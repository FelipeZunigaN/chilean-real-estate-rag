import os
import argparse
from statistics import mean
from typing import List, Tuple

from langchain.embeddings import HuggingFaceEmbeddings
from langchain.vectorstores import Chroma
from langchain.chains import RetrievalQA
from langchain_community.chat_models import ChatOllama
from langchain.schema import Document
from dotenv import load_dotenv

load_dotenv()
ollama_url = os.getenv("OLLAMA_URL")
ollama_model = os.getenv("OLLAMA_MODEL", "phi3")

class RAGSystem:
    def __init__(
        self,
        persist_dir: str,
        model_name: str = "all-MiniLM-L6-v2",
        ollama_model: str = None,
        ollama_url: str = None,
    ):
        # Embeddings y vectorstore
        self.embedder = HuggingFaceEmbeddings(model_name=model_name)
        self.vectordb = Chroma(
            persist_directory=persist_dir,
            embedding_function=self.embedder
        )
        # LLM
        self.llm = ChatOllama(
            model=ollama_model,
            base_url=ollama_url,
            temperature=0.0  # temperatura baja para respuestas más determinísticas
        )
        # QA chain
        self.qa = RetrievalQA.from_chain_type(
            llm=self.llm,
            retriever=self.vectordb.as_retriever(search_kwargs={"k": 5})
        )

    def retrieve_with_scores(self, query: str, k: int = 5
    ) -> List[Tuple[Document, float]]:
        """
        Recupera los k documentos más cercanos al query, junto con sus puntuaciones
        (cuanto menor el score, más parecido, en el caso de Chroma es distancia).
        """
        return self.vectordb.similarity_search_with_score(query, k=k)

    def answer(self, query: str) -> Tuple[str, float, List[Tuple[str, float]]]:
        """
        1) Recupera y puntúa documentos.
        2) Genera la respuesta con RetrievalQA.
        3) Calcula un puntaje medio de similitud.
        Devuelve (respuesta, puntaje_medio, [(snippet, score), ...]).
        """
        docs_scores = self.retrieve_with_scores(query)
        # extraigo texto y score para mostrar
        snippets_and_scores = [
            (doc.page_content, score) for doc, score in docs_scores
        ]
        # media de scores
        avg_score = mean(score for _, score in snippets_and_scores)

        # obtengo la respuesta
        answer = self.qa.run(query)

        return answer, avg_score, snippets_and_scores


def main():
    parser = argparse.ArgumentParser(description="RAG con Chroma + Ollama")
    parser.add_argument("-q", "--query", required=True, help="Pregunta para RAG")
    parser.add_argument(
        "--chroma-dir", default="chroma_db", help="Directorio de ChromaDB"
    )
    parser.add_argument(
        "--ollama-model", default=os.getenv("OLLAMA_MODEL"), help="Nombre del modelo Ollama"
    )
    parser.add_argument(
        "--ollama-url", default=os.getenv("OLLAMA_URL"), help="URL base de Ollama"
    )
    args = parser.parse_args()

    rag = RAGSystem(
        persist_dir=args.chroma_dir,
        ollama_model=args.ollama_model,
        ollama_url=args.ollama_url
    )

    print(f"\n🔍 Ejecutando RAG para: {args.query!r}\n")
    answer, avg_score, snippets = rag.answer(args.query)

    print("📄 Respuesta:")
    print(answer, "\n")

    print(f"📊 Puntaje medio de similitud : {avg_score:.4f}")
    print("\n🔗 Top documentos y sus scores:")
    for i, (text, score) in enumerate(snippets, 1):
        snippet = text.replace("\n", " ").strip()[:100]
        print(f"  {i}. [{score:.4f}] {snippet!r}...")

if __name__ == "__main__":
    main()
