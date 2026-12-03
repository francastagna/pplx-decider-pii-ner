"""
Esquema declarativo de entidades PII para pplx-decider v1.3.
Cada entrada usa la primitiva 'locate' con instrucciones contextuales.
"""

PII_SCHEMA = {
    "persona": {
        "type": "locate",
        "instructions": (
            "Nombres y apellidos completos de personas físicas (clientes, pacientes o usuarios). "
            "Ignorar nombres de agentes de soporte, empleados de la empresa o marcas comerciales."
        ),
    },
    "documento_id": {
        "type": "locate",
        "instructions": (
            "Números de DNI, CUIT, CUIL, pasaporte o cédula de identidad. "
            "Ignorar números de ticket, factura, pedido o códigos internos de seguimiento."
        ),
    },
    "contacto": {
        "type": "locate",
        "instructions": (
            "Direcciones de correo electrónico, números de teléfono celular o fijo, "
            "y direcciones postales particulares. Ignorar alias bancarios o de billeteras virtuales."
        ),
    },
    "datos_financieros": {
        "type": "locate",
        "instructions": (
            "Números de tarjeta de crédito o débito, CBU, CVU, números de cuenta bancaria "
            "y alias bancarios o de pago (por ejemplo palabra.palabra.mp)."
        ),
    },
}
