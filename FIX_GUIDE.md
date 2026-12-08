# 🔧 Research Portal — Final Fix Guide

## 1. Install New Dependencies
The AI backend now uses local embeddings to avoid Gemini API quota limits. Run:
```bash
venv/bin/pip install sentence-transformers
```

## 2. Re-Seed with 30+ Landmark Papers
I have updated `seed_data.py` with 30 real landmark research papers. To get them into your system:

**Step A: Clear old papers (if any)**
```bash
venv/bin/python -c "import sqlite3; c=sqlite3.connect('users.db'); c.execute('DELETE FROM papers'); c.execute('DELETE FROM paper_tags'); c.commit(); print('Old data cleared.')"
```

**Step B: Reset Milvus Vectors**
```bash
venv/bin/python -c "from pymilvus import connections, Collection, utility; connections.connect(alias='default', uri='./milvus_face.db'); utility.drop_collection('pdf_chunks'); print('Milvus reset.')"
```

**Step C: Run New Seeder**
```bash
venv/bin/python seed_data.py
```

## 3. Restart and Enjoy
```bash
venv/bin/python app.py
```

### What's improved:
*   **Chatbot Stability:** Embeddings are now computed locally. No more "404" or "Quota Exceeded" errors during search or indexing.
*   **Rich Content:** 30 landmark papers (Transformer, BERT, ResNet, AlphaFold, Bitcoin, etc.) are pre-loaded across all categories.
*   **Prompt Precision:** The AI now acts as a dedicated Research Assistant, using local library context to provide grounded answers.
