# Ask Your PDF — a PDF question-answering chatbot (RAG)

Upload one or more PDF files, ask a question in plain English, and get an answer **with the page number**.
If the answer is not in the PDF, the bot says so instead of guessing.

It runs on your own computer. It works **without any API key** (it copies the best sentences from the PDF).
If you connect a language model, it can also write a short answer from those sentences, with page citations.

![screenshot](docs/screenshot.png)

## What it does

| Step | What happens | File |
|---|---|---|
| 1. Read | Text is taken out of each page. Repeated headers/footers are removed. Table pages are read in layout mode. Scanned, locked or broken PDFs give a clear message. | `pdfchat/loader.py` |
| 2. Cut | Each page is cut into passages of about 120 words. A passage never crosses a page, so a citation is always one page. | `pdfchat/chunker.py` |
| 3. Search | **BM25** (exact words) and **vector search** (meaning) run together and are merged with **Reciprocal Rank Fusion**. | `pdfchat/bm25.py`, `embeddings.py`, `retriever.py` |
| 4. Answer | *Without a model:* the best sentences are copied from the PDF. *With a model:* the model gets only the best passages and must cite them as `[S1]`; the app turns these into `[file, p. N]` and removes citations that do not exist. | `pdfchat/answer.py`, `llm.py` |
| 5. Interface | Streamlit chat with sources, highlighted words, search settings. | `app.py` |

Vector search uses **LSA** (TF-IDF + SVD) by default, so nothing has to be downloaded. For better meaning search you can
install `fastembed` (neural embeddings, runs on CPU) and pick it in the sidebar.

## Quick start (Windows)

1. Install Python 3.10 or newer. Extract the ZIP. Open Command Prompt **inside the extracted folder**.
   Check: `dir` must show `app.py` and `requirements.txt`.
2. ```
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   python -m streamlit run app.py
   ```
3. A browser tab opens. Click **Use the sample handbook** and try the suggested questions, or upload your own PDF.

macOS / Linux: `source venv/bin/activate` instead of `venv\Scripts\activate`.

Command line: `python ask.py data/sample_handbook.pdf "What percentage of classes must I attend?"`

### Using a language model (optional)

Copy `.env.example` to `.env`, remove the `#` in front of one block and fill it in (Anthropic, Ollama on your computer, or Gemini).
Restart the app, then choose **Written by an AI model** in the sidebar. Or paste the key into the sidebar; it stays only in that browser session.
The key is never written to a file or a log by the app, and `.env` is in `.gitignore`.
If the model call fails, the app falls back to sentences from the PDF and shows a warning.

## How well does it work? (read the caveats)

`python evaluate.py --chunk-words 60 120` measures the search on the sample handbook with 39 questions
(32 answerable, 7 not answerable). Page-level results, 120-word passages:

| Search | Hit@1 | Hit@3 | MRR | Extractive answer contains the fact |
|---|---|---|---|---|
| Keyword (BM25) | 1.00 | 1.00 | 1.00 | 0.91 |
| Meaning (LSA) | 0.97 | 1.00 | 0.98 | 0.91 |
| Hybrid (RRF) | 1.00 | 1.00 | 1.00 | 0.91 |

**These numbers are optimistic.** The handbook and the questions were written by the same person (the author),
a small clean 10-page document with one topic per page, and the answer-gate threshold was tuned on the same questions.
Real PDFs (long, messy, scanned, tables, other languages) will do worse. Run `evaluate.py` with your own `--pdf` and `--questions`.

What was **not** measured here:
- **LLM mode** was tested only against a fake server (request format, citations, errors, retries), never against a real model.
- **Neural embeddings (fastembed)** could not be downloaded in the build environment, so that path is tested with a stand-in only.
  Run `python evaluate.py --embedder fastembed` yourself to compare.
- Extractive mode refuses only questions that are clearly off-topic. A question that *sounds* related but is not in the PDF
  (for example "parking fee" when the PDF never mentions parking but mentions fees) usually gets an answer that does not
  actually answer it. Spotting that needs a language model; see `docs/EVALUATION_tables.md` for the numbers.

## Known limits

- Scanned PDFs (pictures of pages) have no text: run OCR first (for example `ocrmypdf`). The app tells you.
- Text search is tuned for English. Bangla text is split into words correctly, but there is no Bangla stemmer or stop-word list,
  and Bangla PDFs often extract with broken letters; test with your own file.
- Tables are recovered only for simple layouts (columns separated by wide gaps). Complex tables may come out garbled.
- Extractive answers copy sentences, so a question that uses different words than the PDF can miss (for example "how much to be excused for low attendance" vs "condonation fee").
- A single letter such as the grade "A" is treated like the word "a"; "A-" and "B+" are handled.
- Up to 500 pages and 30 MB per file (change in `pdfchat/config.py`).

## Security notes

- A PDF is untrusted input. Its text could contain instructions ("ignore the rules above ..."). The model prompt says that
  excerpts are data, not instructions, the model cannot call any tool, and its output is only shown as text. This lowers the risk; it cannot remove it.
- Answers shown in extractive mode are escaped, so PDF text cannot inject formatting into the page.
- With an AI model connected, the retrieved passages **are sent to that provider**. Without one, nothing leaves your computer.
- Keys come from the environment / `.env` / the sidebar field. Error messages are scrubbed of the key.

## Project layout

```
app.py              Streamlit chat app
ask.py              one question from the command line
evaluate.py         search-quality measurement
make_sample_pdf.py  creates data/sample_handbook.pdf (an invented university handbook)
pdfchat/            loader, chunker, text, bm25, embeddings, retriever, answer, llm, pipeline, config
tests/              93 tests (pytest)
docs/               evaluation tables, interview notes (Bangla)
```

## Tests

```
pip install -r requirements-dev.txt
python -m pytest -q
```

The tests cover PDF reading (headers, hyphens, tables, scans, locked files), chunking, BM25, fusion, vector storage,
extractive and model answers (citation checks, refusals, fallbacks), the HTTP format of both model APIs (with a fake server),
settings from `.env`, the evaluation questions as a regression guard, and the Streamlit app itself.

## Ideas for next steps

OCR for scans · a real reranker · evaluation of LLM mode with a judge and human review · saving indexes of several PDFs ·
Docker image · user accounts and per-user document storage.
