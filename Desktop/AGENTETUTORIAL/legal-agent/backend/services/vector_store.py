from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from pathlib import Path
from typing import List, Dict
from config import settings

def get_vector_store():
    embeddings = HuggingFaceEmbeddings(
        model_name=settings.EMBEDDING_MODEL
    )
    vs = Chroma(
        embedding_function=embeddings,
        persist_directory=str(settings.CHROMA_DIR),
    )
    return vs

def add_documents(docs: List[Dict]):
    """docs: [{"text": "...", "metadata": {...}}]"""
    vs = get_vector_store()
    texts = [d["text"] for d in docs]
    metadatas = [d["metadata"] for d in docs]
    vs.add_texts(texts=texts, metadatas=metadatas)

def search_docs(query: str, k: int = 8) -> List[Dict]:
    vs = get_vector_store()
    results = vs.similarity_search_with_score(query, k=k)
    return [{"text": r[0].page_content, "metadata": r[0].metadata, "score": r[1]} for r in results]