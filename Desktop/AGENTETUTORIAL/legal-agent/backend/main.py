from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List
from models.schemas import QuestionRequest, AnswerResponse
from agent.agent import answer_question
from services.ingestion import extract_text_from_pdf, chunk_legal_text
from services.vector_store import add_documents
from pathlib import Path
from config import settings

app = FastAPI(title="Agente Legal RAG")

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

@app.post("/legal-agent/query", response_model=AnswerResponse)
async def query_agent(req: QuestionRequest):
    result = answer_question(req.question)
    return AnswerResponse(**result)

@app.post("/legal-agent/ingest")
async def ingest_pdfs(files: List[UploadFile] = File(...)):
    if not files:
        raise HTTPException(400, "No se enviaron archivos")

    all_docs = []
    tmp_dir = settings.DATA_DIR / "tmp"
    tmp_dir.mkdir(exist_ok=True)

    for f in files:
        tmp_path = tmp_dir / f.filename
        with tmp_path.open("wb") as out:
            out.write(await f.read())

        pdf_chunks = extract_text_from_pdf(tmp_path)
        for ch in pdf_chunks:
            chunks = chunk_legal_text(ch["text"], f.filename)
            all_docs.extend(chunks)

    add_documents(all_docs)
    return {"status": "ok", "ingested_chunks": len(all_docs)}
