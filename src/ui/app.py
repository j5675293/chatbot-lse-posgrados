"""
Interfaz Streamlit del Chatbot LSE-FIUBA.
Asistente inteligente sobre memorias de tesis y consultas administrativas
del Laboratorio de Sistemas Embebidos (LSE) de FIUBA.

Autor: Juan Ruiz Otondo - CEIA FIUBA
Carrera de Especialización en Inteligencia Artificial
Laboratorio de Sistemas Embebidos - FIUBA - UBA
"""

import sys
import uuid
from pathlib import Path

import streamlit as st
import requests

# Agregar root al path
ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))

# ── Configuración de página ────────────────────────────────────
st.set_page_config(
    page_title="Asistente LSE-FIUBA",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Rutas a logos ──────────────────────────────────────────────
LOGO_FIUBA = ROOT / "assets" / "logo_fiuba.png"

# ── CSS Personalizado (estilo institucional FIUBA) ─────────────
st.markdown(
    """
<style>
    /* Header institucional con colores UBA-FIUBA */
    .institutional-header {
        background: linear-gradient(135deg, #00A0DC 0%, #003366 100%);
        padding: 1.5rem 2rem;
        border-radius: 12px;
        margin-bottom: 1.5rem;
        color: white;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
    }
    .institutional-header h1 {
        color: white;
        font-size: 1.7rem;
        margin: 0 0 0.3rem 0;
        font-weight: 600;
    }
    .institutional-header p {
        color: #e0f0fa;
        font-size: 0.95rem;
        margin: 0;
    }
    /* Sidebar info */
    .sidebar-info {
        background: #f0f4f8;
        padding: 0.9rem;
        border-radius: 8px;
        margin-bottom: 0.8rem;
        font-size: 0.85rem;
        border-left: 4px solid #00A0DC;
    }
    /* Badges */
    .badge {
        display: inline-block;
        padding: 2px 8px;
        border-radius: 12px;
        font-size: 0.75rem;
        margin-right: 4px;
    }
    .badge-tesis { background: #e3f2fd; color: #0d47a1; }
    .badge-admin { background: #fff3e0; color: #e65100; }
</style>
""",
    unsafe_allow_html=True,
)

# ── Estado de sesión ───────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []
if "api_url" not in st.session_state:
    st.session_state.api_url = "http://localhost:8000"
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
if "feedback_given" not in st.session_state:
    st.session_state.feedback_given = set()


# ── Funciones auxiliares ───────────────────────────────────────


def call_api(
    question: str,
    mode: str = "hybrid",
    program_filter: str = None,
    session_id: str = None,
) -> dict:
    """Llama al endpoint de chat de la API."""
    url = f"{st.session_state.api_url}/api/v1/chat"
    payload = {
        "question": question,
        "mode": mode,
        "session_id": session_id or st.session_state.session_id,
    }
    if program_filter and program_filter != "Todos":
        payload["program_filter"] = program_filter

    try:
        response = requests.post(url, json=payload, timeout=120)
        response.raise_for_status()
        return response.json()
    except requests.ConnectionError:
        return {
            "answer": (
                "No se pudo conectar con la API. Asegurate de que el servidor "
                "esté corriendo con: `python run_api.py`"
            ),
            "confidence": 0.0,
            "method": "error",
            "sources": [],
            "warnings": ["API no disponible"],
        }
    except Exception as e:
        return {
            "answer": f"Error: {str(e)}",
            "confidence": 0.0,
            "method": "error",
            "sources": [],
            "warnings": [str(e)],
        }


def call_comparison_api(question: str, program_filter: str = None) -> dict:
    """Llama al endpoint de comparación."""
    url = f"{st.session_state.api_url}/api/v1/chat/compare"
    payload = {"question": question}
    if program_filter and program_filter != "Todos":
        payload["program_filter"] = program_filter

    try:
        response = requests.post(url, json=payload, timeout=180)
        response.raise_for_status()
        return response.json()
    except Exception:
        return None


def submit_feedback(
    question: str,
    answer: str,
    rating: int,
    method: str,
    confidence: float,
    is_correct: bool = None,
    is_complete: bool = None,
    comment: str = "",
) -> bool:
    """Envía feedback a la API."""
    url = f"{st.session_state.api_url}/api/v1/feedback"
    payload = {
        "session_id": st.session_state.session_id,
        "question": question,
        "answer": answer,
        "rating": rating,
        "method": method,
        "confidence": confidence,
        "is_correct": is_correct,
        "is_complete": is_complete,
        "user_comment": comment,
    }
    try:
        response = requests.post(url, json=payload, timeout=10)
        return response.status_code == 200
    except Exception:
        return False


def display_confidence(confidence: float):
    """Muestra indicador visual de confianza."""
    if confidence >= 0.7:
        color = "green"
        label = "Alta"
    elif confidence >= 0.4:
        color = "orange"
        label = "Media"
    else:
        color = "red"
        label = "Baja"

    st.markdown(f"**Confianza:** :{color}[{label} ({confidence:.0%})]")


def display_sources(sources: list):
    """Muestra las fuentes citadas."""
    if not sources:
        return

    with st.expander("📚 Fuentes consultadas", expanded=False):
        for i, source in enumerate(sources, 1):
            doc = source.get("document_name", "Desconocido")
            section = source.get("section_title", "")
            score = source.get("score", 0)
            snippet = source.get("text_snippet", "")
            source_type = source.get("source_type", "rag")

            icon = "📄" if source_type == "rag" else "🔗"
            st.markdown(f"{icon} **[{i}] {doc}**")
            if section:
                st.markdown(f"   Sección: {section}")
            st.markdown(f"   Relevancia: {score:.2f}")
            if snippet:
                st.caption(snippet[:200])
            st.divider()


def display_feedback_form(
    msg_index: int,
    question: str,
    answer: str,
    method: str,
    confidence: float,
):
    """Muestra formulario de feedback para una respuesta."""
    feedback_key = f"fb_{msg_index}"

    if feedback_key in st.session_state.feedback_given:
        st.success("Gracias por tu feedback.", icon="✅")
        return

    with st.expander("📝 Valorar esta respuesta", expanded=False):
        col1, col2 = st.columns([1, 1])
        with col1:
            rating = st.slider(
                "Rating",
                1,
                5,
                3,
                key=f"rating_{msg_index}",
                help="1=Muy mala, 5=Excelente",
            )
            is_correct = st.radio(
                "Respuesta correcta?",
                ["Si", "No", "No sé"],
                horizontal=True,
                key=f"correct_{msg_index}",
            )
        with col2:
            is_complete = st.radio(
                "Respuesta completa?",
                ["Si", "No", "No sé"],
                horizontal=True,
                key=f"complete_{msg_index}",
            )
            comment = st.text_input(
                "Comentario (opcional)",
                key=f"comment_{msg_index}",
            )

        if st.button("Enviar feedback", key=f"btn_fb_{msg_index}"):
            correct_map = {"Si": True, "No": False, "No sé": None}
            success = submit_feedback(
                question=question,
                answer=answer,
                rating=rating,
                method=method,
                confidence=confidence,
                is_correct=correct_map[is_correct],
                is_complete=correct_map[is_complete],
                comment=comment,
            )
            if success:
                st.session_state.feedback_given.add(feedback_key)
                st.success("Feedback enviado correctamente.")
                st.rerun()
            else:
                st.error("No se pudo enviar el feedback. Verificar API.")


# ── Sidebar ────────────────────────────────────────────────────
with st.sidebar:
    # Logo FIUBA institucional
    if LOGO_FIUBA.exists():
        st.image(str(LOGO_FIUBA), use_container_width=True)
    else:
        st.markdown("### UBA · FIUBA")
        st.caption("Facultad de Ingeniería")

    st.divider()
    st.markdown("### ⚙️ Configuración")

    st.session_state.api_url = st.text_input(
        "URL de la API",
        value=st.session_state.api_url,
    )

    mode = st.selectbox(
        "Modo de retrieval",
        options=["hybrid", "rag", "graph"],
        format_func=lambda x: {
            "hybrid": "🔄 Híbrido (RAG + GraphRAG)",
            "rag": "📄 RAG Vectorial",
            "graph": "🔗 GraphRAG",
        }[x],
    )

    program_filter = st.selectbox(
        "Filtrar por programa",
        options=[
            "Todos",
            "CEIA",
            "CESE",
            "CEIoT",
            "MIA",
            "MIAE",
            "MIoT",
            "MCB",
        ],
    )

    comparison_mode = st.toggle("Modo comparación", value=False)

    st.divider()

    # Técnicas activas
    st.markdown("### 🧠 Técnicas Activas")
    st.markdown(
        """
    <div class="sidebar-info">
    ✅ RAG + FAISS vectorial<br>
    ✅ GraphRAG + NetworkX<br>
    ✅ HyDE (Doc. Hipotético)<br>
    ✅ Query Expansion<br>
    ✅ Cross-Encoder Reranking<br>
    ✅ Anti-alucinación multi-capa<br>
    ✅ Memoria conversacional
    </div>
    """,
        unsafe_allow_html=True,
    )

    st.divider()

    st.markdown("### 📋 Consultas ejemplo")
    st.caption("**Buscar trabajos finales:**")
    search_examples = [
        "¿Qué trabajos finales hay sobre Internet de las Cosas?",
        "Mostrame los trabajos finales del 2024",
        "¿Hay tesis sobre Machine Learning aplicado a salud?",
        "¿Qué memorias hay de la CEIA?",
    ]
    for i, q in enumerate(search_examples):
        if st.button(q, key=f"search_{i}", use_container_width=True):
            st.session_state.example_question = q

    st.caption("**Contenido de los trabajos:**")
    content_examples = [
        "¿Qué metodologías usan los trabajos sobre IoT?",
        "Resumime las conclusiones de tesis sobre redes neuronales",
        "¿Qué tecnologías son más usadas en los trabajos?",
    ]
    for i, q in enumerate(content_examples):
        if st.button(q, key=f"content_{i}", use_container_width=True):
            st.session_state.example_question = q

    st.caption("**Por autor / director / comparativas:**")
    author_examples = [
        "¿Qué trabajos hay del director Ariel Lutenberg?",
        "Compará tesis sobre IoT entre 2022 y 2024",
        "¿Cuántos trabajos finales hay en total?",
    ]
    for i, q in enumerate(author_examples):
        if st.button(q, key=f"author_{i}", use_container_width=True):
            st.session_state.example_question = q

    st.divider()

    # Controles de sesión
    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("🗑️ Limpiar chat", use_container_width=True):
            st.session_state.messages = []
            st.session_state.session_id = str(uuid.uuid4())
            st.session_state.feedback_given = set()
            st.rerun()
    with col_b:
        st.caption(f"Sesión: {st.session_state.session_id[:8]}...")

    st.divider()
    st.markdown(
        "**Trabajo Final**\n\n"
        "Juan Ruiz Otondo\n\n"
        "Carrera de Especialización en IA\n\n"
        "LSE - FIUBA - UBA"
    )

# ── Header institucional ─────────────────────────────────────
st.markdown(
    """
<div class="institutional-header">
    <h1>🎓 FIUBA-Conecta · Asistente de Trabajos Finales</h1>
    <p>Explorá, consultá y obtené información sobre los trabajos finales publicados por estudiantes del Laboratorio de Sistemas Embebidos · FIUBA · UBA</p>
</div>
""",
    unsafe_allow_html=True,
)

st.caption(
    "💡 Consultá la base de trabajos finales de "
    "[FIUBA-Conecta](https://fiuba-conecta.vercel.app/) por tema, año, autor, "
    "metodología o tecnología. También respondo dudas sobre los reglamentos y "
    "procesos administrativos de los posgrados."
)

# ── Mostrar historial de mensajes ─────────────────────────────
for i, message in enumerate(st.session_state.messages):
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message.get("metadata"):
            meta = message["metadata"]
            display_confidence(meta.get("confidence", 0))
            display_sources(meta.get("sources", []))
            if meta.get("warnings"):
                for w in meta["warnings"]:
                    st.warning(w)

            if message["role"] == "assistant" and meta.get("method") != "error":
                display_feedback_form(
                    msg_index=i,
                    question=(
                        st.session_state.messages[i - 1]["content"] if i > 0 else ""
                    ),
                    answer=message["content"],
                    method=meta.get("method", "hybrid"),
                    confidence=meta.get("confidence", 0),
                )

# ── Input del usuario ─────────────────────────────────────────
prompt = st.chat_input("Hacé tu consulta sobre tesis o posgrados del LSE...")

# Manejar pregunta ejemplo
if hasattr(st.session_state, "example_question"):
    prompt = st.session_state.example_question
    del st.session_state.example_question

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        if comparison_mode:
            with st.spinner("Comparando RAG vs GraphRAG vs Hybrid..."):
                comparison = call_comparison_api(prompt, program_filter)

            if comparison:
                tab_rag, tab_graph, tab_hybrid = st.tabs(
                    ["📄 RAG Vectorial", "🔗 GraphRAG", "🔄 Híbrido"]
                )

                for tab, key, label in [
                    (tab_rag, "rag_answer", "RAG"),
                    (tab_graph, "graph_answer", "GraphRAG"),
                    (tab_hybrid, "hybrid_answer", "Híbrido"),
                ]:
                    with tab:
                        data = comparison[key]
                        st.markdown(data["answer"])
                        display_confidence(data["confidence"])
                        st.caption(
                            f"Tiempo: {data.get('processing_time_ms', 0):.0f}ms"
                        )
                        display_sources(data.get("sources", []))

                hybrid_data = comparison["hybrid_answer"]
                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": hybrid_data["answer"],
                        "metadata": hybrid_data,
                    }
                )
            else:
                st.error("Error al comparar. Verificar conexión con la API.")
        else:
            with st.spinner("Buscando en los documentos..."):
                response = call_api(prompt, mode, program_filter)

            answer = response.get("formatted_answer") or response.get("answer", "")
            st.markdown(answer)

            display_confidence(response.get("confidence", 0))
            display_sources(response.get("sources", []))

            for w in response.get("warnings", []):
                st.warning(w)

            if response.get("fallback_contacts"):
                st.info(
                    "📧 Contactos sugeridos: "
                    + ", ".join(response["fallback_contacts"])
                )

            st.caption(
                f"Método: {response.get('method', 'N/A')} | "
                f"Tiempo: {response.get('processing_time_ms', 0):.0f}ms"
            )

            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": answer,
                    "metadata": response,
                }
            )
