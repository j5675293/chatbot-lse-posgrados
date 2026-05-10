#!/usr/bin/env python3
"""
script.py
=========
Descarga las memorias (trabajos finales) del LSE-FIUBA publicadas en
FIUBA-Conecta (https://fiuba-conecta.vercel.app/) a partir del archivo
`exec.html` guardado manualmente desde el sitio.

ESTRATEGIA MULTI-CAPA (en cascada, se acumulan candidatos):
    1. URL DIRECTA   - patrón `lse-posgrados-files.fi.uba.ar/tesis/*.pdf`
                       (formato del HTML antiguo).
    2. NEXT_DATA     - bloque <script id="__NEXT_DATA__"> con el JSON
                       hidratado de Next.js (PDFs en `pdfUrl`, `archivo`,
                       `url`, `file`, `link` o slug + año).
    3. DETALLE       - enlaces `/trabajos/<slug>` apuntando a páginas de
                       detalle. Para cada slug se hace fetch de la página
                       y se busca el PDF en el HTML del detalle (URL
                       directa o `__NEXT_DATA__` interno).

Mantiene del script original:
    - Logging detallado a archivo y consola.
    - Reintentos con backoff exponencial.
    - Persistencia de progreso (descarga_progress.json).
    - Filtrado a memorias finales (`*-YYYY.pdf`, sin `plan`, `presentacion`,
      `informe`, `anexo`).

Uso:
    python script.py
    python script.py --max 50
    python script.py --reset
    python script.py --no-fetch-detail   # omite estrategia 3 (más rápido)

Autor: Juan Ruiz Otondo - CEIA FIUBA
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from time import sleep
from typing import Iterable, List, Tuple

import requests

# ── Configuración por defecto ─────────────────────────────────

HTML_FILE = "exec.html"
OUTPUT_DIR = "pdfs_memoria"
PROGRESS_FILE = "descarga_progress.json"
LOG_FILE = "descarga_pdfs.log"

PDF_BASE_URL = "https://lse-posgrados-files.fi.uba.ar/tesis"
DETAIL_BASE_URL = "https://fiuba-conecta.vercel.app/trabajos"

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/121.0 Safari/537.36"
)
HEADERS = {"User-Agent": USER_AGENT}

# Documentos auxiliares que NO son la memoria final del trabajo.
# Cada página de detalle de FIUBA-Conecta suele tener 5 documentos:
#   - Plan de Trabajo Final (propuesta inicial)             [PLAN]
#   - Presentación del Plan                                 [PRESENTACION]
#   - Informe de Avance                                     [INFORME / AVANCE]
#   - Presentación Final                                    [PRESENTACION]
#   - Memoria / Trabajo Final completo                      ← ESTE QUEREMOS
# El filtro tokeniza el nombre y rechaza si alguna palabra **completa**
# (no substring) coincide con la lista de exclusión, así no descartamos
# por error nombres como "planificacion" o "informatica".
DEFAULT_EXCLUDED_KEYWORDS: tuple[str, ...] = (
    "plan",
    "presentacion",
    "presentación",
    "informe",
    "avance",
    "anexo",
    "anexos",
)

# Timeouts ajustados para que cada operación termine entre 2-10 segundos
TIMEOUT_HEAD = 5
TIMEOUT_GET = 30
TIMEOUT_DETAIL = 8


# ── Logging ────────────────────────────────────────────────────


def setup_logging() -> logging.Logger:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(LOG_FILE, encoding="utf-8"),
            logging.StreamHandler(),
        ],
        force=True,
    )
    return logging.getLogger(__name__)


# ── Estrategia 1: URLs directas ────────────────────────────────


def extract_direct_urls(html: str) -> List[str]:
    """Patrón clásico: lse-posgrados-files.fi.uba.ar/tesis/*.pdf"""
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
    """Recorrer recursivamente un JSON buscando PDFs y slugs."""
    if isinstance(node, dict):
        for key, value in node.items():
            # PDFs explícitos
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
                # Campos típicos con slug
                elif key.lower() in ("slug", "permalink", "id", "url-slug"):
                    if re.match(r"^[a-zA-Z0-9\-_]+$", value):
                        slugs.add(value)
            else:
                _walk_for_pdfs(value, urls, slugs)
    elif isinstance(node, list):
        for item in node:
            _walk_for_pdfs(item, urls, slugs)


def extract_from_next_data(html: str) -> Tuple[List[str], List[str]]:
    """Devuelve (urls_de_pdfs, slugs_detectados) parseando __NEXT_DATA__."""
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
    """Extrae slugs de enlaces /trabajos/<slug> en el HTML."""
    pattern = r'/trabajos/([a-zA-Z0-9\-_]+?)(?=["\'/?#\s])'
    matches = re.findall(pattern, html)
    # Remover duplicados manteniendo orden
    seen: set[str] = set()
    unique: List[str] = []
    for slug in matches:
        if slug and slug not in seen and len(slug) > 5:  # filtro de slugs muy cortos
            seen.add(slug)
            unique.append(slug)
    return unique


def fetch_pdfs_from_detail_page(slug: str, logger: logging.Logger) -> List[str]:
    """Visita la página de detalle y devuelve TODAS las URLs de PDF que encuentre.

    Algunas páginas pueden contener varios documentos (ej: el plan + la
    memoria final). Devolvemos todas las que matcheen para que el filtrado
    posterior decida cuál(es) descargar.
    """
    detail_url = f"{DETAIL_BASE_URL}/{slug}"
    try:
        response = requests.get(detail_url, headers=HEADERS, timeout=TIMEOUT_DETAIL)
        response.raise_for_status()
    except requests.RequestException as e:
        logger.debug(f"No se pudo acceder al detalle {slug}: {e}")
        return []

    detail_html = response.text
    found: set[str] = set()

    # 1) Patrón de URL directa en el HTML
    found.update(extract_direct_urls(detail_html))

    # 2) __NEXT_DATA__ del detalle
    urls_nd, _ = extract_from_next_data(detail_html)
    found.update(urls_nd)

    return sorted(found)


def fetch_pdfs_concurrently(
    slugs: List[str],
    logger: logging.Logger,
    max_workers: int = 5,
) -> List[str]:
    """Resuelve PDFs de varias páginas de detalle en paralelo."""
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


# ── Filtrado y deduplicación ───────────────────────────────────


def _clean_filename(url_or_name: str) -> str:
    """Devuelve el nombre del archivo sin query string ni fragment."""
    cleaned = url_or_name.split("?", 1)[0].split("#", 1)[0]
    return Path(cleaned).name


def _tokenize(stem: str) -> set[str]:
    """Parte un nombre de archivo en tokens (palabras completas).

    Ejemplo:
        'desarrollo-de-planificacion-2024' -> {'desarrollo','de','planificacion','2024'}
    Esto permite distinguir 'plan' (palabra) de 'planificacion' (substring).
    """
    return set(t for t in re.split(r"[-_\s.]+", stem.lower()) if t)


def is_memoria_final(
    filename: str,
    strict_year: bool = False,
    excluded_keywords: tuple[str, ...] = DEFAULT_EXCLUDED_KEYWORDS,
) -> Tuple[bool, str]:
    """Devuelve (es_memoria, motivo_si_no).

    Filtros:
      - Debe terminar en .pdf
      - Si excluded_keywords no está vacío: rechaza si algún token completo
        del filename coincide (ej: `anexo`). Tokeniza por -, _, ., espacio
        para evitar falsos positivos por substrings (`plan` vs `planificacion`).
      - Si strict_year=True: exige sufijo `-YYYY.pdf`.
    """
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
    """Filtra y deduplica. Si se pasa logger, reporta motivos de rechazo."""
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
        for reason, count in sorted(
            rejection_count.items(), key=lambda x: -x[1]
        ):
            logger.info(f"     - {reason}: {count}")
        logger.info(f"   Ejemplos rechazados:")
        for fn, reason in rejection_examples:
            logger.info(f"     - {fn}  ({reason})")

    return result


# ── Extractor principal ────────────────────────────────────────


def extract_pdf_urls_from_html(
    html_file: str,
    fetch_detail: bool,
    logger: logging.Logger,
    strict_year: bool = False,
    excluded_keywords: tuple[str, ...] = DEFAULT_EXCLUDED_KEYWORDS,
) -> List[Tuple[str, str]]:
    """Combina las 3 estrategias y devuelve (filename, url) deduplicado."""
    with open(html_file, "r", encoding="utf-8") as f:
        html = f.read()

    candidates: set[str] = set()

    # 1. URLs directas
    direct = extract_direct_urls(html)
    logger.info(f"   Estrategia 1 (URL directa): {len(direct)} URLs")
    candidates.update(direct)

    # 2. NEXT_DATA
    nd_urls, nd_slugs = extract_from_next_data(html)
    logger.info(
        f"   Estrategia 2 (NEXT_DATA): {len(nd_urls)} URLs, {len(nd_slugs)} slugs"
    )
    candidates.update(nd_urls)

    # 3. Detalle
    detail_slugs = extract_detail_slugs(html)
    logger.info(f"   Estrategia 3 (slugs /trabajos/): {len(detail_slugs)} slugs")

    # Combinar slugs (de NEXT_DATA + detalle) y resolver via fetch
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


# ── Persistencia de progreso ───────────────────────────────────


def load_progress(progress_file: str = PROGRESS_FILE) -> dict:
    if os.path.exists(progress_file):
        try:
            with open(progress_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError:
            pass
    return {"downloaded": [], "failed": [], "last_index": 0}


def save_progress(progress: dict, progress_file: str = PROGRESS_FILE) -> None:
    with open(progress_file, "w", encoding="utf-8") as f:
        json.dump(progress, f, indent=2, ensure_ascii=False)


# ── Descarga ───────────────────────────────────────────────────


def download_pdf(
    url: str,
    filename: str,
    output_dir: str = OUTPUT_DIR,
    timeout: int = TIMEOUT_GET,
    retry_count: int = 3,
) -> bool:
    """Descarga un PDF con HEAD-check, reintentos y backoff exponencial."""
    Path(output_dir).mkdir(exist_ok=True)
    output_path = Path(output_dir) / filename

    if output_path.exists() and output_path.stat().st_size > 1000:
        return True

    # HEAD-check rápido para evitar GETs sobre 404
    try:
        head = requests.head(url, headers=HEADERS, timeout=TIMEOUT_HEAD,
                             allow_redirects=True)
        if head.status_code == 404:
            return False
    except requests.RequestException:
        pass  # seguimos con GET de todos modos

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
                output_path.unlink()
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
        description="Descarga memorias de FIUBA-Conecta desde exec.html",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Procedimiento previo:\n"
            "  1. Abrir https://fiuba-conecta.vercel.app/ en Chrome.\n"
            "  2. Esperar a que cargue todo (scrollear).\n"
            "  3. Ctrl+S -> guardar como exec.html (página completa).\n"
            "  4. python script.py\n"
        ),
    )
    parser.add_argument("--html", default=HTML_FILE,
                        help=f"HTML de entrada (default: {HTML_FILE})")
    parser.add_argument("--output-dir", default=OUTPUT_DIR,
                        help=f"Directorio de salida (default: {OUTPUT_DIR})")
    parser.add_argument("--max", type=int, default=None,
                        help="Máximo de PDFs a descargar")
    parser.add_argument("--delay", type=float, default=0.5,
                        help="Pausa entre descargas (default: 0.5s)")
    parser.add_argument("--reset", action="store_true",
                        help="Borrar progreso previo y empezar de cero")
    parser.add_argument("--no-fetch-detail", action="store_true",
                        help="Omitir estrategia 3 (no visita páginas de detalle)")
    parser.add_argument("--strict-year", action="store_true",
                        help="Exigir formato `*-YYYY.pdf` (HTMLs antiguos). "
                             "Por defecto se aceptan todos los PDFs no auxiliares.")
    parser.add_argument("--exclude-keywords", type=str, default="",
                        help="Lista separada por comas de palabras (tokens "
                             "completos) cuyos PDFs deben excluirse. "
                             "Ej: --exclude-keywords presentacion,informe,anexo")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    logger = setup_logging()

    logger.info("=" * 60)
    logger.info("FIUBA-CONECTA - DESCARGA DE TRABAJOS FINALES")
    logger.info("=" * 60)

    if not os.path.exists(args.html):
        logger.error(f"❌ No se encuentra el archivo {args.html}")
        logger.info("")
        logger.info("Procedimiento:")
        logger.info("  1. Abrir https://fiuba-conecta.vercel.app/ en Chrome")
        logger.info("  2. Esperar a que cargue todo (scrollear)")
        logger.info(f"  3. Ctrl+S -> guardar como '{args.html}' (página completa)")
        logger.info("  4. python script.py")
        return

    if args.reset and os.path.exists(PROGRESS_FILE):
        os.remove(PROGRESS_FILE)
        logger.info("🔄 Progreso reseteado")

    logger.info("Extrayendo URLs de PDFs (3 estrategias)...")
    progress = load_progress()

    # Parsear lista de exclusiones del usuario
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
        logger.info(f"Trabajos finales detectados: {len(pdf_urls)}")

        if not pdf_urls:
            logger.error("No se pudo extraer ningún trabajo final del HTML.")
            logger.info("")
            logger.info("Posibles causas:")
            logger.info("  - El HTML está incompleto (no se cargó todo el listado)")
            logger.info("  - FIUBA-Conecta cambió su estructura")
            logger.info("  - Si pasaste --strict-year, probá sin ese flag")
            logger.info("  - Si pasaste --exclude-keywords, probá sin ese flag")
            return

        if args.max:
            pdf_urls = pdf_urls[: args.max]
            logger.info(f"🔢 Limitando a primeras {args.max} memorias")

        start_index = progress.get("last_index", 0)
        successful = len(progress.get("downloaded", []))
        failed = len(progress.get("failed", []))

        logger.info(f"📊 Progreso anterior: {successful} exitosas, {failed} fallidas")
        if start_index > 0:
            logger.info(f"🔄 Continuando desde el archivo #{start_index + 1}")

        # ── Descarga ─────────────────────────────────
        for i in range(len(pdf_urls)):
            filename, url = pdf_urls[i]

            if filename in progress["downloaded"]:
                continue
            if filename in progress["failed"]:
                continue

            logger.info(f"⬇️  [{i+1}/{len(pdf_urls)}] Descargando {filename}...")

            if download_pdf(url, filename, args.output_dir):
                successful += 1
                progress["downloaded"].append(filename)
                size_kb = (Path(args.output_dir) / filename).stat().st_size // 1024
                logger.info(f"✅ {filename} ({size_kb} KB)")
            else:
                failed += 1
                progress["failed"].append(filename)
                logger.error(f"❌ Error descargando {filename}")

            if (i + 1) % 10 == 0:
                progress["last_index"] = i + 1
                save_progress(progress)
                logger.info(f"💾 Progreso guardado - {successful} OK / {failed} fallidas")

            sleep(args.delay)

        progress["last_index"] = len(pdf_urls)
        save_progress(progress)

        logger.info("=" * 60)
        logger.info("🎉 Descarga completada:")
        logger.info(f"   • Exitosas: {successful}")
        logger.info(f"   • Fallidas: {failed}")
        logger.info(f"   • Total procesados: {len(pdf_urls)}")
        logger.info(f"   • Archivos guardados en: {os.path.abspath(args.output_dir)}")

        if progress.get("failed"):
            logger.info("\n❌ Archivos que fallaron:")
            for f in progress["failed"][:10]:
                logger.info(f"   - {f}")
            if len(progress["failed"]) > 10:
                logger.info(f"   ... y {len(progress['failed']) - 10} más")

    except Exception as e:
        logger.error(f"💥 Error crítico: {e}", exc_info=True)
        save_progress(progress)


if __name__ == "__main__":
    main()
