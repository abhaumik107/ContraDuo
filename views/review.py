"""Clause review, Constellation and Export: everything that shows the open review."""
from pathlib import Path
import streamlit as st
from langgraph.types import Command
import retriever as store
import ui
from analysis.constellation import ai_links, local_links
from docx_exporter import export
from views.common import redirect, run
from views.tools import clause_dashboard, game_hud

def never_started(graph, user, tid, config, review):
    """A review saved while the server was busy has no checkpoint, so offer to start it."""
    info = store.review_info(user, tid)
    if not info:
        return
    doc, role, stance = info
    with review:
        st.warning("This review has not started yet.")
        if st.button("Start this review"):
            name = next(n for d, n, _ in store.docs(user) if d == doc)
            if run(graph, {"owner": user, "doc_id": doc, "name": name, "role": role, "stance": stance}, config):
                st.rerun()

def dashboard_top(graph, user, tid, s, m, status, clauses):
    links, deep = local_links(clauses), st.session_state.get(f"sky-{tid}")
    if deep is not None:
        pairs = {frozenset((x["a"], x["b"])) for x in deep}
        links = deep + [x for x in links if frozenset((x["a"], x["b"])) not in pairs]
    past = [(i, v, when) for i, v, when in ui.reviews(graph, user)]
    scored = [v["clauses"] for _, v, _ in sorted(past, key=lambda r: r[2]) if v.get("clauses") and all("score" in c for c in v["clauses"])]
    runs = [round(100 - 10 * sum(c["score"] for c in x) / len(x)) for x in scored]
    names = [(i, v.get("name", "Unnamed")) for i, v, _ in sorted(past, key=lambda r: -r[2])]
    pdf = Path(s["docx"]).with_suffix(".pdf") if s.get("docx") else None
    clause_dashboard(s.get("name", "contract"), clauses, status, m["nodes"], links, deep is not None, runs, names, tid,
                     pdf.read_bytes() if pdf and pdf.exists() else None)

def decide_all(keys, choice):
    """Button callback: it runs before the radios are drawn, so it may set their values."""
    for key in keys:
        st.session_state[key] = choice

def render(graph, user, tid, config, snap, s, m, review, sky_tab, export_tab):
    if tid and not s:
        never_started(graph, user, tid, config, review)
    if snap and snap.next and snap.next != ("human",):
        with review:
            st.warning("This review stopped before finishing.")
            if st.button("Retry from last checkpoint") and run(graph, None, config):
                st.rerun()
    if not s.get("clauses") or snap.next not in (("human",), ()):
        with review:
            st.info("No clauses ready to review yet.")
        with sky_tab:
            st.info("Run or open a review to see its constellation.")
        with export_tab:
            st.info("Exports appear after final approval.")
        st.stop()
    with review:
        done_nodes = {"ingest": "Completed"} | {k: "Completed" for k in m["nodes"]} | {"human": "Completed" if s.get("docx") else "Running"}
        clauses = s["clauses"]
        dashboard_top(graph, user, tid, s, m, done_nodes, clauses)
    with review, st.container(key="cr_below"):
        sections = store.sections(user, s["doc_id"])
        st.caption(f"{len(sections)} sections found, {len(clauses)} reviewed.")
        with st.expander("Sections NOT reviewed"):
            used = {c["section"] for c in clauses}
            for i, t in enumerate(sections):
                if i not in used:
                    st.text(t)

        done = bool(s.get("docx"))
        if st.session_state.pop("celebrate", False):
            st.balloons()
        progress = st.empty()
        decisions = {}
        if not done:
            keys = [f"{tid}d{c['id']}" + (f"-{c['edits']}" if c.get("edits") else "") for c in clauses]  # same keys as the radios below
            for col, (text, choice) in zip(st.columns(3), (("Approve all", "Approve"), ("Reject all", "Reject"), ("Clear all", None))):
                col.button(text, key=f"all_{choice}", on_click=decide_all, args=(keys, choice), width="stretch")
            st.caption("This sets every clause at once. You can still change any one of them before final approval.")
        for c in sorted(clauses, key=lambda c: -c["score"]):
            boss = {"High": "🐉 BOSS", "Medium": "⚔️ ELITE", "Low": "🛰️ SCOUT"}[c["level"]]
            with st.container(key=f"cl_{c['level']}_{c['id']}"), st.expander(f"{boss} · {c['level']} {c['score']}/10 · {c['title']}"):
                left, right = st.columns(2)
                with left:
                    st.caption("Original wording")
                    ui.original(c)
                old = c.get("decision", {})
                # after a re-check the widgets are new, so the decision has to be made again
                again = f"-{c['edits']}" if c.get("edits") else ""
                text = right.text_area("Proposed counter-clause (editable)", height=260, value= old.get("text", c["counter_clause"]), key=f"{tid}t{c['id']}{again}", disabled=done)
                choice = right.radio("Decision", ["Approve", "Reject"], index=(0 if old["approve"] else 1) if old else None,
                                     key=f"{tid}d{c['id']}{again}", horizontal=True, disabled=done)
                if not c["approved"]:
                    st.error("Critic still not satisfied: " + c["feedback"])
                if not c["evidence"]:
                    st.warning("No sufficiently relevant evidence found.")
                why, proof = st.tabs(["Why it matters", f"Evidence ({len(c['evidence'])})"])
                with why:
                    st.write(c["explanation"])
                    st.write("**Problems:**", "; ".join(c["problems"]))
                    st.write("**Obligations:**", "; ".join(c["obligations"]))
                    st.write("**Ambiguities:**", "; ".join(c["ambiguities"]))
                    st.write("**Uncertainty:**", c["uncertainty"])
                    if c.get("feedback") and c["approved"]:
                        st.caption("Critic: " + c["feedback"])
                with proof:
                    for e in c["evidence"]:
                        st.markdown(f"- `{e['source_id']}` `{e['authority_tier']}` **{e['source_title']}** ({e['jurisdiction']}): {e['standard_position']} "
                                    f"_{e['scope_and_limitations']}_ {e['source_url'] or '(no verified link)'}")
                if choice:
                    decisions[c["id"]] = {"approve": choice == "Approve", "text": text}

        with progress.container():
            game_hud(clauses, set(decisions))
        edited = sum(decisions[c["id"]]["approve"] and decisions[c["id"]]["text"].split() != c["counter_clause"].split()
                     for c in clauses if c["id"] in decisions)
        if not done and edited:
            st.info(f"You edited {edited} approved proposal(s). The critic will check them again before the report is made.")
        if not done and st.button("Final approval", type="primary", disabled=len(decisions) < len(clauses)):
            if run(graph, Command(resume=decisions), config):
                if graph.get_state(config).values.get("docx"):
                    st.session_state["celebrate"] = True
                    redirect("Export", "Approved. Your report is ready to download.")
                redirect("Clause review", "Your edited wording was re-checked. Read the critic's verdict and decide again.")
    with sky_tab:
        title, action = st.columns([2, 1])
        links = local_links(clauses)
        key = f"sky-{tid}"
        if action.button("Find hidden dependencies and conflicts (uses one AI request)", disabled=key in st.session_state):
            try:
                with ui.working("Comparing your clauses…"), st.spinner("Reading the clauses against each other…"):
                    st.session_state[key] = ai_links(user, s["doc_id"], clauses)
                st.rerun()
            except Exception as e:
                st.error(str(e))
        deep = st.session_state.get(key)
        if deep is not None:
            pairs = {frozenset((x["a"], x["b"])) for x in deep}
            links = deep + [x for x in links if frozenset((x["a"], x["b"])) not in pairs]
            st.caption(f"AI found {sum(x['kind'] == 'conflicts' for x in deep)} possible conflicts and "
                       f"{sum(x['kind'] == 'depends' for x in deep)} dependencies. Check each against the wording.")
        from views.tools import constellation_view
        constellation_view(user, s["doc_id"], clauses, links)
    with export_tab:
        if not done:
            st.info("Exports appear after final approval in Clause review.")
        else:
            ui.cards([("Clauses reviewed", len(clauses)), ("Approved changes", sum(c["decision"]["approve"] for c in clauses)),
                      ("High risk", sum(c["level"] == "High" for c in clauses))])
    if done:
        export_tab.download_button("Download audit report (JSON)", Path(s["docx"]).with_suffix(".json").read_bytes(), "audit.json")
        report = Path(s["docx"]).with_suffix(".pdf")  # state key kept from the earlier Word export
        if not report.exists():  # a review approved before the switch to PDF
            export(s["name"], s["clauses"], store.sections(user, s["doc_id"]), report)
        export_tab.download_button("Download redlined PDF", report.read_bytes(), "contraduo_review.pdf", "application/pdf")
