"""
ingestion.py
------------
Servicio de ingesta de documentos PDF.
Extrae el texto de cada página de un PDF y lo divide en fragmentos
(chunks) con solapamiento para optimizar la recuperación semántica.
"""

from pathlib import Path
from typing import Iterable
import pypdf

def extract_text_from_pdf(pdf_path: Path) -> list[dict]:
    """
    Extrae el texto de cada página de un archivo PDF.

    Args:
        pdf_path (Path): Ruta al archivo PDF.

    Returns:
        list[dict]: Lista de dicts con 'page' (int) y 'text' (str) por cada página con contenido.
    """
    reader = pypdf.PdfReader(str(pdf_path))
    chunks = []
    for i, page in enumerate(reader.pages):
        text = page.extract_text() or ""
        if not text.strip():
            continue
        chunks.append({
            "page": i + 1,
            "text": text,
        })
    return chunks

def chunk_text(text: str, max_chars: int = 1200, overlap: int = 200) -> list[str]:
    """
    Divide un texto en fragmentos de tamaño máximo con solapamiento entre ellos.

    El solapamiento ayuda a preservar el contexto entre fragmentos consecutivos,
    mejorando la calidad de la recuperación semántica.

    Args:
        text (str): Texto a dividir.
        max_chars (int): Número máximo de caracteres por fragmento. Default: 1200.
        overlap (int): Número de palabras de solapamiento entre fragmentos. Default: 200.

    Returns:
        list[str]: Lista de fragmentos de texto.
    """
    words = text.split()
    chunks = []
    start = 0
    while start < len(words):
        end = start
        current_len = 0
        while end < len(words) and current_len + len(words[end]) + 1 <= max_chars:
            current_len += len(words[end]) + 1
            end += 1
        chunk = " ".join(words[start:end]).strip()
        if chunk:
            chunks.append(chunk)
        start = max(end - overlap, end)
    return chunks
