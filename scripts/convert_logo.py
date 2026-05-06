"""
Convierte el PDF del logo de FIUBA a PNG para usarlo en la interfaz.
Uso:
    python scripts/convert_logo.py "C:/ruta/al/logoFIUBA.pdf"

Si no se pasa ruta, busca en ubicaciones por defecto.

Autor: Juan Ruiz Otondo - CEIA FIUBA
"""

import sys
from pathlib import Path

import fitz  # PyMuPDF


DEFAULT_PATHS = [
    Path.home() / "Desktop" / "logoFIUBA.pdf",
    Path.home() / "Downloads" / "logoFIUBA.pdf",
]


def convert_pdf_to_png(pdf_path: Path, output_path: Path, dpi: int = 300) -> None:
    """Convierte la primera página del PDF a PNG."""
    doc = fitz.open(str(pdf_path))
    page = doc.load_page(0)

    # Matriz de zoom para alta resolución (dpi/72)
    zoom = dpi / 72
    matrix = fitz.Matrix(zoom, zoom)
    pix = page.get_pixmap(matrix=matrix, alpha=True)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    pix.save(str(output_path))
    doc.close()
    print(f"Logo convertido: {output_path} ({pix.width}x{pix.height} px)")


def main():
    project_root = Path(__file__).resolve().parent.parent
    output_path = project_root / "assets" / "logo_fiuba.png"

    # Buscar el PDF de origen
    if len(sys.argv) > 1:
        pdf_path = Path(sys.argv[1])
    else:
        pdf_path = None
        for default in DEFAULT_PATHS:
            if default.exists():
                pdf_path = default
                break

    if pdf_path is None or not pdf_path.exists():
        print("ERROR: No se encontró logoFIUBA.pdf")
        print("Uso: python scripts/convert_logo.py <ruta_al_pdf>")
        print(f"O coloque el archivo en: {DEFAULT_PATHS[0]}")
        sys.exit(1)

    print(f"Convirtiendo: {pdf_path}")
    convert_pdf_to_png(pdf_path, output_path)


if __name__ == "__main__":
    main()
