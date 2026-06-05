# Weaviate quickstart: semantic + hybrid search

A tiny, runnable example of vector search with [Weaviate](https://weaviate.io). It inserts 10 short notes, lets Weaviate embed them with its built-in vectorizer (no OpenAI key needed), then runs a **semantic** search and a **hybrid** (keyword + vector) search.

I built this as a ZTM AI Engineering student to try Weaviate hands-on after using FAISS, Pinecone, and Voyage in coursework.

## Run it (about 15 minutes)

**1. Create a free Weaviate Cloud sandbox** at [console.weaviate.cloud](https://console.weaviate.cloud) (no credit card). Copy its **REST endpoint** and an **Admin API key**.

**2. Set up Python and install the client:**
```bash
python3 -m venv .venv
.venv/bin/pip install -U "weaviate-client>=4.9"
```

**3. Set your keys as environment variables** (never hard-code secrets):
```bash
export WEAVIATE_URL="your-endpoint.weaviate.cloud"
export WEAVIATE_API_KEY="your-admin-key"
```

**4. Run it:**
```bash
.venv/bin/python run_weaviate_quickstart.py
```

## What I learned

- **Semantic search matches meaning, not keywords.** A query that shares zero words with the right note still came back first.
- **Hybrid search** blends keyword (BM25) and vector in one call, with an `alpha` dial (0 = keyword, 1 = vector).
- **Gotcha:** vectorizing is asynchronous. My first semantic search returned empty because the index had not caught up yet. A short `time.sleep` fixes it — the embeddings existed, they just were not indexed for search yet.

## Notes
- The built-in vectorizer (`text2vec_weaviate`) is free on the sandbox, so no separate embedding API is required.
- Keep your API key out of the code and out of screenshots. This script reads it from an environment variable on purpose.
