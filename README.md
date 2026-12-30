# MedLeaf

MedLeaf answers questions about medicines **only from official FDA drug labels**. It shows which section of the label each statement came from, links to the original label on DailyMed, and says "I couldn't find this in the leaflet" instead of guessing. You can ask in English or Roman Urdu.

**Live demo:** https://medleaf47.vercel.app/

> The API runs on a free container that sleeps when idle. The first question after a quiet period can take 60 to 90 seconds. After that, answers come back in a few seconds.

> MedLeaf is an educational project, not medical advice. It is based on US FDA labels, so strengths, doses and brand names in your country may differ. Check your pack or ask a doctor or pharmacist.

![MedLeaf answering a fluoxetine and MAOI question with a cited label section](docs/screenshot-answer.png)

<p>
  <img src="docs/screenshot-dose.png" alt="A dosing answer with its source" width="49%">
  <img src="docs/screenshot-emergency.png" alt="The urgent message shown for an overdose question" width="49%">
</p>

## What it does

- Answers questions such as "Can I take ibuprofen in the third trimester?" or "brufen khane se pait kharab hota hai kya?" using only the text of the matching label.
- Cites the medicine and section for every claim, for example `[ibuprofen - warnings]`, and links each source to DailyMed.
- Refuses when the label does not contain the answer, when the medicine is not in the library, or when a cited section cannot be verified.
- Suggests medicines whose label clearly covers a symptom (for example a sore throat), again quoting the label.
- Shows a rule-based emergency message for red-flag phrases such as overdose, instead of a normal answer.
- Library: 115 medicines (about 2,500 label chunks) from openFDA.

## How it works

```
Question
  -> emergency keyword check
  -> query analysis (alias table, plus one LLM call for Roman Urdu or when no medicine is named)
  -> retrieval: pgvector similarity search, restricted to the named medicine, with section hints
  -> answer written by the LLM from the retrieved label text only
  -> citation check: every [medicine - section] must match a retrieved chunk
  -> answer with sources, or a refusal
```

- **Chunking:** section-aware, at most 1200 characters with 150 overlap. Each chunk carries a `Medicine: X | Section: Y` header.
- **Embeddings:** `BAAI/bge-small-en-v1.5` (384 dimensions) through `fastembed`, stored in PostgreSQL with `pgvector` and an HNSW cosine index.
- **Score threshold:** weak matches are refused before the LLM is called.
- **LLM gateway:** Gemini through an OpenAI-compatible API, with a fallback model, retries on 5xx errors and a cooldown on rate limits. The model replies `NOT_IN_LABEL` when the excerpt does not answer the question.
- **Medicine names:** a single alias table maps brand names and spellings to the label names. A medicine that is in the database but not in the alias table is treated as unknown.
- **Public hardening:** shared-secret check between the website and the API, per-IP and daily rate limits, generic error messages, an in-memory analysis cache.

## Stack

| Part | Technology |
|---|---|
| Web | Next.js (App Router), React, Framer Motion |
| API | FastAPI, Python 3.12 |
| Database | PostgreSQL with pgvector (Neon in production, Docker locally) |
| Embeddings | fastembed, BAAI/bge-small-en-v1.5 |
| LLM | Gemini via an OpenAI-compatible endpoint |
| Hosting | Vercel (web), SnapDeploy free container (API), Neon (database) |

## Evaluation

I kept two kinds of test sets and report them separately.

**Fresh set (n = 10).** Written after the code was frozen and run once. Six questions the labels can answer (two in Roman Urdu) and four they cannot.

| Check | Result |
|---|---|
| Right label in the top 5 results (answerable) | 6 / 6 |
| Right label ranked first (answerable) | 5 / 6 |
| Answered or refused correctly, end to end | 9 / 10 |

The one miss was a question the label does not answer ("can I lift heavy weights while taking tamsulosin?"). MedLeaf did not refuse. It quoted the label's dizziness and fainting warnings and added that the label gives no guidance on weight lifting. That is a reasonable answer to read, but strict scoring counts it as a miss. Ten questions is a small sample, so treat these numbers as a sanity check, not a benchmark.

**Development sets (115-medicine library).** I tuned retrieval rules on these, so they are not an unbiased estimate.

| Set | Questions | Right label in top 5 | Ranked first |
|---|---|---|---|
| English | 40 answerable | 100% | 82% |
| Roman Urdu | 20 answerable | 100% | 100% |
| Own questions | 13 answerable | 100% | 85% |

I also tried a cross-encoder reranker. It made the metrics worse, so I reverted it. The code is kept in `api/reranker.py` as a record and is not used.

## Limitations

- Only US FDA labels and only the 115 medicines in the library. Drugs sold mainly outside the US are refused.
- The emergency check is keyword based. Phrases like "overdose" or "chest pain" also trigger it for purely informational questions, and a different spelling can slip past it ("zyada kha li" triggers it, "zada kha li" gets a normal label answer about liver damage).
- Symptom suggestions are deliberately strict. A question like "pait mein dard hai" is refused because the labels say "upset stomach" or "heartburn", not "stomach pain".
- Misspelled medicine names that are not in the alias table are not fuzzy matched.
- The test sets are small, and the fresh set has only 10 questions.
- Questions are sent to a third-party LLM API to write the answer. Do not type personal details.
- Chat history is stored only in your browser (localStorage), never on a server.
- The rate limiter lives in memory and resets when the API container restarts.
- The free API container sleeps when idle, so the first request can be slow.

## Run it locally

You need Docker Desktop, Node.js 20 or newer, and a Gemini API key.

1. Copy `.env.example` to `.env` and fill in the `LLM_*` values. Never commit `.env`.
2. Start the database and create the table:
   ```
   docker compose up -d db
   docker compose run --rm app python embedding/create_table.py
   ```
3. Download the labels and build the chunks (run each script from its own folder):
   ```
   cd ingest && python run.py
   cd ../chunking && python build_chunks.py
   ```
4. Load the chunks and start the API:
   ```
   cd ..
   docker compose run --rm app python embedding/load_chunks.py
   docker compose up -d api
   ```
5. Start the website:
   ```
   cd web
   npm install
   npm run dev
   ```
   Open http://localhost:3000. Set `MEDLEAF_API_URL` in `web/.env.local` if the API is not on `http://localhost:8000`.

Evaluation:
```
docker compose exec -T api python -m evaluation.run_eval --file questions_own.json --full
```

## Project layout

```
api/         FastAPI app: retrieval, prompts, citation check, safety, LLM gateway, rate limit
embedding/   embedder, pgvector schema and loader
ingest/      openFDA label download and parsing
chunking/    section-aware chunker
evaluation/  question sets and the evaluation script
web/         Next.js interface
Dockerfile   production image for the API (Dockerfile.dev is used by docker-compose)
```

## Data and credits

Label text comes from the openFDA drug label API. Each answer links to the matching label on DailyMed.