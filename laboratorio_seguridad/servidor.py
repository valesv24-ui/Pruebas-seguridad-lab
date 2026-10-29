"""API de laboratorio; escucha SOLO en 127.0.0.1. No desplegar públicamente."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit
from src.lab import estado_inicial, leer_expediente, actualizar_nota, revocar_sesion


TAMANO_MAXIMO_CUERPO = 1024  # bytes; SEC-07


class ServidorLaboratorio(BaseHTTPRequestHandler):
    estado = estado_inicial()

    def _token(self):
        encabezado = self.headers.get("Authorization", "")
        return encabezado[7:] if encabezado.startswith("Bearer ") else ""

    def _salida(self, codigo, datos):
        cuerpo = json.dumps(datos, ensure_ascii=False).encode("utf-8")
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(cuerpo)))
        self.end_headers()
        self.wfile.write(cuerpo)

    def _leer_nota(self):
        """Lee y valida el cuerpo JSON. Devuelve (nota, None) o (None, (codigo, error))."""
        try:
            cantidad = int(self.headers.get("Content-Length", "0"))
            if cantidad < 0:
                return None, (400, {"error": "Content-Length inválido"})
            if cantidad > TAMANO_MAXIMO_CUERPO:
                return None, (413, {"error": "Solicitud demasiado grande"})
            datos = json.loads(self.rfile.read(cantidad).decode("utf-8"))
        except (ValueError, UnicodeError):
            return None, (400, {"error": "JSON inválido"})
        if not isinstance(datos, dict):
            return None, (400, {"error": "Objeto JSON esperado"})
        return datos.get("nota"), None

    def do_GET(self):
        ruta = urlsplit(self.path).path
        if ruta == "/health":
            return self._salida(200, {"estado": "laboratorio"})
        segmentos = ruta.split("/")  # "/expedientes/101" -> ["", "expedientes", "101"]
        if len(segmentos) == 3 and segmentos[1] == "expedientes" and segmentos[2]:
            codigo, resultado = leer_expediente(self.estado, self._token(), segmentos[2])
            return self._salida(codigo, resultado)
        return self._salida(404, {"error": "Ruta inexistente"})

    def do_POST(self):
        ruta = urlsplit(self.path).path
        if ruta == "/sesiones/revocar":
            codigo, resultado = revocar_sesion(self.estado, self._token())
            return self._salida(codigo, resultado)
        segmentos = ruta.split("/")  # "/expedientes/101/nota" -> ["", "expedientes", "101", "nota"]
        if len(segmentos) == 4 and segmentos[1] == "expedientes" and segmentos[2] and segmentos[3] == "nota":
            nota, error = self._leer_nota()
            if error:
                return self._salida(*error)
            codigo, resultado = actualizar_nota(self.estado, self._token(), segmentos[2], nota)
            return self._salida(codigo, resultado)
        return self._salida(404, {"error": "Ruta inexistente"})

    def log_message(self, fmt, *args):
        # Log sin encabezados de autorización.
        print("[LAB] " + fmt % args)


if __name__ == "__main__":
    servidor = ThreadingHTTPServer(("127.0.0.1", 8765), ServidorLaboratorio)
    print("Laboratorio: http://127.0.0.1:8765 (CTRL+C para finalizar)")
    servidor.serve_forever()
