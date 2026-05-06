"""
Descargador de PDFs (memorias de tesis) desde el sitio FIUBA-Conecta.
Detecta automáticamente las URLs en el HTML y guarda los PDFs en data/raw/.

Uso:
    python scripts/download_pdfs.py
    python scripts/download_pdfs.py --output-dir data/raw --max 50
    python scripts/download_pdfs.py --source-url https://fiuba-conecta.vercel.app/

Autor: Juan Ruiz Otondo - CEIA FIUBA
Adaptado del script original de descarga de FIUBA-Conecta.
"""

import argparse
import json
import logging
import os
import re
import sys
from pathlib import Path
from time import sleep
from typing import Optional

import requests

# Permitir ejecutar desde la raíz del proyecto
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from config.settings import Settings  # noqa: E402

logger = logging.getLogger(__name__)


def setup_logging(log_file: Path) -> None:
    log_file.parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[
            logging.FileHandler(str(log_file), encoding="utf-8"),
            logging.StreamHandler(),
        ],
        force=True,
    )


def fetch_html(source_url: str, timeout: int = 30) -> str:
    """Descarga el HTML del sitio fuente."""
    logger.info(f"Descargando HTML de: {source_url}")
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
        )
    }
    response = requests.get(source_url, headers=headers, timeout=timeout)
    response.raise_for_status()
    return response.text


def extract_pdf_urls(html: str, base_url: str) -> list[tuple[str, str]]:
    """Extrae URLs de PDFs (memorias) del HTML.

    Filtra solo memorias finales (PDFs que terminan en `-YYYY.pdf`)
    excluyendo planes, presentaciones e informes.
    """
    base_pattern = re.escape(base_url.rstrip("/"))
    pattern = rf"{base_pattern}\\?/?([^\"'\\\s]+\.pdf)"
    matches = re.findall(pattern, html, flags=re.IGNORECASE)

    pdf_urls: list[tuple[str, str]] = []
    seen: set[str] = set()

    for match in matches:
        clean_path = match.replace("\\/", "/").replace("\\", "")
        full_url = f"{base_url.rstrip('/')}/{clean_path}"
        filename = Path(clean_path).name

        if full_url in seen:
            continue
        seen.add(full_url)

        # Filtrar a "memorias" (terminan en YYYY.pdf, sin keywords excluyentes)
        if not re.search(r"-\d{4}\.pdf$", filename):
            continue
        excluded_keywords = ["plan", "presentacion", "presentación", "informe"]
        if any(kw in filename.lower() for kw in excluded_keywords):
            continue

        pdf_urls.append((filename, full_url))

    return pdf_urls


def load_progress(progress_file: Path) -> dict:
    if progress_file.exists():
        try:
            with open(progress_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError:
            pass
    return {"downloaded": [], "failed": [], "last_index": 0}


def save_progress(progress: dict, progress_file: Path) -> None:
    progress_file.parent.mkdir(parents=True, exist_ok=True)
    with open(progress_file, "w", encoding="utf-8") as f:
        json.dump(progress, f, indent=2, ensure_ascii=False)


def download_pdf(
    url: str,
    filename: str,
    output_dir: Path,
    timeout: int = 60,
    retries: int = 3,
) -> bool:
    """Descarga un PDF con reintentos y backoff exponencial."""
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / filename

    if output_path.exists() and output_path.stat().st_size > 1000:
        return True

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 Chrome/120.0 Safari/537.36"
        )
    }

    for attempt in range(retries):
        try:
            response = requests.get(url, headers=headers, stream=True, timeout=timeout)
            response.raise_for_status()

            with open(output_path, "wb") as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)

            if output_path.stat().st_size < 1000:
                output_path.unlink(missing_ok=True)
                logger.warning(f"Archivo muy pequeño, descartado: {filename}")
                continue

            return True

        except Exception as e:
            logger.warning(f"Intento {attempt + 1}/{retries} falló para {filename}: {e}")
            if attempt < retries - 1:
                sleep(2 ** attempt)
            else:
                output_path.unlink(missing_ok=True)
                return False

    return False


def parse_args():
    parser = argparse.ArgumentParser(
        description="Descarga PDFs (memorias) desde FIUBA-Conecta"
    )
    parser.add_argument(
        "--source-url",
        type=str,
        default=None,
        help="URL del sitio HTML fuente (default: PDF_SOURCE_URL del .env)",
    )
    parser.add_argument(
        "--base-url",
        type=str,
        default=None,
        help="URL base de los PDFs (default: PDF_BASE_URL del .env)",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="data/raw",
        help="Directorio de salida",
    )
    parser.add_argument(
        "--max",
        type=int,
        default=None,
        help="Máximo de PDFs a descargar (default: todos)",
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=0.5,
        help="Pausa entre descargas en segundos",
    )
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Resetea el progreso y vuelve a descargar todo",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    settings = Settings()

    source_url = args.source_url or settings.PDF_SOURCE_URL
    base_url = args.base_url or settings.PDF_BASE_URL
    output_dir = Path(args.output_dir)
    progress_file = output_dir.parent / "download_progress.json"
    log_file = output_dir.parent / "download.log"

    setup_logging(log_file)

    logger.info("=" * 70)
    logger.info("DESCARGADOR DE PDFS - LSE-FIUBA / FIUBA-Conecta")
    logger.info("=" * 70)
    logger.info(f"Fuente HTML: {source_url}")
    logger.info(f"Base PDFs:   {base_url}")
    logger.info(f"Salida:      {output_dir.resolve()}")

    if args.reset and progress_file.exists():
        progress_file.unlink()
        logger.info("Progreso reseteado")

    # 1. Descargar HTML del sitio
    try:
        html = fetch_html(source_url)
        logger.info(f"HTML descargado ({len(html)} chars)")
    except Exception as e:
        logger.error(f"No se pudo descargar el HTML: {e}")
        logger.info("Sugerencia: si el sitio requiere JavaScript, guarda el HTML "
                    "manualmente y poné el archivo en data/exec.html")
        # Plan B: usar archivo HTML local si existe
        local_html = Path("data/exec.html")
        if local_html.exists():
            html = local_html.read_text(encoding="utf-8")
            logger.info(f"Usando HTML local: {local_html}")
        else:
            sys.exit(1)

    # 2. Extraer URLs de PDFs
    pdf_urls = extract_pdf_urls(html, base_url)
    logger.info(f"PDFs detectados: {len(pdf_urls)}")

    if not pdf_urls:
        logger.warning("No se encontraron PDFs en el HTML.")
        logger.info(f"Patrón buscado: {base_url}*.pdf con formato '*-YYYY.pdf'")
        sys.exit(1)

    if args.max:
        pdf_urls = pdf_urls[: args.max]
        logger.info(f"Limitando a primeros {args.max} PDFs")

    # 3. Descargar con manejo de progreso
    progress = load_progress(progress_file)
    successful = len(progress.get("downloaded", []))
    failed = len(progress.get("failed", []))

    logger.info(f"Progreso anterior: {successful} exitosas, {failed} fallidas")

    for i, (filename, url) in enumerate(pdf_urls):
        if filename in progress["downloaded"]:
            logger.debug(f"[{i+1}/{len(pdf_urls)}] {filename} ya descargado")
            continue

        logger.info(f"[{i+1}/{len(pdf_urls)}] Descargando: {filename}")

        if download_pdf(url, filename, output_dir):
            progress["downloaded"].append(filename)
            successful += 1
            logger.info(f"  OK ({(output_dir / filename).stat().st_size // 1024} KB)")
        else:
            progress["failed"].append(filename)
            failed += 1
            logger.error(f"  FALLÓ tras reintentos")

        # Guardar progreso cada 10
        if (i + 1) % 10 == 0:
            progress["last_index"] = i + 1
            save_progress(progress, progress_file)

        sleep(args.delay)

    # Guardar progreso final
    progress["last_index"] = len(pdf_urls)
    save_progress(progress, progress_file)

    logger.info("=" * 70)
    logger.info(f"DESCARGA COMPLETADA")
    logger.info(f"  Exitosas: {successful}")
    logger.info(f"  Fallidas: {failed}")
    logger.info(f"  Total:    {len(pdf_urls)}")
    logger.info(f"  Guardado: {output_dir.resolve()}")
    logger.info("=" * 70)


if __name__ == "__main__":
    main()
