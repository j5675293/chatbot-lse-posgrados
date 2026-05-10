"""
Descargador de trabajos finales (memorias) desde FIUBA-Conecta.

Versión integrada con la estructura del proyecto (data/exec.html -> data/raw/).
La lógica de extracción es idéntica al `script.py` del root: tres estrategias
en cascada (URL directa, __NEXT_DATA__, páginas de detalle).

Uso:
    python scripts/download_pdfs.py
    python scripts/download_pdfs.py --max 50
    python scripts/download_pdfs.py --reset
    python scripts/download_pdfs.py --no-fetch-detail

Autor: Juan Ruiz Otondo - CEIA FIUBA
"""

from __future__ import annotations

import argparse
import json
import logging
import re
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from time import sleep
from typing import Iterable, List, Tuple

import requests

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

# ── Configuración del proyecto ────────────────────────────────

DEFAULT_HTML = ROOT / "data" / "exec.html"
DEFAULT_OUTPUT = ROOT / "data" / "raw"
DEFAULT_PROGRESS = ROOT / "data" / "download_progress.json"
DEFAULT_LOG = ROOT / "data" / "download.log"

PDF_BASE_URL = "https://lse-posgrados-files.fi.uba.ar/tesis"
DETAIL_BASE_URL = "https://fiuba-conecta.vercel.app/trabajos"

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/121.0 Safari/537.36"
)
HEADERS = {"User-Agent": USER_AGENT}

# Documentos auxiliares que NO son la memoria final del trabajo.
# Cada página de detalle de FIUBA-Conecta suele tener 5 documentos:
#   Plan + Presentación-Plan + Informe-Avance + Presentación-Final + Memoria.
# Solo queremos la última (memoria/trabajo final completo).
DEFAULT_EXCLUDED_KEYWORDS: tuple[str, ...] = (
    "plan",
    "presentacion",
    "presentación",
    "informe",
    "avance",
    "anexo",
    "anexos",
)

TIMEOUT_HEAD = 5
TIMEOUT_GET = 30
TIMEOUT_DETAIL = 8


# ── Logging ────────────────────────────────────────────────────


def setup_logging(log_file: Path) -> logging.Logger:
    log_file.parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(str(log_file), encoding="utf-8"),
            logging.StreamHandler(),
        ],
        force=True,
    )
    return logging.getLogger(__name__)


# ── Estrategia 1: URLs directas ────────────────────────────────


def extract_direct_urls(html: str) -> List[str]:
    pattern = (
        r'https?:\\?/?\\?/?lse-posgrados-files\.fi\.uba\.ar'
        r'\\?/?tesis\\?/?([^"\'\\\s<>]+\.pdf)'
    )
    matches = re.findall(pattern, html, flags=re.IGNORECASE)
    urls = []
    for m in matches:
        clean = m.replace("\\/", "/").replace("\\", "")
        urls.append(f"{PDF_BASE_URL}/{clean}")
    return urls


# ── Estrategia 2: __NEXT_DATA__ ────────────────────────────────


def _walk_for_pdfs(node, urls: set[str], slugs: set[str]) -> None:
    if isinstance(node, dict):
        for key, value in node.items():
            if isinstance(value, str):
                lower = value.lower()
                if lower.endswith(".pdf"):
                    if value.startswith("http"):
                        urls.add(value)
                    elif value.startswith("/"):
                        urls.add(f"{PDF_BASE_URL}{value}" if "/tesis/" in value
                                 else f"{PDF_BASE_URL}/{Path(value).name}")
                    else:
                        urls.add(f"{PDF_BASE_URL}/{value}")
                elif key.lower() in ("slug", "permalink", "id", "url-slug"):
                    if re.match(r"^[a-zA-Z0-9\-_]+$", value):
                        slugs.add(value)
            else:
                _walk_for_pdfs(value, urls, slugs)
    elif isinstance(node, list):
        for item in node:
            _walk_for_pdfs(item, urls, slugs)


def extract_from_next_data(html: str) -> Tuple[List[str], List[str]]:
    match = re.search(
        r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>',
        html,
        flags=re.DOTALL,
    )
    if not match:
        return [], []
    try:
        data = json.loads(match.group(1))
    except json.JSONDecodeError:
        return [], []

    urls: set[str] = set()
    slugs: set[str] = set()
    _walk_for_pdfs(data, urls, slugs)
    return list(urls), list(slugs)


# ── Estrategia 3: Páginas de detalle ───────────────────────────


def extract_detail_slugs(html: str) -> List[str]:
    pattern = r'/trabajos/([a-zA-Z0-9\-_]+?)(?=["\'/?#\s])'
    matches = re.findall(pattern, html)
    seen: set[str] = set()
    unique: List[str] = []
    for slug in matches:
        if slug and slug not in seen and len(slug) > 5:
            seen.add(slug)
            unique.append(slug)
    return unique


def fetch_pdfs_from_detail_page(slug: str, logger: logging.Logger) -> List[str]:
    """Devuelve TODAS las URLs de PDF que aparezcan en la página de detalle."""
    detail_url = f"{DETAIL_BASE_URL}/{slug}"
    try:
        response = requests.get(detail_url, headers=HEADERS, timeout=TIMEOUT_DETAIL)
        response.raise_for_status()
    except requests.RequestException as e:
        logger.debug(f"No se pudo acceder al detalle {slug}: {e}")
        return []

    detail_html = response.text
    found: set[str] = set()
    found.update(extract_direct_urls(detail_html))
    urls_nd, _ = extract_from_next_data(detail_html)
    found.update(urls_nd)
    return sorted(found)


def fetch_pdfs_concurrently(
    slugs: List[str],
    logger: logging.Logger,
    max_workers: int = 5,
) -> List[str]:
    if not slugs:
        return []
    all_urls: List[str] = []
    pages_with_pdfs = 0
    logger.info(f"Resolviendo {len(slugs)} páginas de detalle...")
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(fetch_pdfs_from_detail_page, s, logger): s
                   for s in slugs}
        for i, future in enumerate(as_completed(futures), 1):
            urls = future.result()
            if urls:
                pages_with_pdfs += 1
                all_urls.extend(urls)
            if i % 20 == 0:
                logger.info(f"   Progreso detalle: {i}/{len(slugs)} resueltas")
    logger.info(
        f"   Detalle: {pages_with_pdfs}/{len(slugs)} páginas con PDF "
        f"({len(all_urls)} URLs totales)"
    )
    return all_urls


# ── Filtrado ───────────────────────────────────────────────────


def _clean_filename(url_or_name: str) -> str:
    cleaned = url_or_name.split("?", 1)[0].split("#", 1)[0]
    return Path(cleaned).name


def _tokenize(stem: str) -> set[str]:
    return set(t for t in re.split(r"[-_\s.]+", stem.lower()) if t)


def is_memoria_final(
    filename: str,
    strict_year: bool = False,
    excluded_keywords: tuple[str, ...] = DEFAULT_EXCLUDED_KEYWORDS,
) -> Tuple[bool, str]:
    """Devuelve (es_memoria, motivo_si_no). Filtro por tokens completos."""
    name = _clean_filename(filename)
    lower = name.lower()

    if not lower.endswith(".pdf"):
        return False, "no termina en .pdf"

    if excluded_keywords:
        stem = Path(name).stem
        tokens = _tokenize(stem)
        matched = tokens & set(kw.lower() for kw in excluded_keywords)
        if matched:
            return False, f"token excluido: {sorted(matched)[0]!r}"

    if strict_year:
        stem = Path(name).stem
        if not re.search(r"-\d{4}$", stem.lower()):
            return False, "sin formato `-YYYY.pdf`"

    return True, ""


def filter_and_dedupe(
    urls: Iterable[str],
    strict_year: bool = False,
    excluded_keywords: tuple[str, ...] = DEFAULT_EXCLUDED_KEYWORDS,
    logger: logging.Logger | None = None,
) -> List[Tuple[str, str]]:
    seen: set[str] = set()
    result: List[Tuple[str, str]] = []
    rejection_count: dict[str, int] = {}
    rejection_examples: list[Tuple[str, str]] = []

    for url in urls:
        if url in seen:
            continue
        seen.add(url)
        filename = _clean_filename(url)
        ok, reason = is_memoria_final(
            filename,
            strict_year=strict_year,
            excluded_keywords=excluded_keywords,
        )
        if not ok:
            rejection_count[reason] = rejection_count.get(reason, 0) + 1
            if len(rejection_examples) < 5:
                rejection_examples.append((filename, reason))
            continue
        result.append((filename, url))

    if logger and rejection_count:
        total = sum(rejection_count.values())
        logger.info(f"   Rechazados por filtro: {total}")
        for reason, count in sorted(rejection_count.items(), key=lambda x: -x[1]):
            logger.info(f"     - {reason}: {count}")
        logger.info(f"   Ejemplos rechazados:")
        for fn, reason in rejection_examples:
            logger.info(f"     - {fn}  ({reason})")

    return result


# ── Extractor principal ────────────────────────────────────────


def extract_pdf_urls_from_html(
    html_file: Path,
    fetch_detail: bool,
    logger: logging.Logger,
    strict_year: bool = False,
    excluded_keywords: tuple[str, ...] = DEFAULT_EXCLUDED_KEYWORDS,
) -> List[Tuple[str, str]]:
    html = html_file.read_text(encoding="utf-8")

    candidates: set[str] = set()

    direct = extract_direct_urls(html)
    logger.info(f"   Estrategia 1 (URL directa): {len(direct)} URLs")
    candidates.update(direct)

    nd_urls, nd_slugs = extract_from_next_data(html)
    logger.info(
        f"   Estrategia 2 (NEXT_DATA): {len(nd_urls)} URLs, {len(nd_slugs)} slugs"
    )
    candidates.update(nd_urls)

    detail_slugs = extract_detail_slugs(html)
    logger.info(f"   Estrategia 3 (slugs /trabajos/): {len(detail_slugs)} slugs")

    all_slugs = list(set(detail_slugs) | set(nd_slugs))

    if all_slugs and fetch_detail:
        resolved = fetch_pdfs_concurrently(all_slugs, logger)
        candidates.update(resolved)
    elif all_slugs and not fetch_detail:
        logger.info(
            "   (--no-fetch-detail activo: no se visitarán páginas de detalle)"
        )

    logger.info(f"   Candidatos brutos (deduplicados): {len(candidates)}")
    filtered = filter_and_dedupe(
        candidates,
        strict_year=strict_year,
        excluded_keywords=excluded_keywords,
        logger=logger,
    )

    if not filtered and candidates:
        logger.warning("")
        logger.warning("Todos los PDFs fueron descartados por el filtro.")
        logger.warning(
            "Si los nombres son legítimos, ejecutá sin --exclude-keywords."
        )

    return filtered


# ── Persistencia ───────────────────────────────────────────────


def load_progress(progress_file: Path) -> dict:
    if progress_file.exists():
        try:
            return json.loads(progress_file.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            pass
    return {"downloaded": [], "failed": [], "last_index": 0}


def save_progress(progress: dict, progress_file: Path) -> None:
    progress_file.parent.mkdir(parents=True, exist_ok=True)
    progress_file.write_text(
        json.dumps(progress, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


# ── Descarga ───────────────────────────────────────────────────


def download_pdf(
    url: str,
    filename: str,
    output_dir: Path,
    timeout: int = TIMEOUT_GET,
    retry_count: int = 3,
) -> bool:
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / filename

    if output_path.exists() and output_path.stat().st_size > 1000:
        return True

    try:
        head = requests.head(url, headers=HEADERS, timeout=TIMEOUT_HEAD,
                             allow_redirects=True)
        if head.status_code == 404:
            return False
    except requests.RequestException:
        pass

    for attempt in range(retry_count):
        try:
            response = requests.get(url, headers=HEADERS, stream=True,
                                    timeout=timeout)
            if response.status_code == 404:
                return False
            response.raise_for_status()

            content_length = response.headers.get("content-length")
            if content_length and int(content_length) < 1000:
                continue

            with open(output_path, "wb") as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)

            if output_path.stat().st_size < 1000:
                output_path.unlink(missing_ok=True)
                continue

            return True

        except Exception:
            if attempt == retry_count - 1:
                output_path.unlink(missing_ok=True)
                return False
            sleep(2 ** attempt)

    return False


# ── CLI ────────────────────────────────────────────────────────


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Descarga trabajos finales desde FIUBA-Conecta",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Procedimiento previo:\n"
            "  1. Abrir https://fiuba-conecta.vercel.app/ en Chrome.\n"
            "  2. Ctrl+S -> guardar como data/exec.html (página completa).\n"
            "  3. python scripts/download_pdfs.py\n"
        ),
    )
    parser.add_argument("--html", type=Path, default=DEFAULT_HTML)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--max", type=int, default=None)
    parser.add_argument("--delay", type=float, default=0.5)
    parser.add_argument("--reset", action="store_true")
    parser.add_argument("--no-fetch-detail", action="store_true")
    parser.add_argument("--strict-year", action="store_true",
                        help="Exigir formato `*-YYYY.pdf` (HTMLs antiguos)")
    parser.add_argument("--exclude-keywords", type=str, default="",
                        help="Lista separada por comas de tokens a excluir. "
                             "Ej: presentacion,informe,anexo")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    logger = setup_logging(DEFAULT_LOG)

    logger.info("=" * 70)
    logger.info("FIUBA-CONECTA - DESCARGA DE TRABAJOS FINALES")
    logger.info("=" * 70)
    logger.info(f"HTML:    {args.html}")
    logger.info(f"Salida:  {args.output_dir}")

    if not args.html.exists():
        logger.error(f"❌ No se encuentra el archivo {args.html}")
        logger.info("")
        logger.info("Procedimiento:")
        logger.info("  1. Abrir https://fiuba-conecta.vercel.app/ en Chrome")
        logger.info("  2. Esperar que carguen todos los trabajos (scrollear)")
        logger.info(f"  3. Ctrl+S -> guardar como '{args.html}' (página completa)")
        logger.info("  4. Volver a ejecutar este script")
        sys.exit(1)

    if args.reset and DEFAULT_PROGRESS.exists():
        DEFAULT_PROGRESS.unlink()
        logger.info("Progreso reseteado")

    logger.info("Extrayendo URLs de PDFs (3 estrategias)...")
    progress = load_progress(DEFAULT_PROGRESS)

    excluded = tuple(
        kw.strip().lower()
        for kw in args.exclude_keywords.split(",")
        if kw.strip()
    ) if args.exclude_keywords else DEFAULT_EXCLUDED_KEYWORDS
    if excluded:
        logger.info(f"Exclusiones activas: {excluded}")
    else:
        logger.info("Sin exclusiones (todos los PDFs válidos serán descargados)")

    try:
        pdf_urls = extract_pdf_urls_from_html(
            args.html,
            fetch_detail=not args.no_fetch_detail,
            logger=logger,
            strict_year=args.strict_year,
            excluded_keywords=excluded,
        )
        logger.info(f"Memorias finales detectadas: {len(pdf_urls)}")

        if not pdf_urls:
            logger.error("No se pudo extraer ninguna memoria del HTML.")
            logger.info("Verificá que el HTML esté completo (scrollear hasta el final).")
            sys.exit(1)

        if args.max:
            pdf_urls = pdf_urls[: args.max]
            logger.info(f"Limitando a primeras {args.max} memorias")

        successful = len(progress.get("downloaded", []))
        failed = len(progress.get("failed", []))
        logger.info(f"Progreso anterior: {successful} exitosas, {failed} fallidas")

        for i, (filename, url) in enumerate(pdf_urls):
            if filename in progress["downloaded"]:
                continue
            if filename in progress["failed"]:
                continue

            logger.info(f"[{i+1}/{len(pdf_urls)}] {filename}")

            if download_pdf(url, filename, args.output_dir):
                successful += 1
                progress["downloaded"].append(filename)
                size_kb = (args.output_dir / filename).stat().st_size // 1024
                logger.info(f"  OK ({size_kb} KB)")
            else:
                failed += 1
                progress["failed"].append(filename)
                logger.error(f"  FALLÓ tras reintentos")

            if (i + 1) % 10 == 0:
                progress["last_index"] = i + 1
                save_progress(progress, DEFAULT_PROGRESS)

            sleep(args.delay)

        progress["last_index"] = len(pdf_urls)
        save_progress(progress, DEFAULT_PROGRESS)

        logger.info("=" * 70)
        logger.info(f"COMPLETADO · Exitosas: {successful} · Fallidas: {failed}")
        logger.info(f"Guardado en: {args.output_dir.resolve()}")
        logger.info("=" * 70)

    except Exception as e:
        logger.error(f"Error crítico: {e}", exc_info=True)
        save_progress(progress, DEFAULT_PROGRESS)


if __name__ == "__main__":
    main()
