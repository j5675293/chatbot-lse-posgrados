# Asesor Administrativo Inteligente mediante Procesamiento de Lenguaje Natural

### Posgrados del Laboratorio de Sistemas Embebidos · FIUBA · UBA

**Trabajo Final** de la Carrera de Especialización en Inteligencia Artificial
Facultad de Ingeniería · Universidad de Buenos Aires

| | |
|---|---|
| **Autor** | Juan Ruiz Otondo (a1702) |
| **Director** | _Por designar_ |
| **Institución** | Laboratorio de Sistemas Embebidos (LSE) - FIUBA - UBA |
| **Fecha** | 2025 |

---

## Índice

1. [Descripción general](#1-descripción-general)
2. [Características principales](#2-características-principales)
3. [Arquitectura del sistema](#3-arquitectura-del-sistema)
4. [Flujo de procesamiento de consultas](#4-flujo-de-procesamiento-de-consultas)
5. [Estructura del proyecto](#5-estructura-del-proyecto)
6. [Instalación paso a paso](#6-instalación-paso-a-paso)
7. [Despliegue desde Visual Studio Code](#7-despliegue-desde-visual-studio-code)
8. [Uso del sistema](#8-uso-del-sistema)
9. [Evaluación y métricas](#9-evaluación-y-métricas)
10. [Limitaciones y casos de fallo](#10-limitaciones-y-casos-de-fallo)
11. [Stack tecnológico](#11-stack-tecnológico)

---

## 1. Descripción general

Este proyecto implementa un **agente conversacional inteligente** basado en técnicas de Procesamiento de Lenguaje Natural (NLP) y Generación Aumentada por Recuperación (RAG) que asiste a estudiantes y postulantes de los posgrados del Laboratorio de Sistemas Embebidos (LSE) de FIUBA-UBA.

### Fuentes de información que el sistema consume

1. **Memorias de Tesis y Trabajos Finales** publicados en el portal institucional [FIUBA-Conecta](https://fiuba-conecta.vercel.app/), que recopila los trabajos finales de los estudiantes de las carreras de posgrado del LSE.
2. **Documentación administrativa**: reglamentos de cursada, planes de estudios de las carreras de especialización (CEIA, CESE, CEIoT) y maestrías (MIA, MIAE, MIoT, MCB), FAQs y normativas vigentes.

### Alcance funcional

El asistente responde a tres tipos de consultas:

| Tipo | Ejemplos |
|---|---|
| **Búsqueda en tesis** | "¿Qué memorias se hicieron sobre IoT en 2023?", "¿Hay tesis sobre Machine Learning?" |
| **Contenido de tesis** | "¿Qué metodologías usan las tesis del LSE?", "Resumime el abstract de la tesis de [autor]" |
| **Administrativas** | "¿Cuál es la asistencia mínima?", "¿Qué requisitos tiene la MIA?" |

### Innovación técnica

A diferencia de los chatbots tradicionales basados en reglas o RAG simple, este sistema combina:

- **Recuperación dual** (RAG vectorial + GraphRAG)
- **Múltiples capas anti-alucinación** que verifican fidelidad y abstienen al sistema cuando no tiene información suficiente
- **Mejoras de retrieval** con HyDE (Hypothetical Document Embeddings) y Query Expansion
- **Memoria conversacional** con resumen progresivo
- **Feedback Human-in-the-Loop** para mejora continua
- **Métricas RAGAS** para evaluación cuantitativa

---

## 2. Características principales

| Característica | Descripción |
|---|---|
| 🔍 **RAG Vectorial (FAISS)** | Búsqueda semántica multilingüe con embeddings de 384 dimensiones |
| 🕸️ **GraphRAG (NetworkX)** | Grafo de conocimiento con entidades y relaciones académicas |
| 🔀 **Sistema Híbrido** | Routing inteligente según el tipo de consulta |
| 🧪 **HyDE** | Genera documentos hipotéticos para mejorar el retrieval |
| ✨ **Query Expansion** | Reformulaciones LLM + sinónimos del dominio |
| 🛡️ **Anti-alucinación multi-capa** | Faithfulness + Cross-reference + Abstención |
| 💬 **Memoria conversacional** | Ventana deslizante + resumen progresivo |
| 👤 **Feedback HITL** | Sistema de valoración de respuestas |
| 📊 **Métricas RAGAS** | Faithfulness, Answer Relevance, Context Precision/Recall |
| 🎯 **Citaciones automáticas** | Trazabilidad completa con fuentes |
| ⚙️ **Pipeline automatizado** | Procesamiento incremental con detección de cambios SHA-256 |
| 📈 **Analytics Dashboard** | Visualización en tiempo real de métricas |
| 🐳 **Docker Compose** | Despliegue con un comando |

---

## 3. Arquitectura del sistema

El sistema implementa una arquitectura **en 5 capas** que combina técnicas avanzadas de RAG con GraphRAG y mecanismos anti-alucinación:

```
┌──────────────────────────────────────────────────────────────────────┐
│                    CAPA 1: PRESENTACIÓN                              │
│   Streamlit UI                       Analytics Dashboard             │
│   (chat conversacional)              (métricas + feedback)           │
├──────────────────────────────────────────────────────────────────────┤
│                    CAPA 2: API REST (FastAPI)                        │
│   /chat   /chat/compare   /feedback   /health   /docs                │
├──────────────────────────────────────────────────────────────────────┤
│                    CAPA 3: ORQUESTACIÓN E INTELIGENCIA               │
│  ┌──────────────────────┐  ┌─────────────────────────────────────┐   │
│  │  Query Enhancement   │  │      Anti-Hallucination Engine      │   │
│  │  - HyDE              │  │  - Faithfulness check (embed/LLM)   │   │
│  │  - Query Expansion   │  │  - Cross-reference RAG↔GraphRAG     │   │
│  │  - Conv. Memory      │  │  - Abstention + Fallback contacts   │   │
│  └──────────────────────┘  └─────────────────────────────────────┘   │
│  ┌──────────────────────┐  ┌─────────────────────────────────────┐   │
│  │   Hybrid Retriever   │  │     Answer Synthesizer              │   │
│  │  (RAG + GraphRAG +   │  │   + Citation Manager                │   │
│  │   weight adjuster)   │  │                                     │   │
│  └──────────────────────┘  └─────────────────────────────────────┘   │
├──────────────────────────────────────────────────────────────────────┤
│                    CAPA 4: ALMACENAMIENTO                            │
│  ┌──────────────────────┐  ┌─────────────────────────────────────┐   │
│  │     RAG (FAISS)      │  │     GraphRAG (NetworkX)             │   │
│  │  - IndexFlatIP       │  │  - 10 tipos de entidades            │   │
│  │  - 384 dims          │  │  - 11 tipos de relaciones           │   │
│  │  - MMR + Reranker    │  │  - Comunidades (Louvain)            │   │
│  └──────────────────────┘  └─────────────────────────────────────┘   │
├──────────────────────────────────────────────────────────────────────┤
│                    CAPA 5: PIPELINE DE DATOS                         │
│   Download (FIUBA-Conecta) → PDF Extraction → Cleaning →             │
│   Chunking → Metadata Extraction → Embeddings → Index/Graph          │
└──────────────────────────────────────────────────────────────────────┘
                              ↑
                     OpenAI GPT-4o-mini
                  (o Ollama llama3.2 local)
```

### Componentes principales

#### CAPA 1 - Interfaz Streamlit

- **`src/ui/app.py`**: Chat conversacional con feedback integrado
- **`src/ui/pages/analytics.py`**: Dashboard de métricas y rendimiento

#### CAPA 2 - API FastAPI

- **`src/api/main.py`**: Aplicación FastAPI con `lifespan` para inicialización temprana
- **`src/api/routes/chat.py`**: Endpoints `/chat`, `/chat/compare`, `/feedback`
- **`src/api/routes/health.py`**: Health checks y stats
- **`src/api/dependencies.py`**: Inyección de dependencias (singleton)
- **`src/api/schemas.py`**: Validación Pydantic

#### CAPA 3 - Orquestación

- **`src/hybrid/hybrid_retriever.py`**: Combina RAG + GraphRAG con pesos adaptativos
- **`src/hybrid/answer_synthesizer.py`**: Genera la respuesta final
- **`src/hybrid/anti_hallucination.py`**: Motor anti-alucinación de 7 capas
- **`src/hybrid/citation_manager.py`**: Gestión de citaciones
- **`src/hybrid/conversation_memory.py`**: Memoria conversacional
- **`src/rag/hyde.py`**: HyDE retriever
- **`src/rag/query_expansion.py`**: Expansión de queries

#### CAPA 4 - Almacenamiento

- **`src/rag/embeddings.py`**: Sentence-Transformers multilingüe
- **`src/rag/vector_store.py`**: FAISS con MMR
- **`src/rag/retriever.py`**: RAG con cross-encoder reranking
- **`src/graph_rag/entity_extractor.py`**: 10 tipos de entidades académicas
- **`src/graph_rag/relationship_mapper.py`**: 11 tipos de relaciones
- **`src/graph_rag/graph_builder.py`**: Construcción del grafo NetworkX
- **`src/graph_rag/community_detector.py`**: Algoritmo Louvain

#### CAPA 5 - Pipeline de datos

- **`scripts/download_pdfs.py`**: Descarga PDFs desde FIUBA-Conecta
- **`src/data_pipeline/pdf_extractor.py`**: Extracción dual (PyMuPDF + pdfplumber)
- **`src/data_pipeline/text_cleaner.py`**: Normalización de español rioplatense
- **`src/data_pipeline/chunker.py`**: Chunking multi-estrategia (fixed/semantic/FAQ)
- **`src/data_pipeline/metadata_extractor.py`**: Detecta tesis y docs administrativos
- **`src/data_pipeline/pipeline_orchestrator.py`**: Procesamiento incremental

---

## 4. Flujo de procesamiento de consultas

Cuando el usuario hace una pregunta, esta atraviesa **9 etapas** hasta producir la respuesta final:

```
┌─────────────────────────────────────────────────────────────────────┐
│ Usuario: "¿Qué tesis se hicieron sobre IoT en 2023?"                │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│ ETAPA 1: Contextualización (ConversationMemory)                     │
│ Si la query depende de contexto previo, se reformula con LLM.       │
│ Ej: "¿Y de 2024?" → "¿Qué tesis sobre IoT del 2024?"                │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│ ETAPA 2: Query Enhancement                                          │
│ - Sinónimos del dominio (tesis → memoria, IoT → Internet de Cosas)  │
│ - Generación HyDE: documento hipotético del LLM                     │
│ - Query Expansion: 3 reformulaciones LLM                            │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│ ETAPA 3: Routing inteligente (HybridRetriever._adjust_weights)      │
│ Detecta el tipo de query y ajusta pesos RAG/GraphRAG:               │
│ - Estructural ("requisito", "antes de") → RAG=0.3, Graph=0.7        │
│ - Descriptiva ("qué es", "cómo")        → RAG=0.8, Graph=0.2        │
│ - Multi-hop ("camino desde")            → RAG=0.1, Graph=0.9        │
│ - Default                               → RAG=0.6, Graph=0.4        │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│ ETAPA 4: Recuperación dual (en paralelo)                            │
│ ┌─────────────────────────┐  ┌─────────────────────────────────┐    │
│ │     RAG vectorial       │  │       GraphRAG                  │    │
│ │  1. Embed query (384d)  │  │  1. Detecta entidades en query  │    │
│ │  2. FAISS top-K (k=20)  │  │  2. Subgrafo + paths            │    │
│ │  3. MMR para diversidad │  │  3. Comunidades relacionadas    │    │
│ │  4. Cross-encoder rerank│  │                                 │    │
│ │  5. Top-5 final         │  │                                 │    │
│ └─────────────────────────┘  └─────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│ ETAPA 5: Fusión de contextos                                        │
│ Combina chunks RAG + subgrafos en un contexto único ordenado        │
│ por relevancia (RAG_weight × score_RAG + Graph_weight × score_G)    │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│ ETAPA 6: Anti-alucinación pre-generación                            │
│ Si confianza < ABSTENTION_THRESHOLD (0.3) → ABSTENERSE              │
│ + Sugerir email de contacto institucional                           │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│ ETAPA 7: Generación con LLM (OpenAI GPT-4o-mini)                    │
│ - System prompt institucional + reglas de respuesta                 │
│ - Contexto recuperado + historial conversacional                    │
│ - Temperature: 0.1 (determinista)                                   │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│ ETAPA 8: Anti-alucinación post-generación                           │
│ - Faithfulness check: cada claim contra el contexto (embeddings)    │
│ - Cross-reference: consistencia entre RAG y GraphRAG                │
│ - Cómputo de confianza agregada                                     │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│ ETAPA 9: Citación y empaquetado                                     │
│ - CitationManager genera citas [1], [2], [3]                        │
│ - Estructura final: respuesta + fuentes + warnings + confianza      │
│ - Registro en memoria conversacional                                │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
                    Respuesta al usuario
```

### Pipeline de procesamiento de documentos (offline)

```
PDFs en data/raw/ (descargados de FIUBA-Conecta)
        ↓
1. PDFExtractor (PyMuPDF + pdfplumber)
   - Extrae texto + tablas
   - Detecta headers/footers
        ↓
2. SpanishTextCleaner
   - Normaliza Unicode
   - Corrige hyphenation
   - Elimina headers institucionales repetitivos
        ↓
3. DocumentChunker
   - FAQ Q&A pairs (para FAQs)
   - Semantic por artículos (para reglamentos)
   - Fixed-size 512 tokens, overlap 128 (para tesis)
        ↓
4. MetadataExtractor
   - Detecta si es tesis (filename: nombre-...-AÑO.pdf)
   - Extrae autor, año, director, tema
   - O metadata administrativa (programa, tipo)
        ↓
5. EmbeddingModel (sentence-transformers)
   - Genera vectores de 384 dimensiones
        ↓
6a. FAISSVectorStore.build_index()      6b. KnowledgeGraphBuilder.build_graph()
    - data/indexes/faiss_index.bin           - Entidades + relaciones
    - data/indexes/chunks.pkl                - data/graphs/knowledge_graph.pkl
                                             - Comunidades Louvain
```

---

## 5. Estructura del proyecto

```
chatbot-lse-posgrados/
├── assets/
│   └── logo_fiuba.png            # Logo institucional FIUBA-UBA
├── config/
│   └── settings.py               # Configuración centralizada (Pydantic)
├── data/
│   ├── raw/                      # PDFs originales (descargados o copiados)
│   ├── processed/                # Chunks + metadata (JSON)
│   ├── indexes/                  # Índice FAISS + chunks.pkl
│   ├── graphs/                   # Grafo NetworkX (GraphML + pickle)
│   └── evaluation/               # Reportes de evaluación + feedback
├── scripts/
│   ├── convert_logo.py           # Convierte logoFIUBA.pdf → PNG
│   └── download_pdfs.py          # Descarga PDFs desde FIUBA-Conecta
├── src/
│   ├── data_pipeline/
│   │   ├── pdf_extractor.py      # Extracción dual PyMuPDF + pdfplumber
│   │   ├── text_cleaner.py       # Normalización español rioplatense
│   │   ├── chunker.py            # 3 estrategias: fixed/semantic/FAQ
│   │   ├── metadata_extractor.py # Tesis + administrativos
│   │   └── pipeline_orchestrator.py # Procesamiento incremental
│   ├── rag/
│   │   ├── embeddings.py         # Sentence-Transformers multilingual
│   │   ├── vector_store.py       # FAISS IndexFlatIP + MMR
│   │   ├── retriever.py          # Cross-encoder reranker
│   │   ├── rag_chain.py          # Cadena RAG completa
│   │   ├── hyde.py               # Hypothetical Document Embeddings
│   │   └── query_expansion.py    # Expansión LLM + sinónimos del dominio
│   ├── graph_rag/
│   │   ├── entity_extractor.py   # 10 tipos de entidades
│   │   ├── relationship_mapper.py # 11 tipos de relaciones
│   │   ├── graph_builder.py      # NetworkX
│   │   ├── graph_retriever.py    # Búsqueda en grafo
│   │   └── community_detector.py # Algoritmo Louvain
│   ├── hybrid/
│   │   ├── hybrid_retriever.py   # RAG + GraphRAG con pesos adaptativos
│   │   ├── anti_hallucination.py # 7 capas anti-alucinación
│   │   ├── citation_manager.py   # Citas [1], [2], [3]
│   │   ├── answer_synthesizer.py # Síntesis final
│   │   └── conversation_memory.py # Memoria + resumen progresivo
│   ├── llm/
│   │   ├── llm_provider.py       # Abstracción OpenAI / Ollama
│   │   └── prompts.py            # Templates en español rioplatense
│   ├── api/
│   │   ├── main.py               # FastAPI + lifespan
│   │   ├── schemas.py            # Pydantic models
│   │   ├── dependencies.py       # DI singleton
│   │   └── routes/
│   │       ├── chat.py           # /chat, /compare, /feedback
│   │       └── health.py         # /health, /stats, /documents
│   ├── ui/
│   │   ├── app.py                # Streamlit principal
│   │   └── pages/
│   │       └── analytics.py      # Dashboard analytics
│   └── evaluation/
│       ├── evaluator.py          # Evaluación comparativa + RAGAS
│       ├── ragas_metrics.py      # Métricas RAGAS
│       ├── test_sets.py          # Ground truth (tesis + admin)
│       └── feedback.py           # Sistema HITL
├── tests/                        # Tests unitarios e integración
│   ├── test_data_pipeline/
│   ├── test_rag/
│   ├── test_graph_rag/
│   ├── test_hybrid/
│   └── test_api/
├── Dockerfile                    # Imagen del proyecto
├── docker-compose.yml            # Orquestación completa
├── run_pipeline.py               # Pipeline de datos
├── run_api.py                    # API
├── run_app.py                    # Streamlit
├── run_evaluation.py             # Evaluación comparativa
├── requirements.txt              # Dependencias Python
├── pytest.ini                    # Configuración pytest
├── .env.example                  # Plantilla de variables de entorno
└── README.md                     # Este archivo
```

---

## 6. Instalación paso a paso

### Prerrequisitos

| Requisito | Versión mínima |
|---|---|
| Python | 3.10+ |
| RAM | 4 GB (8 GB recomendado) |
| Disco | 2 GB libres |
| Cuenta OpenAI | con créditos para API |

### Opción A: Instalación local (recomendada para desarrollo)

```bash
# 1. Clonar el repositorio
git clone https://github.com/<tu-usuario>/chatbot-lse-posgrados.git
cd chatbot-lse-posgrados

# 2. Crear entorno virtual
python -m venv venv

# Windows PowerShell
venv\Scripts\Activate.ps1
# Windows CMD
venv\Scripts\activate.bat
# Linux/Mac
source venv/bin/activate

# 3. Instalar dependencias
pip install --upgrade pip
pip install -r requirements.txt

# 4. Configurar variables de entorno
cp .env.example .env
# Editá .env y poné tu OPENAI_API_KEY

# 5. Convertir el logo (si tenés logoFIUBA.pdf)
python scripts/convert_logo.py "C:/ruta/al/logoFIUBA.pdf"

# 6. Descargar PDFs (memorias) desde FIUBA-Conecta
python scripts/download_pdfs.py --max 50

# 7. Procesar PDFs (genera índice FAISS y grafo)
python run_pipeline.py
```

### Opción B: Docker Compose

```bash
# Iniciar todos los servicios
docker-compose up -d

# Descargar PDFs y procesar pipeline
docker-compose run --rm api python scripts/download_pdfs.py --max 50
docker-compose run --rm pipeline

# Logs
docker-compose logs -f api

# Detener
docker-compose down
```

---

## 7. Despliegue desde Visual Studio Code

### Paso 1: Abrir el proyecto

```
File → Open Folder → seleccionar carpeta del proyecto
```

### Paso 2: Seleccionar intérprete Python

```
Ctrl+Shift+P → "Python: Select Interpreter" → ./venv/Scripts/python.exe
```

### Paso 3: Configurar tareas (opcional)

Crear archivo `.vscode/launch.json` para depurar:

```json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "Run API",
            "type": "python",
            "request": "launch",
            "program": "${workspaceFolder}/run_api.py",
            "console": "integratedTerminal",
            "envFile": "${workspaceFolder}/.env"
        },
        {
            "name": "Run Streamlit UI",
            "type": "python",
            "request": "launch",
            "module": "streamlit",
            "args": ["run", "src/ui/app.py"],
            "console": "integratedTerminal",
            "envFile": "${workspaceFolder}/.env"
        },
        {
            "name": "Run Pipeline",
            "type": "python",
            "request": "launch",
            "program": "${workspaceFolder}/run_pipeline.py",
            "console": "integratedTerminal",
            "envFile": "${workspaceFolder}/.env"
        }
    ]
}
```

### Paso 4: Levantar el sistema (3 terminales)

**Terminal 1 - Descargar PDFs y procesar (una sola vez):**
```bash
python scripts/download_pdfs.py --max 50
python run_pipeline.py
```

**Terminal 2 - API:**
```bash
python run_api.py
```
Esperá ver: `SISTEMA INICIALIZADO en XX.Xs` y `API lista para recibir requests`.

**Terminal 3 - Streamlit:**
```bash
python run_app.py
```

### Paso 5: Acceder al sistema

| Servicio | URL |
|---|---|
| 🎓 **Chatbot** | http://localhost:8501 |
| 📊 **Analytics Dashboard** | http://localhost:8501/analytics |
| 🔌 **API Docs (Swagger)** | http://localhost:8000/docs |
| ❤️ **Health check** | http://localhost:8000/api/v1/health |

---

## 8. Uso del sistema

### Ejemplos de consultas

**Sobre memorias de tesis:**
```
"¿Qué tesis se hicieron sobre Internet de las Cosas?"
"Mostrame las memorias del 2023"
"¿Hay tesis sobre Machine Learning aplicado a salud?"
"¿Qué metodologías usan las tesis del LSE?"
"Resumime el abstract de la tesis sobre [tema]"
```

**Sobre administración:**
```
"¿Cuál es la asistencia mínima requerida?"
"¿Qué título otorga la CEIA?"
"¿Cuáles son los requisitos para la MIA?"
"¿A quién contacto para inscripción?"
```

**Memoria conversacional:**
```
Usuario: "¿Qué tesis hay sobre IoT?"
Bot:     [lista tesis sobre IoT]
Usuario: "¿Y del 2024?"          ← se contextualiza solo
Bot:     [lista tesis sobre IoT del 2024]
```

### Uso vía API

```bash
# Consulta simple
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{"question": "¿Qué tesis hay sobre IoT?", "mode": "hybrid"}'

# Comparación de los 3 métodos
curl -X POST http://localhost:8000/api/v1/chat/compare \
  -H "Content-Type: application/json" \
  -d '{"question": "¿Cuáles son los requisitos de la MIA?"}'

# Enviar feedback
curl -X POST http://localhost:8000/api/v1/feedback \
  -H "Content-Type: application/json" \
  -d '{
    "question": "¿Cuál es la asistencia mínima?",
    "answer": "75%",
    "rating": 5,
    "is_correct": true
  }'
```

---

## 9. Evaluación y métricas

### Ejecutar evaluación

```bash
# Evaluación completa con métricas RAGAS
python run_evaluation.py

# Evaluación rápida (5 preguntas)
python run_evaluation.py --quick

# Por categoría
python run_evaluation.py --category tesis_topic
python run_evaluation.py --category factual
```

### Métricas implementadas

| Métrica | Descripción | Rango |
|---|---|---|
| **Keyword Hit Rate** | % de keywords esperados en la respuesta | 0-1 |
| **RAGAS Faithfulness** | Claims respaldados por el contexto | 0-1 |
| **RAGAS Answer Relevance** | Relevancia respuesta↔pregunta | 0-1 |
| **RAGAS Context Precision** | % de contextos recuperados relevantes | 0-1 |
| **RAGAS Context Recall** | Cobertura de información esperada | 0-1 |
| **Source Accuracy** | Coincidencia de fuentes esperadas | 0-1 |
| **Abstención correcta** | OOD detectado correctamente | 0-1 |
| **Tiempo de respuesta** | Latencia por método | ms |

### Comparación RAG vs GraphRAG vs Hybrid

| Tipo de consulta | Mejor método | Razón |
|---|---|---|
| Datos específicos | RAG | Búsqueda semántica directa |
| Búsqueda de tesis por tema | RAG/Hybrid | Embeddings capturan tema |
| Relaciones entre programas | GraphRAG | Navegación por nodos |
| Tesis con director compartido | GraphRAG | Aristas entre entidades |
| Comparativas complejas | Hybrid | Combina ambas señales |

---

## 10. Limitaciones y casos de fallo

### Limitaciones conocidas

| Limitación | Descripción | Mitigación |
|---|---|---|
| **Costo OpenAI** | GPT-4o-mini cuesta ~$0.15/1M tokens entrada | Se puede usar Ollama local gratis |
| **Cobertura** | Solo PDFs descargados de FIUBA-Conecta | Pipeline incremental con `--download` |
| **Idioma** | Optimizado para español rioplatense | Embeddings multilingües |
| **Actualización** | Manual (re-ejecutar pipeline) | Detección de cambios SHA-256 |
| **Tesis nuevas** | Requiere re-descarga + reindex | `python scripts/download_pdfs.py` |

### Casos de fallo documentados

1. **Memorias con OCR de baja calidad**: PDFs escaneados sin texto extraíble se omiten silenciosamente.
   - *Mitigación:* PyMuPDF + pdfplumber con fallback. PDFs escaneados requerirían OCR adicional.

2. **Tesis con metadatos no estándar**: Si el filename no sigue el patrón `nombre-...-YYYY.pdf`, no se detecta como tesis.
   - *Mitigación:* `metadata_extractor.py` busca también en el contenido (`Autor:`, `Director:`).

3. **Preguntas multi-hop muy complejas**: "¿Qué directores trabajaron en tesis de IoT y luego en IA?" puede requerir reasoning de varios saltos.
   - *Mitigación:* GraphRAG con depth configurable.

4. **Preguntas ambiguas**: "¿Cuáles son los requisitos?" sin programa específico puede mezclar info.
   - *Mitigación:* Usar el filtro de programa en la UI.

5. **Tablas complejas**: Algunas tablas se extraen mal con formato.
   - *Mitigación:* Extracción dual con fallback automático.

### Evolución futura

- Fine-tuning del modelo de embeddings para el dominio académico
- Graph Neural Networks para node embeddings
- Soporte multimodal (figuras, diagramas de tesis)
- Active learning con el feedback recolectado
- Cache de respuestas frecuentes para reducir costos OpenAI

---

## 11. Stack tecnológico

| Capa | Tecnología | Versión |
|---|---|---|
| **LLM (default)** | OpenAI GPT-4o-mini | API |
| **LLM (alt.)** | Ollama (llama3.2:3b) | local |
| **Embeddings** | sentence-transformers (multilingual-MiniLM-L12-v2) | 384 dims |
| **Vector DB** | FAISS (IndexFlatIP) | 1.8+ |
| **Graph DB** | NetworkX + python-louvain | 3.3+ |
| **Reranker** | Cross-encoder ms-marco-MiniLM-L-6-v2 | - |
| **API** | FastAPI + uvicorn | 0.111+ |
| **UI** | Streamlit | 1.36+ |
| **PDF** | PyMuPDF + pdfplumber | - |
| **Eval** | RAGAS-style + scikit-learn | - |
| **Deploy** | Docker Compose | 3.8+ |
| **Tests** | pytest | 8.2+ |

---

## Contacto

**Juan Ruiz Otondo** - a1702
Carrera de Especialización en Inteligencia Artificial
Laboratorio de Sistemas Embebidos · FIUBA · UBA

---

> **Trabajo Final** · Carrera de Especialización en Inteligencia Artificial
> Facultad de Ingeniería · Universidad de Buenos Aires
> 2025
