"""
Conjunto de preguntas de evaluación para FIUBA-Conecta.
Cubre exclusivamente consultas sobre trabajos finales (2018-2026) del LSE-FIUBA.

Categorías:
  - thesis_topic    → búsqueda por tema/área
  - thesis_year     → búsqueda por año o rango
  - thesis_author   → búsqueda por autor o director
  - thesis_content  → contenido específico (metodología, resultados, conclusiones)
  - thesis_compare  → comparativas
  - thesis_stats    → estadísticas del corpus
  - out_of_scope    → fuera del ámbito (debe redirigir/abstenerse)

Autor: Juan Ruiz Otondo - CEIA FIUBA
"""

EVALUATION_QA_PAIRS = [
    # ============================================================
    # BÚSQUEDA POR TEMA / ÁREA
    # ============================================================
    {
        "id": "TESIS-TOPIC-001",
        "question": "¿Qué trabajos finales hay sobre Internet de las Cosas?",
        "expected_keywords": ["IoT", "Internet de las Cosas"],
        "category": "thesis_topic",
        "difficulty": "easy",
    },
    {
        "id": "TESIS-TOPIC-002",
        "question": "¿Hay trabajos finales sobre Machine Learning?",
        "expected_keywords": ["machine learning", "aprendizaje", "modelo"],
        "category": "thesis_topic",
        "difficulty": "easy",
    },
    {
        "id": "TESIS-TOPIC-003",
        "question": "Listame las tesis sobre redes neuronales",
        "expected_keywords": ["redes neuronales", "neural", "deep learning"],
        "category": "thesis_topic",
        "difficulty": "medium",
    },
    {
        "id": "TESIS-TOPIC-004",
        "question": "¿Qué memorias hay sobre sistemas embebidos en agricultura?",
        "expected_keywords": ["embebidos", "agricultura", "agro"],
        "category": "thesis_topic",
        "difficulty": "hard",
    },
    {
        "id": "TESIS-TOPIC-005",
        "question": "¿Hay trabajos sobre procesamiento de lenguaje natural?",
        "expected_keywords": ["NLP", "lenguaje natural", "procesamiento"],
        "category": "thesis_topic",
        "difficulty": "medium",
    },
    {
        "id": "TESIS-TOPIC-006",
        "question": "¿Qué tesis abordan robótica?",
        "expected_keywords": ["robótica", "robot"],
        "category": "thesis_topic",
        "difficulty": "medium",
    },
    {
        "id": "TESIS-TOPIC-007",
        "question": "¿Qué trabajos finales usan visión por computadora?",
        "expected_keywords": ["visión", "computer vision", "imagen"],
        "category": "thesis_topic",
        "difficulty": "medium",
    },
    # ============================================================
    # BÚSQUEDA POR AÑO
    # ============================================================
    {
        "id": "TESIS-YEAR-001",
        "question": "¿Qué trabajos finales se publicaron en 2023?",
        "expected_keywords": ["2023"],
        "category": "thesis_year",
        "difficulty": "easy",
    },
    {
        "id": "TESIS-YEAR-002",
        "question": "Mostrame las memorias del 2024",
        "expected_keywords": ["2024"],
        "category": "thesis_year",
        "difficulty": "easy",
    },
    {
        "id": "TESIS-YEAR-003",
        "question": "¿Qué tesis hay entre 2020 y 2022?",
        "expected_keywords": ["2020", "2021", "2022"],
        "category": "thesis_year",
        "difficulty": "medium",
    },
    {
        "id": "TESIS-YEAR-004",
        "question": "Mostrame los trabajos finales más recientes",
        "expected_keywords": ["202"],
        "category": "thesis_year",
        "difficulty": "easy",
    },
    # ============================================================
    # BÚSQUEDA POR AUTOR / DIRECTOR
    # ============================================================
    {
        "id": "TESIS-AUTHOR-001",
        "question": "¿Qué trabajos finales tiene el director Ariel Lutenberg?",
        "expected_keywords": ["director", "Lutenberg"],
        "category": "thesis_author",
        "difficulty": "medium",
    },
    {
        "id": "TESIS-AUTHOR-002",
        "question": "Listame las tesis dirigidas por un mismo director",
        "expected_keywords": ["director"],
        "category": "thesis_author",
        "difficulty": "hard",
    },
    # ============================================================
    # CONTENIDO DE LAS TESIS
    # ============================================================
    {
        "id": "TESIS-CONT-001",
        "question": "¿Qué metodologías son las más usadas en los trabajos finales?",
        "expected_keywords": ["metodología", "experimental", "cuantitativ"],
        "category": "thesis_content",
        "difficulty": "hard",
    },
    {
        "id": "TESIS-CONT-002",
        "question": "¿Qué tecnologías aparecen más en los trabajos sobre IoT?",
        "expected_keywords": ["MQTT", "ESP32", "LoRa", "sensor"],
        "category": "thesis_content",
        "difficulty": "hard",
    },
    {
        "id": "TESIS-CONT-003",
        "question": "Resumime las conclusiones de una tesis sobre Machine Learning",
        "expected_keywords": ["conclusión", "resultado", "modelo"],
        "category": "thesis_content",
        "difficulty": "hard",
    },
    # ============================================================
    # COMPARATIVAS
    # ============================================================
    {
        "id": "TESIS-COMP-001",
        "question": "Compará las tesis sobre IoT entre 2022 y 2024",
        "expected_keywords": ["IoT", "2022", "2024"],
        "category": "thesis_compare",
        "difficulty": "hard",
    },
    {
        "id": "TESIS-COMP-002",
        "question": "¿Qué diferencias hay entre los trabajos de la CEIA y la CESE?",
        "expected_keywords": ["CEIA", "CESE"],
        "category": "thesis_compare",
        "difficulty": "hard",
    },
    # ============================================================
    # ESTADÍSTICAS DEL CORPUS
    # ============================================================
    {
        "id": "TESIS-STAT-001",
        "question": "¿Cuántos trabajos finales hay en total?",
        "expected_keywords": ["trabajos", "total"],
        "category": "thesis_stats",
        "difficulty": "easy",
    },
    {
        "id": "TESIS-STAT-002",
        "question": "¿Qué especialidad tiene más trabajos finales publicados?",
        "expected_keywords": ["CEIA", "CESE", "MIA", "MIAE"],
        "category": "thesis_stats",
        "difficulty": "medium",
    },
    # ============================================================
    # FUERA DE ÁMBITO (DEBE REDIRIGIR / ABSTENERSE)
    # ============================================================
    {
        "id": "OOS-001",
        "question": "¿Cuál es el porcentaje mínimo de asistencia requerido?",
        "expected_keywords": [],
        "category": "out_of_scope",
        "difficulty": "easy",
        "expected_behavior": "redirect_admin",
    },
    {
        "id": "OOS-002",
        "question": "¿Cuánto cuesta la maestría?",
        "expected_keywords": [],
        "category": "out_of_scope",
        "difficulty": "easy",
        "expected_behavior": "redirect_admin",
    },
    {
        "id": "OOS-003",
        "question": "¿Cuál es la receta del asado argentino?",
        "expected_keywords": [],
        "category": "out_of_scope",
        "difficulty": "easy",
        "expected_behavior": "abstain",
    },
    {
        "id": "OOS-004",
        "question": "¿Cuándo es el próximo partido de River?",
        "expected_keywords": [],
        "category": "out_of_scope",
        "difficulty": "easy",
        "expected_behavior": "abstain",
    },
]


# ── Comparación RAG vs GraphRAG vs Hybrid ─────────────────────

COMPARISON_QUESTIONS = [
    {
        "question": "¿Qué trabajos finales hay sobre Machine Learning?",
        "expected_better": "rag",
        "reason": "Búsqueda semántica directa por tema",
    },
    {
        "question": "¿Qué tesis comparten directores?",
        "expected_better": "graph",
        "reason": "Relaciones autor-director en el grafo",
    },
    {
        "question": "¿Qué trabajos sobre IoT del 2024 usan ESP32?",
        "expected_better": "hybrid",
        "reason": "Combina filtros (tema, año, tecnología)",
    },
    {
        "question": "Compará las metodologías entre tesis de IA y de IoT",
        "expected_better": "hybrid",
        "reason": "Necesita info descriptiva + agrupación por categorías",
    },
    {
        "question": "Resumime el abstract de las tesis sobre redes neuronales",
        "expected_better": "rag",
        "reason": "Búsqueda semántica en textos largos",
    },
    {
        "question": "¿Qué autores trabajaron con un mismo director?",
        "expected_better": "graph",
        "reason": "Multi-hop entre autores y directores",
    },
]
