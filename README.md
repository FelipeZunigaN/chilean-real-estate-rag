# 🏠 Real Estate RAG System

Sistema de Preguntas y Respuestas basado en propiedades inmobiliarias en Chile

Este proyecto es un sistema RAG (Retrieval-Augmented Generation) que combina scraping web, embeddings semánticos y modelos de lenguaje, permite hacer preguntas sobre propiedades chilenas scrapeadas desde TocToc usando:

## 🧠 Tecnologías utilizadas

- **Python**
- **Playwright**: Scraping dinámico
- **LangChain**: Sistema RAG y embeddings
- **Chroma**: Vector DB para almacenamiento semántico
- **Ollama o HuggingFaceEmbeddings**: Embeddings locales
- **FastAPI**: API para preguntas y scraping por comuna
- **Streamlit**: Interfaz amigable para usuario final
- **Typer**: CLI moderna
- **Pydantic**: Validación de datos

---

```
chilean-real-estate-rag/
├── app/
│ └── app.py # Interfaz Streamlit
├── scraped_data/ # Archivos JSON generados por el scraper
├── chroma_db/ # Persistencia de vectores para Chroma
├── src/
│ ├── scraper.py # CLI para scraping
│ ├── scraping_core.py # Clase ToctocScraper
│ ├── ingest_to_chroma.py # Conversión de JSON a vectores
│ ├── rag_system.py # Lógica principal de RAG
│ └── embedder.py # Selector de embedder (HuggingFace u Ollama)
├── server/
│ └── llama_server.py # API FastAPI
└── README.md
```

## ⚙️ Cómo usar

### 1. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 2. Ejecutar el scraper
```bash

python src/scraper.py --comunas nunoa providencia las-condes --max_pages 4
```
Esto descargará propiedades de Toctoc en formato .json dentro del directorio scraped_data/.

### 3. Ingestar los datos a Chroma
```bash
python src/ingest_to_chroma.py --json_dir scraped_data/ --overwrite
```
Esto crea (o actualiza) la base de datos vectorial en chroma_db/.


### 🔌 Ejecutar el servidor FastAPI
```bash
python -m uvicorn server.llama_server:app --reload --port 8000
```


### 🚀 Ejecutar la interfaz web con Streamlit
```bash
python -m streamlit run app/app.py
```

### 📌 Notas
Si usas HuggingFaceEmbeddings, asegúrate de tener instalada sentence-transformers.


