#!/usr/bin/env bash
# Pruebas manuales por API (MP-01..MP-08) con curl contra 127.0.0.1:8765.
# Uso:  bash evidencias/pruebas_manuales.sh <carpeta_laboratorio_seguridad>
# Cada prueba arranca el servidor con datos sintéticos limpios y lo detiene al terminar.
set -u
DIR="${1:?indica la carpeta laboratorio_seguridad}"
URL=http://127.0.0.1:8765
cd "$DIR" || exit 1

nueva_sesion() { python3 servidor.py >/dev/null 2>&1 & PID=$!; for _ in $(seq 1 50); do curl -s -o /dev/null "$URL/health" && break; sleep 0.1; done; }
fin_sesion()   { kill "$PID" 2>/dev/null; wait "$PID" 2>/dev/null; }
# peticion <metodo> <ruta> [token] [cuerpo]  -> imprime comando, HTTP y cuerpo
peticion() {
  local metodo=$1 ruta=$2 token=${3:-} cuerpo=${4:-} args=(-s -X "$1" -w '\nHTTP %{http_code}')
  [ -n "$token" ] && args+=(-H "Authorization: Bearer $token")
  [ -n "$cuerpo" ] && args+=(-H 'Content-Type: application/json' --data "$cuerpo")
  echo "\$ curl -X $metodo ${token:+-H 'Authorization: Bearer $token' }${cuerpo:+--data '$cuerpo' }$URL$ruta"
  curl "${args[@]}" "$URL$ruta"; echo
}
caso() { echo; echo "=== $1 · $2 ==="; echo "Esperado: $3"; nueva_sesion; }

caso MP-01 "Salud del servicio" "200 {estado: laboratorio}"
peticion GET /health; fin_sesion
caso MP-02 "Acceso entre sedes (docente Central lee expediente de Pacífico)" "403 sin datos"
peticion GET /expedientes/202 lab-maria; fin_sesion
caso MP-03 "Cambio de nota entre sedes" "403; la nota 202 sigue en 91"
peticion POST /expedientes/202/nota lab-maria '{"nota":10}'
peticion GET /expedientes/202 lab-admin; fin_sesion
caso MP-04 "Entrada inválida: nota fuera de rango (150)" "400; la nota 101 sigue en 82"
peticion POST /expedientes/101/nota lab-maria '{"nota":150}'
peticion GET /expedientes/101 lab-admin; fin_sesion
caso MP-05 "Entrada inválida: JSON roto" "400 JSON inválido"
peticion POST /expedientes/101/nota lab-maria '{roto'; fin_sesion
caso MP-06 "Sesión expirada" "401 sin datos"
peticion GET /expedientes/101 lab-vencida; fin_sesion
caso MP-07 "Sesión revocada" "200 y luego 401"
peticion POST /sesiones/revocar lab-ana
peticion GET /expedientes/101 lab-ana; fin_sesion
caso MP-08 "Sin encabezado Authorization / token inventado" "401 en ambos"
peticion GET /expedientes/101
peticion GET /expedientes/101 lab-inventado; fin_sesion
