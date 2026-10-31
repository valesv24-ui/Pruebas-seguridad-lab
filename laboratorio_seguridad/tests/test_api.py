"""Pruebas de integración: servidor HTTP real en 127.0.0.1 con puerto efímero.

Se levanta un servidor por prueba y se reinicia el estado sintético, de modo
que las pruebas no dependen unas de otras ni del puerto 8765.
"""
import http.client
import json
import threading
import unittest
from http.server import ThreadingHTTPServer

from servidor import ServidorLaboratorio
from src.lab import estado_inicial

TIEMPO_MAXIMO = 3  # segundos; un servidor bloqueado debe detectarse, no colgar la suite.


class ServidorSilencioso(ServidorLaboratorio):
    """Mismo servidor, sin las líneas `[LAB] ...` en consola, para que el reporte de unittest sea legible.
    Solo cambia el registro de consola; la lógica y el estado son los de ServidorLaboratorio."""

    def log_message(self, fmt, *args):
        pass


class PruebasApi(unittest.TestCase):
    def setUp(self):
        ServidorLaboratorio.estado = estado_inicial()
        self.servidor = ThreadingHTTPServer(("127.0.0.1", 0), ServidorSilencioso)
        self.puerto = self.servidor.server_address[1]
        hilo = threading.Thread(target=self.servidor.serve_forever, daemon=True)
        hilo.start()
        self.addCleanup(self._detener)

    def _detener(self):
        self.servidor.shutdown()
        self.servidor.server_close()

    # --- utilidades -------------------------------------------------------
    @property
    def estado(self):
        return ServidorLaboratorio.estado

    def reiniciar_estado(self):
        """Restablece los datos sintéticos entre subcasos (el servidor lee el estado en cada petición)."""
        ServidorLaboratorio.estado = estado_inicial()

    def nota_guardada(self, expediente_id):
        return self.estado["expedientes"][expediente_id]["nota"]

    def peticion(self, metodo, ruta, token=None, cuerpo=None, autorizacion=None, content_length=None):
        """Envía una petición; devuelve (codigo, encabezados, json). `cuerpo` es str o bytes crudos."""
        conexion = http.client.HTTPConnection("127.0.0.1", self.puerto, timeout=TIEMPO_MAXIMO)
        try:
            conexion.putrequest(metodo, ruta)
            if autorizacion is not None:
                conexion.putheader("Authorization", autorizacion)
            elif token is not None:
                conexion.putheader("Authorization", f"Bearer {token}")
            datos = cuerpo.encode("utf-8") if isinstance(cuerpo, str) else cuerpo
            if content_length is not None:
                conexion.putheader("Content-Length", str(content_length))
            elif datos is not None:
                conexion.putheader("Content-Length", str(len(datos)))
            conexion.endheaders(datos)
            respuesta = conexion.getresponse()
            texto = respuesta.read().decode("utf-8")
            return respuesta.status, respuesta, json.loads(texto)
        except TimeoutError:
            self.fail(f"{metodo} {ruta}: el servidor no respondió en {TIEMPO_MAXIMO} s (posible bloqueo)")
        finally:
            conexion.close()

    def ultimo_evento(self):
        """Último evento de la bitácora; si no hay ninguno, FALLA con causa clara (no IndexError)."""
        self.assertTrue(self.estado["auditoria"], "SEC-06: la operación no quedó registrada en la bitácora")
        return self.estado["auditoria"][-1]

    def assert_solo_error(self, datos):
        self.assertEqual({"error"}, set(datos))

    def assert_bitacora_sin_tokens(self):
        """SEC-06: ningún token de las sesiones aparece en la bitácora."""
        texto = str(self.estado["auditoria"])
        for token in self.estado["sesiones"]:
            self.assertNotIn(token, texto)

    # --- Ciclo 1: autorización, confidencialidad y bitácora ----------------
    def test_API_TC01_lectura_legitima_por_http(self):
        codigo, respuesta, datos = self.peticion("GET", "/expedientes/101", token="lab-ana")
        self.assertEqual(200, codigo)
        self.assertEqual("ana", datos["estudiante"])
        self.assertEqual(82, datos["nota"])
        self.assertEqual("no-store", respuesta.getheader("Cache-Control"))

    def test_API_TC04_lectura_horizontal_denegada_sin_filtrar(self):
        codigo, respuesta, datos = self.peticion("GET", "/expedientes/202", token="lab-ana")
        self.assertEqual(403, codigo)
        self.assert_solo_error(datos)
        self.assertEqual("no-store", respuesta.getheader("Cache-Control"))
        self.assertEqual("denegado", self.ultimo_evento()["resultado"])
        self.assert_bitacora_sin_tokens()

    def test_API_TC06_cambio_entre_sedes_denegado_y_estado_intacto(self):
        codigo, _, datos = self.peticion(
            "POST", "/expedientes/202/nota", token="lab-maria", cuerpo='{"nota":10}')
        self.assertEqual(403, codigo)
        self.assert_solo_error(datos)
        self.assertEqual(91, self.nota_guardada("202"))

    def test_API_SEC06_bitacora_sin_tokens_tras_varias_peticiones(self):
        self.peticion("GET", "/expedientes/101", token="lab-ana")                       # permitida
        self.peticion("GET", "/expedientes/202", token="lab-ana")                       # denegada
        self.peticion("POST", "/expedientes/101/nota", token="lab-maria", cuerpo='{"nota":85}')  # permitida
        self.assertEqual(3, len(self.estado["auditoria"]))
        self.assert_bitacora_sin_tokens()

    # --- Ciclo 2: sesiones (SEC-03), validación (SEC-04) y robustez (SEC-07) --
    def test_API_TC08_revocar_por_endpoint_invalida_la_sesion(self):
        codigo, _, _ = self.peticion("POST", "/sesiones/revocar", token="lab-ana")
        self.assertEqual(200, codigo)
        codigo, _, datos = self.peticion("GET", "/expedientes/101", token="lab-ana")
        self.assertEqual(401, codigo)
        self.assert_solo_error(datos)
        codigo, _, _ = self.peticion("POST", "/sesiones/revocar", token="lab-ana")
        self.assertEqual(401, codigo)

    def test_API_SEC03_peticion_sin_token_o_con_esquema_incorrecto(self):
        casos = {
            "sin encabezado": {},
            "esquema Basic": {"autorizacion": "Basic bGFiLWFuYTp4"},
            "token inventado": {"token": "lab-inventado"},
        }
        for nombre, argumentos in casos.items():
            with self.subTest(caso=nombre):
                codigo, _, datos = self.peticion("GET", "/expedientes/101", **argumentos)
                self.assertEqual(401, codigo)
                self.assert_solo_error(datos)

    def test_API_TC11_nota_fuera_de_rango_por_http(self):
        codigo, _, datos = self.peticion(
            "POST", "/expedientes/101/nota", token="lab-maria", cuerpo='{"nota":101}')
        self.assertEqual(400, codigo)
        self.assert_solo_error(datos)
        self.assertEqual(82, self.nota_guardada("101"))

    def test_API_TC12_valores_especiales_en_json(self):
        # NaN e Infinity no son JSON estándar, pero json.loads de Python los acepta.
        for cuerpo in ('{"nota": true}', '{"nota": NaN}', '{"nota": Infinity}', '{"nota": "85"}', '{"nota": null}', '{}'):
            with self.subTest(cuerpo=cuerpo):
                self.reiniciar_estado()
                codigo, _, datos = self.peticion(
                    "POST", "/expedientes/101/nota", token="lab-maria", cuerpo=cuerpo)
                self.assertEqual(400, codigo)
                self.assert_solo_error(datos)
                self.assertEqual(82, self.nota_guardada("101"))

    def test_API_SEC07_entrada_malformada_responde_400(self):
        casos = [
            ("JSON roto", {"cuerpo": "{"}),
            ("lista JSON", {"cuerpo": "[1, 2]"}),
            ("Content-Length negativo", {"content_length": -1}),
            ("Content-Length no numérico", {"content_length": "abc"}),
        ]
        for nombre, argumentos in casos:
            with self.subTest(caso=nombre):
                self.reiniciar_estado()
                codigo, _, datos = self.peticion(
                    "POST", "/expedientes/101/nota", token="lab-maria", **argumentos)
                self.assertEqual(400, codigo)
                self.assert_solo_error(datos)
                self.assertEqual(82, self.nota_guardada("101"))

    def test_API_SEC07_cuerpo_demasiado_grande(self):
        # Solo se declara el tamaño: el servidor debe rechazar sin leer el cuerpo.
        for tamano in (1025, 5000):
            with self.subTest(content_length=tamano):
                self.reiniciar_estado()
                codigo, _, datos = self.peticion(
                    "POST", "/expedientes/101/nota", token="lab-maria", content_length=tamano)
                self.assertEqual(413, codigo)
                self.assert_solo_error(datos)
                self.assertEqual(82, self.nota_guardada("101"))

    def test_API_SEC07_cuerpo_en_el_limite_de_1024_bytes_se_acepta(self):
        base = '{"nota": 85, "relleno": "%s"}'
        cuerpo = base % ("x" * (1024 - len(base % "")))
        self.assertEqual(1024, len(cuerpo.encode("utf-8")))
        codigo, _, _ = self.peticion("POST", "/expedientes/101/nota", token="lab-maria", cuerpo=cuerpo)
        self.assertEqual(200, codigo)
        self.assertEqual(85, self.nota_guardada("101"))

    def test_API_SEC07_rutas_ambiguas_no_se_resuelven(self):
        casos = [
            ("GET", "/expedientes/101/extra", None),
            ("GET", "/expedientes/101/nota", None),
            ("POST", "/expedientes/101/x/nota", '{"nota": 5}'),
            ("POST", "/expedientes/101/nota/extra", '{"nota": 5}'),
            ("POST", "/expedientes//nota", '{"nota": 5}'),
        ]
        for metodo, ruta, cuerpo in casos:
            with self.subTest(ruta=f"{metodo} {ruta}"):
                self.reiniciar_estado()
                codigo, _, datos = self.peticion(metodo, ruta, token="lab-maria", cuerpo=cuerpo)
                self.assertEqual(404, codigo)
                self.assert_solo_error(datos)
                self.assertEqual(82, self.nota_guardada("101"))


if __name__ == "__main__":
    unittest.main()
