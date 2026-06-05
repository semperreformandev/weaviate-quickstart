"""
Weaviate quickstart: insert a few notes, then run semantic + hybrid search.
Uses Weaviate Cloud's built-in vectorizer, so no OpenAI key is needed.

Setup (see README):
  python3 -m venv .venv && .venv/bin/pip install -U weaviate-client
  export WEAVIATE_URL="your-endpoint.weaviate.cloud"
  export WEAVIATE_API_KEY="your-admin-key"
  .venv/bin/python run_weaviate_quickstart.py
"""

import os
import time

import weaviate
from weaviate.classes.init import Auth
from weaviate.classes.config import Configure

# Read your sandbox URL + API key from environment variables.
# Never hard-code secrets. Set them in your terminal first:
#   export WEAVIATE_URL="your-endpoint.weaviate.cloud"
#   export WEAVIATE_API_KEY="your-admin-key"
CLUSTER_URL = os.environ.get("WEAVIATE_URL")
API_KEY = os.environ.get("WEAVIATE_API_KEY")

if not CLUSTER_URL or not API_KEY:
    raise SystemExit("Set WEAVIATE_URL and WEAVIATE_API_KEY environment variables first (see the README).")

print("Connecting to Weaviate...")
client = weaviate.connect_to_weaviate_cloud(
    cluster_url=CLUSTER_URL,
    auth_credentials=Auth.api_key(API_KEY),
)

try:
    print("Connected. Creating the 'Notes' collection...")
    if client.collections.exists("Notes"):
        client.collections.delete("Notes")   # start clean each run
    notes = client.collections.create(
        "Notes",
        # Weaviate makes the embeddings for us (free on the sandbox).
        # (new API: vector_config instead of the deprecated vectorizer_config)
        vector_config=Configure.Vectors.text2vec_weaviate(),
    )

    # 2. Your documents. Swap these for your own text later if you like.
    docs = [
        "A vector database stores embeddings so you can search by meaning.",
        "RAG retrieves relevant context, then an LLM writes the answer.",
        "Hybrid search blends keyword (BM25) and vector search in one query.",
        "Embeddings turn text into numbers that capture meaning, not spelling.",
        "Reranking reorders retrieved results so the best ones land on top.",
        "A good cup of coffee in the morning sets the tone for the day.",
        "FastAPI is a Python framework for building web APIs quickly.",
        "Customer support is about making people feel genuinely heard.",
        "Kyiv has a strong tech and startup community.",
        "Prompt engineering is writing clear instructions for a language model.",
    ]
    print(f"Inserting {len(docs)} notes...")
    with notes.batch.dynamic() as batch:
        for text in docs:
            batch.add_object(properties={"text": text})

    # Vectorizing happens on the server, and the vector index needs a moment
    # to catch up. Without this pause, the FIRST semantic search can come back
    # empty even though the embeddings exist. (A real gotcha worth knowing.)
    print("Waiting a few seconds for the vector index to catch up...")
    time.sleep(4)

    # 3. SEMANTIC SEARCH — notice the query shares no keywords with the answer
    print("\n=== SEMANTIC SEARCH ===")
    print('Query: "how do I find text by what it means, not the exact words?"')
    res = notes.query.near_text(
        query="how do I find text by what it means, not the exact words?",
        limit=3,
    )
    for i, o in enumerate(res.objects, 1):
        print(f"  {i}. {o.properties['text']}")

    # 4. HYBRID SEARCH — keyword + vector together (alpha=0.5 balances them)
    print("\n=== HYBRID SEARCH ===")
    print('Query: "search by meaning"')
    res = notes.query.hybrid(query="search by meaning", alpha=0.5, limit=3)
    for i, o in enumerate(res.objects, 1):
        print(f"  {i}. {o.properties['text']}")

    print("\nDone. That top semantic result matched on MEANING, not keywords. That is the whole point of vector search.")

finally:
    client.close()
