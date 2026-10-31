"""Pruebas de unidad de la lógica de negocio (src/lab.py).

Cada método lleva el identificador del caso de `casos_prueba.csv` (TC-xx) para
mantener la trazabilidad requisito -> caso -> prueba. Se usan SOLO tokens y
datos sintéticos.
"""
import unittest

from src.lab import estado_inicial, leer_expediente, actualizar_nota, revocar_sesion


class BaseUnidad(unittest.TestCase):
    def setUp(self):
        # Un estado independiente y limpio por cada prueba.
        self.estado = estado_inicial()

    def nota_guardada(self, expediente_id):
        return self.estado["expedientes"][expediente_id]["nota"]

    def assert_solo_error(self, datos):
        """SEC-05: una respuesta de error contiene únicamente la clave 'error'."""
        self.assertEqual({"error"}, set(datos))

    def assert_bitacora_sin_tokens(self, *tokens_usados):
        """SEC-06: ningún token (de las sesiones o usado en la prueba) aparece en la bitácora."""
        texto = str(self.estado["auditoria"])
        for token in (*self.estado["sesiones"], *tokens_usados):
            self.assertNotIn(token, texto)


class CasosPositivos(BaseUnidad):
    def test_TC01_estudiante_lee_su_propio_expediente(self):
        codigo, datos = leer_expediente(self.estado, "lab-ana", "101")
        self.assertEqual(200, codigo)
        self.assertEqual("ana", datos["estudiante"])
        self.assertEqual(82, datos["nota"])

    def test_TC02_docente_actualiza_nota_de_su_sede_y_audita(self):
        codigo, datos = actualizar_nota(self.estado, "lab-maria", "101", 85)
        self.assertEqual(200, codigo)
        self.assertEqual(85, datos["nota"])
        self.assertEqual(85, self.nota_guardada("101"))
        self.assertEqual(
            {"accion": "actualizacion", "usuario": "maria", "id": "101", "resultado": "permitido"},
            self.estado["auditoria"][-1],
        )
        self.assert_bitacora_sin_tokens()

    def test_TC03_administrador_lee_expedientes_de_ambas_sedes(self):
        for expediente_id in ("101", "202"):
            with self.subTest(expediente=expediente_id):
                codigo, datos = leer_expediente(self.estado, "lab-admin", expediente_id)
                self.assertEqual(200, codigo)
                self.assertEqual(expediente_id, datos["id"])


class CasosNegativos(BaseUnidad):
    def test_TC04_estudiante_no_lee_expediente_ajeno_ni_se_filtra(self):
        codigo, datos = leer_expediente(self.estado, "lab-ana", "202")
        self.assertEqual(403, codigo)
        self.assert_solo_error(datos)
        self.assertEqual(
            {"accion": "lectura", "usuario": "ana", "id": "202", "resultado": "denegado"},
            self.estado["auditoria"][-1],
        )
        self.assert_bitacora_sin_tokens()

    def test_TC05_docente_no_lee_expediente_de_otra_sede(self):
        codigo, datos = leer_expediente(self.estado, "lab-maria", "202")
        self.assertEqual(403, codigo)
        self.assert_solo_error(datos)

    def test_TC06_docente_no_modifica_nota_de_otra_sede(self):
        # Ambos sentidos (OBS-06): un control que compare mal las sedes en una sola dirección no pasa.
        # (token, expediente, docente que intenta, nota original). El valor 10 es válido: el 403 se debe a la sede.
        casos = [
            ("lab-maria", "202", "maria", 91),  # Central -> Pacífico
            ("lab-pedro", "101", "pedro", 82),  # Pacífico -> Central (subcaso simétrico)
        ]
        for token, expediente_id, usuario, original in casos:
            with self.subTest(docente=usuario, expediente=expediente_id):
                self.estado = estado_inicial()  # Estado reiniciado en cada subcaso.
                self.assertEqual(original, self.nota_guardada(expediente_id))
                codigo, datos = actualizar_nota(self.estado, token, expediente_id, 10)
                self.assertEqual(403, codigo)
                self.assert_solo_error(datos)
                self.assertEqual(original, self.nota_guardada(expediente_id))
                self.assertEqual(
                    {"accion": "actualizacion", "usuario": usuario, "id": expediente_id, "resultado": "denegado"},
                    self.estado["auditoria"][-1],
                )
                self.assert_bitacora_sin_tokens(token)

    def test_OBS07_otra_sede_con_nota_invalida_responde_403_no_400(self):
        """Precedencia SEC-02: la autorización se evalúa antes de validar la nota (otra sede + nota inválida -> 403)."""
        casos = [
            ("lab-maria", "202", "maria", 91),  # Central -> Pacífico
            ("lab-pedro", "101", "pedro", 82),  # Pacífico -> Central
        ]
        for token, expediente_id, usuario, original in casos:
            for nota_invalida in (150, -1, True, float("nan"), "85", None):
                with self.subTest(docente=usuario, nota=repr(nota_invalida)):
                    self.estado = estado_inicial()
                    codigo, datos = actualizar_nota(self.estado, token, expediente_id, nota_invalida)
                    self.assertEqual(403, codigo)  # Si fuera 400, se validaría antes de autorizar.
                    self.assert_solo_error(datos)
                    self.assertEqual("Operación denegada", datos["error"])
                    self.assertEqual(original, self.nota_guardada(expediente_id))
                    self.assertEqual(
                        {"accion": "actualizacion", "usuario": usuario, "id": expediente_id, "resultado": "denegado"},
                        self.estado["auditoria"][-1],
                    )
                    self.assert_bitacora_sin_tokens(token)

    def test_TC07_roles_sin_permiso_de_cambio_no_modifican_notas(self):
        for token in ("lab-admin", "lab-ana"):
            with self.subTest(token=token):
                self.estado = estado_inicial()  # Estado reiniciado en cada subcaso.
                codigo, datos = actualizar_nota(self.estado, token, "101", 100)
                self.assertEqual(403, codigo)
                self.assert_solo_error(datos)
                self.assertEqual(82, self.nota_guardada("101"))

    # --- Ciclo 2: sesiones (SEC-03) -----------------------------------------
    def test_TC08_sesion_revocada_no_permite_leer(self):
        codigo, _ = revocar_sesion(self.estado, "lab-ana")
        self.assertEqual(200, codigo)
        codigo, datos = leer_expediente(self.estado, "lab-ana", "101")
        self.assertEqual(401, codigo)
        self.assert_solo_error(datos)
        # Revocar una sesión que ya no es válida también responde 401.
        codigo, datos = revocar_sesion(self.estado, "lab-ana")
        self.assertEqual(401, codigo)
        self.assert_solo_error(datos)

    def test_TC09_sesion_expirada_no_lee_ni_modifica(self):
        codigo, datos = leer_expediente(self.estado, "lab-vencida", "101")
        self.assertEqual(401, codigo)
        self.assert_solo_error(datos)
        codigo, datos = actualizar_nota(self.estado, "lab-vencida", "101", 50)
        self.assertEqual(401, codigo)
        self.assert_solo_error(datos)
        self.assertEqual(82, self.nota_guardada("101"))


class CasosFrontera(BaseUnidad):
    """SEC-04: la nota debe ser un número real finito en [0, 100]."""

    def intentar(self, valor):
        return actualizar_nota(self.estado, "lab-maria", "101", valor)

    def test_TC10_limites_validos_0_y_100_se_aceptan(self):
        for valor in (0, 100, 99.99):
            with self.subTest(valor=valor):
                codigo, _ = self.intentar(valor)
                self.assertEqual(200, codigo)
                self.assertEqual(valor, self.nota_guardada("101"))

    def test_TC11_valores_justo_fuera_del_rango_se_rechazan(self):
        for valor in (-1, 101, -0.01, 100.01):
            with self.subTest(valor=valor):
                self.estado = estado_inicial()
                codigo, datos = self.intentar(valor)
                self.assertEqual(400, codigo)
                self.assert_solo_error(datos)
                self.assertEqual(82, self.nota_guardada("101"))

    def test_TC12_valores_especiales_de_tipo_se_rechazan(self):
        for valor in (True, False, float("nan"), float("inf"), "85", None):
            with self.subTest(valor=repr(valor)):
                self.estado = estado_inicial()
                codigo, datos = self.intentar(valor)
                self.assertEqual(400, codigo)
                self.assert_solo_error(datos)
                self.assertEqual(82, self.nota_guardada("101"))


class CasosAuditoriaComplementarios(BaseUnidad):
    """Surgidos de la revisión estática (Fase C): SEC-06 exige registrar TAMBIÉN los intentos denegados."""

    def test_SEC06_revocacion_queda_auditada(self):
        revocar_sesion(self.estado, "lab-ana")
        self.assertEqual(
            {"accion": "revocacion", "usuario": "ana", "id": None, "resultado": "permitido"},
            self.estado["auditoria"][-1],
        )
        self.assert_bitacora_sin_tokens()

    def test_SEC06_sesion_invalida_se_audita_sin_token(self):
        leer_expediente(self.estado, "lab-vencida", "101")
        self.assertEqual(
            {"accion": "lectura", "usuario": None, "id": "101", "resultado": "denegado"},
            self.estado["auditoria"][-1],
        )
        actualizar_nota(self.estado, "lab-inventado", "101", 50)
        self.assertEqual(
            {"accion": "actualizacion", "usuario": None, "id": "101", "resultado": "denegado"},
            self.estado["auditoria"][-1],
        )
        revocar_sesion(self.estado, "lab-ana-falso")
        self.assertEqual(
            {"accion": "revocacion", "usuario": None, "id": None, "resultado": "denegado"},
            self.estado["auditoria"][-1],
        )
        self.assert_bitacora_sin_tokens("lab-vencida", "lab-inventado", "lab-ana-falso")


if __name__ == "__main__":
    unittest.main()
