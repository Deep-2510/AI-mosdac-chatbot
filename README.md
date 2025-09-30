Python 3.10+ recommended.

This prototype uses local FAISS. For production use a managed vector DB (Pinecone, Milvus, Chroma, etc.).

For answer generation, the prototype can call OpenAI. If you do not want to call OpenAI, I'll show a fallback to simple snippet-aggregation answer.

Keep sensitive keys (OPENAI_API_KEY) in env vars