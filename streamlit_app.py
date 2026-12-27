import streamlit as st
from app.service import ask
from app.retrieval import build_index,get_collection
st.set_page_config(page_title="FinTech Customer Support Assistant Support",page_icon="💠",layout="wide")
st.markdown("""<style>
.main{background:#f6f8fb}.block-container{max-width:1120px;padding-top:2rem}
.hero{padding:1.4rem 1.6rem;border-radius:18px;background:linear-gradient(115deg,#10243b,#1d5570);color:white;margin-bottom:1.3rem}
.hero h1{color:white;margin:0;font-size:2rem}.hero p{color:#dce8f2;margin:.35rem 0 0}
</style><div class="hero"><h1>FinTech Customer Support Assistant | Customer Support</h1>
<p>Answers grounded in official FinTech Customer Support Assistant product, payment and compliance documents.</p></div>""",unsafe_allow_html=True)
with st.sidebar:
    st.markdown("### Knowledge base")
    st.caption("Six supplied FinTech Customer Support Assistant policy PDFs are included.")
    if st.button("Build / refresh document index",use_container_width=True):
        with st.spinner("Reading PDFs and creating embeddings..."):
            n=build_index(force=True)
        st.success(f"Indexed {n:,} chunks.")
    try: st.metric("Indexed chunks",f"{get_collection().count():,}")
    except Exception: st.info("Index is created on first question.")
    st.divider()
    st.caption("Document-based information only; not personalized financial advice.")
suggestions=["What is the foreclosure charge on a personal loan?","How long does a failed UPI transaction reversal take?","What are the savings account interest rates?","What documents are accepted for KYC?"]
st.markdown("**Try asking**")
cols=st.columns(4)
for c,q in zip(cols,suggestions):
    if c.button(q,use_container_width=True): st.session_state.pending_question=q
if "messages" not in st.session_state: st.session_state.messages=[]
for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])
        if m.get("sources"):
            with st.expander(f"Sources used ({len(m['sources'])})"):
                for s in m["sources"]:
                    st.markdown(f"**{s['citation']}** · relevance `{s['score']:.3f}`")
                    st.caption(s["excerpt"])
q=st.chat_input("Ask about loans, cards, savings, payments, deposits or KYC...")
if st.session_state.get("pending_question"): q=st.session_state.pop("pending_question")
if q:
    st.session_state.messages.append({"role":"user","content":q})
    with st.chat_message("user"): st.markdown(q)
    with st.chat_message("assistant"):
        with st.spinner("Searching the FinTech Customer Support Assistant knowledge base..."):
            try:
                result=ask(q); st.markdown(result["answer"])
                if result["sources"]:
                    with st.expander(f"Sources used ({len(result['sources'])})",expanded=True):
                        for s in result["sources"]:
                            st.markdown(f"**{s['citation']}** · relevance `{s['score']:.3f}`")
                            st.caption(s["excerpt"])
                if result["mode"]=="retrieval-only": st.info("No LLM key configured; showing retrieved source passages.")
                st.session_state.messages.append({"role":"assistant","content":result["answer"],"sources":result["sources"]})
            except Exception as e: st.error(f"Could not answer: {e}")
if st.session_state.messages and st.button("Clear conversation"):
    st.session_state.messages=[]; st.rerun()
