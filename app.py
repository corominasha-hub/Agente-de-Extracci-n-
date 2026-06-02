# ============================================================
# config/settings.py
# Configuración central del proyecto
# Agente de Extracción LLM Multimodal — Expedientes de Seguros
# Autor: Hector | Máster IA y Machine Learning
# ============================================================

import os

# -----------------------------------------------------------
# RUTAS DEL PROYECTO
# -----------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INPUT_DIR = os.path.join(BASE_DIR, "data", "input")
OUTPUT_DIR = os.path.join(BASE_DIR, "data", "output")

# -----------------------------------------------------------
# CONFIGURACIÓN OCR
# -----------------------------------------------------------
# Idioma de Tesseract. Para documentos dominicanos usamos español.
TESSERACT_LANG = "spa"

# Ruta a Tesseract si no está en el PATH del sistema
# En Windows: TESSERACT_CMD = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
TESSERACT_CMD = None  # None = usa el PATH del sistema

# Resolución para conversión PDF a imagen (DPI)
PDF_DPI = 300

# -----------------------------------------------------------
# CONFIGURACIÓN LLM
# -----------------------------------------------------------
# Proveedor del LLM: "openai", "anthropic", o "simulado"
LLM_PROVIDER = "simulado"  # Cambiar cuando se tenga API Key

# Claves de API (se recomienda usar variables de entorno en producción)
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")

# Modelo a usar según proveedor
LLM_MODEL = {
    "openai": "gpt-4o",
    "anthropic": "claude-3-5-sonnet-20241022",
    "simulado": "mock"
}

# Temperatura del modelo (0 = más determinístico)
LLM_TEMPERATURE = 0.2

# -----------------------------------------------------------
# CONFIGURACIÓN DE CONFIANZA
# -----------------------------------------------------------
# Umbral mínimo para considerar un campo como confiable
CONFIDENCE_THRESHOLD = 0.6

# Documentos que se consideran críticos para una reclamación de vehículo
DOCUMENTOS_CRITICOS = [
    "cedula",
    "matricula",
    "licencia",
    "denuncia",
    "cotizacion_taller"
]

# -----------------------------------------------------------
# CONFIGURACIÓN DE GOOGLE VISION AI (para integración futura)
# -----------------------------------------------------------
GOOGLE_VISION_ENABLED = False
GOOGLE_APPLICATION_CREDENTIALS = os.getenv("GOOGLE_APPLICATION_CREDENTIALS", "")

# -----------------------------------------------------------
# CONFIGURACIÓN STREAMLIT
# -----------------------------------------------------------
APP_TITLE = "Agente de Extracción Multimodal — Expedientes de Reclamaciones"
APP_ICON = "🚗"
