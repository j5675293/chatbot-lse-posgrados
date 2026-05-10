"""
Script de diagnóstico del Chatbot FIUBA-Conecta.
Identifica por qué el sistema "no responde o no reconoce" verificando
cada componente de forma aislada.

Uso:
    python scripts/diagnose.py
    python scripts/diagnose.py --quick       # solo checks básicos
    python scripts/diagnose.py --verbose     # con stack traces

Autor: Juan Ruiz Otondo - CEIA FIUBA
"""

from __future__ import annotations

import argparse
import io
import sys
from pathlib import Path

# Forzar UTF-8 en stdout para Windows
if sys.platform == "win32":
    try:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")
    except Exception:
        pass

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

# Codigos ANSI para color en consola
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
RESET = "\033[0m"
BOLD = "\033[1m"


def ok(msg: str) -> None:
    print(f"  {GREEN}[OK]{RESET} {msg}")


def err(msg: str) -> None:
    print(f"  {RED}[X]{RESET}  {msg}")


def warn(msg: str) -> None:
    print(f"  {YELLOW}[!]{RESET}  {msg}")


def info(msg: str) -> None:
    print(f"  {BLUE}[i]{RESET}  {msg}")


def header(msg: str) -> None:
    print(f"\n{BOLD}{msg}{RESET}")


# ── Checks individuales ──────────────────────────────────────


def check_env(verbose: bool) -> bool:
    """Verifica que .env exista y tenga las claves necesarias."""
    header("[1/8] Variables de entorno")
    env_file = ROOT / ".env"

    if not env_file.exists():
        err(".env no existe.")
        info(f"Solución: cp .env.example .env  →  poné OPENAI_API_KEY")
        return False
    ok(".env existe")

    try:
        from config.settings import Settings
        s = Settings()
    except Exception as e:
        err(f"No se pudo cargar settings: {e}")
        if verbose:
            import traceback; traceback.print_exc()
        return False

    if not s.OPENAI_API_KEY or "PEGA-AQUI" in s.OPENAI_API_KEY:
        err("OPENAI_API_KEY no está configurada (sigue con placeholder).")
        info("Solución: editar .env y poner tu clave de https://platform.openai.com/api-keys")
        return False
    if not s.OPENAI_API_KEY.startswith("sk-"):
        warn("OPENAI_API_KEY no parece válida (debería empezar con 'sk-').")

    ok(f"OPENAI_API_KEY configurada ({s.OPENAI_API_KEY[:12]}...)")
    ok(f"LLM_BACKEND = {s.LLM_BACKEND}")
    ok(f"LLM_MODEL = {s.LLM_MODEL}")
    return True


def check_openai_connectivity(verbose: bool) -> bool:
    """Hace una llamada mínima a OpenAI para validar la API key."""
    header("[2/8] Conectividad con OpenAI")
    try:
        from openai import OpenAI
        from config.settings import Settings
        s = Settings()
        client = OpenAI(api_key=s.OPENAI_API_KEY)
        resp = client.chat.completions.create(
            model=s.OPENAI_MODEL,
            messages=[{"role": "user", "content": "ok"}],
            max_tokens=5,
        )
        ok(f"Llamada exitosa al modelo {s.OPENAI_MODEL}")
        ok(f"Respuesta: {resp.choices[0].message.content!r}")
        return True
    except Exception as e:
        err(f"Falló la llamada: {e}")
        if "Incorrect API key" in str(e) or "401" in str(e):
            info("La API key parece inválida o fue rotada.")
        if verbose:
            import traceback; traceback.print_exc()
        return False


def check_pdfs(verbose: bool) -> bool:
    """Verifica que haya PDFs descargados en data/raw/."""
    header("[3/8] PDFs en data/raw/")
    raw_dir = ROOT / "data" / "raw"

    if not raw_dir.exists():
        err(f"No existe {raw_dir}")
        info("Solución: python scripts/download_pdfs.py")
        return False

    pdfs = list(raw_dir.glob("*.pdf"))
    if not pdfs:
        err(f"No hay PDFs en {raw_dir}")
        info("Procedimiento:")
        info("  1. Abrir https://fiuba-conecta.vercel.app/ en Chrome")
        info("  2. Ctrl+S -> guardar como data/exec.html (pagina completa)")
        info("  3. python scripts/download_pdfs.py")
        return False

    ok(f"{len(pdfs)} PDFs encontrados")
    total_mb = sum(p.stat().st_size for p in pdfs) / 1024 / 1024
    info(f"Tamaño total: {total_mb:.1f} MB")
    if verbose:
        for p in pdfs[:5]:
            info(f"  - {p.name}")
        if len(pdfs) > 5:
            info(f"  ... y {len(pdfs) - 5} más")
    return True


def check_index(verbose: bool) -> bool:
    """Verifica que el índice FAISS exista y tenga vectores."""
    header("[4/8] Índice vectorial FAISS")
    index_dir = ROOT / "data" / "indexes"
    faiss_file = index_dir / "faiss_index.bin"
    chunks_file = index_dir / "chunks.pkl"

    if not faiss_file.exists():
        err(f"No existe {faiss_file}")
        info("Solución: python run_pipeline.py")
        return False
    if not chunks_file.exists():
        err(f"No existe {chunks_file}")
        return False

    try:
        from src.rag.vector_store import FAISSVectorStore
        vs = FAISSVectorStore(embedding_dim=384)
        vs.load(index_dir)
        n = vs.index.ntotal
        if n == 0:
            err("El índice existe pero tiene 0 vectores.")
            info("Solución: python run_pipeline.py --force")
            return False
        ok(f"Índice cargado con {n} vectores")
        ok(f"Chunks: {len(vs.chunks)}")
        return True
    except Exception as e:
        err(f"No se pudo cargar el índice: {e}")
        if verbose:
            import traceback; traceback.print_exc()
        return False


def check_graph(verbose: bool) -> bool:
    """Verifica que el grafo de conocimiento exista."""
    header("[5/8] Grafo de conocimiento")
    graph_dir = ROOT / "data" / "graphs"
    graph_file = graph_dir / "knowledge_graph.pkl"

    if not graph_file.exists():
        warn(f"No existe {graph_file} (GraphRAG no estará disponible)")
        info("Solución: python run_pipeline.py")
        return False

    try:
        from src.graph_rag.graph_builder import KnowledgeGraphBuilder
        builder = KnowledgeGraphBuilder()
        builder.load(graph_dir)
        ok(f"Nodos: {builder.graph.number_of_nodes()}")
        ok(f"Aristas: {builder.graph.number_of_edges()}")
        return True
    except Exception as e:
        err(f"No se pudo cargar el grafo: {e}")
        if verbose:
            import traceback; traceback.print_exc()
        return False


def check_embedding_model(verbose: bool) -> bool:
    """Verifica que el modelo de embeddings se pueda cargar."""
    header("[6/8] Modelo de embeddings")
    try:
        from src.rag.embeddings import EmbeddingModel
        from config.settings import Settings
        s = Settings()
        em = EmbeddingModel(model_name=s.EMBEDDING_MODEL, device=s.EMBEDDING_DEVICE)
        vec = em.embed_text("test")
        ok(f"Modelo cargado: {s.EMBEDDING_MODEL}")
        ok(f"Dimensión: {len(vec)}")
        return True
    except Exception as e:
        err(f"Error: {e}")
        if verbose:
            import traceback; traceback.print_exc()
        return False


def check_api(verbose: bool) -> bool:
    """Verifica que la API esté corriendo."""
    header("[7/8] API REST (FastAPI)")
    try:
        import requests
        r = requests.get("http://localhost:8000/api/v1/health", timeout=5)
        if r.status_code == 200:
            data = r.json()
            ok(f"API corriendo en http://localhost:8000")
            ok(f"Estado: {data.get('status', 'unknown')}")
            for k, v in data.get("components", {}).items():
                if v.get("status") == "ok":
                    ok(f"  {k}: OK")
                else:
                    warn(f"  {k}: {v}")
            return True
        else:
            err(f"API respondió con código {r.status_code}")
            return False
    except requests.ConnectionError:
        warn("API no está corriendo (no es error si querés iniciarla manualmente).")
        info("Iniciar: python run_api.py")
        return False
    except Exception as e:
        err(f"Error: {e}")
        if verbose:
            import traceback; traceback.print_exc()
        return False


def check_query_e2e(verbose: bool) -> bool:
    """Hace una consulta end-to-end al sistema."""
    header("[8/8] Consulta end-to-end")
    try:
        import requests
        r = requests.post(
            "http://localhost:8000/api/v1/chat",
            json={"question": "¿Qué trabajos finales hay sobre IoT?", "mode": "rag"},
            timeout=60,
        )
        if r.status_code != 200:
            err(f"Status: {r.status_code}")
            return False
        data = r.json()
        ok(f"Respuesta recibida ({data.get('processing_time_ms', 0):.0f}ms)")
        ok(f"Confianza: {data.get('confidence', 0):.0%}")
        ok(f"Fuentes: {len(data.get('sources', []))}")
        if verbose:
            answer = data.get("answer", "")[:200]
            info(f"Preview: {answer}")
        return True
    except requests.ConnectionError:
        warn("API no disponible para test E2E.")
        return False
    except Exception as e:
        err(f"Error: {e}")
        if verbose:
            import traceback; traceback.print_exc()
        return False


# ── Main ──────────────────────────────────────────────────────


def main():
    parser = argparse.ArgumentParser(description="Diagnóstico del sistema")
    parser.add_argument("--quick", action="store_true",
                        help="Solo checks básicos (env + PDFs + índice)")
    parser.add_argument("--verbose", action="store_true",
                        help="Mostrar stack traces y detalles")
    args = parser.parse_args()

    print(f"\n{BOLD}{'=' * 70}{RESET}")
    print(f"{BOLD}DIAGNOSTICO - CHATBOT FIUBA-CONECTA{RESET}")
    print(f"{BOLD}{'=' * 70}{RESET}")

    if args.quick:
        checks = [
            ("env", check_env),
            ("pdfs", check_pdfs),
            ("index", check_index),
        ]
    else:
        checks = [
            ("env", check_env),
            ("openai", check_openai_connectivity),
            ("pdfs", check_pdfs),
            ("index", check_index),
            ("graph", check_graph),
            ("embedding", check_embedding_model),
            ("api", check_api),
            ("e2e", check_query_e2e),
        ]

    results: dict[str, bool] = {}
    for name, fn in checks:
        try:
            results[name] = fn(args.verbose)
        except Exception as e:
            results[name] = False
            err(f"Excepción no manejada: {e}")
            if args.verbose:
                import traceback; traceback.print_exc()

    # Resumen
    print(f"\n{BOLD}{'=' * 70}{RESET}")
    print(f"{BOLD}RESUMEN{RESET}")
    print(f"{BOLD}{'=' * 70}{RESET}")
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    for name, ok_status in results.items():
        symbol = f"{GREEN}[OK]{RESET}" if ok_status else f"{RED}[X] {RESET}"
        print(f"  {symbol} {name}")

    print()
    if passed == total:
        print(f"{GREEN}{BOLD}TODO OK ({passed}/{total}){RESET}")
        sys.exit(0)
    else:
        print(f"{YELLOW}{BOLD}{passed}/{total} checks pasaron{RESET}")
        print()
        print("Pasos sugeridos según los fallos:")
        if not results.get("env"):
            print("  1. Configurar .env con tu API key de OpenAI")
        if not results.get("openai"):
            print("  2. Verificar que la API key sea válida y tenga créditos")
        if not results.get("pdfs"):
            print("  3. Descargar PDFs: python scripts/download_pdfs.py")
        if not results.get("index"):
            print("  4. Ejecutar pipeline: python run_pipeline.py")
        if not results.get("api"):
            print("  5. Iniciar API: python run_api.py")
        sys.exit(1)


if __name__ == "__main__":
    main()
