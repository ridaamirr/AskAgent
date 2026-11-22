"""Demo UI for AskAgent.   pip install -r requirements-ui.txt   then:   streamlit run app.py"""
import streamlit as st

from askagent.service import AskAgentService

st.set_page_config(page_title="AskAgent: Campus Assistant", page_icon="", layout="wide")
st.title("AskAgent: FAST-NU Campus Assistant")

use_hyde = st.sidebar.toggle("HyDE retrieval (V3)", value=False,
                             help="Off = V2 AskAgent, On = V3 AskAgent + HyDE")
show_trace = st.sidebar.toggle("Show agent trace", value=True)
st.sidebar.markdown("**Try:**")
examples = ["What is the per credit hour fee?",
            "I got A, B+ and C in three 3-credit courses. What is my GPA?",
            "Can I still withdraw from a course on 15 March?",
            "What is the weather in Lahore today?"]
clicked = None
for ex in examples:
    if st.sidebar.button(ex, use_container_width=True):
        clicked = ex
if st.sidebar.button("Clear chat"):
    st.session_state.pop("history", None)

service = AskAgentService()
history = st.session_state.setdefault("history", [])


def render(res: dict):
    st.markdown(res["answer"])
    c1, c2, c3 = st.columns(3)
    c1.metric("Route", res["route"])
    c2.metric("Verified", {True: "✅ yes", False: "⚠️ no", None: "n/a"}[res["verified"]])
    c3.metric("Retries", res["retries"])
    if res["tool"]:
        with st.expander("🛠 Tool call", expanded=True):
            st.json(res["tool"])
    if res["sources"]:
        with st.expander(f"📄 Sources ({len(res['sources'])})", expanded=True):
            for s in res["sources"]:
                st.markdown(f"**[{s['n']}] {s['title']}** (p.{s['page']}, {s['date'] or 'n/d'}) · `{s['file']}`")
                st.caption(s["snippet"] + "…")
    if show_trace and res["trace"]:
        with st.expander("🔎 Agent trace"):
            for t in res["trace"]:
                st.markdown(f"- **{t['agent']}**: {t['detail']}")


for turn in history:
    with st.chat_message("user"):
        st.write(turn["question"])
    with st.chat_message("assistant"):
        render(turn["result"])

question = st.chat_input("Ask about fees, policies, the calendar, GPA...") or clicked
if question:
    with st.chat_message("user"):
        st.write(question)
    with st.chat_message("assistant"):
        with st.spinner("Router → retrieval → tools → verifier..."):
            res = service.answer(question, use_hyde=use_hyde)
        render(res)
    history.append({"question": question, "result": res})
