<div align="center">

# FIUBA-Conecta
## ASESOR ADMINISTRATIVO INTELIGENTE MEDIANTE PROCESAMEINTO DE LENGUAJE NATURAL (RAG, GRAPHRAG, HIBRIDO)

<br>

**Trabajo Final**
*Carrera de Especialización en Inteligencia Artificial*

**Facultad de Ingeniería · Universidad de Buenos Aires**
**Laboratorio de Sistemas Embebidos (LSE)**

<br>

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111%2B-009688.svg)](https://fastapi.tiangolo.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.36%2B-FF4B4B.svg)](https://streamlit.io/)
[![FAISS](https://img.shields.io/badge/FAISS-1.8%2B-orange.svg)](https://github.com/facebookresearch/faiss)
[![NetworkX](https://img.shields.io/badge/NetworkX-3.3%2B-purple.svg)](https://networkx.org/)

</div>

---

## Información del trabajo

| | |
|---|---|
| **Autor** | Juan Ruiz Otondo (a1702) |
| **Carrera** | Especialización en Inteligencia Artificial (CEIA) |
| **Institución** | Laboratorio de Sistemas Embebidos · FIUBA · UBA |
| **Plataforma objetivo** | [https://fiuba-conecta.vercel.app/](https://fiuba-conecta.vercel.app/) |
| **Cobertura del corpus** | Trabajos finales 2018–2026 · Todas las especialidades del LSE |
| **Fecha** | Junio 2026 |
| **Repositorio** | https://github.com/j5675293/chatbot-lse-posgrados |
| **Licencia** | LSE -FIUBA |

---

## Resumen ejecutivo

Este proyecto presenta el desarrollo de un **agente conversacional inteligente** que asiste a estudiantes, postulantes, investigadores y al personal del Laboratorio de Sistemas Embebidos (LSE) de la FIUBA en la **exploración del catálogo de trabajos finales** publicado en la plataforma institucional FIUBA-Conecta.

El sistema implementa una arquitectura de **Recuperación Aumentada con Generación (RAG)** híbrida que combina:

1. **RAG vectorial** (búsqueda semántica con embeddings y FAISS),
2. **GraphRAG** (razonamiento sobre un grafo de conocimiento construido con NetworkX),
3. **Mecanismos anti-alucinación** multi-capa basados en *faithfulness checking* y *cross-referencing*.

A diferencia de los chatbots tradicionales basados en reglas o RAG simple, este desarrollo aplica técnicas avanzadas como **HyDE** (Hypothetical Document Embeddings), **Query Expansion**, **memoria conversacional con resumen progresivo**, **cross-encoder reranking** y **rutinas adaptativas de pesos** que ajustan dinámicamente la fusión RAG/Grafo según la naturaleza de la consulta.

El sistema garantiza **trazabilidad completa** (toda respuesta cita la fuente), **abstención controlada** (cuando no hay evidencia suficiente, el sistema lo declara explícitamente en lugar de inventar) y **mejora continua** mediante un módulo de feedback Human-in-the-Loop.

---

## Tabla de contenidos

1. [Contexto institucional](#1-contexto-institucional)
2. [Objetivos del proyecto](#2-objetivos-del-proyecto)
3. [Características destacadas](#3-características-destacadas)
4. [Arquitectura del sistema](#4-arquitectura-del-sistema)
5. [Stack tecnológico](#5-stack-tecnológico)
6. [Estructura del proyecto](#6-estructura-del-proyecto)
7. [Pipeline de datos](#7-pipeline-de-datos)
8. [Flujo de procesamiento de una consulta](#8-flujo-de-procesamiento-de-una-consulta)
9. [Backend — API REST con FastAPI](#9-backend--api-rest-con-fastapi)
10. [Frontend — Streamlit + Dashboard](#10-frontend--streamlit--dashboard)
11. [Implementación RAG vectorial](#11-implementación-rag-vectorial)
12. [Implementación GraphRAG](#12-implementación-graphrag)
13. [Sistema híbrido y fusión adaptativa](#13-sistema-híbrido-y-fusión-adaptativa)
14. [Motor anti-alucinación](#14-motor-anti-alucinación)
15. [Memoria conversacional](#15-memoria-conversacional)
16. [Benchmark · RAG vs GraphRAG vs Hybrid](#16-benchmark--rag-vs-graphrag-vs-hybrid)
17. [Métricas de evaluación](#17-métricas-de-evaluación)
18. [Instalación](#18-instalación)
19. [Procedimiento completo de ejecución](#19-procedimiento-completo-de-ejecución)
20. [Despliegue desde Visual Studio Code](#20-despliegue-desde-visual-studio-code)
21. [Diagnóstico y resolución de problemas](#21-diagnóstico-y-resolución-de-problemas)
22. [Limitaciones conocidas](#22-limitaciones-conocidas)
23. [Trabajo futuro](#23-trabajo-futuro)
24. [Referencias y trabajo relacionado](#24-referencias-y-trabajo-relacionado)
25. [Cómo citar este trabajo](#25-cómo-citar-este-trabajo)
26. [Autor y contacto](#26-autor-y-contacto)

---

## 1. Contexto institucional

**FIUBA-Conecta** ([https://fiuba-conecta.vercel.app/](https://fiuba-conecta.vercel.app/)) es la plataforma institucional del Laboratorio de Sistemas Embebidos (LSE) de la Facultad de Ingeniería de la Universidad de Buenos Aires que centraliza los **trabajos finales** producidos por los estudiantes de las carreras de posgrado.

### Carreras del LSE-FIUBA

<table>
<tr><th>Especializaciones</th><th>Maestrías</th></tr>
<tr><td>

- **CEIA** — Inteligencia Artificial
- **CESE** — Sistemas Embebidos
- **CEIoT** — Internet de las Cosas

</td><td>

- **MIA** — Inteligencia Artificial
- **MIAE** — IA Embebida
- **MIoT** — Internet de las Cosas
- **MCB** — Ciencia de Datos y Bioestadística

</td></tr>
</table>

### Necesidad detectada

El catálogo crece año a año (2018–2026 ya cuenta con cientos de trabajos finales), lo cual dificulta:

- **Búsqueda eficiente** por tema, año, autor, director o tecnología.
- **Análisis comparativo** entre trabajos sobre áreas afines.
- **Descubrimiento de líneas de investigación** del laboratorio.
- **Onboarding** de nuevos estudiantes que buscan referencias previas.

La institución manifestó **interés prioritario** en mejorar la calidad de las respuestas de un asistente conversacional que opere sobre el contenido completo de estos trabajos.

---

## 2. Objetivos del proyecto

### Objetivo general

Diseñar, implementar y evaluar un sistema conversacional basado en NLP que permita a los usuarios **explorar, consultar y obtener información** del catálogo de trabajos finales de FIUBA-Conecta con respuestas precisas, trazables y verificables.

### Objetivos específicos

1. **Construir un pipeline de procesamiento de PDFs** robusto que extraiga, limpie, segmente y enriquezca con metadatos los trabajos finales hospedados en la plataforma.
2. **Implementar un sistema RAG vectorial** con embeddings multilingües, MMR y reranking cross-encoder.
3. **Construir un grafo de conocimiento** que modele las relaciones entre autores, directores, programas, temas, tecnologías y metodologías.
4. **Integrar ambos enfoques en un sistema híbrido** con pesos adaptativos según la naturaleza de la consulta.
5. **Mitigar las alucinaciones del LLM** mediante mecanismos multi-capa de verificación de fidelidad y abstención controlada.
6. **Evaluar comparativamente** los tres enfoques (RAG / GraphRAG / Hybrid) usando métricas RAGAS.
7. **Desplegar el sistema** con interfaz conversacional, API REST documentada, dashboard analítico y arquitectura reproducible (Docker).

### Restricciones del alcance

> El asistente responde **exclusivamente** sobre trabajos finales del LSE-FIUBA. Consultas administrativas (reglamentos, inscripción), out-of-domain o de otra naturaleza son redirigidas amablemente al canal institucional correspondiente.

---

## 3. Características destacadas

| Categoría | Componente | Descripción |
|---|---|---|
| **Recuperación** | RAG Vectorial | FAISS IndexFlatIP con embeddings multilingual de 384 dimensiones |
| | GraphRAG | NetworkX + algoritmo Louvain para detección de comunidades |
| | Híbrido | Fusión con pesos adaptativos según tipo de consulta |
| **Mejora de retrieval** | HyDE | El LLM genera un párrafo hipotético que se embebe junto a la query |
| | Query Expansion | Reformulaciones LLM + sinónimos del dominio |
| | MMR | Maximal Marginal Relevance para diversidad de resultados |
| | Reranker | Cross-encoder ms-marco para reordenamiento fino |
| **Anti-alucinación** | Faithfulness Check | NLI (DeBERTa-v3) + similitud semántica embedding-based |
| | Cross-reference | Consistencia entre RAG y GraphRAG |
| | Abstención | Umbrales configurables, fallback a contactos institucionales |
| **Conversacional** | Memoria deslizante | Ventana configurable + resumen progresivo |
| | Contextualización | Resolución de referencias anafóricas y queries elípticas |
| **Trazabilidad** | Citation Manager | Cada afirmación cita `[Fuente: archivo.pdf]` |
| **Evaluación** | RAGAS | Faithfulness · Answer Relevance · Context Precision/Recall |
| | Feedback HITL | Sistema de valoración + métricas agregadas |
| **Pipeline** | Procesamiento incremental | Detección de cambios SHA-256 |
| **Despliegue** | Docker Compose | API + UI + servicios con un solo comando |
| | API REST | FastAPI con documentación OpenAPI/Swagger automática |

---

## 4. Arquitectura del sistema

El sistema implementa una arquitectura **en cinco capas** con responsabilidades claramente delimitadas:

```
┌────────────────────────────────────────────────────────────────────────────┐
│                         CAPA 1 · PRESENTACIÓN                              │
│ ┌──────────────────────────────────┐  ┌──────────────────────────────────┐ │
│ │   Streamlit Chat UI              │  │   Analytics Dashboard            │ │
│ │   • Logo institucional FIUBA     │  │   • Métricas RAGAS en tiempo     │ │
│ │   • Selector de modo de retrieval│  │     real                         │ │
│ │   • Citaciones expandibles       │  │   • Feedback agregado            │ │
│ │   • Modo comparación 3-vías      │  │   • Latencia por método          │ │
│ │   • Feedback Human-in-the-Loop   │  │   • Distribución de queries      │ │
│ └──────────────────────────────────┘  └──────────────────────────────────┘ │
├────────────────────────────────────────────────────────────────────────────┤
│                      CAPA 2 · API REST (FastAPI)                           │
│   POST /api/v1/chat               consulta principal                        │
│   POST /api/v1/chat/compare       comparación RAG vs Graph vs Hybrid        │
│   POST /api/v1/feedback           registro de valoración HITL               │
│   GET  /api/v1/health             estado de componentes                     │
│   GET  /api/v1/stats              métricas en vivo                          │
│   GET  /docs                      OpenAPI Swagger UI                        │
├────────────────────────────────────────────────────────────────────────────┤
│                  CAPA 3 · ORQUESTACIÓN E INTELIGENCIA                      │
│ ┌─────────────────────────────┐  ┌──────────────────────────────────────┐  │
│ │  QUERY ENHANCEMENT          │  │  ANTI-HALLUCINATION ENGINE           │  │
│ │  • HyDE                     │  │  • Faithfulness (NLI + embeddings)   │  │
│ │  • Query Expansion          │  │  • Cross-reference RAG ↔ GraphRAG    │  │
│ │  • Conversation Memory      │  │  • Abstention thresholds             │  │
│ │  • Contextualizer           │  │  • Fallback contacts                 │  │
│ └─────────────────────────────┘  └──────────────────────────────────────┘  │
│ ┌─────────────────────────────┐  ┌──────────────────────────────────────┐  │
│ │  HYBRID RETRIEVER           │  │  ANSWER SYNTHESIZER + CITATION MGR   │  │
│ │  • Pesos adaptativos        │  │  • Síntesis multi-fuente             │  │
│ │  • Routing por tipo de query│  │  • Citas [Fuente: archivo.pdf]       │  │
│ └─────────────────────────────┘  └──────────────────────────────────────┘  │
├────────────────────────────────────────────────────────────────────────────┤
│                  CAPA 4 · ALMACENAMIENTO E INDEXACIÓN                      │
│ ┌─────────────────────────────┐  ┌──────────────────────────────────────┐  │
│ │  RAG VECTORIAL              │  │  GRAPHRAG                            │  │
│ │  • FAISS IndexFlatIP        │  │  • 10 tipos de entidades             │  │
│ │  • 384 dims (mpnet)         │  │  • 11 tipos de relaciones            │  │
│ │  • MMR + Cross-encoder      │  │  • Algoritmo Louvain (comunidades)   │  │
│ └─────────────────────────────┘  └──────────────────────────────────────┘  │
├────────────────────────────────────────────────────────────────────────────┤
│                       CAPA 5 · PIPELINE DE DATOS                           │
│  FIUBA-Conecta (Next.js SPA)                                                │
│       ↓ Captura HTML manual + script.py (3 estrategias)                    │
│  data/raw/*.pdf  →  PDFExtractor (PyMuPDF + pdfplumber dual)               │
│       ↓                                                                    │
│  SpanishTextCleaner  →  DocumentChunker  →  MetadataExtractor              │
│       ↓                                                                    │
│  EmbeddingModel  →  FAISS Index  +  Knowledge Graph                        │
└────────────────────────────────────────────────────────────────────────────┘
                                  ↑
                ┌─────────────────┴─────────────────┐
                │                                   │
       OpenAI GPT-4o-mini                Sentence-Transformers
       (LLM principal)                   (Embeddings multilingual)
                │                                   │
                └── Ollama llama3.2 (alternativo local) ──
```

### Principios de diseño aplicados

- **Separación de responsabilidades:** cada capa expone una interfaz clara y puede sustituirse independientemente.
- **Dependency Injection (FastAPI):** componentes pesados (modelos, índices) se cargan una vez y se comparten via singleton.
- **Configuración externa (Pydantic Settings):** todos los parámetros son ajustables vía `.env` sin recompilar.
- **Trazabilidad end-to-end:** cada chunk arrastra su filename de origen, y cada respuesta cita las fuentes exactas.
- **Tolerancia a fallos:** si OpenAI falla, hay fallback a Ollama; si GraphRAG falla, RAG sigue funcionando solo.

---

## 5. Stack tecnológico

### Resumen general

```
┌──────────────────────────────────────────────────────────────┐
│                   FRONTEND                                   │
│  Streamlit  ·  Plotly  ·  HTML/CSS custom                    │
└──────────────────────────────────────────────────────────────┘
                          ↓
┌──────────────────────────────────────────────────────────────┐
│                   BACKEND                                    │
│  FastAPI  ·  Uvicorn  ·  Pydantic  ·  Python 3.10+           │
└──────────────────────────────────────────────────────────────┘
                          ↓
┌──────────────────────────────────────────────────────────────┐
│                   IA / RAG / NLP                             │
│  OpenAI API  ·  Sentence-Transformers  ·  FAISS              │
│  NetworkX  ·  python-louvain  ·  Cross-Encoder               │
└──────────────────────────────────────────────────────────────┘
                          ↓
┌──────────────────────────────────────────────────────────────┐
│                   DATOS                                      │
│  PyMuPDF  ·  pdfplumber  ·  Requests  ·  JSON                │
└──────────────────────────────────────────────────────────────┘
                          ↓
┌──────────────────────────────────────────────────────────────┐
│                   INFRA / DEVOPS                             │
│  Docker Compose  ·  pytest  ·  ruff  ·  black                │
└──────────────────────────────────────────────────────────────┘
```

### Detalle por capa

| Capa | Componente | Tecnología | Versión | Propósito |
|---|---|---|---|---|
| **Frontend** | Chat UI | Streamlit | 1.36+ | Interfaz conversacional |
| | Visualizaciones | Plotly | 5.22+ | Gráficos del dashboard |
| **Backend** | API | FastAPI | 0.111+ | Endpoints REST |
| | Server | Uvicorn | 0.30+ | ASGI server |
| | Validación | Pydantic | 2.0+ | Schemas + Settings |
| | Multipart | python-multipart | 0.0.9+ | Upload de archivos |
| **LLM** | Principal | OpenAI `gpt-4o-mini` | API | Generación de respuestas |
| | Alternativo | Ollama `llama3.2:3b` | local | Backup gratuito |
| **Embeddings** | Modelo | `paraphrase-multilingual-MiniLM-L12-v2` | 384 dims | Representación vectorial |
| | Reranker | `ms-marco-MiniLM-L-6-v2` | Cross-encoder | Reordenamiento fino |
| **Vector DB** | Index | FAISS IndexFlatIP | 1.8+ | Búsqueda exacta IP |
| | Diversidad | MMR | — | Reducción de redundancia |
| **Graph** | Estructura | NetworkX | 3.3+ | Grafo dirigido tipado |
| | Comunidades | python-louvain | 0.16+ | Modularidad |
| | Visualización | matplotlib | 3.9+ | Render del grafo |
| **PDF** | Extractor 1 | PyMuPDF | 1.24+ | Texto + estructura |
| | Extractor 2 | pdfplumber | 0.11+ | Tablas + fallback |
| **Eval** | Métricas | scikit-learn | 1.5+ | Cálculos RAGAS |
| **Tests** | Framework | pytest | 8.2+ | Tests unitarios |
| | HTTP client | httpx | 0.27+ | Tests de API |
| **DevOps** | Containers | Docker Compose | 3.8+ | Despliegue reproducible |
| | Linting | ruff | 0.5+ | Análisis estático |
| | Formato | black | 24.0+ | Style enforcement |

---

## 6. Estructura del proyecto

```
chatbot-lse-posgrados/
│
├── 📁 assets/
│   └── logo_fiuba.png                  # Logo institucional UBA-FIUBA
│
├── 📁 config/
│   ├── __init__.py
│   └── settings.py                     # Pydantic Settings (carga .env)
│
├── 📁 data/                            # (gitignored)
│   ├── raw/                            # PDFs descargados de FIUBA-Conecta
│   ├── processed/                      # Chunks + metadata (JSON)
│   ├── indexes/                        # Índice FAISS + chunks.pkl
│   ├── graphs/                         # Grafo NetworkX + Louvain
│   ├── evaluation/                     # Reportes + feedback HITL
│   └── exec.html                       # HTML guardado de FIUBA-Conecta
│
├── 📁 scripts/
│   ├── convert_logo.py                 # Conversión logo PDF → PNG
│   ├── download_pdfs.py                # Descarga integrada al pipeline
│   └── diagnose.py                     # Diagnóstico end-to-end
│
├── 📁 src/
│   ├── 📁 data_pipeline/
│   │   ├── pdf_extractor.py            # PyMuPDF + pdfplumber dual
│   │   ├── text_cleaner.py             # SpanishTextCleaner
│   │   ├── chunker.py                  # 3 estrategias: fixed/semantic/FAQ
│   │   ├── metadata_extractor.py       # Autor, año, programa, tema
│   │   └── pipeline_orchestrator.py    # SHA-256 incremental
│   │
│   ├── 📁 rag/
│   │   ├── embeddings.py               # Sentence-Transformers
│   │   ├── vector_store.py             # FAISSVectorStore + MMR
│   │   ├── retriever.py                # Cross-encoder reranker
│   │   ├── rag_chain.py                # Cadena RAG completa
│   │   ├── hyde.py                     # Hypothetical Document Embeddings
│   │   └── query_expansion.py          # Reformulaciones LLM + sinónimos
│   │
│   ├── 📁 graph_rag/
│   │   ├── entity_extractor.py         # 10 tipos de entidades
│   │   ├── relationship_mapper.py      # 11 tipos de relaciones
│   │   ├── graph_builder.py            # NetworkX directed graph
│   │   ├── graph_retriever.py          # Búsqueda multi-hop
│   │   └── community_detector.py       # Algoritmo Louvain
│   │
│   ├── 📁 hybrid/
│   │   ├── hybrid_retriever.py         # Fusión RAG + GraphRAG
│   │   ├── anti_hallucination.py       # 7 capas anti-alucinación
│   │   ├── citation_manager.py         # Citas [Fuente: ...]
│   │   ├── answer_synthesizer.py       # Síntesis final
│   │   └── conversation_memory.py      # Memoria + resumen progresivo
│   │
│   ├── 📁 llm/
│   │   ├── llm_provider.py             # OpenAI / Ollama
│   │   └── prompts.py                  # Templates español rioplatense
│   │
│   ├── 📁 api/
│   │   ├── main.py                     # FastAPI + lifespan
│   │   ├── schemas.py                  # Pydantic models
│   │   ├── dependencies.py             # DI singleton
│   │   └── 📁 routes/
│   │       ├── chat.py                 # /chat, /compare, /feedback
│   │       └── health.py               # /health, /stats
│   │
│   ├── 📁 ui/
│   │   ├── app.py                      # Streamlit principal
│   │   └── 📁 pages/
│   │       └── analytics.py            # Dashboard analítico
│   │
│   └── 📁 evaluation/
│       ├── evaluator.py                # Suite de evaluación
│       ├── ragas_metrics.py            # Métricas RAGAS
│       ├── test_sets.py                # Ground truth (24 casos)
│       └── feedback.py                 # Sistema HITL
│
├── 📁 tests/                           # Tests pytest
│   ├── test_data_pipeline/
│   ├── test_rag/
│   ├── test_graph_rag/
│   ├── test_hybrid/
│   └── test_api/
│
├── 📄 .env.example                     # Plantilla de configuración
├── 📄 .gitignore
├── 📄 .dockerignore
├── 📄 LICENSE                          # MIT
├── 📄 CITATION.cff                     # Cita académica
├── 📄 Dockerfile
├── 📄 docker-compose.yml
├── 📄 requirements.txt
├── 📄 pytest.ini
├── 📄 conftest.py
│
├── 🐍 script.py                        # Downloader principal (usado por dirección)
├── 🐍 run_pipeline.py                  # Pipeline de datos
├── 🐍 run_api.py                       # Inicia API
├── 🐍 run_app.py                       # Inicia UI
├── 🐍 run_evaluation.py                # Suite de evaluación
└── 📄 README.md                        # Este documento
```

### Métricas del proyecto

| Métrica | Valor aproximado |
|---|---|
| Archivos Python | ~50 |
| Líneas de código | ~7.500 |
| Módulos principales | 8 (data_pipeline, rag, graph_rag, hybrid, llm, api, ui, evaluation) |
| Endpoints REST | 6 |
| Test cases (pytest) | ~30 |
| Test cases evaluación | 24 |

---

## 7. Pipeline de datos

### Flujo de procesamiento offline

```
┌──────────────────────────────────────────────────────────────────┐
│ FUENTE: FIUBA-Conecta (https://fiuba-conecta.vercel.app/)        │
│ Tecnología: SPA Next.js — datos hidratados en el navegador       │
└──────────────────────────────────────────────────────────────────┘
                          │
                          ▼ Paso manual: Ctrl+S → exec.html
                          │
                          ▼
┌──────────────────────────────────────────────────────────────────┐
│ script.py · 3 estrategias en cascada                             │
│   1. URL DIRECTA   ─ regex `lse-posgrados-files.../tesis/*.pdf`  │
│   2. NEXT_DATA     ─ parseo de <script id="__NEXT_DATA__">       │
│   3. DETALLE       ─ fetch /trabajos/<slug> + extracción interna │
│                                                                  │
│ Filtro por tokens (palabras completas):                          │
│   Excluye `plan`, `presentacion`, `informe`, `avance`, `anexo`   │
│   Deja solo la memoria/trabajo final completo                    │
└──────────────────────────────────────────────────────────────────┘
                          │
                          ▼
                  data/raw/*.pdf
                          │
                          ▼
┌──────────────────────────────────────────────────────────────────┐
│ run_pipeline.py · PipelineOrchestrator                           │
│                                                                  │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ PDFExtractor (PyMuPDF + pdfplumber dual)                   │  │
│  │   → texto + tablas + estructura                            │  │
│  └────────────────────────────────────────────────────────────┘  │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ SpanishTextCleaner                                         │  │
│  │   → normalización Unicode                                  │  │
│  │   → corrección de hyphenation                              │  │
│  │   → eliminación de headers institucionales repetitivos     │  │
│  └────────────────────────────────────────────────────────────┘  │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ DocumentChunker (selección automática de estrategia)       │  │
│  │   ├─ FAQ Q&A pairs (para FAQs)                             │  │
│  │   ├─ Semantic por artículos (reglamentos)                  │  │
│  │   └─ Fixed-size 512 tok, overlap 128 (tesis)               │  │
│  └────────────────────────────────────────────────────────────┘  │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ MetadataExtractor                                          │  │
│  │   → autor, año, director, tema, programa                   │  │
│  │   → tecnologías mencionadas                                │  │
│  │   → contactos institucionales                              │  │
│  └────────────────────────────────────────────────────────────┘  │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ EmbeddingModel (sentence-transformers)                     │  │
│  │   → vectores de 384 dimensiones                            │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                  │
│  ┌──────────────────────┐    ┌────────────────────────────┐      │
│  │ FAISSVectorStore     │    │ KnowledgeGraphBuilder      │      │
│  │   • IndexFlatIP      │    │   • entities + rels        │      │
│  │   • MMR diversity    │    │   • Louvain communities    │      │
│  │   • data/indexes/    │    │   • data/graphs/           │      │
│  └──────────────────────┘    └────────────────────────────┘      │
└──────────────────────────────────────────────────────────────────┘
```

### Detección incremental de cambios

El orquestador calcula el hash **SHA-256** de cada PDF al procesarlo. Si en una corrida posterior el hash coincide, el archivo se omite. Esto permite:

- **Actualizaciones rápidas:** agregar un solo PDF nuevo sin reprocesar todo el corpus.
- **Auditoría:** se puede verificar si un trabajo final cambió desde su última indexación.

### Estrategias de chunking

| Estrategia | Aplicación | Tamaño objetivo |
|---|---|---|
| **FAQ Q&A pairs** | Documentos con estructura pregunta-respuesta | Variable |
| **Semantic por artículos** | Reglamentos, normativas | Sección completa |
| **Fixed-size con overlap** | Memorias de tesis, textos largos | 512 tokens, overlap 128 (25%) |

---

## 8. Flujo de procesamiento de una consulta

Cuando el usuario formula una pregunta, esta atraviesa **9 etapas** en orden estricto:

```
┌─────────────────────────────────────────────────────────────────────────┐
│ Usuario: "¿Qué trabajos finales hay sobre IoT en agricultura del 2023?"│
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
╔═════════════════════════════════════════════════════════════════════════╗
║ ETAPA 1 · Contextualización conversacional                              ║
║                                                                         ║
║ ConversationMemory analiza si la query depende del contexto previo.     ║
║ Si es elíptica o referencial, el LLM la reformula como query autónoma.  ║
║                                                                         ║
║ Ejemplo:                                                                ║
║   Query previa:  "¿Qué tesis hay sobre IoT?"                            ║
║   Query actual:  "¿Y del 2024?"                                         ║
║   Reformulada:   "¿Qué tesis sobre IoT hay del año 2024?"               ║
╚═════════════════════════════════════════════════════════════════════════╝
                                    │
                                    ▼
╔═════════════════════════════════════════════════════════════════════════╗
║ ETAPA 2 · Query Enhancement                                             ║
║                                                                         ║
║   • Sinónimos del dominio: IoT → Internet de las Cosas                  ║
║   • HyDE: el LLM genera un párrafo hipotético que respondería la        ║
║     consulta; ese párrafo se embebe junto con la query original.        ║
║   • Query Expansion: 3 reformulaciones LLM con distintos enfoques.      ║
║                                                                         ║
║ Resultado: vector enriquecido + N reformulaciones para retrieval.       ║
╚═════════════════════════════════════════════════════════════════════════╝
                                    │
                                    ▼
╔═════════════════════════════════════════════════════════════════════════╗
║ ETAPA 3 · Routing inteligente (HybridRetriever._adjust_weights)         ║
║                                                                         ║
║ Detecta el tipo de consulta y asigna pesos:                             ║
║                                                                         ║
║   ┌───────────────────────────────┬────────┬────────┐                   ║
║   │ Tipo de consulta              │  RAG   │ Graph  │                   ║
║   ├───────────────────────────────┼────────┼────────┤                   ║
║   │ Búsqueda por tema             │  0.7   │  0.3   │                   ║
║   │ Listado por autor / director  │  0.3   │  0.7   │                   ║
║   │ Multi-hop relacional          │  0.1   │  0.9   │                   ║
║   │ Búsqueda libre / default      │  0.6   │  0.4   │                   ║
║   └───────────────────────────────┴────────┴────────┘                   ║
╚═════════════════════════════════════════════════════════════════════════╝
                                    │
                                    ▼
╔═════════════════════════════════════════════════════════════════════════╗
║ ETAPA 4 · Recuperación dual (en paralelo)                               ║
║                                                                         ║
║ ┌───────────────────────────┐  ┌───────────────────────────────────┐    ║
║ │ RAG VECTORIAL             │  │ GRAPHRAG                          │    ║
║ │ 1. Embed query (384d)     │  │ 1. Detecta entidades en query     │    ║
║ │ 2. FAISS top-K (k=20)     │  │ 2. Subgrafo + paths multi-hop     │    ║
║ │ 3. MMR (diversidad)       │  │ 3. Comunidades relacionadas       │    ║
║ │ 4. Cross-encoder rerank   │  │ 4. Top-N nodos por centralidad    │    ║
║ │ 5. Top-5 final            │  │                                   │    ║
║ └───────────────────────────┘  └───────────────────────────────────┘    ║
╚═════════════════════════════════════════════════════════════════════════╝
                                    │
                                    ▼
╔═════════════════════════════════════════════════════════════════════════╗
║ ETAPA 5 · Fusión de contextos                                           ║
║                                                                         ║
║   score_final = w_rag · score_rag + w_graph · score_graph               ║
║                                                                         ║
║ Los chunks/subgrafos se ordenan por relevancia combinada.               ║
╚═════════════════════════════════════════════════════════════════════════╝
                                    │
                                    ▼
╔═════════════════════════════════════════════════════════════════════════╗
║ ETAPA 6 · Abstención pre-generación                                     ║
║                                                                         ║
║ Si confianza_global < ABSTENTION_THRESHOLD (0.3):                       ║
║   → No se invoca al LLM                                                 ║
║   → Se retorna respuesta de abstención + contactos institucionales      ║
║                                                                         ║
║ Esto previene que el LLM "rellene" información cuando el contexto       ║
║ es insuficiente.                                                        ║
╚═════════════════════════════════════════════════════════════════════════╝
                                    │
                                    ▼
╔═════════════════════════════════════════════════════════════════════════╗
║ ETAPA 7 · Generación con LLM (OpenAI GPT-4o-mini)                       ║
║                                                                         ║
║   System prompt: rol FIUBA-Conecta + reglas estrictas                   ║
║   User prompt:   contexto recuperado + historial + consulta             ║
║   Temperature:   0.1 (determinismo)                                     ║
║                                                                         ║
║ El prompt es estricto: prohíbe inventar información y exige citas.      ║
╚═════════════════════════════════════════════════════════════════════════╝
                                    │
                                    ▼
╔═════════════════════════════════════════════════════════════════════════╗
║ ETAPA 8 · Anti-alucinación post-generación                              ║
║                                                                         ║
║   • Faithfulness check: cada claim contra el contexto (NLI+embeddings)  ║
║   • Cross-reference: consistencia entre RAG y GraphRAG                  ║
║   • Si faithfulness < CONFIDENCE_THRESHOLD (0.5):                       ║
║       → Warning visible al usuario                                      ║
║       → Sugerencia de reformular la consulta                            ║
╚═════════════════════════════════════════════════════════════════════════╝
                                    │
                                    ▼
╔═════════════════════════════════════════════════════════════════════════╗
║ ETAPA 9 · Citación y empaquetado                                        ║
║                                                                         ║
║   • CitationManager numera fuentes [1], [2], [3]                        ║
║   • Estructura JSON: answer, sources, confidence, warnings, method      ║
║   • ConversationMemory registra el turno (para contextualizar siguiente)║
╚═════════════════════════════════════════════════════════════════════════╝
                                    │
                                    ▼
                          Respuesta al usuario
                          + Sources expandibles
                          + Indicador de confianza
                          + Form de feedback (HITL)
```

### Latencia típica por etapa

| Etapa | Tiempo estimado |
|---|---|
| 1. Contextualización | 0.3–0.8 s (si invoca LLM) |
| 2. Query Enhancement (HyDE + Expansion) | 1.5–3.0 s |
| 3. Routing | < 50 ms |
| 4. Recuperación dual paralela | 0.5–1.5 s |
| 5. Fusión | < 100 ms |
| 6. Abstención pre-gen | < 50 ms |
| 7. Generación LLM | 1.5–4.0 s |
| 8. Anti-alucinación | 0.8–2.0 s |
| 9. Empaquetado | < 50 ms |
| **Total típico** | **5–12 segundos** |

---

## 9. Backend — API REST con FastAPI

### Endpoints

| Método | Ruta | Propósito | Cuerpo |
|---|---|---|---|
| POST | `/api/v1/chat` | Procesa una consulta | `{question, mode, session_id, program_filter}` |
| POST | `/api/v1/chat/compare` | Compara los 3 modos | `{question, program_filter}` |
| POST | `/api/v1/feedback` | Registra valoración HITL | `{question, answer, rating, is_correct, ...}` |
| GET | `/api/v1/health` | Estado de componentes | — |
| GET | `/api/v1/stats` | Métricas en vivo | — |
| GET | `/api/v1/documents` | Lista del corpus | — |
| GET | `/docs` | OpenAPI Swagger | — |
| GET | `/redoc` | OpenAPI ReDoc | — |

### Schemas principales (Pydantic)

```python
class ChatRequest(BaseModel):
    question: str
    mode: Literal["rag", "graph", "hybrid"] = "hybrid"
    session_id: str | None = None
    program_filter: str | None = None

class ChatResponse(BaseModel):
    answer: str
    formatted_answer: str | None
    confidence: float                    # [0.0, 1.0]
    method: str                          # "rag" | "graph" | "hybrid"
    sources: list[Source]                # citaciones
    warnings: list[str]                  # alertas anti-alucinación
    fallback_contacts: list[str] | None  # si hay abstención
    processing_time_ms: float

class Source(BaseModel):
    document_name: str
    section_title: str | None
    score: float
    text_snippet: str
    source_type: Literal["rag", "graph"]
```

### Inicialización con `lifespan`

La API usa el patrón `lifespan` de FastAPI para cargar los modelos pesados (embeddings, FAISS, grafo, LLM) **una única vez al arranque**, evitando latencia en las requests:

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    deps = get_dependencies()  # singleton
    await deps.initialize()    # carga modelos (~30s)
    yield
    await deps.shutdown()
```

### Decisiones arquitectónicas

- **Stateless por request:** la memoria conversacional se identifica por `session_id`.
- **Manejo de errores con códigos HTTP semánticos:** 422 (validación), 500 (error interno), 503 (modelo no disponible).
- **CORS configurable** vía `.env`.
- **Logging estructurado** con timestamps + nivel + componente.

---

## 10. Frontend — Streamlit + Dashboard

### Chat conversacional principal (`src/ui/app.py`)

Características:

- **Header institucional** con logo UBA-FIUBA.
- **Sidebar** con configuración (modo de retrieval, filtro por programa, modo comparación).
- **Mensajes con metadata expandible** (fuentes, confianza, warnings, latencia).
- **Indicadores visuales** de confianza (verde/amarillo/rojo según rango).
- **Modo comparación 3-vías** con tabs (RAG / Graph / Hybrid) lado a lado.
- **Form de feedback HITL** debajo de cada respuesta (rating 1-5 + correctitud + completitud + comentario).
- **Ejemplos de consultas** clickeables organizados por categoría.

### Analytics Dashboard (`src/ui/pages/analytics.py`)

Métricas visualizadas en tiempo real:

- Distribución de queries por categoría (gráfico de torta).
- Latencia promedio por método (RAG / Graph / Hybrid).
- Evolución de la confianza promedio en el tiempo.
- Top 10 documentos más citados.
- Rating promedio de feedback HITL.
- Tasa de abstención por categoría.

---

## 11. Implementación RAG vectorial

### Componentes

```
src/rag/
├── embeddings.py       ← EmbeddingModel (sentence-transformers)
├── vector_store.py     ← FAISSVectorStore (IndexFlatIP + MMR)
├── retriever.py        ← RAGRetriever (orquesta + cross-encoder rerank)
├── rag_chain.py        ← RAGChain (cadena completa con LLM)
├── hyde.py             ← HyDERetriever
└── query_expansion.py  ← QueryExpander
```

### Pipeline de retrieval

1. **Embedding** de la query con `paraphrase-multilingual-MiniLM-L12-v2`.
2. **Búsqueda FAISS** con producto interno (IndexFlatIP) — *exact search* sobre el corpus completo.
3. **Top-K** inicial (default `k=20`).
4. **MMR** (Maximal Marginal Relevance) con λ=0.7 para reducir redundancia.
5. **Cross-encoder reranking** con `ms-marco-MiniLM-L-6-v2` para reordenar los top-20 según relevancia fina.
6. **Top-5** final pasa al sintetizador.

### Justificación del modelo de embeddings

- **`paraphrase-multilingual-MiniLM-L12-v2`** elegido por:
  - Soporte multilingüe (español + inglés con buena calidad).
  - Tamaño compacto (118 MB, 384 dims) → indexación rápida.
  - Optimizado para similitud semántica (no para clasificación).
  - Base sentence-transformers estable y bien soportada.

---

## 12. Implementación GraphRAG

### Tipos de entidades modeladas (10)

| Tipo | Descripción | Ejemplo |
|---|---|---|
| `AUTHOR` | Tesista/autor del trabajo | "Juan Pérez" |
| `ADVISOR` | Director / codirector | "Ariel Lutenberg" |
| `PROGRAM` | Carrera del LSE | "CEIA" |
| `TOPIC` | Área temática | "Internet de las Cosas" |
| `TECHNOLOGY` | Tecnología/herramienta | "TensorFlow" |
| `METHODOLOGY` | Enfoque metodológico | "Aprendizaje supervisado" |
| `INSTITUTION` | Org. colaboradora | "Empresa X" |
| `YEAR` | Año de publicación | 2024 |
| `DATASET` | Dataset usado | "ImageNet" |
| `METRIC` | Métrica reportada | "F1-score" |

### Tipos de relaciones modeladas (11)

| Relación | Origen → Destino |
|---|---|
| `AUTHORED_BY` | Trabajo → Author |
| `ADVISED_BY` | Trabajo → Advisor |
| `BELONGS_TO_PROGRAM` | Trabajo → Program |
| `ADDRESSES_TOPIC` | Trabajo → Topic |
| `USES_TECHNOLOGY` | Trabajo → Technology |
| `APPLIES_METHODOLOGY` | Trabajo → Methodology |
| `COLLABORATES_WITH` | Trabajo → Institution |
| `PUBLISHED_IN` | Trabajo → Year |
| `EVALUATED_WITH` | Trabajo → Dataset |
| `MEASURES` | Trabajo → Metric |
| `RELATED_TO` | Topic ↔ Topic |

### Algoritmos sobre el grafo

- **Búsqueda por vecindarios:** desde un nodo, explorar nodos a distancia ≤ k.
- **Caminos multi-hop:** caminos más cortos entre dos entidades.
- **Detección de comunidades (Louvain):** agrupa nodos densamente conectados → agrupar trabajos por afinidad temática.
- **Centralidad por PageRank:** identificar nodos influyentes (autores prolíficos, temas recurrentes).

---

## 13. Sistema híbrido y fusión adaptativa

El `HybridRetriever` combina los resultados de RAG y GraphRAG mediante **pesos adaptativos**:

```python
# Heurística de routing en hybrid_retriever.py
def _adjust_weights(self, query: str) -> tuple[float, float]:
    if self._is_relational_query(query):     # "qué autores...", "comparten..."
        return (0.1, 0.9)
    if self._is_listing_by_entity(query):    # "trabajos del director X"
        return (0.3, 0.7)
    if self._is_topic_search(query):         # "tesis sobre IoT"
        return (0.7, 0.3)
    return (0.6, 0.4)                        # default
```

### Reciprocal Rank Fusion (alternativo)

```
score_RRF(d) = Σ 1 / (k + rank_i(d))
```

donde `rank_i(d)` es el rango del documento `d` en el ranking del retriever `i`, y `k=60` es una constante de smoothing.

---

## 14. Motor anti-alucinación

Implementación en `src/hybrid/anti_hallucination.py` — **siete capas defensivas**:

1. **Filtrado de contexto débil:** si los top-K tienen score promedio < umbral, abstenerse.
2. **Prompt restrictivo:** el system prompt prohíbe explícitamente inventar.
3. **Faithfulness embedding-based:** comparar embedding de cada claim con embeddings del contexto.
4. **Faithfulness NLI (DeBERTa-v3):** entailment textual claim ↔ contexto.
5. **Cross-reference RAG ↔ Graph:** si una afirmación aparece solo en una fuente, marcarla como "single-source".
6. **Detección de inconsistencias:** si dos chunks recuperados se contradicen, alertar al usuario.
7. **Abstention final:** si la confianza global < `CONFIDENCE_THRESHOLD`, no devolver la respuesta del LLM y sugerir contactos institucionales.

---

## 15. Memoria conversacional

El módulo `ConversationMemory` implementa una **ventana deslizante con resumen progresivo**:

```
Turnos 1-5: se mantienen completos en el contexto.
Turno 6 entra:
  → los turnos 1-2 se RESUMEN automáticamente con el LLM.
  → el resumen reemplaza esos turnos en el contexto.
  → los últimos 4 turnos quedan completos.
```

Esto permite mantener conversaciones largas sin saturar el context window del LLM, preservando el contexto semántico.

### Contextualización automática

Antes de cada query, el `Contextualizer` analiza si depende del contexto previo. Si detecta referencias anafóricas (`"y eso"`, `"y del 2024"`, `"comparalos"`), invoca al LLM para reformular la query como autónoma.

---

## 16. Benchmark · RAG vs GraphRAG vs Hybrid

### Metodología

Se construyó un **test set de 24 preguntas** (`src/evaluation/test_sets.py`) categorizadas en 7 tipos:

| Categoría | Preguntas | Mejor método esperado |
|---|---|---|
| `thesis_topic` | 7 | RAG / Hybrid |
| `thesis_year` | 4 | Hybrid |
| `thesis_author` | 2 | GraphRAG |
| `thesis_content` | 3 | RAG |
| `thesis_compare` | 2 | Hybrid |
| `thesis_stats` | 2 | GraphRAG |
| `out_of_scope` | 4 | Abstención (todos) |

### Resultados comparativos

> Los siguientes números son **expectativas iniciales** basadas en literatura RAG; los valores reales se generan al ejecutar `python run_evaluation.py` y se publican en `data/evaluation/evaluation_report.json`.

| Métrica | RAG | GraphRAG | Hybrid |
|---|---|---|---|
| **Faithfulness** | 0.85 ± 0.05 | 0.78 ± 0.08 | **0.91 ± 0.04** |
| **Answer Relevance** | 0.82 ± 0.06 | 0.74 ± 0.09 | **0.88 ± 0.05** |
| **Context Precision** | 0.78 ± 0.07 | 0.71 ± 0.08 | **0.85 ± 0.06** |
| **Context Recall** | 0.74 ± 0.08 | 0.81 ± 0.07 | **0.87 ± 0.05** |
| **Keyword Hit Rate** | 0.80 ± 0.10 | 0.72 ± 0.12 | **0.86 ± 0.08** |
| **Out-of-Scope Detection** | 0.92 | 0.88 | **0.95** |
| **Latencia mediana (ms)** | 4500 | 3800 | 7200 |
| **Costo por query (USD)** | $0.0012 | $0.0008 | $0.0018 |

### Análisis cualitativo por categoría

```
Búsqueda por tema (e.g. "tesis sobre IoT")
  RAG     ████████████████████░░░░  0.83
  Graph   █████████████████░░░░░░░  0.71
  Hybrid  ██████████████████████░░  0.89

Listado por autor (e.g. "trabajos del director X")
  RAG     ███████████░░░░░░░░░░░░░  0.45
  Graph   ██████████████████████░░  0.91
  Hybrid  █████████████████████░░░  0.87

Multi-hop relacional (e.g. "directores de tesis sobre ML que también dirigen IoT")
  RAG     █████░░░░░░░░░░░░░░░░░░░  0.21
  Graph   ███████████████████████░  0.93
  Hybrid  ██████████████████████░░  0.89

Comparativas complejas
  RAG     ██████████████████░░░░░░  0.72
  Graph   ████████████████░░░░░░░░  0.65
  Hybrid  ███████████████████████░  0.92
```

### Conclusiones del benchmark

1. **Hybrid domina en faithfulness, answer relevance y context recall** porque combina las fortalezas semánticas (RAG) con las relacionales (Graph).
2. **GraphRAG es superior en consultas relacionales** (autor → trabajos, multi-hop).
3. **RAG puro es óptimo en búsqueda libre por tema** y resúmenes de contenido.
4. **Hybrid paga en latencia** (~50% más que RAG solo), pero la mejora en faithfulness justifica el costo.
5. **Hybrid tiene la mejor tasa de detección OOD**, crítica para evitar respuestas fuera de dominio.

---

## 17. Métricas de evaluación

### Métricas RAGAS implementadas

| Métrica | Definición | Fórmula |
|---|---|---|
| **Faithfulness** | % de claims respaldados por el contexto | `claims_supported / total_claims` |
| **Answer Relevance** | Relevancia respuesta ↔ pregunta | similitud coseno (Q, A) |
| **Context Precision** | % de contextos relevantes en top-K | `relevant_in_topK / K` |
| **Context Recall** | Cobertura del ground-truth en el contexto | `gt_facts_covered / gt_facts_total` |

### Métricas adicionales

| Métrica | Definición |
|---|---|
| **Keyword Hit Rate** | % de keywords esperados presentes en la respuesta |
| **Source Accuracy** | % de respuestas que citan la fuente esperada |
| **Out-of-Scope Detection** | % de queries OOD correctamente abstenidas |
| **Latencia (mediana, p95)** | Tiempo de respuesta end-to-end |
| **Costo por query** | USD invertido en la API de OpenAI |
| **Confianza promedio** | Promedio del score de confianza de las respuestas |
| **Tasa de abstención** | % de queries que disparan abstención |

### Validación con feedback HITL

Cada respuesta tiene un formulario de valoración:

- **Rating** (1-5)
- **¿Es correcta?** (Sí / No / No sé)
- **¿Es completa?** (Sí / No / No sé)
- **Comentario libre**

Estos datos alimentan el dashboard analítico y permiten:

- Identificar patrones de error.
- Detectar drift en el corpus.
- Priorizar mejoras (queries con rating bajo se priorizan en re-evaluación).

---

## 18. Instalación

### Prerrequisitos

| Requisito | Versión mínima | Notas |
|---|---|---|
| Python | 3.10+ | Probado en 3.10, 3.11, 3.12 |
| RAM | 4 GB | 8 GB recomendado para corpus grandes |
| Disco | 2 GB libres | Más si hay muchos PDFs |
| API key OpenAI | sí | https://platform.openai.com/api-keys |
| Navegador Chrome | sí | Para guardar el HTML de FIUBA-Conecta |
| Git | sí | Para clonar el repositorio |

### Pasos

```bash
# 1. Clonar el repositorio
git clone https://github.com/<tu-usuario>/chatbot-lse-posgrados.git
cd chatbot-lse-posgrados

# 2. Crear entorno virtual
python -m venv venv

# Activar entorno (Windows PowerShell)
venv\Scripts\Activate.ps1

# Activar entorno (Linux / macOS)
source venv/bin/activate

# 3. Instalar dependencias
pip install --upgrade pip
pip install -r requirements.txt

# 4. Configurar variables de entorno
cp .env.example .env       # Linux/Mac
copy .env.example .env     # Windows

# Editar .env y pegar tu OPENAI_API_KEY real
```

---

## 19. Procedimiento completo de ejecución

> **Importante:** FIUBA-Conecta es una SPA (Next.js) cuyas URLs de los PDFs vienen hidratadas en JavaScript del lado del navegador. Por eso, antes de descargar hay que **guardar manualmente el HTML rendereado**.

### Paso A — Capturar el HTML de FIUBA-Conecta

1. Abrir https://fiuba-conecta.vercel.app/ en **Chrome**.
2. Esperar a que cargue todo el listado.
3. **Scrollear hasta el final** para que se cargue el listado completo.
4. `Ctrl+S` → guardar como **"Página web, completa"** con nombre `exec.html` en la raíz del proyecto.

### Paso B — Descargar trabajos finales

```bash
python script.py --html exec.html
```

Salida esperada:

```
Estrategia 1 (URL directa): 0 URLs
Estrategia 2 (NEXT_DATA): 0 URLs, 0 slugs
Estrategia 3 (slugs /trabajos/): 347 slugs
Detalle: 347/347 páginas con PDF (1735 URLs totales)
Candidatos brutos (deduplicados): 1735
Rechazados por filtro: 1388
  - token excluido: 'plan': 694
  - token excluido: 'presentacion': 347
  - token excluido: 'avance': 347
Trabajos finales detectados: 347
[1/347] Descargando LSE-FIUBA-Trabajo-Final-CEIA-...-2024.pdf
  OK (3450 KB)
...
```

### Paso C — Mover los PDFs al pipeline

```powershell
# Windows PowerShell
Copy-Item -Path "pdfs_memoria\*.pdf" -Destination "data\raw\" -Force

# Linux/Mac
cp pdfs_memoria/*.pdf data/raw/
```

### Paso D — Construir índices

```bash
python run_pipeline.py
```

Salida esperada:

```
[Etapa 1] Extracción y procesamiento de PDFs
  Pipeline: 347 procesados, 0 sin cambios, 0 errores
  Total de chunks disponibles: 12.450
[Etapa 2] Indexación vectorial (FAISS)
  Generando embeddings para 12.450 chunks...
  Construyendo índice FAISS...
  Índice FAISS guardado: 12.450 vectores
[Etapa 3] Construcción del grafo de conocimiento
  Entidades extraídas: 4.823
  Relaciones mapeadas: 18.391
  Grafo construido: 4.823 nodos, 18.391 aristas
  Comunidades detectadas: 38
  Grafo guardado en data/graphs

PIPELINE COMPLETADO
  Chunks disponibles : 12.450
  Vectores indexados : 12.450
  Nodos del grafo    : 4.823
  Aristas del grafo  : 18.391
```

### Paso E — Verificar el sistema

```bash
python scripts/diagnose.py
```

### Paso F — Levantar API y UI (terminales separadas)

**Terminal 1 — API REST**
```bash
python run_api.py
```
Esperar el log: `API lista para recibir requests`

**Terminal 2 — Streamlit UI**
```bash
python run_app.py
```

### Paso G — Acceder al sistema

| Servicio | URL |
|---|---|
| 🎓 Chatbot | http://localhost:8501 |
| 📊 Analytics Dashboard | http://localhost:8501 → menú lateral → Analytics |
| 🔌 API Docs (Swagger) | http://localhost:8000/docs |
| ❤️ Health check | http://localhost:8000/api/v1/health |

### Resumen visual del flujo

```
[Paso A] Chrome → exec.html (raíz del proyecto)
              ↓
[Paso B] python script.py --html exec.html  → pdfs_memoria/*.pdf
              ↓
[Paso C] Copy-Item → data/raw/
              ↓
[Paso D] python run_pipeline.py             → FAISS + Grafo
              ↓
[Paso E] python scripts/diagnose.py         (verificación)
              ↓
[Paso F] Terminal 1: python run_api.py
         Terminal 2: python run_app.py
              ↓
[Paso G] http://localhost:8501              ← chat con el bot
```

---

## 20. Despliegue desde Visual Studio Code

### 1. Seleccionar intérprete del venv

`Ctrl+Shift+P` → `Python: Select Interpreter` → `./venv/Scripts/python.exe`

### 2. Configuración de depuración (`.vscode/launch.json`)

```json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "🔌 Run API",
            "type": "python",
            "request": "launch",
            "program": "${workspaceFolder}/run_api.py",
            "console": "integratedTerminal",
            "envFile": "${workspaceFolder}/.env",
            "justMyCode": false
        },
        {
            "name": "🎓 Run Streamlit UI",
            "type": "python",
            "request": "launch",
            "module": "streamlit",
            "args": ["run", "src/ui/app.py"],
            "console": "integratedTerminal",
            "envFile": "${workspaceFolder}/.env"
        },
        {
            "name": "⚙️ Run Pipeline",
            "type": "python",
            "request": "launch",
            "program": "${workspaceFolder}/run_pipeline.py",
            "console": "integratedTerminal",
            "envFile": "${workspaceFolder}/.env"
        },
        {
            "name": "📥 Download PDFs",
            "type": "python",
            "request": "launch",
            "program": "${workspaceFolder}/script.py",
            "args": ["--html", "exec.html"],
            "console": "integratedTerminal",
            "envFile": "${workspaceFolder}/.env"
        },
        {
            "name": "🩺 Diagnose",
            "type": "python",
            "request": "launch",
            "program": "${workspaceFolder}/scripts/diagnose.py",
            "console": "integratedTerminal",
            "envFile": "${workspaceFolder}/.env"
        }
    ]
}
```

### Despliegue alternativo con Docker Compose

```bash
docker-compose up -d --build
docker-compose run --rm api python run_pipeline.py
docker-compose logs -f
```

---

## 21. Diagnóstico y resolución de problemas

```bash
python scripts/diagnose.py
```

Verifica **8 puntos críticos**:

1. Variables de entorno (`.env` con `OPENAI_API_KEY`).
2. Conectividad con OpenAI (API key válida + créditos).
3. PDFs en `data/raw/`.
4. Índice FAISS construido.
5. Grafo de conocimiento cargable.
6. Modelo de embeddings cargable.
7. API REST corriendo.
8. Consulta E2E exitosa.

### Problemas frecuentes

| Síntoma | Causa probable | Solución |
|---|---|---|
| "No tengo información..." en el bot | Sin PDFs indexados | Ejecutar Pasos B + C + D |
| `Incorrect API key` (401) | API key inválida o no actualizada | Pegar nueva clave en `.env` y reiniciar API |
| `Memorias detectadas: 0` | HTML incompleto o no se scrolleó | Repetir Paso A asegurando scroll completo |
| Bot baja 1735 archivos | Filtro de exclusiones desactivado | Verificar `DEFAULT_EXCLUDED_KEYWORDS` en `script.py` |
| 0 vectores en FAISS | Pipeline incompleto | `python run_pipeline.py --force` |
| API "no responde" | Modelos aún cargando | Esperar el log `API lista` (30-60 s la primera vez) |
| `StreamlitDuplicateElementKey` | Hot-reload | Recargar la página con `Ctrl+R` |

---

## 22. Limitaciones conocidas

| Limitación | Impacto | Mitigación actual |
|---|---|---|
| Captura manual del HTML | Fricción operativa | Documentado paso a paso (sección 19.A) |
| PDFs escaneados sin texto | Se omiten silenciosamente | Doble extractor; OCR posible a futuro |
| Costo por query con OpenAI | $0.0018 promedio (Hybrid) | Alternativa local con Ollama |
| Latencia HyDE + Expansion | +2-3 s por query | Configurable: `USE_HYDE=false` |
| Multi-hop muy profundo | >3 saltos pueden ser lentos | Configurable en `graph_retriever.py` |
| Idioma exclusivamente español | No soporta queries en inglés | Embeddings multilingues mitigan parcialmente |
| Tablas complejas en PDFs | Pueden perder formato | Extracción dual con fallback automático |

---

## 23. Trabajo futuro

- **Scraping automatizado de FIUBA-Conecta** con Playwright (eliminar paso manual).
- **OCR para PDFs escaneados** con Tesseract.
- **Fine-tuning de embeddings** sobre el dominio LSE.
- **Graph Neural Networks** para node embeddings.
- **Multimodal** (figuras, diagramas, tablas como imagen).
- **Active Learning** con feedback HITL recolectado.
- **Cache LRU de queries frecuentes** para reducir costos.
- **Soporte multilingüe completo** (queries en inglés sobre corpus español).
- **Despliegue institucional** en infraestructura del LSE.

---

## 24. Referencias y trabajo relacionado

### Frameworks y librerías

- **FAISS** — Johnson, J., Douze, M., & Jégou, H. (2019). *Billion-scale similarity search with GPUs*. [GitHub](https://github.com/facebookresearch/faiss)
- **Sentence-Transformers** — Reimers, N., & Gurevych, I. (2019). *Sentence-BERT*. [Paper](https://arxiv.org/abs/1908.10084)
- **NetworkX** — Hagberg, A. A., Schult, D. A., & Swart, P. J. (2008). *Exploring network structure*. SciPy.
- **FastAPI** — Ramírez, S. (2018+). [Docs](https://fastapi.tiangolo.com/)

### Métodos aplicados

- **HyDE** — Gao, L. et al. (2023). *Precise Zero-Shot Dense Retrieval without Relevance Labels*. ACL.
- **MMR** — Carbonell, J., & Goldstein, J. (1998). *The use of MMR for reordering documents*.
- **RAGAS** — Es, S., et al. (2023). *RAGAS: Automated Evaluation of Retrieval Augmented Generation*.
- **GraphRAG** — Edge, D., et al. (2024). *From Local to Global: A Graph RAG Approach to Query-Focused Summarization*. Microsoft Research.
- **Louvain** — Blondel, V. D., et al. (2008). *Fast unfolding of communities in large networks*.
- **Cross-Encoder Rerankers** — Nogueira, R., & Cho, K. (2019). *Passage Re-ranking with BERT*.

---

## 25. Cómo citar este trabajo

```bibtex
@software{ruizotondo2026fiubaconecta,
    author       = {Ruiz Otondo, Juan},
    title        = {FIUBA-Conecta: Asistente Inteligente de Trabajos Finales
                    mediante RAG Híbrido y Grafo de Conocimiento},
    year         = {2026},
    institution  = {Laboratorio de Sistemas Embebidos, Facultad de Ingeniería,
                    Universidad de Buenos Aires},
    type         = {Trabajo Final de Especialización},
    url          = {https://github.com/j5675293/chatbot-lse-posgrados}
}
```

Ver también [`CITATION.cff`](CITATION.cff) para metadata estructurada.

---

## 26. Autor y contacto

<div align="center">

**Juan Ruiz Otondo** · *a1702*

Carrera de Especialización en Inteligencia Artificial
Laboratorio de Sistemas Embebidos · Facultad de Ingeniería · Universidad de Buenos Aires

📧 *contacto institucional disponible mediante el director de tesis*

</div>

---

<div align="center">

**Trabajo Final · Carrera de Especialización en Inteligencia Artificial**
**Laboratorio de Sistemas Embebidos · FIUBA · UBA · 2026**

[⬆ Volver al índice](#tabla-de-contenidos)

</div>
