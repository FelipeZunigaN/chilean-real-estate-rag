import os
from dotenv import load_dotenv
from langchain.vectorstores import Chroma
from langchain_community.chat_models import ChatOllama
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
from langchain.chains.question_answering import load_qa_chain
from langchain_huggingface import HuggingFaceEmbeddings

load_dotenv()

class RAGSystem:
    def __init__(self, persist_dir="chroma_db"):
        # Embeddings
        self.embedding = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        self.vectordb = Chroma(persist_directory=persist_dir, embedding_function=self.embedding)

        # LLM
        self.llm = ChatOllama(
            model=os.getenv("OLLAMA_MODEL", "phi3"),
            base_url=os.getenv("OLLAMA_URL"),
            temperature=0.7
        )

        # Prompt personalizado
        self.qa_prompt = PromptTemplate(
            template=(
                "Eres un asesor inmobiliario profesional. Responde de forma clara, precisa y útil al cliente.\n"
                "Pregunta del cliente: {question}\n"
                "Documentos útiles:\n{context}\n"
                "Responde solo con la información necesaria. Si hay varias propiedades, enuméralas de forma breve. "
                "No hagas afirmaciones sobre la disponibilidad de datos, solo responde con lo que los documentos proveen."
            ),
            input_variables=["question", "context"]
        )

        # QA Chain con prompt
        self.qa_chain = load_qa_chain(llm=self.llm, chain_type="stuff", prompt=self.qa_prompt)

    def ask(self, question: str) -> str:
        docs = self.vectordb.similarity_search(question, k=3)
        return self.qa_chain.run(input_documents=docs, question=question)

    def get_answer_with_score(self, question: str):
        # Recuperar documentos con score
        docs_with_score = self.vectordb.similarity_search_with_score(question, k=3)
        
        # Extraer solo los documentos para la respuesta
        docs = [doc for doc, _ in docs_with_score]
        answer = self.qa_chain.run(input_documents=docs, question=question)
        
        # Armar lista (texto plano, score)
        scored_docs = [(doc.page_content, score) for doc, score in docs_with_score]

        return answer, scored_docs