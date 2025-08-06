import os
import csv
import json
from datetime import datetime
from streamlit import session_state as st

LOG_FILE = "data/logs/interaction_logs.jsonl"

def log_interaction(question, answer, scored_docs, feedback, user_id=None, session_id=None):
    """
    Guarda una interacción usuario-modelo en formato JSONL.
    Cada entrada contiene:
        - timestamp
        - pregunta
        - respuesta
        - documentos recuperados (con score)
        - si fue útil o no
    """
    structured_docs = [{"content": doc[0], "score": doc[1]} for doc in scored_docs]

    log_entry = {
        "timestamp": datetime.utcnow().isoformat(),
        "session_id": session_id,
        "user_id": user_id,
        "question": question,
        "answer": answer,
        "retrieved_docs": structured_docs,
        "is_useful": feedback
    }

    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(log_entry, ensure_ascii=False) + "\n")

def save_feedback(question, answer, feedback, user_id=None, session_id=None):
    """
    Guarda el feedback del usuario posterior a la interacción.  
    Reutiliza los documentos recuperados desde session_state.
    """
    scored_docs = st.get("last_scored_docs", [])
    if not scored_docs:
        print("⚠️ No se encontraron documentos con score para guardar feedback.")
    else:
        log_interaction(question, answer, scored_docs, feedback, session_id=session_id, user_id=user_id)

