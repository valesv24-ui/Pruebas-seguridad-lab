# Laboratorio local: seguridad de expedientes académicos

**Material didáctico, NO apto para producción.** Solo ejecutar en una máquina propia, en `127.0.0.1`, con datos y credenciales completamente ficticias. No publicar en Internet ni conectar a datos reales. Los tokens (`lab-ana`, etc.) no son credenciales reales: **no copiar esta estrategia de autenticación a un sistema real**.

## Requisitos

- Python 3.10 o superior (se probó con Python 3.12 en Linux y Windows, 3.13 y 3.14 en Windows).
- Solo biblioteca estándar: **no hay que instalar paquetes** ni crear un entorno virtual.
- `curl` (en Windows: `curl.exe`) solo para las pruebas manuales.

## Instalación

```text
git clone https://github.com/valesv24-ui/Pruebas-seguridad-lab.git
cd Pruebas-seguridad-lab/laboratorio_seguridad
python --version
```

(O descomprimir el ZIP y entrar a la carpeta `laboratorio_seguridad`.) **Todos los comandos siguientes se ejecutan desde `laboratorio_seguridad/`.** En Linux/macOS usar `python3` en lugar de `python`.

## Ejecutar las pruebas automatizadas

| Qué | Comando |
| --- | --- |
| Toda la suite (34 pruebas) | `python -m unittest discover -s tests -v` |
| Solo unidad (lógica de negocio) | `python -m unittest tests.test_unidad -v` |
| Solo integración (servidor HTTP real, puerto efímero) | `python -m unittest tests.test_api -v` |
| Una prueba concreta | `python -m unittest tests.test_unidad.CasosNegativos.test_TC04_estudiante_no_lee_expediente_ajeno_ni_se_filtra -v` |

Resultado esperado en la versión corregida: `Ran 34 tests ... OK` (unos 6 segundos). Cada prueba reinicia los datos sintéticos, y las de integración levantan su propio servidor en un puerto libre, por lo que **no hace falta tener `servidor.py` corriendo** y no choca con el puerto 8765.

Los nombres de las pruebas llevan el identificador del caso (`TC-01` a `TC-13`) de `casos_prueba.csv` y de `matriz_trazabilidad.csv`.

### Reproducir el estado rojo (código original del profesor)

El código base con los defectos intencionales está en el commit `75b3565`. Para ver cómo fallan las pruebas nuevas contra él:

```text
git checkout 75b3565 -- src servidor.py
python -m unittest discover -s tests -v      # fallan 24 pruebas (47 comprobaciones, contando subpruebas) y no hay errores
git checkout HEAD -- src servidor.py         # volver a la versión corregida
```

## Servidor local y pruebas manuales

1. En una terminal: `python servidor.py` (escucha en `http://127.0.0.1:8765`; CTRL+C para detener).
2. En otra terminal:
   - Salud: `curl.exe http://127.0.0.1:8765/health`
   - Consulta legítima: `curl.exe -H "Authorization: Bearer lab-ana" http://127.0.0.1:8765/expedientes/101`
   - Acceso entre sedes (debe dar 403): `curl.exe -H "Authorization: Bearer lab-maria" http://127.0.0.1:8765/expedientes/202`
   - Nota inválida (debe dar 400 con el mensaje `Nota inválida: debe ser un número entre 0 y 100.`). En Windows PowerShell se envía el cuerpo por tubería para no depender del escape de comillas: `'{"nota":150}' | curl.exe -i -X POST -H "Authorization: Bearer lab-maria" --data-binary "@-" http://127.0.0.1:8765/expedientes/101/nota`. En Git Bash o Linux: `curl -i -X POST -H "Authorization: Bearer lab-maria" --data '{"nota":150}' http://127.0.0.1:8765/expedientes/101/nota`. Para comprobar que es otra causa, el cuerpo `'{roto'` debe responder `JSON inválido`.
   - Cambio legítimo en PowerShell: `Invoke-RestMethod -Uri "http://127.0.0.1:8765/expedientes/101/nota" -Method Post -Headers @{ Authorization = "Bearer lab-maria" } -ContentType "application/json" -Body '{"nota":85}'`
   - Revocar sesión: `curl.exe -X POST -H "Authorization: Bearer lab-ana" http://127.0.0.1:8765/sesiones/revocar`
3. Guion completo MP-01..MP-08 (arranca y detiene el servidor por sí mismo, en bash/Git Bash; el archivo `.gitattributes` mantiene sus finales de línea en LF, porque con CRLF bash falla): `bash ../evidencias/pruebas_manuales.sh .`

### Restablecer los datos sintéticos

Los datos y las sesiones viven solo en memoria. **Para volver al estado inicial basta detener el servidor (CTRL+C) y volver a ejecutar `python servidor.py`.** Las pruebas `unittest` reinician el estado solas antes de cada caso. No hay base de datos ni archivos que limpiar.

## Actores y reglas esperadas

| Actor | Token sintético | Sede | Permisos esperados |
| --- | --- | --- | --- |
| Ana, estudiante | `lab-ana` | Central | Leer solo su expediente 101 |
| Luis, estudiante | `lab-luis` | Pacífico | Leer solo su expediente 202 |
| María, docente | `lab-maria` | Central | Leer y modificar solo notas de su sede |
| Pedro, docente | `lab-pedro` | Pacífico | Leer y modificar solo notas de su sede |
| Admin | `lab-admin` | Global | Leer expedientes; no cambiar notas |
| Cuenta con sesión expirada | `lab-vencida` | Central | No debe consultar ni modificar |

Códigos: acceso denegado `403`; sesión ausente, revocada o expirada `401`; datos inválidos `400`; cuerpo mayor a 1024 bytes `413`; ruta inexistente o ambigua `404`; operación permitida `200`. Las respuestas de error contienen solo la clave `error` y todas llevan `Cache-Control: no-store`. Los textos fijos son: 401 `Sesión inválida o expirada. Inicie sesión nuevamente.` (igual para token ausente, inventado, revocado o expirado); 403 `No tiene permiso para realizar esta operación sobre el expediente.`; 400 de nota `Nota inválida: debe ser un número entre 0 y 100.`; 404 `No existe` o `Ruta inexistente`; 413 `Solicitud demasiado grande`. Un cambio rechazado conserva intacta la nota original. La bitácora (`estado["auditoria"]`) registra `{accion, usuario, id, resultado}` de intentos permitidos y denegados, y nunca el token.

## Estructura del repositorio

- `laboratorio_seguridad/src/lab.py`: lógica de negocio (política de acceso, validación de notas, sesiones, auditoría).
- `laboratorio_seguridad/servidor.py`: API HTTP local mínima.
- `laboratorio_seguridad/tests/test_unidad.py`: pruebas de unidad (TC-01 a TC-13, auditoría complementaria y mensajes de error de la Fase E.2).
- `laboratorio_seguridad/tests/test_api.py`: pruebas de integración por HTTP.
- `laboratorio_seguridad/tests/test_laboratorio.py`: suite inicial del profesor (se conserva sin cambiar sus aserciones; solo se renombraron dos pruebas por su conducta, `test_TC04_original_...` y `test_TC08_original_...`, y duplican a propósito TC-04 y TC-08 como comprobación independiente).
- `docs/01_fase_A_requisitos_amenazas.md`: Fase A (activos, amenazas, requisitos, criterios, trazabilidad).
- `docs/02_fase_BC_implementacion_y_ejecucion.md`: Fases B y C (ciclos TDD, ejecución, revisión estática, correcciones).
- `evidencias/`: salidas de cada ejecución (rojo/verde/refactor, ejecuciones limpias, pruebas manuales).
- `casos_prueba.csv`, `matriz_trazabilidad.csv`: diseño de casos y trazabilidad.

## Limitaciones conocidas

Autenticación con tokens estáticos y en memoria, sin TLS ni persistencia, y sin sincronización de hilos sobre el estado compartido. Es un laboratorio: ver el riesgo residual en la documentación de la Fase B/C.
