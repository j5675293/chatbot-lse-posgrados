"""
Dependency injection para FastAPI. Inicializa todos los componentes del sistema.
Inicialización tolerante a fallos con logging detallado.

Autor: Juan Ruiz Otondo - CEIA FIUBA
"""

import logging
import time
from pathlib import Path

from config.settings import Settings
from src.rag.embeddings import EmbeddingModel
from src.rag.vector_store import FAISSVectorStore
from src.rag.retriever import RAGRetriever, CrossEncoderReranker
from src.rag.rag_chain import RAGChain
from src.graph_rag.entity_extractor import AcademicEntityExtractor
from src.graph_rag.graph_builder import KnowledgeGraphBuilder
from src.graph_rag.graph_retriever import GraphRetriever
from src.hybrid.hybrid_retriever import HybridRetriever
from src.hybrid.answer_synthesizer import AnswerSynthesizer
from src.hybrid.anti_hallucination import AntiHallucinationEngine
from src.hybrid.citation_manager import CitationManager
from src.hybrid.conversation_memory import ConversationMemory
from src.llm.llm_provider import LLMProvider
from src.rag.query_expansion import QueryExpander
from src.rag.hyde import HyDERetriever
from src.evaluation.feedback import FeedbackCollector
from src.data_pipeline.pipeline_orchestrator import PipelineOrchestrator

logger = logging.getLogger(__name__)


class AppDependencies:
    """Contenedor de todas las dependencias del sistema."""

    def __init__(self):
        self.settings: Settings = Settings()
        self.embedding_model: EmbeddingModel = None
        self.vector_store: FAISSVectorStore = None
        self.rag_retriever: RAGRetriever = None
        self.rag_chain: RAGChain = None
        self.graph_builder: KnowledgeGraphBuilder = None
        self.graph_retriever: GraphRetriever = None
        self.hybrid_retriever: HybridRetriever = None
        self.answer_synthesizer: AnswerSynthesizer = None
        self.llm_provider: LLMProvider = None
        self.pipeline: PipelineOrchestrator = None
        self.query_expander: QueryExpander = None
        self.hyde_retriever: HyDERetriever = None
        self.conversation_memory: ConversationMemory = None
        self.feedback_collector: FeedbackCollector = None
        self._initialized = False

    def initialize(self) -> None:
        """Inicializa todos los componentes con manejo de errores por etapa."""
        if self._initialized:
            return

        start_total = time.time()
        logger.info("=" * 60)
        logger.info("INICIALIZANDO COMPONENTES DEL SISTEMA")
        logger.info("=" * 60)

        # 1. LLM
        t = time.time()
        logger.info(f"[1/10] Inicializando LLM: {self.settings.LLM_BACKEND} / {self.settings.LLM_MODEL}")
        try:
            self.llm_provider = LLMProvider(
                backend=self.settings.LLM_BACKEND,
                model_name=self.settings.LLM_MODEL,
                base_url=self.settings.OLLAMA_BASE_URL,
                api_key=self.settings.OPENAI_API_KEY,
                temperature=self.settings.LLM_TEMPERATURE,
                max_tokens=self.settings.LLM_MAX_TOKENS,
            )
            logger.info(f"    LLM OK ({time.time() - t:.1f}s)")
        except Exception as e:
            logger.error(f"    LLM FALLÓ: {e}")

        # 2. Embeddings (lazy load - no carga el modelo todavía)
        t = time.time()
        logger.info("[2/10] Inicializando embedding model (lazy load)...")
        self.embedding_model = EmbeddingModel(
            model_name=self.settings.EMBEDDING_MODEL,
            device=self.settings.EMBEDDING_DEVICE,
        )
        logger.info(f"    Embedding model configurado ({time.time() - t:.1f}s)")

        # 3. Vector Store
        t = time.time()
        logger.info("[3/10] Inicializando FAISS vector store...")
        try:
            self.vector_store = FAISSVectorStore(
                embedding_dim=384,
                index_path=self.settings.INDEX_DIR,
            )
            index_file = self.settings.INDEX_DIR / "faiss_index.bin"
            if index_file.exists():
                self.vector_store.load(self.settings.INDEX_DIR)
                logger.info(f"    FAISS cargado: {self.vector_store.index.ntotal} vectores ({time.time() - t:.1f}s)")
            else:
                logger.warning(f"    FAISS: No hay índice en {index_file}. Ejecutar run_pipeline.py primero.")
        except Exception as e:
            logger.error(f"    FAISS FALLÓ: {e}")

        # 4. RAG Retriever (sin cross-encoder para ahorrar RAM)
        t = time.time()
        logger.info("[4/10] Inicializando RAG retriever...")
        reranker = None
        if self.settings.USE_RERANKER:
            try:
                reranker = CrossEncoderReranker()
                logger.info(f"    Cross-encoder reranker cargado")
            except Exception as e:
                logger.warning(f"    Cross-encoder no disponible (no crítico): {e}")

        self.rag_retriever = RAGRetriever(
            embedding_model=self.embedding_model,
            vector_store=self.vector_store,
            reranker=reranker,
        )

        self.rag_chain = RAGChain(
            retriever=self.rag_retriever,
            llm_provider=self.llm_provider,
            top_k=self.settings.RAG_TOP_K,
        )
        logger.info(f"    RAG retriever OK ({time.time() - t:.1f}s)")

        # 5. Graph
        t = time.time()
        logger.info("[5/10] Inicializando grafo de conocimiento...")
        try:
            self.graph_builder = KnowledgeGraphBuilder()
            graph_file = self.settings.GRAPH_DIR / "knowledge_graph.pkl"
            if graph_file.exists():
                self.graph_builder.load(self.settings.GRAPH_DIR)
                logger.info(f"    Grafo cargado: {self.graph_builder.graph.number_of_nodes()} nodos ({time.time() - t:.1f}s)")
            else:
                logger.warning(f"    Grafo: No hay archivo en {graph_file}. Ejecutar run_pipeline.py primero.")

            entity_extractor = AcademicEntityExtractor()
            self.graph_retriever = GraphRetriever(
                graph_builder=self.graph_builder,
                entity_extractor=entity_extractor,
            )
        except Exception as e:
            logger.error(f"    Grafo FALLÓ: {e}")

        # 6. Hybrid Retriever
        t = time.time()
        logger.info("[6/10] Inicializando retriever híbrido...")
        self.hybrid_retriever = HybridRetriever(
            rag_retriever=self.rag_retriever,
            graph_retriever=self.graph_retriever,
        )

        # Anti-hallucination
        anti_hallucination = AntiHallucinationEngine(
            llm_provider=self.llm_provider,
            embedding_model=self.embedding_model,
            confidence_threshold=self.settings.CONFIDENCE_THRESHOLD,
            abstention_threshold=self.settings.ABSTENTION_THRESHOLD,
        )

        self.answer_synthesizer = AnswerSynthesizer(
            llm_provider=self.llm_provider,
            anti_hallucination=anti_hallucination,
            citation_manager=CitationManager(),
        )
        logger.info(f"    Hybrid + anti-hallucination OK ({time.time() - t:.1f}s)")

        # 7. Query Expander
        t = time.time()
        logger.info("[7/10] Inicializando query expansion...")
        if self.settings.USE_QUERY_EXPANSION:
            self.query_expander = QueryExpander(
                llm_provider=self.llm_provider,
                embedding_model=self.embedding_model,
                max_expansions=self.settings.MAX_QUERY_EXPANSIONS,
            )
        logger.info(f"    Query expansion OK ({time.time() - t:.1f}s)")

        # 8. HyDE
        t = time.time()
        logger.info("[8/10] Inicializando HyDE retriever...")
        if self.settings.USE_HYDE:
            self.hyde_retriever = HyDERetriever(
                llm_provider=self.llm_provider,
                embedding_model=self.embedding_model,
                vector_store=self.vector_store,
                reranker=reranker,
                alpha=self.settings.HYDE_ALPHA,
            )
        logger.info(f"    HyDE OK ({time.time() - t:.1f}s)")

        # 9. Conversation Memory + Feedback
        t = time.time()
        logger.info("[9/10] Inicializando memoria y feedback...")
        self.conversation_memory = ConversationMemory(
            llm_provider=self.llm_provider,
            window_size=self.settings.CONVERSATION_WINDOW_SIZE,
            max_summary_length=self.settings.MAX_SUMMARY_LENGTH,
        )

        self.feedback_collector = FeedbackCollector(
            storage_path=Path(self.settings.FEEDBACK_STORAGE_PATH),
        )
        logger.info(f"    Memoria + feedback OK ({time.time() - t:.1f}s)")

        # 10. Pipeline
        t = time.time()
        logger.info("[10/10] Inicializando pipeline...")
        self.pipeline = PipelineOrchestrator(
            raw_dir=self.settings.RAW_DATA_DIR,
            processed_dir=self.settings.PROCESSED_DATA_DIR,
        )
        logger.info(f"    Pipeline OK ({time.time() - t:.1f}s)")

        self._initialized = True
        total = time.time() - start_total
        logger.info("=" * 60)
        logger.info(f"SISTEMA INICIALIZADO en {total:.1f}s")
        logger.info("=" * 60)


# Singleton
_deps: AppDependencies = None


def get_dependencies() -> AppDependencies:
    """Obtiene la instancia singleton de dependencias."""
    global _deps
    if _deps is None:
        _deps = AppDependencies()
        _deps.initialize()
    return _deps
