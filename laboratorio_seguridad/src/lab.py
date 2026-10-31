"""Laboratorio didáctico: contiene fallas INTENCIONALES que deben identificarse.

No se debe reutilizar este código en producción. No realiza autenticación real.
"""
import math

NOTA_MINIMA = 0
NOTA_MAXIMA = 100

USUARIOS = {
    "ana": {"id": "ana", "rol": "estudiante", "sede": "Central"},
    "luis": {"id": "luis", "rol": "estudiante", "sede": "Pacifico"},
    "maria": {"id": "maria", "rol": "docente", "sede": "Central"},
    "pedro": {"id": "pedro", "rol": "docente", "sede": "Pacifico"},
    "admin": {"id": "admin", "rol": "administrador", "sede": None},
}


def estado_inicial():
    """Crea datos de laboratorio independientes para cada ejecución."""
    return {
        "expedientes": {
            "101": {"id": "101", "estudiante": "ana", "sede": "Central", "nota": 82},
            "202": {"id": "202", "estudiante": "luis", "sede": "Pacifico", "nota": 91},
        },
        "sesiones": {
            f"lab-{id_usuario}": {"usuario": id_usuario, "revocada": False, "expirada": False}
            for id_usuario in USUARIOS
        } | {"lab-vencida": {"usuario": "ana", "revocada": False, "expirada": True}},
        "auditoria": [],
    }


def puede_leer(usuario, expediente):
    """SEC-01: dueño (estudiante), docente de la misma sede o administrador."""
    rol = usuario["rol"]
    if rol == "estudiante":
        return expediente["estudiante"] == usuario["id"]
    if rol == "docente":
        return expediente["sede"] == usuario["sede"]
    return rol == "administrador"


def puede_modificar_nota(usuario, expediente):
    """SEC-02: solo un docente de la misma sede del expediente."""
    return usuario["rol"] == "docente" and expediente["sede"] == usuario["sede"]


def _auditar(estado, accion, usuario, expediente_id, resultado):
    """SEC-06: registra quién hizo qué. NUNCA guarda el token."""
    estado["auditoria"].append(
        {
            "accion": accion,
            "usuario": usuario["id"] if usuario else None,  # None: sesión no válida (no se confía en el token)
            "id": expediente_id,
            "resultado": resultado,
        }
    )


def autenticar(estado, token):
    """Recibe tokens SINTETICOS; no implementa autenticación de producción."""
    sesion = estado["sesiones"].get(token)
    if sesion is None or sesion["revocada"] or sesion["expirada"]:
        return None  # SEC-03: ausente, revocada y expirada se tratan igual (401 genérico).
    return USUARIOS[sesion["usuario"]]


# Textos fijos por código (SEC-05). Dicen qué hacer sin revelar datos protegidos (Fase E.2, OBR-04).
ERROR_NO_AUTENTICADO = {"error": "Sesión inválida o expirada. Inicie sesión nuevamente."}  # 401: único para los 4 casos
ERROR_NO_EXISTE = {"error": "No existe"}
ERROR_DENEGADO = {"error": "No tiene permiso para realizar esta operación sobre el expediente."}  # 403
ERROR_NOTA_INVALIDA = {"error": f"Nota inválida: debe ser un número entre {NOTA_MINIMA} y {NOTA_MAXIMA}."}  # 400


def _nota_valida(nota):
    """SEC-04: número real finito en [0, 100]; excluye bool (subclase de int), NaN, inf, str y None."""
    if isinstance(nota, bool) or not isinstance(nota, (int, float)):
        return False
    return math.isfinite(nota) and NOTA_MINIMA <= nota <= NOTA_MAXIMA


def _resolver(estado, token, expediente_id, accion):
    """Autentica y busca el expediente. Devuelve (usuario, expediente, error_http)."""
    usuario = autenticar(estado, token)
    if usuario is None:
        _auditar(estado, accion, None, expediente_id, "denegado")
        return None, None, (401, dict(ERROR_NO_AUTENTICADO))
    expediente = estado["expedientes"].get(expediente_id)
    if expediente is None:
        return None, None, (404, dict(ERROR_NO_EXISTE))
    return usuario, expediente, None


def leer_expediente(estado, token, expediente_id):
    usuario, expediente, error = _resolver(estado, token, expediente_id, "lectura")
    if error:
        return error
    if not puede_leer(usuario, expediente):
        _auditar(estado, "lectura", usuario, expediente_id, "denegado")
        return 403, dict(ERROR_DENEGADO)
    _auditar(estado, "lectura", usuario, expediente_id, "permitido")
    return 200, dict(expediente)


def actualizar_nota(estado, token, expediente_id, nota):
    usuario, expediente, error = _resolver(estado, token, expediente_id, "actualizacion")
    if error:
        return error
    if not puede_modificar_nota(usuario, expediente):
        _auditar(estado, "actualizacion", usuario, expediente_id, "denegado")
        return 403, dict(ERROR_DENEGADO)
    if not _nota_valida(nota):
        return 400, dict(ERROR_NOTA_INVALIDA)
    expediente["nota"] = nota
    _auditar(estado, "actualizacion", usuario, expediente_id, "permitido")
    return 200, dict(expediente)


def revocar_sesion(estado, token):
    usuario = autenticar(estado, token)
    if usuario is None:  # SEC-03: revocar una sesión ya inválida también es 401.
        _auditar(estado, "revocacion", None, None, "denegado")
        return 401, dict(ERROR_NO_AUTENTICADO)
    estado["sesiones"][token]["revocada"] = True
    _auditar(estado, "revocacion", usuario, None, "permitido")
    return 200, {"mensaje": "Sesión revocada"}
