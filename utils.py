# ============================================================
# src/llm_agent.py
# Agente LLM que interpreta el texto extraído y devuelve
# el expediente estructurado en JSON
# Soporta: OpenAI, Anthropic, o modo simulado (sin API key)
# Autor: Hector | Máster IA y Machine Learning
# ============================================================

import json
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.settings import (
    LLM_PROVIDER, LLM_MODEL, LLM_TEMPERATURE,
    OPENAI_API_KEY, ANTHROPIC_API_KEY
)


# ============================================================
# PROMPT DEL SISTEMA
# Define el rol y contexto del agente LLM
# ============================================================

SYSTEM_PROMPT = """Eres un agente especializado en el análisis de expedientes de reclamaciones 
de seguros de vehículos de motor en la República Dominicana.

Tu tarea es analizar el texto extraído de documentos de seguros y devolver ÚNICAMENTE 
un objeto JSON estructurado con la información del expediente. No incluyas texto adicional, 
explicaciones ni formato markdown. Solo el JSON.

El JSON debe seguir exactamente esta estructura:
{
  "asegurado": {
    "nombre": "",
    "cedula_o_rnc": "",
    "telefono": "",
    "direccion": ""
  },
  "poliza": {
    "numero_poliza": "",
    "ramo": "",
    "vigencia_desde": "",
    "vigencia_hasta": "",
    "cobertura": ""
  },
  "vehiculo": {
    "marca": "",
    "modelo": "",
    "ano": "",
    "placa": "",
    "chasis": "",
    "color": ""
  },
  "siniestro": {
    "fecha": "",
    "lugar": "",
    "tipo_evento": "",
    "descripcion": "",
    "monto_reclamado": ""
  },
  "resumen_ejecutivo": ""
}

Si no encuentras un campo, déjalo como cadena vacía "". 
Para el resumen_ejecutivo, escribe 2-3 oraciones resumiendo el caso.
Responde SOLO con el JSON. Sin texto adicional."""


def construir_prompt_usuario(texto: str, entidades_previas: dict) -> str:
    """
    Construye el prompt que se le envía al LLM combinando el texto
    original y las entidades ya extraídas por las reglas NLP.
    """
    entidades_str = json.dumps(entidades_previas, ensure_ascii=False, indent=2)

    return f"""A continuación te presento el texto extraído de un expediente de reclamación de seguro 
y las entidades que ya pude identificar con reglas básicas. 
Usa ambos para completar y mejorar la extracción.

=== TEXTO DEL DOCUMENTO ===
{texto[:4000]}  

=== ENTIDADES YA EXTRAÍDAS (pueden tener errores) ===
{entidades_str}

Analiza el texto completo y devuelve el JSON estructurado con toda la información que puedas extraer."""


# ============================================================
# LLAMADAS A LA API LLM
# ============================================================

def llamar_openai(prompt_usuario: str) -> str:
    """Llama a la API de OpenAI (GPT-4o)."""
    try:
        from openai import OpenAI
        client = OpenAI(api_key=OPENAI_API_KEY)

        respuesta = client.chat.completions.create(
            model=LLM_MODEL["openai"],
            temperature=LLM_TEMPERATURE,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt_usuario}
            ]
        )
        return respuesta.choices[0].message.content

    except ImportError:
        raise ImportError("Instala openai: pip install openai")
    except Exception as e:
        raise RuntimeError(f"Error llamando OpenAI: {e}")


def llamar_anthropic(prompt_usuario: str) -> str:
    """Llama a la API de Anthropic (Claude)."""
    try:
        import anthropic
        client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

        mensaje = client.messages.create(
            model=LLM_MODEL["anthropic"],
            max_tokens=2000,
            temperature=LLM_TEMPERATURE,
            system=SYSTEM_PROMPT,
            messages=[
                {"role": "user", "content": prompt_usuario}
            ]
        )
        return mensaje.content[0].text

    except ImportError:
        raise ImportError("Instala anthropic: pip install anthropic")
    except Exception as e:
        raise RuntimeError(f"Error llamando Anthropic: {e}")


def llamar_simulado(texto: str, entidades: dict) -> str:
    """
    Modo simulado — no requiere API Key.
    Construye un JSON de respuesta usando las entidades extraídas por NLP.
    Útil para desarrollo y pruebas del flujo completo.
    """
    respuesta = {
        "asegurado": {
            "nombre": entidades.get("nombre", ""),
            "cedula_o_rnc": entidades.get("cedula_o_rnc", ""),
            "telefono": entidades.get("telefono", ""),
            "direccion": ""
        },
        "poliza": {
            "numero_poliza": entidades.get("numero_poliza", ""),
            "ramo": "Vehículos de Motor",
            "vigencia_desde": entidades.get("todas_las_fechas", [""])[0] if entidades.get("todas_las_fechas") else "",
            "vigencia_hasta": entidades.get("todas_las_fechas", ["", ""])[1] if len(entidades.get("todas_las_fechas", [])) > 1 else "",
            "cobertura": ""
        },
        "vehiculo": {
            "marca": entidades.get("marca", ""),
            "modelo": "",
            "ano": entidades.get("ano", ""),
            "placa": entidades.get("placa", ""),
            "chasis": entidades.get("chasis", ""),
            "color": entidades.get("color", "")
        },
        "siniestro": {
            "fecha": entidades.get("fecha_siniestro", ""),
            "lugar": entidades.get("lugar", ""),
            "tipo_evento": entidades.get("tipo_evento", ""),
            "descripcion": "",
            "monto_reclamado": entidades.get("monto_reclamado", "")
        },
        "resumen_ejecutivo": (
            f"Expediente procesado en modo simulado. "
            f"Se identificó un vehículo {entidades.get('marca', 'desconocido')} "
            f"con placa {entidades.get('placa', 'no detectada')}. "
            f"Evento reportado: {entidades.get('tipo_evento', 'no especificado')}. "
            f"Para mayor precisión, configure una API Key de LLM en settings.py."
        )
    }
    return json.dumps(respuesta, ensure_ascii=False)


# ============================================================
# FUNCIÓN PRINCIPAL DEL AGENTE
# ============================================================

def procesar_con_llm(texto: str, entidades_previas: dict) -> dict:
    """
    Función principal del agente. Selecciona el proveedor LLM
    configurado y devuelve el expediente estructurado como dict.

    Parámetros:
        texto: Texto completo extraído del documento
        entidades_previas: Entidades ya identificadas por NLP (regex)

    Retorna:
        dict con el expediente estructurado
    """
    try:
        if LLM_PROVIDER == "openai":
            prompt = construir_prompt_usuario(texto, entidades_previas)
            respuesta_texto = llamar_openai(prompt)

        elif LLM_PROVIDER == "anthropic":
            prompt = construir_prompt_usuario(texto, entidades_previas)
            respuesta_texto = llamar_anthropic(prompt)

        else:
            # Modo simulado — no requiere API
            respuesta_texto = llamar_simulado(texto, entidades_previas)

        # Limpiar la respuesta y parsear JSON
        respuesta_limpia = respuesta_texto.strip()

        # Remover bloques de código markdown si los hay
        if respuesta_limpia.startswith("```"):
            respuesta_limpia = respuesta_limpia.split("```")[1]
            if respuesta_limpia.startswith("json"):
                respuesta_limpia = respuesta_limpia[4:]

        return json.loads(respuesta_limpia)

    except json.JSONDecodeError as e:
        print(f"[ERROR LLM] No se pudo parsear el JSON de respuesta: {e}")
        # Devolver estructura vacía con error registrado
        return _estructura_vacia_con_error(str(e))

    except Exception as e:
        print(f"[ERROR LLM] {e}")
        return _estructura_vacia_con_error(str(e))


def _estructura_vacia_con_error(mensaje_error: str) -> dict:
    """Devuelve estructura vacía cuando el LLM falla."""
    return {
        "asegurado": {"nombre": "", "cedula_o_rnc": "", "telefono": "", "direccion": ""},
        "poliza": {"numero_poliza": "", "ramo": "", "vigencia_desde": "", "vigencia_hasta": "", "cobertura": ""},
        "vehiculo": {"marca": "", "modelo": "", "ano": "", "placa": "", "chasis": "", "color": ""},
        "siniestro": {"fecha": "", "lugar": "", "tipo_evento": "", "descripcion": "", "monto_reclamado": ""},
        "resumen_ejecutivo": f"Error en el procesamiento del LLM: {mensaje_error}"
    }
