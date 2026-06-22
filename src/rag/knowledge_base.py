import json
import numpy as np
from src.storage import postgres_client as pg
from src.storage import minio_client as mc

_model = None

def get_model():
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        _model = SentenceTransformer('all-MiniLM-L6-v2')
    return _model

def add_document(filename: str, content: str):
    embedding = get_model().encode(content).tolist()
    pg.run_query("""
        INSERT INTO documents (filename, content, embedding)
        VALUES (%s, %s, %s)
    """, (filename, content, json.dumps(embedding)))
    mc.upload_text('documents', filename, content)
    print(f"✅ Document added: {filename}")

def search_documents(query: str, top_k: int = 3):
    query_embedding = get_model().encode(query).tolist()
    docs = pg.run_query("SELECT filename, content, embedding FROM documents")
    if not docs:
        return []
    results = []
    for doc in docs:
        doc_embedding = json.loads(doc['embedding'])
        a = np.array(query_embedding)
        b = np.array(doc_embedding)
        similarity = np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))
        results.append({'filename': doc['filename'], 'content': doc['content'], 'score': float(similarity)})
    results.sort(key=lambda x: x['score'], reverse=True)
    return results[:top_k]
