# ============================================================
# src/nlp_extractor.py
# Extracción de entidades clave mediante expresiones regulares
# y patrones adaptados a documentos de seguros dominicanos
# Autor: Hector | Máster IA y Machine Learning
# ============================================================

import re
from typing import Optional


# ============================================================
# PATRONES REGEX PARA DOCUMENTOS DOMINICANOS
# ============================================================

PATRONES = {
    # Cédula dominicana: 001-1234567-8
    "cedula": r"\b\d{3}-\d{7}-\d{1}\b",

    # RNC: 1-23-45678-9 o formato sin guiones
    "rnc": r"\b\d{1}-\d{2}-\d{5}-\d{1}\b",

    # Número de póliza: varios formatos comunes en RD
    "numero_poliza": r"\b(?:SP|POL|AUT|VH|VM)[-\s]?\d{4,10}\b",

    # Placa dominicana: letra(s) + números
    "placa": r"\b[A-Z]{1,3}[-\s]?\d{4,6}\b",

    # Chasis / VIN: 17 caracteres alfanuméricos
    "chasis": r"\b[A-HJ-NPR-Z0-9]{17}\b",

    # Fecha: formatos DD/MM/AAAA, DD-MM-AAAA, AAAA-MM-DD
    "fecha": r"\b(?:\d{2}[\/\-]\d{2}[\/\-]\d{4}|\d{4}[\/\-]\d{2}[\/\-]\d{2})\b",

    # Teléfono dominicano: 809/829/849 + 7 dígitos
    "telefono": r"\b(?:809|829|849)[-.\s]?\d{3}[-.\s]?\d{4}\b",

    # Monto en pesos: RD$ 00,000.00 o variantes
    "monto": r"(?:RD\$|DOP|RD\s?\$)\s?[\d,]+(?:\.\d{2})?",

    # Año del vehículo: 4 dígitos entre 1960-2030
    "ano_vehiculo": r"\b(?:19[6-9]\d|20[0-2]\d|2030)\b",
}

# Marcas de vehículos comunes en República Dominicana
MARCAS_VEHICULOS = [
    "toyota", "honda", "nissan", "hyundai", "kia", "chevrolet",
    "ford", "volkswagen", "mitsubishi", "subaru", "jeep", "dodge",
    "mercedes", "bmw", "audi", "lexus", "mazda", "suzuki",
    "isuzu", "daihatsu", "ram", "gmc", "renault", "peugeot"
]

# Tipos de evento de siniestro
TIPOS_EVENTO = [
    "colisión", "colision", "choque", "impacto", "robo", "hurto",
    "incendio", "inundación", "inundacion", "vandalism", "volcamiento",
    "atropello", "rayado", "pérdida total", "perdida total",
    "daño parcial", "dano parcial"
]

# Colores de vehículos
COLORES_VEHICULOS = [
    "blanco", "negro", "gris", "plateado", "rojo", "azul",
    "verde", "amarillo", "naranja", "marrón", "marron",
    "beige", "dorado", "café", "cafe", "vinotinto"
]


# ============================================================
# FUNCIONES DE EXTRACCIÓN
# ============================================================

def extraer_cedula_o_rnc(texto: str) -> str:
    """Extrae cédula o RNC del texto."""
    cedula = re.search(PATRONES["cedula"], texto)
    if cedula:
        return cedula.group()
    rnc = re.search(PATRONES["rnc"], texto)
    if rnc:
        return rnc.group()
    return ""


def extraer_numero_poliza(texto: str) -> str:
    """Extrae el número de póliza."""
    match = re.search(PATRONES["numero_poliza"], texto, re.IGNORECASE)
    return match.group() if match else ""


def extraer_placa(texto: str) -> str:
    """Extrae el número de placa."""
    match = re.search(PATRONES["placa"], texto, re.IGNORECASE)
    return match.group().replace(" ", "").upper() if match else ""


def extraer_chasis(texto: str) -> str:
    """Extrae el número de chasis (VIN)."""
    match = re.search(PATRONES["chasis"], texto, re.IGNORECASE)
    return match.group().upper() if match else ""


def extraer_fechas(texto: str) -> list:
    """Extrae todas las fechas encontradas en el texto."""
    return re.findall(PATRONES["fecha"], texto)


def extraer_telefono(texto: str) -> str:
    """Extrae número de teléfono dominicano."""
    match = re.search(PATRONES["telefono"], texto)
    return match.group() if match else ""


def extraer_monto(texto: str) -> str:
    """Extrae montos en pesos dominicanos."""
    matches = re.findall(PATRONES["monto"], texto, re.IGNORECASE)
    # Devolver el monto mayor encontrado (probablemente el reclamado)
    if matches:
        return max(matches, key=lambda x: float(
            re.sub(r"[^\d.]", "", x.replace(",", "")) or "0"
        ))
    return ""


def extraer_marca_vehiculo(texto: str) -> str:
    """Detecta la marca del vehículo por lista de marcas conocidas."""
    texto_lower = texto.lower()
    for marca in MARCAS_VEHICULOS:
        if marca in texto_lower:
            return marca.capitalize()
    return ""


def extraer_ano_vehiculo(texto: str) -> str:
    """Extrae el año del vehículo."""
    match = re.search(PATRONES["ano_vehiculo"], texto)
    return match.group() if match else ""


def extraer_tipo_evento(texto: str) -> str:
    """Detecta el tipo de evento del siniestro."""
    texto_lower = texto.lower()
    for evento in TIPOS_EVENTO:
        if evento in texto_lower:
            return evento.capitalize()
    return ""


def extraer_color_vehiculo(texto: str) -> str:
    """Detecta el color del vehículo."""
    texto_lower = texto.lower()
    for color in COLORES_VEHICULOS:
        if color in texto_lower:
            return color.capitalize()
    return ""


def extraer_nombre_asegurado(texto: str) -> str:
    """
    Intenta extraer el nombre del asegurado buscando patrones contextuales.
    Busca texto después de palabras clave como 'asegurado:', 'nombre:', etc.
    """
    patrones_nombre = [
        r"(?:asegurado|nombre del asegurado|titular|tomador)\s*[:]\s*([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+(?:\s+[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+){1,4})",
        r"(?:señor|señora|sr\.|sra\.)\s+([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+(?:\s+[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+){1,3})"
    ]
    for patron in patrones_nombre:
        match = re.search(patron, texto, re.IGNORECASE)
        if match:
            return match.group(1).strip()
    return ""


def extraer_lugar_siniestro(texto: str) -> str:
    """
    Extrae el lugar del siniestro buscando patrones contextuales.
    """
    patrones_lugar = [
        r"(?:lugar|dirección|direccion|ubicación|ubicacion|ocurrió en|ocurrio en)\s*[:]\s*(.{10,80}?)(?:\n|\.)",
        r"(?:en la|en el|frente a|intersección de|interseccion de)\s+(.{10,60}?)(?:\n|\.)"
    ]
    for patron in patrones_lugar:
        match = re.search(patron, texto, re.IGNORECASE)
        if match:
            return match.group(1).strip()
    return ""


# ============================================================
# FUNCIÓN PRINCIPAL DE EXTRACCIÓN
# ============================================================

def extraer_entidades(texto: str) -> dict:
    """
    Función principal que ejecuta todas las extracciones
    y devuelve un dict estructurado con todos los campos encontrados.

    Parámetros:
        texto: Texto completo extraído del documento

    Retorna:
        dict con todas las entidades extraídas por reglas NLP
    """
    fechas = extraer_fechas(texto)

    return {
        # Asegurado
        "nombre": extraer_nombre_asegurado(texto),
        "cedula_o_rnc": extraer_cedula_o_rnc(texto),
        "telefono": extraer_telefono(texto),

        # Póliza
        "numero_poliza": extraer_numero_poliza(texto),

        # Vehículo
        "marca": extraer_marca_vehiculo(texto),
        "ano": extraer_ano_vehiculo(texto),
        "placa": extraer_placa(texto),
        "chasis": extraer_chasis(texto),
        "color": extraer_color_vehiculo(texto),

        # Siniestro
        "fecha_siniestro": fechas[0] if fechas else "",
        "lugar": extraer_lugar_siniestro(texto),
        "tipo_evento": extraer_tipo_evento(texto),
        "monto_reclamado": extraer_monto(texto),

        # Todas las fechas para que el LLM decida cuál es cuál
        "todas_las_fechas": fechas
    }
