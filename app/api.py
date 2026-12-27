from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from app.service import ask
from app.retrieval import build_index
app=FastAPI(title="FinTech Customer Support Assistant API",version="1.0.0")
class AskRequest(BaseModel):
    question:str=Field(min_length=3,max_length=1500)
    top_k:int=Field(default=5,ge=1,le=10)
@app.get("/health")
def health(): return {"status":"ok","service":"finbase-rag"}
@app.post("/admin/reindex")
def reindex():
    try: return {"chunks_indexed":build_index(force=True)}
    except Exception as e: raise HTTPException(500,detail=str(e))
@app.post("/ask")
def ask_endpoint(payload:AskRequest):
    try: return ask(payload.question,payload.top_k)
    except ValueError as e: raise HTTPException(400,detail=str(e))
    except Exception as e: raise HTTPException(500,detail=f"RAG request failed: {e}")
