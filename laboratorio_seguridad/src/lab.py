"""Laboratorio didáctico: contiene fallas INTENCIONALES que deben identificarse.

No se debe reutilizar este código en producción. No realiza autenticación real.
"""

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
        {"accion": accion, "usuario": usuario["id"], "id": expediente_id, "resultado": resultado}
    )


def autenticar(estado, token):
    """Recibe tokens SINTETICOS; no implementa autenticación de producción."""
    sesion = estado["sesiones"].get(token)
    if sesion is None:
        return None
    # TODO SEC-03: investigar el tratamiento de sesiones revocadas o expiradas.
    return USUARIOS[sesion["usuario"]]


ERROR_NO_AUTENTICADO = {"error": "No autenticado"}
ERROR_NO_EXISTE = {"error": "No existe"}
ERROR_DENEGADO = {"error": "Operación denegada"}
ERROR_NOTA_INVALIDA = {"error": "Nota inválida"}


def _resolver(estado, token, expediente_id):
    """Autentica y busca el expediente. Devuelve (usuario, expediente, error_http)."""
    usuario = autenticar(estado, token)
    if usuario is None:
        return None, None, (401, dict(ERROR_NO_AUTENTICADO))
    expediente = estado["expedientes"].get(expediente_id)
    if expediente is None:
        return None, None, (404, dict(ERROR_NO_EXISTE))
    return usuario, expediente, None


def leer_expediente(estado, token, expediente_id):
    usuario, expediente, error = _resolver(estado, token, expediente_id)
    if error:
        return error
    if not puede_leer(usuario, expediente):
        _auditar(estado, "lectura", usuario, expediente_id, "denegado")
        return 403, dict(ERROR_DENEGADO)
    _auditar(estado, "lectura", usuario, expediente_id, "permitido")
    return 200, dict(expediente)


def actualizar_nota(estado, token, expediente_id, nota):
    usuario, expediente, error = _resolver(estado, token, expediente_id)
    if error:
        return error
    if not puede_modificar_nota(usuario, expediente):
        _auditar(estado, "actualizacion", usuario, expediente_id, "denegado")
        return 403, dict(ERROR_DENEGADO)
    if not isinstance(nota, (int, float)):
        return 400, dict(ERROR_NOTA_INVALIDA)
    # TODO SEC-04: validar rango y valores de frontera (ciclo 2).
    expediente["nota"] = nota
    _auditar(estado, "actualizacion", usuario, expediente_id, "permitido")
    return 200, dict(expediente)


def revocar_sesion(estado, token):
    sesion = estado["sesiones"].get(token)
    if sesion is None:
        return 401, {"error": "No autenticado"}
    sesion["revocada"] = True
    return 200, {"mensaje": "Sesión revocada"}
