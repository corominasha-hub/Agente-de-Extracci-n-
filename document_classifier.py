# ============================================================
# src/ocr_engine.py
# Motor de OCR para extracción de texto de imágenes y PDFs
# Implementación actual: pytesseract (local)
# Preparado para integración con Google Vision AI
# Autor: Hector | Máster IA y Machine Learning
# ============================================================

import os
import pytesseract
import cv2
import numpy as np
from PIL import Image
from typing import List, Optional
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.settings import TESSERACT_LANG, TESSERACT_CMD, GOOGLE_VISION_ENABLED


# Configurar ruta de Tesseract si se especificó en settings
if TESSERACT_CMD:
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_CMD


# ============================================================
# MOTOR PRINCIPAL OCR (pytesseract - local)
# ============================================================

def extraer_texto_ocr(paginas: List[Image.Image], texto_previo: str = "") -> dict:
    """
    Extrae texto de una lista de imágenes PIL usando OCR.

    Si el PDF ya tenía texto extraído directamente (texto_previo),
    lo prioriza para evitar pérdida de calidad por OCR innecesario.

    Parámetros:
        paginas: Lista de objetos PIL.Image
        texto_previo: Texto ya extraído del PDF de forma nativa (si existe)

    Retorna:
        dict con:
            - 'texto_completo': texto unificado de todas las páginas
            - 'texto_por_pagina': lista con el texto de cada página
            - 'metodo': método usado ('pdf_nativo' o 'ocr')
            - 'confianza_promedio': confianza promedio del OCR (0-100)
    """

    # Si el PDF ya tenía texto legible, usarlo directamente
    if texto_previo and len(texto_previo.strip()) > 100:
        return {
            "texto_completo": texto_previo,
            "texto_por_pagina": [texto_previo],
            "metodo": "pdf_nativo",
            "confianza_promedio": 95.0
        }

    # Si no, aplicar OCR sobre las imágenes
    textos_paginas = []
    confianzas = []

    for i, pagina in enumerate(paginas):
        try:
            # Preprocesar imagen para mejorar la calidad del OCR
            imagen_procesada = _preprocesar_imagen(pagina)

            # Extraer texto con datos de confianza
            datos = pytesseract.image_to_data(
                imagen_procesada,
                lang=TESSERACT_LANG,
                output_type=pytesseract.Output.DICT
            )

            # Filtrar palabras con confianza > 0
            palabras = [
                datos["text"][j]
                for j in range(len(datos["text"]))
                if int(datos["conf"][j]) > 0 and datos["text"][j].strip()
            ]
            confs = [
                int(datos["conf"][j])
                for j in range(len(datos["conf"]))
                if int(datos["conf"][j]) > 0 and datos["text"][j].strip()
            ]

            texto_pagina = " ".join(palabras)
            textos_paginas.append(texto_pagina)

            if confs:
                confianzas.append(sum(confs) / len(confs))

            print(f"[OCR] Página {i+1} procesada — {len(palabras)} palabras extraídas")

        except Exception as e:
            print(f"[ERROR OCR] Página {i+1}: {e}")
            textos_paginas.append("")

    texto_completo = "\n\n".join(textos_paginas)
    confianza_promedio = sum(confianzas) / len(confianzas) if confianzas else 0.0

    return {
        "texto_completo": texto_completo,
        "texto_por_pagina": textos_paginas,
        "metodo": "ocr_tesseract",
        "confianza_promedio": round(confianza_promedio, 2)
    }


def _preprocesar_imagen(imagen_pil: Image.Image) -> Image.Image:
    """
    Aplica técnicas de preprocesamiento para mejorar la calidad del OCR.
    Muy útil para documentos escaneados de baja resolución.

    Pasos aplicados:
    1. Convertir a escala de grises
    2. Aumentar contraste con umbralización adaptativa
    3. Eliminar ruido con filtro de mediana
    """
    # Convertir PIL a array numpy para OpenCV
    img_array = np.array(imagen_pil)

    # Convertir a escala de grises
    if len(img_array.shape) == 3:
        gris = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
    else:
        gris = img_array

    # Umbralización adaptativa (mejora documentos con iluminación no uniforme)
    umbral = cv2.adaptiveThreshold(
        gris, 255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        11, 2
    )

    # Reducción de ruido
    sin_ruido = cv2.medianBlur(umbral, 1)

    # Reconvertir a imagen PIL
    return Image.fromarray(sin_ruido)


# ============================================================
# INTEGRACIÓN FUTURA: GOOGLE VISION AI
# ============================================================

def extraer_texto_google_vision(imagen_pil: Image.Image) -> dict:
    """
    Placeholder para integración con Google Cloud Vision API.
    
    Esta función se activa cuando GOOGLE_VISION_ENABLED = True en settings.py.
    
    Para activarla:
    1. Instalar: pip install google-cloud-vision
    2. Configurar credenciales: GOOGLE_APPLICATION_CREDENTIALS en settings.py
    3. Cambiar GOOGLE_VISION_ENABLED = True
    
    Google Vision AI ofrece mayor precisión para:
    - Documentos en español con acentos
    - Cédulas y documentos de identidad dominicanos
    - Matrículas y formularios estructurados
    """
    if not GOOGLE_VISION_ENABLED:
        raise NotImplementedError(
            "Google Vision AI no está habilitado. "
            "Cambia GOOGLE_VISION_ENABLED = True en config/settings.py"
        )

    try:
        from google.cloud import vision
        import io

        client = vision.ImageAnnotatorClient()

        # Convertir PIL a bytes
        buffer = io.BytesIO()
        imagen_pil.save(buffer, format="PNG")
        contenido = buffer.getvalue()

        imagen = vision.Image(content=contenido)
        respuesta = client.text_detection(image=imagen)
        anotaciones = respuesta.text_annotations

        if anotaciones:
            texto = anotaciones[0].description
            return {
                "texto_completo": texto,
                "metodo": "google_vision",
                "confianza_promedio": 99.0  # Google Vision no devuelve confianza por palabra
            }
        return {"texto_completo": "", "metodo": "google_vision", "confianza_promedio": 0.0}

    except ImportError:
        raise ImportError("Instala google-cloud-vision: pip install google-cloud-vision")
    except Exception as e:
        raise RuntimeError(f"Error llamando Google Vision API: {e}")


# ============================================================
# FUNCIÓN UNIFICADA DE OCR
# ============================================================

def procesar_ocr(paginas: List[Image.Image], texto_previo: str = "") -> dict:
    """
    Función unificada que decide qué motor OCR usar según configuración.
    Si Google Vision está habilitado, lo usa; si no, usa pytesseract.
    """
    if GOOGLE_VISION_ENABLED:
        # Para Google Vision, procesar página por página
        textos = []
        for pagina in paginas:
            resultado = extraer_texto_google_vision(pagina)
            textos.append(resultado["texto_completo"])
        return {
            "texto_completo": "\n\n".join(textos),
            "texto_por_pagina": textos,
            "metodo": "google_vision",
            "confianza_promedio": 99.0
        }
    else:
        return extraer_texto_ocr(paginas, texto_previo)
