# ה-30 שניות + 5 דקות להסברה

## ⏱️ 30 שניות - בפני המראיין

```
"I built an AI CV processing system with two main features:

1. EXTRACTION: Uses Claude Opus 5.5 with 4 validation tools 
   to extract structured data - name, email, phone, skills.
   
2. Q&A with RAG: Semantic search using multilingual embeddings
   so you can ask questions in Hebrew or English on English CVs.

Everything runs locally - no cloud, full transparency, every step visible."
```

---

## ⏱️ 5 דקות - כשאומרים "תן לי עוד פרטים"

### Minute 1: What & Why

```
"The challenge: CVs are unstructured text. We need:
1. Reliable structured extraction (name, contact, skills)
2. Smart Q&A that understands Hebrew queries on English CVs

My solution: Hybrid AI system combining two approaches:
- Agent-based extraction with tool validation
- RAG (Retrieval-Augmented Generation) with semantic search"
```

### Minute 2: Architecture

```
"Three components:

1. EXTRACTION AGENT (Claude Opus 5.5)
   - Reads CV
   - Calls 4 validation tools: email, phone, names, skills
   - Returns JSON with verified data
   
2. CHUNKING (Paragraph-based)
   - Splits CV into semantic chunks
   - Robust, works with any format
   
3. VECTOR SEARCH (FAISS + E5 embeddings)
   - Embeds chunks with multilingual-e5-small
   - Stores vectors in FAISS locally
   - Stores text in JSON
   - When user asks: embed question, search FAISS, retrieve text"
```

### Minute 3: Why These Choices

```
"Models I chose and why:

Claude Opus 5.5 (not Haiku/Sonnet):
- Extraction accuracy critical (95%+ needed)
- Speed less important (runs once per CV)
- Opus = best reasoning for validation

Multilingual-E5-Small (not BGE/all-MiniLM):
- 384-dimensional (efficient)
- Native Hebrew + English support
- Semantic understanding better than smaller models

FAISS (not Pinecone/Weaviate):
- 100% local (privacy + transparency)
- Cosine similarity via IndexFlatIP (perfect for semantic)
- Simple to debug
- Free, no vendor lock-in"
```

### Minute 4: How RAG Works

```
"When user asks 'כמה שנות ניסיון?' (Hebrew):

1. EMBED: 'כמה שנות ניסיון?' → 384-dim vector via E5
2. SEARCH: Compare with CV chunk vectors in FAISS
3. RETRIEVE: Get top chunks from JSON
4. FILTER: Only use high-confidence matches (>0.60 similarity)
5. ANSWER: Send chunks + question to Claude → get answer

Hybrid approach:
- 70% semantic (vector similarity)
- 30% lexical (BM25 keyword match)
- Best of both worlds"
```

### Minute 5: Results & Next Steps

```
"Current state:
✓ Extraction: 95%+ accuracy with validation
✓ RAG: Works Hebrew/English seamlessly
✓ Local storage: 100% privacy
✓ All steps transparent: See every decision

Demo shows:
- JSON output from extraction
- Q&A with sources cited
- Full embedding pipeline visible"
```

---

## 🚀 When They Ask Deep Questions

### "Why not use LangChain?"

```
"I considered it. Decided against because:
- Need transparency (debugging complex pipelines)
- Avoid abstraction layers (want to see every decision)
- This project scope = simple RAG, LangChain overkill
- Learning: I wanted to understand components deeply"
```

### "How do you handle hallucinations?"

```
"Multiple validation layers:
1. Schema validation (Pydantic)
2. Format validation (Regex)
3. Hallucination detection (Claude Haiku verification)

For RAG answers:
- Always provide sources
- User can verify independently
- Confidence scoring on each chunk"
```

### "Hebrew support - how?"

```
"Multilingual-E5-Small model:
- Trained on 100+ languages
- Hebrew question becomes same embedding space as English CV
- No special handling needed - just works ✓"
```

### "Scales to production?"

```
"Current setup:
- Perfect for 1-1000 CVs (single machine)
- Beyond 1000: Switch to VectorDB (Pinecone/Weaviate)
- Architecture ready for it (just swap storage)

Bottleneck: LLM API calls, not vectors"
```

---

## 📋 Key Numbers to Mention

- **2 models**: Claude Opus 5.5 (extraction) + multilingual-E5 (embeddings)
- **384 dimensions**: Embedding size (efficient + accurate)
- **4 validation tools**: Email, phone, names, skills extraction
- **70/30**: Vector search hybrid ratio (semantic + keyword)
- **400 characters**: Chunk size (good context window)
- **100% local**: No external storage

---

## ✅ Confidence Checklist

Before interview, make sure you can answer:

- [ ] Why Opus not Haiku? (Accuracy critical)
- [ ] Why E5 not BGE? (Multilingual + efficient)
- [ ] Why FAISS not Pinecone? (Local + transparent)
- [ ] Why paragraphs not sections? (Robust format-independent)
- [ ] How RAG exactly works? (Embed → Search → Retrieve → Answer)
- [ ] Hebrew support how? (Same embedding space)
- [ ] Hallucinations how? (Validation + sources)
- [ ] Scale how? (Local perfect for small, VectorDB for large)

---

## 🎯 זכור

**They're not testing if you know every detail.**  
**They're testing if you understand trade-offs and can explain choices.**

Focus on:
1. ✓ **Why** each component (not how to code it)
2. ✓ **Trade-offs** (accuracy vs speed, local vs cloud)
3. ✓ **Problem solving** (how you chose between options)
4. ✓ **Learning** (what you learned building it)

Good luck! 🚀
