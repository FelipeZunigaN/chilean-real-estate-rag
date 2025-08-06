from fastapi import FastAPI
from pydantic import BaseModel
from src.rag_system import RAGSystem
from typing import List
from src.scraping_core import ToctocScraper

app = FastAPI()
rag = RAGSystem()

class QuestionRequest(BaseModel):
    question: str

@app.post("/ask")
def ask_question(request: QuestionRequest):
    answer, sources = rag.get_answer_with_score(request.question)
    return {
        "answer": answer,
        "sources": sources
    }

# ---------- Proximo desarrollo ----------
# class ComunaRequest(BaseModel):
#     comunas: List[str]

# @app.post("/scrape")
# def scrape_comunas(request: ComunaRequest):
#     result = ToctocScraper(request.comunas)
#     return result