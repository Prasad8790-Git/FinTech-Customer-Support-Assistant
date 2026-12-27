"""Request orchestration and retrieval observability."""
import json, hashlib
from datetime import datetime, timezone
from app.config import ROOT, LOG_RETRIEVALS
from app.retrieval import retrieve
from app.generation import answer_question

def log_retrieval(question,hits):
    if not LOG_RETRIEVALS: return
    path=ROOT/"logs"/"retrievals.jsonl"; path.parent.mkdir(parents=True,exist_ok=True)
    row={"timestamp":datetime.now(timezone.utc).isoformat(),
      "query_sha256":hashlib.sha256(question.encode()).hexdigest(),"query":question,
      "retrieved":[{"chunk_id":h["id"],"source":h["source"],"page":h["page"],"score":h["score"]} for h in hits]}
    with path.open("a",encoding="utf-8") as f: f.write(json.dumps(row,ensure_ascii=False)+"\n")

def ask(question,top_k=None):
    question=question.strip()
    if not question: raise ValueError("Please enter a question.")
    hits=retrieve(question,top_k=top_k or 5); log_retrieval(question,hits)
    result=answer_question(question,hits)
    sources=[{"citation":h["citation"],"source":h["source"],"page":h["page"],"section":h["section"],
      "score":h["score"],"chunk_id":h["id"],"excerpt":h["text"][:420]} for h in hits if h["score"]>=0.10]
    return {**result,"sources":sources}
