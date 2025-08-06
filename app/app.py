import uuid
import requests
import streamlit as st
from src.rag_system import RAGSystem
from src.feedback_logger import save_feedback

API_URL = "http://localhost:8000/ask"

st.title("🏘️ Asistente Inmobiliario RAG")

# Estado para RAGSystem
if "rag" not in st.session_state:
    st.session_state.rag = None

# Historial de mensajes
if "messages" not in st.session_state:
    st.session_state.messages = []

# Feedback dado por pregunta
if "feedback_given" not in st.session_state:
    st.session_state.feedback_given = {}

# Guardar últimos scored_docs
if "last_scored_docs" not in st.session_state:
    st.session_state.last_scored_docs = []

# Mostrar historial
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Generar y guardar un session_id si no existe
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

# Puedes poner un user_id fijo o dinámico (si luego haces login, etc.)
if "user_id" not in st.session_state:
    st.session_state.user_id = "demo_user"  # O pedirlo al usuario con st.text_input

# Input usuario
user_input = st.chat_input("Hazme una pregunta sobre propiedades...")

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    with st.spinner("Consultando al asistente..."):
        try:
            response = requests.post(API_URL, json={
                "question": user_input,
                "user_id": st.session_state.user_id,
                "session_id": st.session_state.session_id
            })
            response.raise_for_status()
            data = response.json()
            answer = data["answer"]
            scored_docs = data.get("sources", [])
            st.session_state.last_scored_docs = scored_docs
        except Exception as e:
            answer = "❌ Error al obtener respuesta del asistente."
            scored_docs = []
            print(f"[ERROR] {e}")

    st.session_state.messages.append({"role": "assistant", "content": answer})
    with st.chat_message("assistant"):
        st.markdown(answer)

        if scored_docs:
            with st.expander("🔎 Documentos relevantes usados"):
                for doc in scored_docs:
                    st.markdown(f"- **Score:** {doc[1]:.4f}\n\n```text\n{doc[0]}\n```")

# Feedback
if st.session_state.messages and st.session_state.messages[-1]["role"] == "assistant":
    last_question = None
    for i in range(len(st.session_state.messages) - 2, -1, -1):
        if st.session_state.messages[i]["role"] == "user":
            last_question = st.session_state.messages[i]["content"]
            break

    if last_question and last_question not in st.session_state.feedback_given:
        st.markdown("### 📝 ¿Te sirvió esta respuesta?")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("👍 Sí, me sirvió", key="btn_yes"):
                save_feedback(
                    last_question,
                    st.session_state.messages[-1]["content"],
                    True,
                    user_id=st.session_state.user_id,
                    session_id=st.session_state.session_id
                )
                st.session_state.feedback_given[last_question] = True
                st.success("¡Gracias por tu feedback!")
        with col2:
            if st.button("👎 No me sirvió", key="btn_no"):
                save_feedback(
                    last_question,
                    st.session_state.messages[-1]["content"],
                    False,
                    user_id=st.session_state.user_id,
                    session_id=st.session_state.session_id
                )
                st.session_state.feedback_given[last_question] = True
                st.info("Gracias, lo tendremos en cuenta.")
    elif last_question:
        st.markdown("✅ *Ya registraste feedback para esta consulta.*")
