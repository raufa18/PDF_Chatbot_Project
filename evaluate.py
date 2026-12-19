"""Measure how well the search finds the right page.  Run:  python evaluate.py

Metrics (page level, so they do not depend on chunk size):
  Hit@k  - share of answerable questions whose correct page is among the first k results
  MRR    - mean of 1 / (rank of the first result on a correct page)
  answer - share of answerable questions whose extractive answer contains the expected phrase
  refuse - share of unanswerable questions for which the bot says "not found" (coverage gate)
"""
import argparse
import json
from pathlib import Path

from pdfchat.answer import extractive_answer
from pdfchat.config import Settings
from pdfchat.pipeline import build_index

MODES = ("bm25", "dense", "hybrid")


def norm(s: str) -> str:
    return " ".join(s.lower().split())


def evaluate(pdf: str, questions: str, embedder: str | None, chunk_words: int, min_coverage: float = 0.10):
    data = Path(pdf).read_bytes()
    qs = json.loads(Path(questions).read_text(encoding="utf8"))
    ans_q = [q for q in qs if q["type"] == "answerable"]
    un_q = [q for q in qs if q["type"].startswith("unanswerable")]
    st = Settings(chunk_words=chunk_words, overlap_words=max(10, chunk_words // 5))
    idx = build_index([(Path(pdf).name, data)], st, embedder)
    rows = {}
    modes = [m for m in MODES if m == "bm25" or idx.retriever.has_dense]
    for mode in modes:
        ranks = []
        correct = 0
        for q in ans_q:
            hits = idx.retriever.search(q["question"], 5, mode)
            r = next((h.rank for h in hits if h.chunk.page in q["gold_pages"]), None)
            ranks.append(r)
            ans = extractive_answer(q["question"], hits, idx.retriever, min_coverage)
            if ans.found and any(norm(a) in norm(ans.text) for a in q["answer_any"]):
                correct += 1
        n = len(ranks)
        rows[mode] = {
            "hit@1": sum(1 for r in ranks if r == 1) / n,
            "hit@3": sum(1 for r in ranks if r and r <= 3) / n,
            "hit@5": sum(1 for r in ranks if r and r <= 5) / n,
            "mrr": sum(1 / r for r in ranks if r) / n,
            "answer": correct / n,
            "missed": [q["id"] for q, r in zip(ans_q, ranks) if not r or r > 3],
        }
    gate = {}
    for thr in (0.10, 0.25, 0.34):
        res = {}
        for kind in ("far", "near"):
            sel = [q for q in un_q if q["type"].endswith(kind)]
            ok = 0
            for q in sel:
                hits = idx.retriever.search(q["question"], 5, "hybrid" if idx.retriever.has_dense else "bm25")
                ok += not extractive_answer(q["question"], hits, idx.retriever, thr).found
            res[kind] = (ok, len(sel))
        false_refusals = 0
        for q in ans_q:
            hits = idx.retriever.search(q["question"], 5, "hybrid" if idx.retriever.has_dense else "bm25")
            false_refusals += not extractive_answer(q["question"], hits, idx.retriever, thr).found
        res["false"] = (false_refusals, len(ans_q))
        gate[thr] = res
    return {"chunks": len(idx.chunks), "n_answerable": len(ans_q), "n_unanswerable": len(un_q), "modes": rows, "gate": gate}


def to_markdown(results: dict, embedder_name: str) -> str:
    out = []
    for cw, r in results.items():
        out.append(f"### Chunk size {cw} words ({r['chunks']} chunks, {r['n_answerable']} answerable questions)\n")
        out.append("| Search | Hit@1 | Hit@3 | Hit@5 | MRR | Extractive answer correct |")
        out.append("|---|---|---|---|---|---|")
        label = {"bm25": "Keyword (BM25)", "dense": f"Semantic ({embedder_name})", "hybrid": "Hybrid (BM25 + semantic, RRF)"}
        for m, v in r["modes"].items():
            out.append(f"| {label[m]} | {v['hit@1']:.2f} | {v['hit@3']:.2f} | {v['hit@5']:.2f} | {v['mrr']:.2f} | {v['answer']:.2f} |")
        out.append("")
        out.append("Refusal gate (extractive mode says \"not found\" when the question's rare words are missing from the best passages):\n")
        out.append("| min_coverage | Far-off questions refused | Near-miss questions refused | Answerable questions wrongly refused |")
        out.append("|---|---|---|---|")
        for thr, g in r["gate"].items():
            out.append(f"| {thr} | {g['far'][0]}/{g['far'][1]} | {g['near'][0]}/{g['near'][1]} | {g['false'][0]}/{g['false'][1]} |")
        out.append("")
    return "\n".join(out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", default="data/sample_handbook.pdf")
    ap.add_argument("--questions", default="data/eval_questions.json")
    ap.add_argument("--embedder", default="lsa", choices=["lsa", "fastembed", "none"])
    ap.add_argument("--chunk-words", type=int, nargs="+", default=[60, 120])
    ap.add_argument("--write", help="write the markdown tables to this file")
    a = ap.parse_args()
    emb = None if a.embedder == "none" else a.embedder
    res = {cw: evaluate(a.pdf, a.questions, emb, cw) for cw in a.chunk_words}
    md = to_markdown(res, a.embedder)
    print(md)
    for cw, r in res.items():
        for m, v in r["modes"].items():
            if v["missed"]:
                print(f"chunk {cw}, {m}: correct page not in top 3 for {v['missed']}")
    if a.write:
        Path(a.write).write_text(md, encoding="utf8")
