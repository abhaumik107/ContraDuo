"""Running the workflow in the background with live progress, and moving between pages."""
import threading
from contextvars import copy_context
from datetime import datetime
import streamlit as st
import performance
import ui
from agents.graph import review_slots

def redirect(tab, notice):
    """Open another page after work finishes. Applied on the next run, before the tabs are drawn."""
    st.session_state["goto"], st.session_state["notice"] = tab, notice
    st.rerun()

JOBS = {}  # user -> the review being worked on; lives in the server, so it outlasts page changes and refreshes

class Job:
    def __init__(self, tid, state, times):
        self.tid, self.state, self.times = tid, state, times
        self.history = [(dict(state), dict(times), datetime.now())]
        self.done = self.settled = self.saved = self.resume = False
        self.error, self.keep = None, {}

    def step(self):
        self.history.append((dict(self.state), dict(self.times), datetime.now()))

def busy(user):
    job = JOBS.get(user)
    return bool(job and not job.done)

def start(user, job, work):
    """Run work(job) on its own thread. Nothing in there may touch the page."""
    if busy(user):
        st.warning("A review is already running. Open Clause review to follow it.")
        return False
    if not review_slots.acquire(blocking=False):
        st.warning("The server is busy with other reviews. Wait a minute, then retry from Clause review.")
        return False

    def worker():
        try:
            work(job)
        except Exception as e:
            job.state = {k: "Failed" if v == "Running" else v for k, v in job.state.items()}
            job.error = str(e)
            job.step()
        finally:
            review_slots.release()
            job.done = True

    JOBS[user] = job
    threading.Thread(target=copy_context().run, args=(worker,), daemon=True).start()
    return True

def stream(graph, payload, config, job):
    for ev in graph.stream(payload, config, stream_mode="tasks"):
        node = ev["name"]
        if "input" in ev:
            job.state[node] = "Running"
        else:
            job.state[node] = "Failed" if ev.get("error") else "Pending" if ev.get("interrupts") else "Completed"
            for r in (ev.get("result") or {}).get("perf", []):
                if r["kind"] == "node":
                    job.times[node] = job.times.get(node, 0) + r["s"]
        job.step()

def run(graph, payload, config):
    """Start or continue a saved review. Returns True once it is under way."""
    user, tid = st.session_state["user"], config["configurable"]["thread_id"]
    times = performance.summary(graph.get_state(config).values.get("perf", []))["nodes"]
    job = Job(tid, {"ingest": "Completed"} | {k: "Completed" for k in times}, dict(times))
    # a re-check redraws the page, so remember the choices already made
    job.resume = payload is not None and not isinstance(payload, dict)
    job.keep = {k: v for k, v in st.session_state.items() if str(k).startswith(f"{tid}d")}
    return start(user, job, lambda job: stream(graph, payload, config, job))

def settle(graph, user):
    """Once the background work ends, open its result. Called before the tabs are drawn."""
    job = JOBS.get(user)
    if not job or not job.done or job.settled:
        return
    job.settled = True
    if job.tid:
        st.query_params["review"] = job.tid
    if job.error:  # stays listed, so Clause review can show what went wrong
        st.toast("The review stopped with an error. Open Clause review.")
        return
    del JOBS[user]
    done = graph.get_state({"configurable": {"thread_id": job.tid}}).values.get("docx")
    st.session_state.update(job.keep)
    if not done:  # the agents have finished: take the user to Clause review, wherever they are
        st.session_state["nav"] = "Clause review"
    if job.saved:
        st.toast("Opened your saved review.")
    elif done:
        st.session_state["celebrate"] = True
        st.toast("Approved. Your report is ready to download.")
        if st.session_state.get("nav") == "Clause review":
            st.session_state["nav"] = "Export"
    elif job.resume:
        st.toast("Your edited wording was re-checked. Read the critic's verdict and decide again.")
    else:
        st.toast("Review ready. Approve or reject each clause.")

def watch(user):
    """Live progress. Redraws itself every second without rerunning the rest of the page."""
    def panel():
        job = JOBS.get(user)
        if not job:
            return
        if job.done and not job.settled:
            st.rerun()
        ui.live_view("The review stopped" if job.error else "AI agents are reviewing your contract…", job.history)
        if job.error:
            st.error(job.error)
            if st.button("Dismiss", key="job_dismiss"):
                JOBS.pop(user, None)
                st.rerun()
        else:
            st.caption("You can open other pages. The review keeps running.")

    job = JOBS.get(user)
    if job:
        st.fragment(panel, run_every=None if job.settled else 1.0)()
