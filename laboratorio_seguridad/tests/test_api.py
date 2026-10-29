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


class PruebasApi(unittest.TestCase):
    def setUp(self):
        ServidorLaboratorio.estado = estado_inicial()
        self.servidor = ThreadingHTTPServer(("127.0.0.1", 0), ServidorLaboratorio)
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

    def assert_solo_error(self, datos):
        self.assertEqual({"error"}, set(datos))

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
        self.assertEqual("denegado", self.estado["auditoria"][-1]["resultado"])
        self.assertNotIn("lab-", str(self.estado["auditoria"]))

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
        self.assertNotIn("lab-", str(self.estado["auditoria"]))


if __name__ == "__main__":
    unittest.main()
