from litellm import completion
from config import settings
from .prompts import SYSTEM_PROMPT
from ..services.vector_store import search_docs

def build_context_snippet(results):
    lines = []
    for r in results:
        m = r["metadata"]
        lines.append(f"[{m.get('source', '?')} p{m.get('page', '?')}]\n{r['text']}\n")
    return "\n\n".join(lines)

def answer_question(question: str):
    results = search_docs(question, k=settings.TOP_K)

    if not results or max(r["score"] for r in results) < settings.MIN_RELEVANCE_SCORE:
        return {
            "answer": "La respuesta a tu pregunta no se encuentra en los documentos disponibles.",
            "sources": []
        }

    context = build_context_snippet(results)

    user_prompt = f"""
Pregunta: {question}

Fragmentos disponibles:
{context}
"""

    resp = completion(
        model=settings.LLM_MODEL,
        api_base=settings.OLLAMA_BASE_URL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.1,
        max_tokens=800
    )

    return {
        "answer": resp["choices"][0]["message"]["content"].strip(),
        "sources": [r["metadata"] for r in results]
    }