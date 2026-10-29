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

    def assert_bitacora_sin_tokens(self):
        self.assertNotIn("lab-", str(self.estado["auditoria"]))


class CasosPositivos(BaseUnidad):
    def test_TC01_estudiante_lee_su_propio_expediente(self):
        codigo, datos = leer_expediente(self.estado, "lab-ana", "101")
        self.assertEqual(200, codigo)
        self.assertEqual("ana", datos["estudiante"])
        self.assertEqual(82, datos["nota"])

    def test_TC02_docente_actualiza_nota_en_su_sede_y_queda_auditado(self):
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
        self.assertEqual(91, self.nota_guardada("202"))
        codigo, datos = actualizar_nota(self.estado, "lab-maria", "202", 10)
        self.assertEqual(403, codigo)
        self.assert_solo_error(datos)
        self.assertEqual(91, self.nota_guardada("202"))

    def test_TC07_roles_sin_permiso_de_cambio_no_modifican_notas(self):
        for token in ("lab-admin", "lab-ana"):
            with self.subTest(token=token):
                self.estado = estado_inicial()  # Estado reiniciado en cada subcaso.
                codigo, datos = actualizar_nota(self.estado, token, "101", 100)
                self.assertEqual(403, codigo)
                self.assert_solo_error(datos)
                self.assertEqual(82, self.nota_guardada("101"))


if __name__ == "__main__":
    unittest.main()
