# ============================================================
# src/document_loader.py
# Carga y prepara documentos para procesamiento OCR
# Soporta: PDF, JPG, PNG, imágenes escaneadas
# Autor: Hector | Máster IA y Machine Learning
# ============================================================

import os
from pathlib import Path
from PIL import Image
import fitz  # PyMuPDF
from pdf2image import convert_from_path
from typing import List
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.settings import PDF_DPI


# -----------------------------------------------------------
# TIPOS DE ARCHIVO SOPORTADOS
# -----------------------------------------------------------
EXTENSIONES_IMAGEN = {".jpg", ".jpeg", ".png", ".bmp", ".tiff", ".tif"}
EXTENSIONES_PDF = {".pdf"}


def cargar_documento(ruta_archivo: str) -> dict:
    """
    Función principal de carga. Detecta el tipo de archivo
    y lo convierte a una lista de imágenes PIL listas para OCR.

    Parámetros:
        ruta_archivo: Ruta completa al archivo a procesar

    Retorna:
        dict con:
            - 'paginas': lista de objetos PIL.Image
            - 'tipo_archivo': 'pdf' o 'imagen'
            - 'nombre_archivo': nombre base del archivo
            - 'total_paginas': cantidad de páginas/imágenes
            - 'texto_pdf': texto extraído directamente del PDF (si aplica)
    """
    ruta = Path(ruta_archivo)

    if not ruta.exists():
        raise FileNotFoundError(f"No se encontró el archivo: {ruta_archivo}")

    extension = ruta.suffix.lower()

    if extension in EXTENSIONES_PDF:
        return _cargar_pdf(ruta_archivo)
    elif extension in EXTENSIONES_IMAGEN:
        return _cargar_imagen(ruta_archivo)
    else:
        raise ValueError(
            f"Formato no soportado: {extension}. "
            f"Use PDF, JPG, PNG u otros formatos de imagen."
        )


def _cargar_pdf(ruta_archivo: str) -> dict:
    """
    Carga un PDF y lo convierte a imágenes.
    También intenta extraer texto directamente si el PDF no es escaneado.

    Estrategia:
    1. Intentar extracción de texto con PyMuPDF (más rápido, para PDFs nativos)
    2. Convertir páginas a imagen con pdf2image (para PDFs escaneados o imagen)
    """
    texto_extraido = ""
    paginas_imagen = []

    # ----- Paso 1: Extraer texto directo con PyMuPDF -----
    try:
        doc = fitz.open(ruta_archivo)
        for pagina in doc:
            texto_extraido += pagina.get_text()
        doc.close()
    except Exception as e:
        print(f"[AVISO] No se pudo extraer texto directo del PDF: {e}")

    # ----- Paso 2: Convertir a imágenes para OCR -----
    try:
        paginas_imagen = convert_from_path(ruta_archivo, dpi=PDF_DPI)
    except Exception as e:
        print(f"[AVISO] No se pudo convertir PDF a imagen: {e}")
        # Si falla pdf2image, intentar con PyMuPDF
        try:
            doc = fitz.open(ruta_archivo)
            for pagina in doc:
                mat = fitz.Matrix(PDF_DPI / 72, PDF_DPI / 72)
                pix = pagina.get_pixmap(matrix=mat)
                img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                paginas_imagen.append(img)
            doc.close()
        except Exception as e2:
            raise RuntimeError(f"No se pudo procesar el PDF: {e2}")

    return {
        "paginas": paginas_imagen,
        "tipo_archivo": "pdf",
        "nombre_archivo": Path(ruta_archivo).name,
        "total_paginas": len(paginas_imagen),
        "texto_pdf": texto_extraido.strip()
    }


def _cargar_imagen(ruta_archivo: str) -> dict:
    """
    Carga una imagen directa (JPG, PNG, etc.) como objeto PIL.
    Convierte a RGB para asegurar compatibilidad con Tesseract.
    """
    try:
        img = Image.open(ruta_archivo).convert("RGB")
        return {
            "paginas": [img],
            "tipo_archivo": "imagen",
            "nombre_archivo": Path(ruta_archivo).name,
            "total_paginas": 1,
            "texto_pdf": ""
        }
    except Exception as e:
        raise RuntimeError(f"No se pudo abrir la imagen: {e}")


def obtener_info_archivo(ruta_archivo: str) -> dict:
    """
    Devuelve metadata básica de un archivo sin cargarlo completamente.
    Útil para validaciones previas en la interfaz Streamlit.
    """
    ruta = Path(ruta_archivo)
    return {
        "nombre": ruta.name,
        "extension": ruta.suffix.lower(),
        "tamano_kb": round(ruta.stat().st_size / 1024, 2) if ruta.exists() else 0,
        "existe": ruta.exists()
    }
