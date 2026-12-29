"""Money map, Compliance, Ask your contract, Safe share and Performance."""
import os
import streamlit as st
import retriever as store
import ui
from analysis.checklist import TYPES, check
from analysis.money_map import money_map
from llm_config import find_names, mask
from rag.qa import answer
from views import legal_compliance

def ask(user):
    st.subheader("Ask your contract")
    st.caption("This is where the Hybrid RAG shortcut leads. Answers cite sections of your contract. "
               "Long contracts are searched by keyword and meaning first; short ones are read in full.")
    mine = {d: n for d, n, _ in store.docs(user)}
    if not mine:
        st.info("Upload a contract and run a review first.")
    else:
        doc = st.selectbox("Contract", list(mine), format_func=mine.get, key="ask_doc")
        for who, body in store.chat(user, doc):
            st.chat_message(who).write(body)
        with st.form("ask", clear_on_submit=True):
            question = st.text_input("Question about this contract")
            sent = st.form_submit_button("Ask")
        if sent and question.strip():
            try:
                with ui.working("Searching your contract…"), st.spinner("Searching your contract…"):
                    answer(user, doc, question.strip())
                st.rerun()
            except Exception as e:
                st.error(str(e))

def money(user):
    ui.html('<i class="fx-money" aria-hidden="true"></i>')
    mine = {d: n for d, n, _ in store.docs(user)}
    if not mine:
        st.info("Upload a contract to see its money map.")
    else:
        doc = st.selectbox("Contract", list(mine), format_func=mine.get, key="money_doc")
        rows, unlimited = money_map(store.sections(user, doc))
        if unlimited:
            st.warning("No upper limit: this contract states unlimited liability. " + unlimited[0])
        if not rows:
            st.info("No rupee amounts (Rs., ₹ or INR) were found.")
        else:
            daily = sum(r["amount"] for r in rows if r["per_day"])
            days = st.slider("What if things run late by this many days?", 0, 180, 30) if daily else 0
            total = lambda kind: sum(r["amount"] for r in rows if r["kind"] == kind and not r["per_day"])
            payment = max((r["amount"] for r in rows if r["kind"] == "Payment"), default=0)
            exposure = daily * days + total("Penalty") + total("Damages") + total("Deposit")
            ui.cards([("Largest payment stated", f"Rs. {payment:,.0f}"), ("Delay charges", f"Rs. {daily * days:,.0f}"),
                      ("Amount at risk", f"Rs. {exposure:,.0f}" + (" + no limit" if unlimited else ""))])
            chart = {}
            for r in rows:
                chart[r["kind"]] = chart.get(r["kind"], 0) + r["amount"] * (days if r["per_day"] else 1)
            st.bar_chart({"Rupees": chart}, horizontal=True, color="#ffc531")
            st.caption("Worked out from the figures written in the contract. At risk adds delay charges, penalties, damages "
                       "and deposits. It does not know which side pays or detect caps, so read the lines below.")
            for r in rows:
                with st.expander(f"{r['kind']}: Rs. {r['amount']:,.0f}" + (" per day" if r["per_day"] else "")):
                    st.text(r["source"])

def compliance(user):
    mine = {d: n for d, n, _ in store.docs(user)}
    if not mine:
        st.info("Upload a contract to check it against the checklist.")
    else:
        doc = st.selectbox("Contract", list(mine), format_func=mine.get, key="compliance_doc")
        kind = st.selectbox("Type of contract", TYPES, key="compliance_type")
        rows = check(store.sections(user, doc), kind)
        missing = [r for r in rows if not r["hits"]]
        ui.cards([("Items checked", str(len(rows))), ("Wording found", str(len(rows) - len(missing))),
                  ("Not detected", str(len(missing)))])
        st.caption("This is a keyword search of the whole contract, with no AI call. Found wording can still be weak or "
                   "unfavourable, and different wording can be missed. It is not a legal compliance certificate.")
        for r in missing:
            st.warning(f"{r['name']}: not detected. Please check the contract.")
        for r in rows:
            if r["hits"]:
                with st.expander(f"{r['name']}: found in {len(r['hits'])} section(s)"):
                    for n, line in r["hits"][:3]:
                        st.caption(f"Section S{n}")
                        st.text(line)
        legal_compliance.render(user, doc, kind)

def safe_share(user):
    sharing = os.environ.get("SAFE_SHARE", "1") == "1"
    mine = {d: n for d, n, _ in store.docs(user)}
    st.write("Names, emails, phone numbers, PAN, Aadhaar, GSTIN, IFSC and account numbers are replaced with "
             "placeholders before text is sent to Gemini or Groq, then restored on your screen.")
    st.warning("Automatic masking can miss names, addresses and unusual formats. Scanned pages and photos are sent "
               "as images and are not masked.")
    if mine:
        doc = st.selectbox("Contract", list(mine), format_func=mine.get, key="safe_doc")
        text = "\n".join(store.sections(user, doc))
        safe, table = mask(text, find_names(text))
        ui.cards([("Details hidden", len(table)), ("Safe share", "On" if sharing else "Off")])
        left, right = st.columns(2)
        left.caption("Hidden on the way out")
        left.table({"Placeholder": list(table), "Your text": list(table.values())}) if table else left.info("Nothing detected.")
        right.caption("What the model receives (start of contract)")
        right.text(safe[:2500])

def performance_page(m):
    ui.html('<i class="fx-perf" aria-hidden="true"></i>')
    if not m["total"]:
        st.info("Timings appear after a review runs.")
    else:
        ui.cards([("Processing time", f"{m['total']:.1f}s"), ("LLM requests", m["calls"]),
                  ("Average LLM response", f"{m['avg_llm']:.2f}s"), ("Failed / retried", f"{m['failed']} / {m['retries']}")])
        ui.cards([(label, f"{m['nodes'].get(k, 0):.2f}s") for k, label in
                  [("extract", "Clause extraction"), ("negotiate", "Negotiation"), ("critic", "Critic")]])
        ui.cards([("Embedding", f"{m['embedding']:.2f}s"), ("RAG retrieval", f"{m['retrieval']:.3f}s")])
        st.bar_chart({"Seconds": {ui.STAGES[k]: v for k, v in m["nodes"].items()}}, horizontal=True, color="#ffc531")
        if m["providers"]:
            st.caption("Requests by provider")
            st.bar_chart({"Requests": m["providers"]}, color="#ffc531")
