"""Grounded answer generation with explicit unsupported-question handling."""
from openai import OpenAI
from app.config import OPENAI_API_KEY, OPENAI_MODEL, OPENAI_BASE_URL, MIN_RELEVANCE
SYSTEM = """You are FinTech Customer Support Assistant's customer support knowledge assistant. Answer ONLY from the supplied
retrieved context. Never invent policy or use outside knowledge. If the answer is absent, say:
'I couldn't find this information in the FinTech Customer Support Assistant knowledge base.' If evidence is incomplete or
ambiguous, explain the limitation. Preserve exact amounts, percentages, dates and conditions.
Do not provide personalized financial, legal or investment advice. Cite factual paragraphs with
[Source: filename, page N]. Only use citations supplied in context. Be concise and calm."""
def answer_question(question,hits):
    if not hits or hits[0]["score"] < MIN_RELEVANCE:
        return {"answer":"I couldn't find this information in the FinTech Customer Support Assistant knowledge base. Please rephrase your question or contact FinTech Customer Support Assistant support for confirmation.","supported":False,"mode":"abstain"}
    context="\n\n".join(f"Source: {h['source']}, page {h['page']}, section {h['section']}\n{h['text']}" for h in hits)
    if not OPENAI_API_KEY:
        selected=[h for h in hits[:3] if h["score"]>=MIN_RELEVANCE]
        answer="I found these relevant passages in the FinTech Customer Support Assistant documents:\n\n"
        answer+="\n\n".join(f"- {h['text']}\n  [Source: {h['source']}, page {h['page']}]" for h in selected)
        answer+="\n\nRetrieval-only mode: these are source passages, not an LLM-generated interpretation."
        return {"answer":answer,"supported":True,"mode":"retrieval-only"}
    args={"api_key":OPENAI_API_KEY}
    if OPENAI_BASE_URL: args["base_url"]=OPENAI_BASE_URL
    client=OpenAI(**args)
    response=client.chat.completions.create(model=OPENAI_MODEL,temperature=0.1,
      messages=[{"role":"system","content":SYSTEM},
      {"role":"user","content":f"Question: {question}\n\nRetrieved context:\n{context}\n\nAnswer with accurate source citations."}])
    return {"answer":response.choices[0].message.content,"supported":True,"mode":"llm"}
