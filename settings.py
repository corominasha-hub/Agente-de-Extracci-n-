# ============================================================
# src/utils.py
# Funciones utilitarias de apoyo al proyecto
# Guardado de resultados, formateo y helpers generales
# Autor: Hector | Máster IA y Machine Learning
# ============================================================

import json
import os
from datetime import datetime
from pathlib import Path
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.settings import OUTPUT_DIR


def guardar_resultado_json(expediente_dict: dict, nombre_archivo: str = None) -> str:
    """
    Guarda el resultado del expediente procesado en un archivo JSON.

    Parámetros:
        expediente_dict: dict con el resultado del expediente
        nombre_archivo: nombre opcional del archivo de salida

    Retorna:
        Ruta completa del archivo guardado
    """
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    if not nombre_archivo:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        nombre_archivo = f"expediente_{timestamp}.json"

    if not nombre_archivo.endswith(".json"):
        nombre_archivo += ".json"

    ruta_salida = os.path.join(OUTPUT_DIR, nombre_archivo)

    with open(ruta_salida, "w", encoding="utf-8") as f:
        json.dump(expediente_dict, f, ensure_ascii=False, indent=2)

    print(f"[OK] Resultado guardado en: {ruta_salida}")
    return ruta_salida


def cargar_resultado_json(ruta_archivo: str) -> dict:
    """Carga un resultado JSON previamente guardado."""
    with open(ruta_archivo, "r", encoding="utf-8") as f:
        return json.load(f)


def formatear_confianza(valor: float) -> str:
    """
    Convierte la confianza global a un texto descriptivo con color para Streamlit.

    Ejemplos:
        0.85 → "Alta (85%)"
        0.55 → "Media (55%)"
        0.30 → "Baja (30%)"
    """
    porcentaje = int(valor * 100)
    if valor >= 0.7:
        return f"Alta ({porcentaje}%)"
    elif valor >= 0.5:
        return f"Media ({porcentaje}%)"
    else:
        return f"Baja ({porcentaje}%)"


def contar_campos_completos(expediente_dict: dict) -> dict:
    """
    Cuenta cuántos campos están completos vs. vacíos en el expediente.
    Útil para mostrar métricas de completitud en Streamlit.
    """
    total = 0
    completos = 0
    vacios = []

    secciones = ["asegurado", "poliza", "vehiculo", "siniestro"]

    for seccion in secciones:
        datos = expediente_dict.get(seccion, {})
        for campo, valor in datos.items():
            total += 1
            if valor and str(valor).strip():
                completos += 1
            else:
                vacios.append(f"{seccion}.{campo}")

    return {
        "total": total,
        "completos": completos,
        "vacios": len(vacios),
        "porcentaje": round((completos / total * 100), 1) if total > 0 else 0,
        "campos_vacios": vacios
    }


def limpiar_texto(texto: str) -> str:
    """
    Limpia el texto extraído por OCR para mejorar la extracción de entidades.
    Elimina caracteres extraños y normaliza espacios.
    """
    import re
    # Eliminar caracteres no imprimibles
    texto = re.sub(r'[^\x20-\x7E\xC0-\xFF\u00C0-\u024F\n]', ' ', texto)
    # Normalizar espacios múltiples
    texto = re.sub(r' {2,}', ' ', texto)
    # Eliminar líneas vacías múltiples
    texto = re.sub(r'\n{3,}', '\n\n', texto)
    return texto.strip()


def timestamp_actual() -> str:
    """Devuelve timestamp formateado para nombres de archivos."""
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def listar_archivos_input() -> list:
    """Lista los archivos disponibles en la carpeta de entrada."""
    from config.settings import INPUT_DIR
    os.makedirs(INPUT_DIR, exist_ok=True)
    extensiones_validas = {".pdf", ".jpg", ".jpeg", ".png", ".bmp", ".tiff"}
    archivos = [
        f for f in os.listdir(INPUT_DIR)
        if Path(f).suffix.lower() in extensiones_validas
    ]
    return sorted(archivos)
