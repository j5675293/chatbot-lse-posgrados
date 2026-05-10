"""
Pipeline de procesamiento de trabajos finales de FIUBA-Conecta.

Toma los PDFs descargados en data/raw/ (memorias de tesis del LSE-FIUBA)
y los convierte en:
  - Chunks indexados en FAISS (data/indexes/)
  - Grafo de conocimiento NetworkX (data/graphs/)
  - Metadatos enriquecidos (data/processed/)

Uso:
    python run_pipeline.py                  # Procesar todos los PDFs en data/raw/
    python run_pipeline.py --force          # Forzar reprocesamiento
    python run_pipeline.py --doc archivo.pdf  # Procesar uno solo
    python run_pipeline.py --skip-graph     # Omitir grafo de conocimiento

Autor: Juan Ruiz Otondo - CEIA FIUBA
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from config.settings import Settings
from src.data_pipeline.pipeline_orchestrator import PipelineOrchestrator
from src.graph_rag.community_detector import CommunityDetector
from src.graph_rag.entity_extractor import AcademicEntityExtractor
from src.graph_rag.graph_builder import KnowledgeGraphBuilder
from src.graph_rag.relationship_mapper import RelationshipMapper
from src.rag.embeddings import EmbeddingModel
from src.rag.vector_store import FAISSVectorStore

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(name)-30s | %(levelname)-7s | %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(ROOT / "data" / "pipeline.log", encoding="utf-8"),
    ],
)
logger = logging.getLogger("pipeline")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Pipeline FIUBA-Conecta: procesa trabajos finales del LSE-FIUBA"
    )
    parser.add_argument(
        "--force", action="store_true",
        help="Forzar reprocesamiento de todos los documentos",
    )
    parser.add_argument(
        "--doc", type=str, default=None,
        help="Procesar solo un documento (nombre del archivo)",
    )
    parser.add_argument(
        "--skip-graph", action="store_true",
        help="Omitir construcción del grafo de conocimiento",
    )
    parser.add_argument(
        "--pdf-dir", type=str, default=None,
        help="Directorio con los PDFs (default: data/raw)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    settings = Settings()

    logger.info("=" * 70)
    logger.info("FIUBA-CONECTA · PIPELINE DE TRABAJOS FINALES")
    logger.info("=" * 70)

    # ── 1. Directorios ────────────────────────────────────
    raw_dir = Path(args.pdf_dir) if args.pdf_dir else settings.RAW_DATA_DIR
    processed_dir = settings.PROCESSED_DATA_DIR
    index_dir = settings.INDEX_DIR
    graph_dir = settings.GRAPH_DIR

    for d in (raw_dir, processed_dir, index_dir, graph_dir):
        d.mkdir(parents=True, exist_ok=True)

    pdfs = list(raw_dir.glob("*.pdf"))
    if not pdfs:
        logger.error(f"No hay PDFs en {raw_dir}")
        logger.info("")
        logger.info("Pasos previos:")
        logger.info("  1. Abrir https://fiuba-conecta.vercel.app/ en Chrome")
        logger.info("  2. Ctrl+S → guardar como data/exec.html (página completa)")
        logger.info("  3. python scripts/download_pdfs.py")
        logger.info("  4. python run_pipeline.py")
        sys.exit(1)

    logger.info(f"PDFs detectados en {raw_dir}: {len(pdfs)}")

    # ── 2. Extracción y procesamiento ─────────────────────
    logger.info("\n[Etapa 1] Extracción y procesamiento de PDFs")
    pipeline = PipelineOrchestrator(raw_dir=raw_dir, processed_dir=processed_dir)

    if args.doc:
        doc_path = raw_dir / args.doc
        if not doc_path.exists():
            logger.error(f"Documento no encontrado: {doc_path}")
            sys.exit(1)
        chunks = pipeline.process_single(doc_path)
        all_chunks = pipeline.get_all_chunks()
        logger.info(f"Documento procesado: {len(chunks)} chunks nuevos")
    else:
        result = pipeline.process_all(force=args.force)
        all_chunks = pipeline.get_all_chunks()
        logger.info(
            f"Pipeline: {len(result['processed'])} procesados, "
            f"{len(result['skipped'])} sin cambios, "
            f"{len(result['errors'])} errores"
        )

    if not all_chunks:
        logger.error("No se generaron chunks. Verificá los PDFs en data/raw/")
        sys.exit(1)

    logger.info(f"Total de chunks disponibles: {len(all_chunks)}")

    # ── 3. Indexación vectorial (FAISS) ──────────────────
    logger.info("\n[Etapa 2] Indexación vectorial (FAISS)")
    embedding_model = EmbeddingModel(
        model_name=settings.EMBEDDING_MODEL,
        device=settings.EMBEDDING_DEVICE,
    )
    vector_store = FAISSVectorStore(embedding_dim=384)

    texts = [chunk.text for chunk in all_chunks]
    logger.info(f"Generando embeddings para {len(texts)} chunks...")
    embeddings = embedding_model.embed_texts(texts)

    logger.info("Construyendo índice FAISS...")
    vector_store.build_index(all_chunks, embeddings)
    vector_store.save(index_dir)
    logger.info(f"Índice FAISS guardado: {vector_store.index.ntotal} vectores")

    # ── 4. Grafo de conocimiento ──────────────────────────
    nodes = edges = 0
    if not args.skip_graph:
        logger.info("\n[Etapa 3] Construcción del grafo de conocimiento")
        entity_extractor = AcademicEntityExtractor()
        relationship_mapper = RelationshipMapper()
        graph_builder = KnowledgeGraphBuilder()

        all_entities = []
        for chunk in all_chunks:
            entities = entity_extractor.extract_entities(chunk.text, chunk.document_name)
            all_entities.extend(entities)
        logger.info(f"Entidades extraídas: {len(all_entities)}")

        full_text = "\n\n".join(c.text for c in all_chunks)
        all_relationships = relationship_mapper.extract_relationships(
            text=full_text, entities=all_entities,
        )
        logger.info(f"Relaciones mapeadas: {len(all_relationships)}")

        graph_builder.build_graph(all_entities, all_relationships)
        nodes = graph_builder.graph.number_of_nodes()
        edges = graph_builder.graph.number_of_edges()
        logger.info(f"Grafo construido: {nodes} nodos, {edges} aristas")

        try:
            detector = CommunityDetector(graph_builder.graph)
            communities = detector.detect_communities()
            logger.info(f"Comunidades detectadas: {len(communities)}")
        except Exception as e:
            logger.warning(f"No se pudieron detectar comunidades: {e}")

        graph_builder.save(graph_dir)
        logger.info(f"Grafo guardado en {graph_dir}")

    # ── Resumen ────────────────────────────────────────────
    logger.info("\n" + "=" * 70)
    logger.info("PIPELINE COMPLETADO")
    logger.info(f"  Chunks disponibles : {len(all_chunks)}")
    logger.info(f"  Vectores indexados : {vector_store.index.ntotal}")
    if not args.skip_graph:
        logger.info(f"  Nodos del grafo    : {nodes}")
        logger.info(f"  Aristas del grafo  : {edges}")
    logger.info("=" * 70)
    logger.info("\nSiguiente paso: python run_api.py  (luego)  python run_app.py")


if __name__ == "__main__":
    main()
