"""Page-aware PDF extraction, cleanup and overlapping chunking."""
import hashlib, json, re
from pathlib import Path
import pymupdf
from app.config import RAW_DIR, DATA_DIR
CHUNK_WORDS, OVERLAP_WORDS = 220, 40

def clean_text(text):
    text = text.replace("\u25a0", "₹").replace("■", "₹")
    text = re.sub(r"(?<=\w)-\n(?=\w)", "", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    lines = [x.strip() for x in text.splitlines()]
    return "\n".join(x for x in lines if x and not re.fullmatch(r"\d{1,3}", x)).strip()

def split_page(text, source, page):
    text = clean_text(text)
    if not text: return []
    section = "General"
    for line in text.splitlines():
        if re.match(r"^(Section\s+\d+|\d+\.\d+)\b", line, re.I):
            section = line[:140]; break
    words, chunks, start = text.split(), [], 0
    while start < len(words):
        end = min(start + CHUNK_WORDS, len(words))
        body = " ".join(words[start:end]).strip()
        if len(body) >= 35:
            cid = hashlib.sha1(f"{source}|{page}|{start}|{body}".encode()).hexdigest()[:14]
            chunks.append({"id":cid,"text":body,"source":source,"page":page,
                           "section":section,"citation":f"{source} — page {page} ({section})"})
        if end == len(words): break
        start = end - OVERLAP_WORDS
    return chunks

def load_pdfs(raw_dir=RAW_DIR):
    result = []
    for pdf in sorted(Path(raw_dir).glob("*.pdf")):
        doc = pymupdf.open(pdf)
        for i, page in enumerate(doc):
            result.extend(split_page(page.get_text("text"), pdf.name, i+1))
        doc.close()
    return result

def save_processed(chunks, output=None):
    output = output or DATA_DIR/"processed"/"chunks.jsonl"
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8") as f:
        for x in chunks: f.write(json.dumps(x, ensure_ascii=False)+"\n")
    return output

if __name__ == "__main__":
    chunks=load_pdfs(); print(f"{len(chunks)} chunks -> {save_processed(chunks)}")
