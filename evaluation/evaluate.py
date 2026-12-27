import json
from pathlib import Path
from app.retrieval import retrieve,build_index
ROOT=Path(__file__).resolve().parents[1]
def run():
    build_index(); cases=json.loads((ROOT/"evaluation/golden_questions.json").read_text())
    hits=terms=found=0
    for c in cases:
        result=retrieve(c["question"],5); ok=any(x["source"]==c["source"] for x in result); hits+=ok
        text=" ".join(x["text"].lower() for x in result)
        n=sum(t.lower() in text for t in c["expected"]); terms+=len(c["expected"]); found+=n
        print(("PASS" if ok else "MISS")+" | "+c["question"])
        print("  "+", ".join(f"{x['source']} p.{x['page']} ({x['score']:.2f})" for x in result[:3]))
    print(f"\nSource hit@5: {hits}/{len(cases)} = {hits/len(cases):.1%}")
    print(f"Expected-term coverage@5: {found}/{terms} = {found/terms:.1%}")
    print("These are retrieval diagnostics, not a semantic answer-quality score.")
if __name__=="__main__": run()
