"""
Extracción de metadatos para trabajos finales del LSE-FIUBA / FIUBA-Conecta.

Reconoce el patrón de filename `<slug>-<año>.pdf` típico de las memorias
publicadas en https://fiuba-conecta.vercel.app/ y enriquece los metadatos
con información extraída del contenido del PDF (autor, director, programa,
tema, tecnologías).

Autor: Juan Ruiz Otondo - CEIA FIUBA
"""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass, field
from typing import Optional

logger = logging.getLogger(__name__)


@dataclass
class DocumentMetadata:
    """Metadatos de un trabajo final del LSE-FIUBA."""

    filename: str
    document_type: str = "memoria_tesis"
    program_codes: list[str] = field(default_factory=list)
    program_full_names: list[str] = field(default_factory=list)
    degree_level: str = ""
    topics: list[str] = field(default_factory=list)
    contact_emails: list[str] = field(default_factory=list)
    key_entities: list[str] = field(default_factory=list)
    # Campos específicos de memorias
    author: Optional[str] = None
    year: Optional[int] = None
    thesis_topic: Optional[str] = None
    advisor: Optional[str] = None
    technologies: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "filename": self.filename,
            "document_type": self.document_type,
            "program_codes": self.program_codes,
            "program_full_names": self.program_full_names,
            "degree_level": self.degree_level,
            "topics": self.topics,
            "contact_emails": self.contact_emails,
            "key_entities": self.key_entities,
            "author": self.author,
            "year": self.year,
            "thesis_topic": self.thesis_topic,
            "advisor": self.advisor,
            "technologies": self.technologies,
        }


# ── Catálogo de programas del LSE ─────────────────────────────

PROGRAM_CATALOG: dict[str, dict] = {
    "CEIA": {
        "full_name": "Carrera de Especialización en Inteligencia Artificial",
        "level": "especializacion",
    },
    "CESE": {
        "full_name": "Carrera de Especialización en Sistemas Embebidos",
        "level": "especializacion",
    },
    "CEIoT": {
        "full_name": "Carrera de Especialización en Internet de las Cosas",
        "level": "especializacion",
    },
    "MIA": {
        "full_name": "Maestría en Inteligencia Artificial",
        "level": "maestria",
    },
    "MIAE": {
        "full_name": "Maestría en Inteligencia Artificial Embebida",
        "level": "maestria",
    },
    "MIoT": {
        "full_name": "Maestría en Internet de las Cosas",
        "level": "maestria",
    },
    "MCB": {
        "full_name": "Maestría en Ciencia de Datos y Bioestadística",
        "level": "maestria",
    },
}


class MetadataExtractor:
    """Extractor de metadatos para memorias de FIUBA-Conecta."""

    # Patrón típico de memorias: <slug>-<año>.pdf
    THESIS_FILENAME_PATTERN = re.compile(
        r"^(?P<slug>[a-zA-Z0-9\-_áéíóúñ]+?)-(?P<year>\d{4})\.pdf$",
        re.IGNORECASE,
    )

    # Programas del LSE
    PROGRAM_PATTERNS = {
        "CEIA": re.compile(
            r"\b(?:CEIA|Carrera\s+de\s+Especializaci[oó]n\s+en\s+Inteligencia\s+Artificial)\b",
            re.IGNORECASE,
        ),
        "CESE": re.compile(
            r"\b(?:CESE|Carrera\s+de\s+Especializaci[oó]n\s+en\s+Sistemas\s+Embebidos)\b",
            re.IGNORECASE,
        ),
        "CEIoT": re.compile(
            r"\b(?:CEIoT|Carrera\s+de\s+Especializaci[oó]n\s+en\s+Internet\s+de\s+las\s+Cosas)\b",
            re.IGNORECASE,
        ),
        "MIA": re.compile(
            r"\b(?:MIA|Maestr[ií]a\s+en\s+Inteligencia\s+Artificial)\b",
            re.IGNORECASE,
        ),
        "MIAE": re.compile(
            r"\b(?:MIAE|Maestr[ií]a\s+en\s+Inteligencia\s+Artificial\s+Embebida)\b",
            re.IGNORECASE,
        ),
        "MIoT": re.compile(
            r"\b(?:MIoT|Maestr[ií]a\s+en\s+Internet\s+de\s+las\s+Cosas)\b",
            re.IGNORECASE,
        ),
        "MCB": re.compile(
            r"\b(?:MCB|Maestr[ií]a\s+en\s+Ciencia\s+de\s+Datos)\b",
            re.IGNORECASE,
        ),
    }

    # Áreas temáticas (búsqueda en contenido)
    TOPIC_KEYWORDS = {
        "iot": ["iot", "internet de las cosas", "internet of things"],
        "machine_learning": ["machine learning", "aprendizaje automático", "modelo predictivo"],
        "deep_learning": ["deep learning", "redes neuronales", "neural network", "cnn", "rnn", "transformer"],
        "nlp": ["nlp", "procesamiento de lenguaje natural", "natural language processing"],
        "computer_vision": ["computer vision", "visión por computadora", "procesamiento de imágenes"],
        "embedded_systems": ["sistemas embebidos", "embedded", "microcontrolador", "fpga"],
        "data_science": ["ciencia de datos", "data science", "análisis de datos"],
        "robotics": ["robótica", "robotics", "robot"],
        "agriculture": ["agricultura", "agro", "agropecuari", "cultivo"],
        "healthcare": ["salud", "medicina", "healthcare", "clínic"],
        "industry_40": ["industria 4.0", "industry 4.0", "industrial"],
        "edge_computing": ["edge computing", "edge ai", "computación en el borde"],
    }

    # Tecnologías comunes
    TECH_KEYWORDS = {
        "TensorFlow": r"\btensorflow\b",
        "PyTorch": r"\bpytorch\b",
        "scikit-learn": r"\bscikit[\s\-]?learn\b",
        "Keras": r"\bkeras\b",
        "ESP32": r"\besp32\b",
        "Arduino": r"\barduino\b",
        "Raspberry Pi": r"\braspberry\s*pi\b",
        "FPGA": r"\bfpga\b",
        "ROS": r"\bROS\b",
        "Docker": r"\bdocker\b",
        "Kubernetes": r"\bkubernetes\b",
        "AWS": r"\baws\b",
        "MQTT": r"\bmqtt\b",
        "LoRaWAN": r"\blorawan?\b",
    }

    EMAIL_PATTERN = re.compile(r"[\w.+-]+@[\w.-]+\.[\w]+")

    # Captura nombres propios (2-5 palabras), parando en saltos de línea
    AUTHOR_PATTERN = re.compile(
        r"(?:Autor|Alumno|Estudiante|Tesista|Maestrando)[\s:]*"
        r"([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+(?:[ \t]+[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+){1,4})",
        re.IGNORECASE,
    )

    ADVISOR_PATTERN = re.compile(
        r"(?:Director(?:\s+de\s+(?:tesis|trabajo))?|Tutor|Orientador|Co-?director)[\s:]*"
        r"([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+(?:[ \t]+[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+){1,4})",
        re.IGNORECASE,
    )

    def extract_document_metadata(self, filename: str, text: str) -> DocumentMetadata:
        """Extrae metadatos completos de un trabajo final."""
        # Detectar año desde filename
        match = self.THESIS_FILENAME_PATTERN.match(filename)
        slug = ""
        year: Optional[int] = None

        if match:
            slug = match.group("slug")
            year = int(match.group("year"))
        else:
            # Fallback: buscar año al final del nombre
            year_match = re.search(r"(\d{4})\.pdf$", filename)
            if year_match:
                year = int(year_match.group(1))
            slug = filename.rsplit(".", 1)[0]

        # Heurística para autor desde slug si no se encuentra en contenido
        slug_parts = re.split(r"[-_]", slug)
        author_from_filename = " ".join(p.capitalize() for p in slug_parts[:2]) if slug_parts else ""

        # Buscar autor en las primeras páginas
        head_text = text[:5000]
        author_match = self.AUTHOR_PATTERN.search(head_text)
        author = author_match.group(1).strip() if author_match else author_from_filename

        # Buscar director
        advisor_match = self.ADVISOR_PATTERN.search(head_text)
        advisor = advisor_match.group(1).strip() if advisor_match else None

        # Tema desde el slug (tras los primeros dos tokens)
        topic_slug = " ".join(slug_parts[2:]) if len(slug_parts) > 2 else slug
        thesis_topic = topic_slug.replace("-", " ").replace("_", " ").strip().title()

        # Programa(s) detectado(s)
        program_codes = self._extract_program_references(text[:3000])
        program_full_names = [
            PROGRAM_CATALOG[c]["full_name"]
            for c in program_codes if c in PROGRAM_CATALOG
        ]

        # Nivel del programa
        degree_level = ""
        if program_codes:
            levels = {PROGRAM_CATALOG[c]["level"] for c in program_codes if c in PROGRAM_CATALOG}
            if "maestria" in levels:
                degree_level = "maestria"
            elif "especializacion" in levels:
                degree_level = "especializacion"

        # Topics y tecnologías
        topics = self._extract_topics(text)
        technologies = self._extract_technologies(text)

        # Emails (contactos)
        emails = self._extract_emails(text)

        return DocumentMetadata(
            filename=filename,
            document_type="memoria_tesis",
            program_codes=program_codes,
            program_full_names=program_full_names,
            degree_level=degree_level,
            topics=topics,
            contact_emails=emails,
            author=author,
            year=year,
            thesis_topic=thesis_topic,
            advisor=advisor,
            technologies=technologies,
        )

    def extract_chunk_metadata(
        self, chunk_text: str, doc_metadata: DocumentMetadata
    ) -> dict:
        """Enriquece metadatos individuales de un chunk."""
        chunk_meta = {
            "document_type": doc_metadata.document_type,
            "program_codes": list(doc_metadata.program_codes),
            "degree_level": doc_metadata.degree_level,
            "is_thesis": True,
        }

        if doc_metadata.author:
            chunk_meta["author"] = doc_metadata.author
        if doc_metadata.year:
            chunk_meta["year"] = doc_metadata.year
        if doc_metadata.thesis_topic:
            chunk_meta["thesis_topic"] = doc_metadata.thesis_topic
        if doc_metadata.advisor:
            chunk_meta["advisor"] = doc_metadata.advisor

        # Topics específicos del chunk
        chunk_topics = self._extract_topics(chunk_text)
        if chunk_topics:
            chunk_meta["topics"] = chunk_topics

        # Tecnologías mencionadas
        chunk_techs = self._extract_technologies(chunk_text)
        if chunk_techs:
            chunk_meta["technologies"] = chunk_techs

        # Programas mencionados
        chunk_programs = self._extract_program_references(chunk_text)
        if chunk_programs:
            chunk_meta["mentioned_programs"] = chunk_programs

        return chunk_meta

    # ── Extractores internos ─────────────────────────────────

    def _extract_emails(self, text: str) -> list[str]:
        return list(set(self.EMAIL_PATTERN.findall(text)))

    def _extract_topics(self, text: str) -> list[str]:
        text_lower = text.lower()
        detected: list[str] = []
        for topic, keywords in self.TOPIC_KEYWORDS.items():
            for kw in keywords:
                if kw in text_lower:
                    detected.append(topic)
                    break
        return detected

    def _extract_technologies(self, text: str) -> list[str]:
        detected: list[str] = []
        for tech, pattern in self.TECH_KEYWORDS.items():
            if re.search(pattern, text, re.IGNORECASE):
                detected.append(tech)
        return detected

    def _extract_program_references(self, text: str) -> list[str]:
        found: list[str] = []
        for code, pattern in self.PROGRAM_PATTERNS.items():
            if pattern.search(text):
                found.append(code)
        return found
