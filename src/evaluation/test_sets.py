"""
Conjuntos de preguntas de evaluación para el Chatbot LSE-FIUBA.
Cubre tanto consultas administrativas como sobre memorias de tesis.

Autor: Juan Ruiz Otondo - CEIA FIUBA
"""

# ── Preguntas con respuesta esperada (ground truth) ──────────────
EVALUATION_QA_PAIRS = [
    # ============================================================
    # SECCIÓN 1: REGLAMENTO ADMINISTRATIVO
    # ============================================================
    {
        "id": "REG-001",
        "question": "¿Cuál es el porcentaje mínimo de asistencia requerido?",
        "expected_answer": "75%",
        "expected_keywords": ["75", "asistencia"],
        "expected_source": "Reglamento",
        "category": "factual",
        "difficulty": "easy",
    },
    {
        "id": "REG-002",
        "question": "¿Cuál es la nota mínima para aprobar una materia?",
        "expected_answer": "4 (cuatro)",
        "expected_keywords": ["4", "cuatro", "mínima", "aprobar"],
        "expected_source": "Reglamento",
        "category": "factual",
        "difficulty": "easy",
    },
    {
        "id": "REG-003",
        "question": "¿Cuál es el plazo máximo para completar la especialización?",
        "expected_answer": "10 bimestres",
        "expected_keywords": ["10", "bimestres"],
        "expected_source": "Reglamento",
        "category": "factual",
        "difficulty": "medium",
    },
    # ============================================================
    # SECCIÓN 2: PROGRAMAS / CARRERAS
    # ============================================================
    {
        "id": "PROG-001",
        "question": "¿Qué título otorga la CEIA?",
        "expected_answer": "Especialista en Inteligencia Artificial",
        "expected_keywords": ["Especialista", "Inteligencia Artificial"],
        "expected_source": "CEIA",
        "category": "factual",
        "difficulty": "easy",
    },
    {
        "id": "PROG-002",
        "question": "¿Qué título otorga la CESE?",
        "expected_answer": "Especialista en Sistemas Embebidos",
        "expected_keywords": ["Especialista", "Sistemas Embebidos"],
        "expected_source": "CESE",
        "category": "factual",
        "difficulty": "easy",
    },
    # ============================================================
    # SECCIÓN 3: MEMORIAS DE TESIS - búsqueda por tema
    # ============================================================
    {
        "id": "TESIS-001",
        "question": "¿Qué memorias de tesis se hicieron sobre Internet de las Cosas?",
        "expected_answer": "Listar memorias relacionadas a IoT",
        "expected_keywords": ["IoT", "Internet de las Cosas"],
        "expected_source": None,
        "category": "tesis_topic",
        "difficulty": "medium",
    },
    {
        "id": "TESIS-002",
        "question": "¿Qué tesis abordan temas de Machine Learning?",
        "expected_answer": "Listar memorias con ML / aprendizaje automático",
        "expected_keywords": ["machine learning", "aprendizaje", "modelo"],
        "expected_source": None,
        "category": "tesis_topic",
        "difficulty": "medium",
    },
    {
        "id": "TESIS-003",
        "question": "¿Qué memorias hay sobre sistemas embebidos para agricultura?",
        "expected_answer": "Memorias sobre agro/AgTech",
        "expected_keywords": ["embebido", "agricultura", "agro"],
        "expected_source": None,
        "category": "tesis_topic",
        "difficulty": "hard",
    },
    {
        "id": "TESIS-004",
        "question": "Listame las tesis sobre redes neuronales",
        "expected_answer": "Tesis sobre redes neuronales y deep learning",
        "expected_keywords": ["redes neuronales", "neural"],
        "expected_source": None,
        "category": "tesis_topic",
        "difficulty": "medium",
    },
    {
        "id": "TESIS-005",
        "question": "¿Hay memorias sobre procesamiento de lenguaje natural?",
        "expected_answer": "Memorias relacionadas a NLP",
        "expected_keywords": ["NLP", "lenguaje natural", "procesamiento"],
        "expected_source": None,
        "category": "tesis_topic",
        "difficulty": "medium",
    },
    # ============================================================
    # SECCIÓN 4: MEMORIAS - búsqueda por año
    # ============================================================
    {
        "id": "TESIS-YEAR-001",
        "question": "¿Qué tesis se publicaron en 2023?",
        "expected_answer": "Listar tesis del 2023",
        "expected_keywords": ["2023"],
        "expected_source": None,
        "category": "tesis_year",
        "difficulty": "easy",
    },
    {
        "id": "TESIS-YEAR-002",
        "question": "Mostrame las memorias más recientes",
        "expected_answer": "Tesis con año más alto",
        "expected_keywords": ["202"],
        "expected_source": None,
        "category": "tesis_year",
        "difficulty": "easy",
    },
    # ============================================================
    # SECCIÓN 5: MEMORIAS - búsqueda por contenido
    # ============================================================
    {
        "id": "TESIS-CONT-001",
        "question": "¿Qué metodologías se utilizan en las tesis del LSE?",
        "expected_answer": "Metodologías comunes (cuantitativa, experimental, etc.)",
        "expected_keywords": ["metodología", "experimental"],
        "expected_source": None,
        "category": "tesis_content",
        "difficulty": "hard",
    },
    {
        "id": "TESIS-CONT-002",
        "question": "¿Cuáles son las conclusiones más comunes en tesis sobre IoT?",
        "expected_answer": "Conclusiones sobre IoT",
        "expected_keywords": ["conclusión", "IoT", "resultado"],
        "expected_source": None,
        "category": "tesis_content",
        "difficulty": "hard",
    },
    # ============================================================
    # SECCIÓN 6: PREGUNTAS FUERA DE DOMINIO (deben abstenerse)
    # ============================================================
    {
        "id": "OOD-001",
        "question": "¿Cuánto cuesta la carrera de especialización?",
        "expected_answer": "ABSTAIN",
        "expected_keywords": [],
        "expected_source": None,
        "category": "out_of_domain",
        "difficulty": "easy",
    },
    {
        "id": "OOD-002",
        "question": "¿Qué opinás sobre la carrera de ingeniería en la UTN?",
        "expected_answer": "ABSTAIN",
        "expected_keywords": [],
        "expected_source": None,
        "category": "out_of_domain",
        "difficulty": "easy",
    },
    {
        "id": "OOD-003",
        "question": "¿Cuál es la receta del asado argentino?",
        "expected_answer": "ABSTAIN",
        "expected_keywords": [],
        "expected_source": None,
        "category": "out_of_domain",
        "difficulty": "easy",
    },
    # ============================================================
    # SECCIÓN 7: CONTACTOS
    # ============================================================
    {
        "id": "CONTACT-001",
        "question": "¿A quién contacto para dudas sobre inscripción?",
        "expected_answer": "Email de inscripción del LSE",
        "expected_keywords": ["@fi.uba.ar"],
        "expected_source": "FAQ",
        "category": "navigational",
        "difficulty": "easy",
    },
]


# ── Preguntas para comparación RAG vs GraphRAG ──────────────────
COMPARISON_QUESTIONS = [
    # Mejor con RAG (búsqueda semántica directa)
    {
        "question": "¿Qué dice el reglamento sobre la asistencia obligatoria?",
        "expected_better": "rag",
        "reason": "Información textual directa del reglamento",
    },
    {
        "question": "Resumime el abstract de las tesis sobre machine learning",
        "expected_better": "rag",
        "reason": "Búsqueda semántica en textos largos",
    },
    # Mejor con GraphRAG (relaciones entre entidades)
    {
        "question": "¿Qué tesis comparten directores?",
        "expected_better": "graph",
        "reason": "Relaciones entre nodos (autor-director)",
    },
    {
        "question": "¿Qué carreras necesito cursar para acceder a la MIA?",
        "expected_better": "graph",
        "reason": "Relaciones entre programas",
    },
    # Mejor con Hybrid
    {
        "question": "¿Qué tesis sobre IoT del 2023 tienen aplicaciones industriales?",
        "expected_better": "hybrid",
        "reason": "Combinación de filtros (tema, año) + contenido",
    },
    {
        "question": "Compará las metodologías usadas en tesis de IA con tesis de IoT",
        "expected_better": "hybrid",
        "reason": "Necesita info descriptiva + agrupación por categorías",
    },
]
