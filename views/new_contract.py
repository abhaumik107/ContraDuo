"""The New contract page: upload, set up, run and delete."""
import uuid
from pathlib import Path
import streamlit as st
import retriever as store
import ui
from long_samples import LEADS, LONG_SAMPLES, long_pdf
from views.common import redirect, run
from views.samples import SAMPLES, sample_pdf

NEW_CSS = """<style>
.st-key-nc_file,.st-key-nc_setup{background:#0a1628e6;border-color:#2d5580!important;border-radius:14px;padding:1.25rem}
.st-key-nc_file h4,.st-key-nc_setup h4{padding:0 0 .25rem;font-size:1.3rem;color:#fff}
:is(.st-key-nc_file,.st-key-nc_setup) [data-testid="stWidgetLabel"] p{font-size:1rem!important;font-weight:600;color:#eaf2ff}
:is(.st-key-nc_file,.st-key-nc_setup) [role="radiogroup"] p{font-size:1rem!important;color:#eaf2ff}
:is(.st-key-nc_file,.st-key-nc_setup) [data-testid="stCaptionContainer"] p{font-size:.92rem!important;color:#b9cbe3}
.st-key-nc_run button{min-height:3.2rem;background:linear-gradient(100deg,#e8bd63,#ffe2a1);border-color:#ffe08a;color:#14100a}
.st-key-nc_run button p{font-size:1.1rem!important;font-weight:700}
.st-key-nc_run button:disabled{background:#1b2b42;border-color:#3a5273;color:#a9bbd6}
</style>"""

def remove_contracts(graph, user, doc_ids):
    """Delete this user's contracts with their reviews, chats, checkpoints and report files."""
    for old_tid in store.reviews(user, 10000):
        values = graph.get_state({"configurable": {"thread_id": old_tid}}).values
        if values.get("doc_id") in doc_ids and values.get("docx"):
            for suffix in (".pdf", ".json", ".docx"):
                Path(values["docx"]).with_suffix(suffix).unlink(missing_ok=True)
    for d in doc_ids:
        for old_tid in store.delete_doc(user, d):
            graph.checkpointer.delete_thread(old_tid)
    st.query_params.clear()
    redirect("New contract", "Deleted.")

def render(graph, user, tid):
    """Draw the page. Returns the review id, which changes when a review is started."""
    st.markdown(NEW_CSS, unsafe_allow_html=True)
    saved = {d: (n, empty) for d, n, empty in store.docs(user)}
    contract_col, setup_col = st.columns([3, 2], gap="medium")
    with contract_col, st.container(border=True, key="nc_file"):
        st.markdown("#### 1. Add your contract")
        files = st.file_uploader("Contract PDF, or photos of its pages", type=["pdf", "jpg", "jpeg", "png"], accept_multiple_files=True)
        st.caption("Photos are read in file name order. Scanned pages are sent to Gemini.")
        picked = st.selectbox("Or use a saved contract", list(saved), index=None,
                              format_func=lambda d: saved[d][0], disabled=bool(files))
        choice = st.selectbox("No contract handy? Pick a sample", list(SAMPLES) + list(LONG_SAMPLES), index=None,
                              disabled=bool(files or picked))
        sample = None
        if choice and not (files or picked):
            if c := LONG_SAMPLES.get(choice):
                data, filename = long_pdf(c, LEADS[c["file"]]), f'{c["file"]}_{c["role"].lower()}.pdf'
                source = repr(c)
            else:
                data, filename = sample_pdf(SAMPLES[choice]), "sample_" + choice.split(" (")[0].lower().replace(" ", "_") + ".pdf"
                source = SAMPLES[choice]
            # identity is the sample text, so the same sample is not saved twice
            sample = (filename, data, (filename + source).encode())
            st.download_button("Download a copy (optional)", data, filename, "application/pdf")
    with setup_col, st.container(border=True, key="nc_setup"):
        st.markdown("#### 2. Set up the review")
        role = st.selectbox("Your role", ["Vendor / Freelancer", "Client / Company", "Employee"])
        stance = st.radio("Stance", ["Balanced", "Strict / Protective"], horizontal=True)
        again = st.radio("If you reviewed this contract before", ["Open the saved review", "Start from scratch"])
        start = st.button("Run Contract Review", key="nc_run", disabled=not (files or picked or sample), type="primary", width="stretch")
        if not (files or picked or sample):
            st.caption("Add or choose a contract to start.")
    if start:  # hand over to Clause review, which shows the animations and the pipeline
        st.session_state["pending"] = (files, picked, sample, role, stance, again)
        st.session_state["goto"] = "Clause review"
        st.rerun()
    target = picked
    if target and saved[target][1]:
        st.warning(f"{saved[target][1]} pages had no readable text (scanned?) and are not covered.")
    if saved:
        with st.expander(f"Saved contracts ({len(saved)}): delete old records"):
            st.caption("Deleting removes the contract, its reviews, chat and reports. This cannot be undone.")
            for d, (n, _) in saved.items():
                name_col, button_col = st.columns([5, 1], vertical_alignment="center")
                name_col.write(n)
                with button_col.popover("Delete"):
                    st.write(f"Delete **{n}**?")
                    if st.button("Yes, delete", key=f"del{d}"):
                        remove_contracts(graph, user, [d])
            with st.popover("Delete all my contracts"):
                st.write(f"Delete all {len(saved)} contracts and their records?")
                if st.button("Yes, delete everything", key="del_all"):
                    remove_contracts(graph, user, list(saved))
    return tid


def run_pending(graph, user):
    """Runs the review requested on New contract, inside the Clause review tab."""
    if "pending" not in st.session_state:
        return None
    files, picked, sample, role, stance, again = st.session_state.pop("pending")
    tid = None
    stage = st.empty()
    try:
        if files and sum(f.size for f in files) > 20 * 1024 * 1024:
            raise ValueError("Upload is over 20 MB. Compress or split it.")
        with ui.working("Reading and indexing your contract…"):
            progress = st.empty()  # the pipeline sits below the two visuals
            ui.timeline({"ingest": "Running"}, {}, progress)
            try:
                with st.spinner("Reading and indexing the contract. The first run also loads the search model, which can take a few minutes…"):
                    doc = store.ingest(user, *store.from_uploads(files)) if files else store.ingest(user, *sample) if sample else picked
            finally:
                progress.empty()
    except Exception as e:
        ui.timeline({"ingest": "Failed"}, {}, stage)
        st.error(str(e))
        st.stop()
    stage.empty()
    found = store.find_review(user, doc, role, stance) if again == "Open the saved review" else None
    if again == "Start from scratch":  # drop saved AI replies so the agents really run again; page scans are kept
        store._run("delete from cache where owner=? and key not like 'ocr%'", (user,))
    if found:
        st.query_params["review"] = tid = found
        redirect("Clause review", "Opened your saved review.")
    else:
        tid = uuid.uuid4().hex
        store.add_review(tid, user, doc, role, stance)
        st.query_params["review"] = tid
        name = next(n for d, n, _ in store.docs(user) if d == doc)
        if run(graph, {"owner": user, "doc_id": doc, "name": name, "role": role, "stance": stance},
               {"configurable": {"thread_id": tid}}):
            redirect("Clause review", "Review ready. Approve or reject each clause.")
        st.button("Go to Clause review to retry", on_click=ui.go, args=("Clause review",))
    return tid
