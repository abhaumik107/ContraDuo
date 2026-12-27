"""Legal Compliance Agent results, shown under the checklist on the Compliance page."""
import streamlit as st
import ui
from agents.common import review_slots
from agents.compliance import analyse

COLOR = {"Missing": "#ff4d6d", "Potential Concern": "#ff8a1f", "Requires Manual Review": "#ffe27a", "Compliant": "#2dffb3"}

def render(user, doc, kind):
    st.markdown("#### Legal Compliance Agent")
    st.caption("Uses AI requests to compare contract sections with the configured playbook rules. It is a screening aid, "
               "not legal advice or proof of compliance, and it never changes or approves your contract.")
    key = f"compliance-{user}-{doc}-{kind}"
    if st.button("Run Legal Compliance Agent", key="run_compliance", disabled=key in st.session_state):
        if not review_slots.acquire(blocking=False):
            st.warning("The server is busy with other reviews. Wait a minute, then try again.")
        else:
            try:
                with ui.working("Checking your contract against the rules…"), st.spinner("Checking your contract against the rules…"):
                    st.session_state[key] = analyse(user, doc, kind)
                st.rerun()
            except Exception as e:
                st.error(str(e))
            finally:
                review_slots.release()
    result = st.session_state.get(key)
    if result is None:
        return
    findings = result["findings"]
    ui.cards([(status, str(sum(f["status"] == status for f in findings))) for status in COLOR])
    st.caption(f"{result['assessed']} of {result['sections']} sections were compared with at least one rule.")
    if result["without_rule"]:
        st.caption("No configured rule matched, so NOT assessed: " + ", ".join(f"S{n}" for n in result["without_rule"]))
    if result["over_limit"]:
        st.warning(f"The last {result['over_limit']} sections were NOT assessed (limit MAX_COMPLIANCE_SECTIONS).")
    if result["discarded"]:
        st.caption(f"{result['discarded']} model item(s) naming an unknown section or rule were discarded.")
    for f in findings:
        clause = "Whole contract" if f["clause_id"] == "-" else f["clause_id"]
        with st.expander(f"{f['status']} · {clause} · {f['category']}"):
            ui.html(ui.badge(f["status"], COLOR[f["status"]]) + ui.badge(f"Severity {f['severity']}"))
            for label, value in (("Contract excerpt", f["excerpt"]), (f"Applicable rule ({f['rule_id']})", f["rule"]),
                                 ("Explanation", f["explanation"]), ("Supporting evidence", f["evidence"]),
                                 ("Suggested correction (draft, review before use)", f["suggestion"])):
                if value:
                    st.caption(label)
                    st.text(value)
