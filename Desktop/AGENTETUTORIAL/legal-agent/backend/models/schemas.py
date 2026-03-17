from pydantic import BaseModel
from typing import List, Optional

class QuestionRequest(BaseModel):
    question: str

class SourceMetadata(BaseModel):
    source: Optional[str] = None
    page: Optional[str] = None

class AnswerResponse(BaseModel):
    answer: str
    sources: List[SourceMetadata] = []