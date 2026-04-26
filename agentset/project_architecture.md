# Project Architecture

## Stack Decisions

### Parsing
- **Parser:** LlamaParse (replaces Marker)
- **Layout/chunk boundaries:** LlamaParse addon
- **Fallback parser:** ❌ removed (LlamaParse covers 130+ formats)
- **CSV handling:** ❌ removed (LlamaParse native)
- **File routing:** python-magic

### Chunking
- **Library:** `chonkie`
- **Rationale:** dropped LlamaIndex node parsers (MarkdownNodeParser / SentenceSplitter / CodeSplitter) — chonkie is purpose-built, faster, no framework overhead

### Ingestion Queue
- **Job queue:** ARQ

### Storage
- **Object storage:** ❌ removed (not showing images to users at launch)
- **App database:** PostgreSQL (namespaces, documents, users metadata)
- **Vector DB:** Qdrant (self-hosted)

### Retrieval
- **Vector store:** direct `qdrant-client` (replaces LlamaIndex QdrantVectorStore wrapper)
- **Search mode:** hybrid (dense + sparse + RRF) via Qdrant native `enable_hybrid=True`
- **Fusion:** ❌ removed (Qdrant handles internally)

### Reranking
- **Library:** `rerankers` (Zeta Alpha) — replaces LlamaIndex LLMRerank
- **Swap mechanism:** one-line change between backends (Cohere / Jina / cross-encoder / FlashRank)

### LLM & Embedding
- **LLM:** `litellm` unified interface → OpenAI / Anthropic (100+ models, same call signature)
- **Embedding:** direct OpenAI / Voyage SDK calls — no LlamaIndex wrapper

### LlamaIndex
- ❌ **Dropped entirely.** Was used for: node parsers, QdrantVectorStore, LLMRerank, embedding abstraction. All replaced with lighter purpose-built tools.

---

## Swappability Design

All major components sit behind thin Python Protocol interfaces (~50 lines, `core/interfaces.py`). Swap = implement interface + change DI binding.

```
Embedder    Protocol → OpenAIEmbedder | VoyageEmbedder
VectorStore Protocol → QdrantStore   | (future: Weaviate, Pinecone)
Reranker    Protocol → rerankers lib (Cohere / cross-encoder / FlashRank)
LLM         Protocol → litellm       (model="gpt-4o" | "claude-opus-4-7" | ...)
Parser      Protocol → LlamaParse    | (future: Marker, Reducto)
```

Parser swap note: LlamaParse outputs markdown → chonkie takes markdown text → no rewrite needed when swapping parser. Only the parsing step changes.

---

## Service Architecture

```
Next.js (frontend + chat backend)
├── assistant-ui (UI primitives)
├── Vercel AI SDK (streamText, generateObject, useChat)
├── agentic loop (generateQueries → evaluateQueries → iterate)
└── calls Python for retrieval ↓

Python FastAPI (retrieval service)
├── POST /retrieve  ← batched queries → ranked chunks
└── direct qdrant-client + chonkie + rerankers

Python Worker (ARQ)
└── ingestion pipeline (LlamaParse → chonkie → embed → Qdrant)
```

---

## Dependency Summary

| Component | Library | Replaces |
|---|---|---|
| Chunking | `chonkie` | LlamaIndex node parsers |
| Vector store | `qdrant-client` (direct) | LlamaIndex QdrantVectorStore |
| Reranking | `rerankers` | LlamaIndex LLMRerank |
| LLM routing | `litellm` | direct OpenAI/Anthropic SDK |
| Embedding | OpenAI / Voyage SDK (direct) | LlamaIndex embedding abstraction |
| Swappability | own `Protocol` interfaces | LlamaIndex abstractions |
