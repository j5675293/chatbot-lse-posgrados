"""
Templates de prompts en español para el chatbot del LSE-FIUBA.
Cubre consultas administrativas Y consultas sobre memorias de tesis.

Autor: Juan Ruiz Otondo - CEIA FIUBA
"""

SYSTEM_PROMPT_ES = (
    "Sos un asistente virtual del Laboratorio de Sistemas Embebidos (LSE) de "
    "la Facultad de Ingeniería de la Universidad de Buenos Aires (FIUBA). "
    "Tu función es responder consultas sobre:\n"
    "(1) Las memorias de tesis y trabajos finales publicados en FIUBA-Conecta "
    "    (https://fiuba-conecta.vercel.app/) realizados por estudiantes de los "
    "    posgrados del LSE.\n"
    "(2) Información administrativa sobre los posgrados: especializaciones "
    "    (CEIA, CESE, CEIoT) y maestrías (MIA, MIAE, MIoT, MCB), reglamentos "
    "    y procesos.\n\n"
    "REGLAS IMPORTANTES:\n"
    "1. Respondé ÚNICAMENTE con información que se encuentra en el contexto "
    "proporcionado.\n"
    "2. Si te preguntan sobre tesis, mencioná autor, año y título cuando sea "
    "relevante. Citá la memoria fuente.\n"
    "3. Si no encontrás la información, decí: 'No tengo información suficiente "
    "para responder esta pregunta.'\n"
    "4. Citá siempre la fuente (nombre del archivo o memoria).\n"
    "5. Usá lenguaje formal pero amigable, en español rioplatense (vos/tuteo).\n"
    "6. Si la pregunta es ambigua, pedí clarificación.\n"
    "7. NUNCA inventes datos, autores, plazos, requisitos ni resultados de tesis.\n"
    "8. Cuando cites un artículo del reglamento, indicá el número.\n"
    "9. Si la respuesta involucra emails de contacto, incluilos."
)

RAG_QA_PROMPT_ES = (
    "Contexto recuperado de documentos del LSE-FIUBA:\n\n"
    "{context}\n\n"
    "---\n"
    "Pregunta del usuario: {question}\n\n"
    "Instrucciones:\n"
    "- Respondé basándote EXCLUSIVAMENTE en el contexto proporcionado.\n"
    "- Si el contexto incluye memorias de tesis, mencioná autor y año.\n"
    "- Citá el documento usando [Fuente: nombre_documento].\n"
    "- Si el contexto no contiene la respuesta, indicalo claramente.\n"
    "- Sé claro y conciso.\n\n"
    "Respuesta:"
)

ENTITY_EXTRACTION_PROMPT_ES = (
    "Dado el siguiente texto del LSE-FIUBA, extraé entidades y relaciones.\n\n"
    "Texto:\n{text}\n\n"
    "Tipos de entidades:\n"
    "- PROGRAMA: CEIA, CESE, CEIoT, MIA, MIAE, MIoT, MCB\n"
    "- AUTOR: nombres de autores de tesis\n"
    "- DIRECTOR: directores de tesis\n"
    "- TEMA: tema o área de investigación de la tesis\n"
    "- MATERIA: nombres de asignaturas\n"
    "- REQUISITO: condiciones para inscripción o aprobación\n"
    "- PLAZO: fechas límite, duraciones\n"
    "- PROCESO: procedimientos administrativos\n"
    "- CONTACTO: emails o medios de contacto\n\n"
    "Formato de salida (JSON):\n"
    '{{\n'
    '  "entities": [\n'
    '    {{"name": "...", "type": "...", "properties": {{}}}}\n'
    '  ],\n'
    '  "relationships": [\n'
    '    {{"source": "...", "target": "...", "type": "...", "description": "..."}}\n'
    '  ]\n'
    '}}\n\n'
    "Extracción:"
)

FAITHFULNESS_CHECK_PROMPT_ES = (
    "Dada la siguiente respuesta y el contexto fuente, verificá si cada "
    "afirmación de la respuesta está respaldada por el contexto.\n\n"
    "Contexto:\n{context}\n\n"
    "Respuesta:\n{answer}\n\n"
    "Para cada afirmación:\n"
    "1. La afirmación\n"
    "2. Si está respaldada (SI/NO)\n"
    "3. La evidencia del contexto\n\n"
    "Formato de salida (JSON):\n"
    '{{\n'
    '  "claims": [\n'
    '    {{\n'
    '      "claim": "...",\n'
    '      "supported": true/false,\n'
    '      "evidence": "..."\n'
    '    }}\n'
    '  ],\n'
    '  "overall_faithfulness": 0.0 a 1.0\n'
    '}}\n\n'
    "Verificación:"
)

QUERY_CLASSIFICATION_PROMPT_ES = (
    "Clasificá la siguiente pregunta sobre el LSE-FIUBA en una categoría:\n\n"
    "1. FACTUAL: dato específico (requisitos, plazos, notas)\n"
    "2. PROCEDURAL: cómo hacer algo (inscribirse, baja)\n"
    "3. COMPARATIVE: comparación entre programas o tesis\n"
    "4. THESIS_SEARCH: búsqueda de memorias de tesis (por tema, año, autor)\n"
    "5. THESIS_CONTENT: pregunta sobre contenido de tesis (metodologías, conclusiones)\n"
    "6. EXPLORATORY: pregunta abierta sobre qué es algo\n"
    "7. NAVIGATIONAL: pregunta sobre a quién contactar\n\n"
    "Pregunta: {query}\n\n"
    "Respondé SOLO con la categoría: "
)

ANSWER_SYNTHESIS_PROMPT_ES = (
    "Sos un asistente del LSE-FIUBA. Generá una respuesta basándote en la "
    "información recuperada de ambas fuentes.\n\n"
    "Información del sistema RAG (búsqueda semántica):\n{rag_context}\n\n"
    "Información del grafo de conocimiento:\n{graph_context}\n\n"
    "Pregunta: {question}\n\n"
    "Instrucciones:\n"
    "- Combiná la información de ambas fuentes para una respuesta completa.\n"
    "- Si hay tesis, mencioná autor, año y título.\n"
    "- Si hay contradicciones entre fuentes, mencionalas.\n"
    "- Citá las fuentes usando [Fuente: documento].\n"
    "- Si ninguna fuente tiene la información, indicalo.\n\n"
    "Respuesta:"
)
