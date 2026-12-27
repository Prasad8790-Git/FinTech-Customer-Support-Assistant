"""SentenceTransformer embeddings with persistent Chroma cosine search."""
from functools import lru_cache
import chromadb
from sentence_transformers import SentenceTransformer
from app.config import CHROMA_DIR, COLLECTION_NAME, EMBEDDING_MODEL, TOP_K
from app.ingest import load_pdfs

@lru_cache(maxsize=1)
def get_embedder():
    return SentenceTransformer(EMBEDDING_MODEL)

def get_collection():
    CHROMA_DIR.mkdir(parents=True, exist_ok=True)
    client=chromadb.PersistentClient(path=str(CHROMA_DIR))
    return client.get_or_create_collection(COLLECTION_NAME, metadata={"hnsw:space":"cosine"})

def build_index(force=False):
    col=get_collection()
    if force and col.count():
        existing = col.get(include=[])["ids"]
        if existing:
            col.delete(ids=existing)
    if col.count() and not force: return col.count()
    chunks=load_pdfs()
    if not chunks: raise RuntimeError("No readable PDF text found in data/raw.")
    model=get_embedder()
    for i in range(0,len(chunks),64):
        batch=chunks[i:i+64]
        vectors=model.encode([x["text"] for x in batch],normalize_embeddings=True).tolist()
        col.upsert(ids=[x["id"] for x in batch],documents=[x["text"] for x in batch],
          embeddings=vectors,metadatas=[{k:x[k] for k in ("source","page","section","citation")} for x in batch])
    return col.count()

def retrieve(query, top_k=TOP_K):
    col=get_collection()
    if col.count()==0: build_index()
    vector=get_embedder().encode([query],normalize_embeddings=True).tolist()
    r=col.query(query_embeddings=vector,n_results=min(top_k,col.count()),
                include=["documents","metadatas","distances"])
    hits=[]
    for doc,meta,dist,cid in zip(r["documents"][0],r["metadatas"][0],r["distances"][0],r["ids"][0]):
        hits.append({"id":cid,"text":doc,"source":meta["source"],"page":meta["page"],
          "section":meta["section"],"citation":meta["citation"],"score":round(max(0,1-float(dist)),4)})
    return hits
