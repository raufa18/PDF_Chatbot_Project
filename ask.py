"""Ask one question from the command line.

  python ask.py data/sample_handbook.pdf "What percentage of classes must I attend?"
  python ask.py my.pdf "Summarise the refund rules" --llm        (needs LLM settings in .env)
"""
import argparse
import sys
from pathlib import Path

from pdfchat.config import Settings
from pdfchat.llm import LLMError, client_from_env, load_dotenv
from pdfchat.loader import PDFError
from pdfchat.pipeline import Chatbot, build_index


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdf", nargs="+", help="one or more PDF files, then the question as the last argument")
    ap.add_argument("--search", default="hybrid", choices=["hybrid", "bm25", "dense"])
    ap.add_argument("--embedder", default="lsa", choices=["lsa", "fastembed", "none"])
    ap.add_argument("--top-k", type=int, default=5)
    ap.add_argument("--llm", action="store_true", help="let a language model write the answer")
    ap.add_argument("--show-passages", action="store_true")
    a = ap.parse_args()
    if len(a.pdf) < 2:
        ap.error("give at least one PDF file and the question")
    *files, question = a.pdf
    load_dotenv()
    settings = Settings(top_k=a.top_k)
    try:
        index = build_index([(Path(f).name, Path(f).read_bytes()) for f in files], settings,
                            None if a.embedder == "none" else a.embedder, cache_dir=".cache")
        client = client_from_env() if a.llm else None
        if a.llm and client is None:
            print("No LLM is configured. Copy .env.example to .env and fill it in, or leave out --llm.", file=sys.stderr)
            return 2
        ans = Chatbot(index, client, settings).ask(question, search=a.search, use_llm=a.llm)
    except (PDFError, LLMError, OSError, RuntimeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    print(ans.text)
    for w in ans.warnings:
        print(f"\n! {w}")
    if ans.citations:
        print("\nSources:", "; ".join(sorted({f"{c.doc} p. {c.page}" for c in ans.citations})))
        if a.show_passages:
            for c in ans.citations:
                print(f"\n--- {c.doc}, page {c.page} ---\n{c.snippet}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
