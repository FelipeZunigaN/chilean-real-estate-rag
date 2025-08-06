import os
import json
import glob
import argparse
import shutil
from typing import List, Optional, Dict
from pydantic import BaseModel, ValidationError
from langchain.schema import Document
from langchain_community.vectorstores import Chroma
from langchain.text_splitter import CharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings


class PropertyItem(BaseModel):
    titulo: str
    comuna: str
    tipo: str
    dormitorios: Optional[str]
    banos: Optional[str]
    superficie: Optional[str]
    precio_clp: Optional[str]
    precio_uf: Optional[str]
    publicado: Optional[str]
    link: str


class ChromaIngestor:
    def __init__(self, persist_dir: str = "chroma_db"):
        self.persist_dir = persist_dir
        self.items: List[PropertyItem] = []
        self.docs: List[Document] = []
        self.embedder = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        self.splitter = CharacterTextSplitter(chunk_size=500, chunk_overlap=50)

    def load_json(self, json_path: str):
        print(f"📂 Cargando JSON desde {json_path}")
        with open(json_path, "r", encoding="utf-8") as f:
            raw = json.load(f)

        for idx, entry in enumerate(raw, 1):
            # Reemplazar None por "" para evitar errores en campos opcionales
            for key in ["dormitorios", "banos", "superficie", "precio_clp", "precio_uf", "publicado"]:
                if entry.get(key) is None:
                    entry[key]
            try:
                item = PropertyItem(**entry)
                self.items.append(item)
            except ValidationError as e:
                print(f"⚠️ Entrada inválida en {json_path}, item #{idx}: {e}")

        print(f"✅ {json_path}: cargadas {len(self.items)} propiedades válidas.")

    def make_documents(self):
        for item in self.items:
            text = (
                f"Título: {item.titulo}. Comuna: {item.comuna}. Tipo: {item.tipo}. "
                f"Dormitorios: {item.dormitorios}. Baños: {item.banos}. "
                f"Superficie: {item.superficie}. Precio: {item.precio_clp} / {item.precio_uf}. "
                f"Publicado: {item.publicado}. URL: {item.link}"
            )
            chunks = self.splitter.split_text(text)
            metadata: Dict[str, str] = item.model_dump()
            for i, chunk in enumerate(chunks):
                self.docs.append(
                    Document(page_content=chunk, metadata={**metadata, "chunk": str(i)})
                )
        print(f"✅ Generados {len(self.docs)} documentos para Chroma.")

    def ingest(self, overwrite: bool = False):
        if overwrite and os.path.isdir(self.persist_dir):
            try:
                print(f"🧹 Borrando carpeta existente: {self.persist_dir}")
                shutil.rmtree(self.persist_dir)
                print("🗑️ Carpeta eliminada correctamente.")
            except Exception as e:
                print(f"❌ Error al borrar carpeta {self.persist_dir}: {e}")

        if os.path.isdir(self.persist_dir) and not overwrite:
            print("🔄 Añadiendo documentos a Chroma existente...")
            vectordb = Chroma(persist_directory=self.persist_dir, embedding_function=self.embedder)
            vectordb.add_documents(self.docs)
        else:
            print("✨ Creando nueva ChromaDB...")
            vectordb = Chroma.from_documents(
                self.docs,
                embedding=self.embedder,
                persist_directory=self.persist_dir,
            )
        print("✅ Ingesta completada.")

    def run_from_files(self, json_files: List[str], overwrite: bool = False):
        self.items = []
        self.docs = []
        for path in json_files:
            self.load_json(path)
        self.make_documents()
        self.ingest(overwrite=overwrite)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Ingesta propiedades a ChromaDB")
    parser.add_argument("--json_dir", type=str, default="scraped_data/", help="Carpeta con JSONs")
    parser.add_argument("--overwrite", action="store_true", help="Sobrescribir base existente")
    args = parser.parse_args()

    json_files = glob.glob(os.path.join(args.json_dir, "*.json"))
    if not json_files:
        print(f"❌ No se encontraron JSONs en {args.json_dir}")
    else:
        print(f"🔍 Encontrados {len(json_files)} archivos JSON")
        ingestor = ChromaIngestor()
        ingestor.run_from_files(json_files, overwrite=args.overwrite)
