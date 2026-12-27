"""Running the workflow with live progress, and moving between pages."""
from pathlib import Path
import streamlit as st
import performance
import ui
from agents.graph import review_slots

def redirect(tab, notice):
    """Open another page after work finishes. Applied on the next run, before the tabs are drawn."""
    st.session_state["goto"], st.session_state["notice"] = tab, notice
    st.rerun()

def run(graph, payload, config):
    if not review_slots.acquire(blocking=False):
        st.warning("The server is busy with other reviews. Wait a minute, then retry from Clause review.")
        return False
    try:
        return pipeline(graph, payload, config)
    finally:
        review_slots.release()

def pipeline(graph, payload, config):
    old = graph.get_state(config).values
    times = performance.summary(old.get("perf", []))["nodes"]
    state = {"ingest": "Completed"} | {k: "Completed" for k in times}
    with ui.working("AI agents are reviewing your contract…"), st.status("Agents working…", expanded=True) as box:
        slot = st.empty()
        try:
            for ev in graph.stream(payload, config, stream_mode="tasks"):
                node = ev["name"]
                if "input" in ev:
                    state[node] = "Running"
                else:
                    state[node] = "Failed" if ev.get("error") else "Pending" if ev.get("interrupts") else "Completed"
                    for r in (ev.get("result") or {}).get("perf", []):
                        if r["kind"] == "node":
                            times[node] = times.get(node, 0) + r["s"]
                ui.timeline(state, times, slot)
            box.update(label="Step complete", state="complete")
            return True
        except Exception as e:
            ui.timeline({k: "Failed" if v == "Running" else v for k, v in state.items()}, times, slot)
            box.update(label="Failed", state="error")
            st.error(str(e))
            return False
