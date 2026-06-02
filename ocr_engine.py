# ============================================================
# src/validators.py
# Validaciones de consistencia y completitud del expediente
# Marca campos faltantes, documentos críticos ausentes
# y genera alertas para el analista de reclamaciones
# Autor: Hector | Máster IA y Machine Learning
# ============================================================

from typing import Tuple
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.settings import DOCUMENTOS_CRITICOS, CONFIDENCE_THRESHOLD


def validar_expediente(datos_llm: dict, documentos_presentes: dict, confianza_ocr: float) -> Tuple[list, float]:
    """
    Valida el expediente completo y genera una lista de alertas.

    Parámetros:
        datos_llm: dict con los datos extraídos por el LLM
        documentos_presentes: dict indicando qué documentos están en el expediente
        confianza_ocr: confianza promedio del proceso OCR (0-100)

    Retorna:
        Tuple de:
            - alertas: lista de strings describiendo problemas encontrados
            - confianza_global: float entre 0 y 1
    """
    alertas = []
    penalizaciones = 0
    total_checks = 0

    # -----------------------------------------------------------
    # VALIDACIONES DE CAMPOS OBLIGATORIOS
    # -----------------------------------------------------------

    # Número de póliza
    total_checks += 1
    poliza = datos_llm.get("poliza", {})
    if not poliza.get("numero_poliza", "").strip():
        alertas.append("⚠️ Número de póliza no encontrado — campo crítico para iniciar la reclamación")
        penalizaciones += 2  # Peso doble por ser campo crítico

    # Placa del vehículo
    total_checks += 1
    vehiculo = datos_llm.get("vehiculo", {})
    if not vehiculo.get("placa", "").strip():
        alertas.append("⚠️ Número de placa no detectado — necesario para identificar el vehículo asegurado")
        penalizaciones += 2

    # Fecha del siniestro
    total_checks += 1
    siniestro = datos_llm.get("siniestro", {})
    if not siniestro.get("fecha", "").strip():
        alertas.append("⚠️ Fecha del siniestro no encontrada — requerida para verificar vigencia de la póliza")
        penalizaciones += 2

    # Monto reclamado
    total_checks += 1
    if not siniestro.get("monto_reclamado", "").strip():
        alertas.append("ℹ️ Monto reclamado no especificado — puede estar pendiente de tasación")
        penalizaciones += 1

    # Nombre del asegurado
    total_checks += 1
    asegurado = datos_llm.get("asegurado", {})
    if not asegurado.get("nombre", "").strip():
        alertas.append("⚠️ Nombre del asegurado no identificado")
        penalizaciones += 1

    # Cédula o RNC
    total_checks += 1
    if not asegurado.get("cedula_o_rnc", "").strip():
        alertas.append("⚠️ Cédula o RNC del asegurado no encontrado")
        penalizaciones += 1

    # Chasis (importante para identificación unívoca del vehículo)
    total_checks += 1
    if not vehiculo.get("chasis", "").strip():
        alertas.append("ℹ️ Número de chasis no detectado — recomendable para evitar duplicidades")
        penalizaciones += 0.5

    # Tipo de evento
    total_checks += 1
    if not siniestro.get("tipo_evento", "").strip():
        alertas.append("ℹ️ Tipo de evento no especificado — se requiere para determinar cobertura aplicable")
        penalizaciones += 1

    # -----------------------------------------------------------
    # VALIDACIONES DE DOCUMENTOS CRÍTICOS
    # -----------------------------------------------------------
    total_checks += len(DOCUMENTOS_CRITICOS)

    for doc in DOCUMENTOS_CRITICOS:
        if not documentos_presentes.get(doc, False):
            nombre_legible = _nombre_documento(doc)
            alertas.append(f"📄 Documento faltante: {nombre_legible}")
            penalizaciones += 1

    # -----------------------------------------------------------
    # VALIDACIÓN DE CONFIANZA OCR
    # -----------------------------------------------------------
    total_checks += 1
    if confianza_ocr < 60:
        alertas.append(
            f"🔍 Calidad de OCR baja ({confianza_ocr:.0f}%) — "
            f"se recomienda reverificar los datos manualmente"
        )
        penalizaciones += 1

    # -----------------------------------------------------------
    # CÁLCULO DE CONFIANZA GLOBAL
    # -----------------------------------------------------------
    # Confianza = 1 - (penalizaciones ponderadas / total de checks)
    max_penalizacion = total_checks + 5  # margen para pesos dobles
    confianza_global = max(0.0, 1.0 - (penalizaciones / max_penalizacion))
    confianza_global = round(confianza_global, 2)

    # Alerta general si confianza es muy baja
    if confianza_global < 0.4:
        alertas.insert(0, "🔴 Expediente con múltiples campos incompletos — revisión manual requerida")
    elif confianza_global < 0.6:
        alertas.insert(0, "🟡 Expediente con información parcial — verificar campos marcados")
    else:
        alertas.insert(0, "🟢 Expediente con información suficiente para procesar")

    return alertas, confianza_global


def _nombre_documento(clave: str) -> str:
    """Convierte la clave interna del documento a nombre legible."""
    nombres = {
        "cedula": "Cédula de identidad",
        "matricula": "Matrícula del vehículo",
        "licencia": "Licencia de conducir",
        "denuncia": "Acta policial o denuncia",
        "cotizacion_taller": "Cotización del taller",
        "fotos_danos": "Fotografías de los daños"
    }
    return nombres.get(clave, clave)


def validar_vigencia_poliza(vigencia_desde: str, vigencia_hasta: str, fecha_siniestro: str) -> bool:
    """
    Valida si el siniestro ocurrió dentro de la vigencia de la póliza.
    Retorna True si está dentro del período, False si no.
    Retorna None si no hay fechas suficientes para validar.
    """
    from datetime import datetime

    formatos = ["%d/%m/%Y", "%d-%m-%Y", "%Y-%m-%d", "%Y/%m/%d"]

    def parsear_fecha(texto_fecha: str):
        for fmt in formatos:
            try:
                return datetime.strptime(texto_fecha.strip(), fmt)
            except ValueError:
                continue
        return None

    fecha_inicio = parsear_fecha(vigencia_desde)
    fecha_fin = parsear_fecha(vigencia_hasta)
    fecha_evento = parsear_fecha(fecha_siniestro)

    if not all([fecha_inicio, fecha_fin, fecha_evento]):
        return None  # No hay suficiente información para validar

    if fecha_inicio <= fecha_evento <= fecha_fin:
        return True
    else:
        return False
