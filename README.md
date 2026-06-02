# ============================================================
# requirements.txt
# Dependencias del proyecto — Agente de Extracción Multimodal
# Autor: Hector | Máster IA y Machine Learning
# ============================================================

# --- Interfaz ---
streamlit>=1.32.0

# --- OCR ---
pytesseract>=0.3.10
pdf2image>=1.17.0

# --- Lectura y procesamiento de PDFs ---
PyMuPDF>=1.23.0          # fitz

# --- Procesamiento de imágenes ---
Pillow>=10.0.0
opencv-python>=4.8.0

# --- Validación de datos ---
pydantic>=2.0.0

# --- LLM (instalar según el proveedor que uses) ---
# openai>=1.0.0           # Descomentar si usas OpenAI
# anthropic>=0.25.0       # Descomentar si usas Anthropic Claude

# --- Utilidades ---
python-dotenv>=1.0.0     # Para manejar variables de entorno (.env)

# --- Integración futura: Google Vision AI ---
# google-cloud-vision>=3.0.0   # Descomentar cuando se integre Google Vision
