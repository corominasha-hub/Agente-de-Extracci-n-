# ============================================================
# src/schemas.py
# Esquemas de datos con Pydantic v2
# Define la estructura del JSON de salida para un expediente
# de reclamación de vehículo de motor
# Autor: Hector | Máster IA y Machine Learning
# ============================================================

from pydantic import BaseModel, Field
from typing import Optional, List


class Asegurado(BaseModel):
    """Datos personales del titular de la póliza."""
    nombre: Optional[str] = Field(default="", description="Nombre completo del asegurado")
    cedula_o_rnc: Optional[str] = Field(default="", description="Cédula de identidad o RNC")
    telefono: Optional[str] = Field(default="", description="Número de contacto")
    direccion: Optional[str] = Field(default="", description="Dirección del asegurado")


class Poliza(BaseModel):
    """Información de la póliza de seguro."""
    numero_poliza: Optional[str] = Field(default="", description="Número único de póliza")
    ramo: Optional[str] = Field(default="", description="Ramo del seguro (ej. Vehículos de Motor)")
    vigencia_desde: Optional[str] = Field(default="", description="Fecha de inicio de vigencia")
    vigencia_hasta: Optional[str] = Field(default="", description="Fecha de vencimiento")
    cobertura: Optional[str] = Field(default="", description="Tipo de cobertura contratada")


class Vehiculo(BaseModel):
    """Datos del vehículo asegurado."""
    marca: Optional[str] = Field(default="", description="Marca del vehículo")
    modelo: Optional[str] = Field(default="", description="Modelo del vehículo")
    ano: Optional[str] = Field(default="", description="Año de fabricación")
    placa: Optional[str] = Field(default="", description="Número de placa")
    chasis: Optional[str] = Field(default="", description="Número de chasis (VIN)")
    color: Optional[str] = Field(default="", description="Color del vehículo")


class Siniestro(BaseModel):
    """Información del evento reportado."""
    fecha: Optional[str] = Field(default="", description="Fecha del siniestro")
    lugar: Optional[str] = Field(default="", description="Lugar donde ocurrió el evento")
    tipo_evento: Optional[str] = Field(default="", description="Tipo: colisión, robo, incendio, etc.")
    descripcion: Optional[str] = Field(default="", description="Descripción narrada del siniestro")
    monto_reclamado: Optional[str] = Field(default="", description="Monto total reclamado en RD$")


class Documentos(BaseModel):
    """
    Control de presencia de documentos en el expediente.
    True = documento encontrado, False = documento faltante.
    """
    cedula: bool = Field(default=False, description="Cédula de identidad del asegurado")
    matricula: bool = Field(default=False, description="Matrícula del vehículo")
    licencia: bool = Field(default=False, description="Licencia de conducir vigente")
    denuncia: bool = Field(default=False, description="Acta policial o denuncia formal")
    cotizacion_taller: bool = Field(default=False, description="Cotización del taller de reparación")
    fotos_danos: bool = Field(default=False, description="Fotografías de los daños")


class ExpedienteReclamacion(BaseModel):
    """
    Modelo principal del expediente de reclamación.
    Este es el JSON que devuelve el sistema al procesar un expediente.
    """
    asegurado: Asegurado = Field(default_factory=Asegurado)
    poliza: Poliza = Field(default_factory=Poliza)
    vehiculo: Vehiculo = Field(default_factory=Vehiculo)
    siniestro: Siniestro = Field(default_factory=Siniestro)
    documentos: Documentos = Field(default_factory=Documentos)
    alertas: List[str] = Field(default_factory=list, description="Lista de alertas y campos faltantes")
    confianza_global: float = Field(default=0.0, description="Nivel de confianza global del 0 al 1")
    tipo_documento_detectado: Optional[str] = Field(default="", description="Tipo de documento procesado")
    resumen_ejecutivo: Optional[str] = Field(default="", description="Resumen breve del expediente")

    class Config:
        json_schema_extra = {
            "example": {
                "asegurado": {
                    "nombre": "Juan Pérez García",
                    "cedula_o_rnc": "001-1234567-8",
                    "telefono": "809-555-0000",
                    "direccion": "Calle Primera #5, Santo Domingo"
                },
                "poliza": {
                    "numero_poliza": "SP-2024-00123",
                    "ramo": "Vehículos de Motor",
                    "vigencia_desde": "2024-01-01",
                    "vigencia_hasta": "2025-01-01",
                    "cobertura": "Cobertura Amplia"
                },
                "vehiculo": {
                    "marca": "Toyota",
                    "modelo": "Corolla",
                    "ano": "2020",
                    "placa": "A123456",
                    "chasis": "1HGBH41JXMN109186",
                    "color": "Blanco"
                },
                "siniestro": {
                    "fecha": "2024-03-15",
                    "lugar": "Av. Winston Churchill, Santo Domingo",
                    "tipo_evento": "Colisión",
                    "descripcion": "Impacto lateral con otro vehículo en intersección",
                    "monto_reclamado": "85,000"
                },
                "documentos": {
                    "cedula": True,
                    "matricula": True,
                    "licencia": False,
                    "denuncia": True,
                    "cotizacion_taller": True,
                    "fotos_danos": False
                },
                "alertas": ["Licencia de conducir no encontrada", "Fotos de daños no adjuntas"],
                "confianza_global": 0.75,
                "tipo_documento_detectado": "poliza",
                "resumen_ejecutivo": "Expediente con información parcial. Faltan documentos críticos."
            }
        }
