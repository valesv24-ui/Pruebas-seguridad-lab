# Fases B y C · Diseño automatizado, TDD, implementación y ejecución

Proyecto: *Laboratorio local de seguridad de expedientes académicos*. Todo se ejecutó en `127.0.0.1` con datos sintéticos. Los 12 casos (TC-01 a TC-12), los requisitos SEC y las amenazas R-xx vienen de la Fase A (`01_fase_A_requisitos_amenazas.md`, `../casos_prueba.csv`).

## B.1 Automatización de los casos

Se automatizaron **los 12 casos** (el mínimo era 8), más 6 pruebas complementarias de integración (SEC-03, SEC-06 y 4 de SEC-07) y 2 de auditoría. Total al momento de las ejecuciones limpias de C.1: **30 pruebas** (26 nuestras + 4 de la suite inicial del profesor, que se conserva). Después se agregaron TC-13 (OBS-07) y 3 pruebas de mensajes (OBR-04): **34 pruebas** en la versión final (`evidencias/ejecucion_final_1.txt` y `ejecucion_final_2.txt`, ambas OK).

| Archivo | Nivel | Pruebas | Contenido |
| --- | --- | --- | --- |
| `tests/test_unidad.py` | Unidad | 14 | `CasosPositivos` (TC-01..03), `CasosNegativos` (TC-04..09), `CasosFrontera` (TC-10..12), `CasosAuditoriaComplementarios` (2) |
| `tests/test_api.py` | Integración (HTTP real, puerto efímero, estado reiniciado) | 12 | API-TC01, 04, 06, 08, 11, 12; API-SEC03; API-SEC06; API-SEC07 (×4) |
| `tests/test_laboratorio.py` | Suite inicial del profesor | 4 | Se conserva sin cambios |

Decisiones de diseño de las pruebas:

- **Cada prueba puede fallar si el control falla.** Antes de corregir se ejecutó la suite contra el código base (`75b3565`) y 18 de las 26 pruebas nuevas fallaron (evidencia: `evidencias/suite_final_sobre_codigo_base.txt`). Los casos que pasan en el código base (TC-01, TC-03, TC-07, TC-10) son deliberadamente de "control no demasiado restrictivo" o de regresión.
- Las pruebas de error no solo comprueban el código HTTP: verifican que el cuerpo contenga **solo** la clave `error`, que la nota almacenada **no cambió** y que la bitácora **no contiene tokens**.
- Los bucles con varios valores usan `subTest` y reinician el estado en cada valor, para que un valor aceptado indebidamente no contamine al siguiente.
- Las pruebas de red tienen tiempo máximo de 3 s: un servidor bloqueado (Content-Length negativo) se reporta como fallo, no cuelga la suite.
- El tamaño `413` se prueba declarando la longitud sin enviar el cuerpo (así el resultado no depende de un reinicio de conexión del sistema operativo) y se comprueba la frontera de 1024 bytes exactos (se acepta).

## B.2 Ciclos TDD (rojo → verde → refactor)

| Ciclo | Fase | Commit | Evidencia | Qué muestra |
| --- | --- | --- | --- | --- |
| 1 · Autorización y confidencialidad (SEC-01, 02, 05, 06) | Rojo | `8924722` | `evidencias/ciclo1_1_rojo.txt` | 11 pruebas, 7 fallos: IDOR horizontal, cambio entre sedes, bitácora sin denegaciones y con token |
| | Verde | `e535029` | `ciclo1_2_verde.txt` | `puede_leer`, `puede_modificar_nota`, `_auditar`: 11/11 |
| | Refactor | `9557c79` | `ciclo1_3_refactor.txt` | Se extrae `_resolver` y constantes de error: 11/11 |
| 2 · Sesiones, validación y robustez (SEC-03, 04, 07) | Rojo | `fe7b49e` | `ciclo2_1_rojo.txt` | 24 pruebas, 17 fallos: sesiones revocadas/expiradas válidas, notas 101/-1/true/NaN/inf aceptadas, Content-Length -1 bloquea el hilo, ruta `/expedientes/101/x/nota` modifica el 101 |
| | Verde | `0fbcaac` | `ciclo2_2_verde.txt` | 24/24 |
| | Refactor | `09579d2` | `ciclo2_3_refactor.txt` | Se extrae `_leer_nota` y `TAMANO_MAXIMO_CUERPO`: 28/28 |
| Fase C · Regresión por hallazgo de la revisión estática (SEC-06) | Rojo | `91a7963` | `faseC_regresion_1_rojo.txt` | 2 pruebas nuevas fallan: revocaciones y accesos con sesión inválida sin auditar |
| | Verde | `d9a5781` | `faseC_regresion_2_verde.txt` | 30/30 (regresión completa; la suite tenía entonces 30 pruebas) |

## C.1 Ejecución de la suite en estado limpio (2 veces)

### C.1a Versión final (34 pruebas): ejecuciones vigentes

Cada ejecución se hizo sobre un **clon nuevo** del repositorio en el commit `b603473`, sin `__pycache__` ni entorno previo. Los commits posteriores solo modifican documentos, CSV y evidencias: `git diff b603473 HEAD -- laboratorio_seguridad` queda vacío.

| | Valor |
| --- | --- |
| Comando | `python3 -m unittest discover -s tests -v` (desde `laboratorio_seguridad/`) |
| Python | 3.12.3 |
| SO | Linux 6.18.44 (contenedor) |
| Ejecución 1 | 34 pruebas, **OK**, 6,04 s: `evidencias/ejecucion_final_1.txt` |
| Ejecución 2 | 34 pruebas, **OK**, 6,04 s: `evidencias/ejecucion_final_2.txt` |

### C.1b Cifras históricas (suite de 30 pruebas, commit `154d6a3`)

Se conservan como registro del avance. Cada ejecución se hizo sobre un **clon nuevo** del repositorio, sin `__pycache__` ni entorno previo, en el commit `154d6a3`.

| | Valor |
| --- | --- |
| Comando | `python3 -m unittest discover -s tests -v` (desde `laboratorio_seguridad/`) |
| Python | 3.13.18 (el código exige 3.10+; no hay dependencias externas) |
| SO | Linux 6.18.44 (contenedor) |
| Ejecución 1 (histórica) | 30 pruebas, **OK**, 6,05 s: `evidencias/ejecucion_limpia_1.txt` |
| Ejecución 2 (histórica) | 30 pruebas, **OK**, 6,05 s: `evidencias/ejecucion_limpia_2.txt` |

Nota: el encabezado de `ejecucion_limpia_1.txt` y `_2.txt` se corrigió al hash `154d6a3`. Originalmente decía `a8e464f`, que era el hash de ese commit antes de integrar el trabajo de la Fase A/F con `git pull --rebase`; ese hash ya no existe en el historial. Los hashes de todo este documento corresponden al historial vigente de `main`.

Resultados idénticos en ambas: no hay pruebas intermitentes ni dependientes del orden.

## C.2 Pruebas manuales por API (curl)

Guion reproducible: `evidencias/pruebas_manuales.sh` (reinicia el servidor con datos limpios en cada caso). Salidas completas en `evidencias/manuales_codigo_base.txt` y `evidencias/manuales_version_corregida.txt`. Se ejecutaron las 8 (el mínimo era 4, incluyendo acceso entre sedes y entrada inválida).

| ID | Petición | Esperado | Código base | Versión corregida |
| --- | --- | --- | --- | --- |
| MP-01 | `GET /health` | 200 | 200 ✅ | 200 ✅ |
| MP-02 | María (Central) `GET /expedientes/202` (Pacífico) | 403 sin datos | **200 con nota 91** ❌ | 403 `{"error":…}` ✅ |
| MP-03 | María `POST /expedientes/202/nota {"nota":10}` | 403 y nota sigue 91 | **200, la nota pasó a 10** ❌ | 403, nota sigue en 91 ✅ |
| MP-04 | María `POST /expedientes/101/nota {"nota":150}` | 400 y nota sigue 82 | **200, nota 150 guardada** ❌ | 400, nota sigue en 82 ✅ |
| MP-05 | María `POST` con cuerpo `{roto` | 400 | 400 ✅ | 400 ✅ |
| MP-06 | `lab-vencida` `GET /expedientes/101` | 401 | **200 con datos** ❌ | 401 ✅ |
| MP-07 | Ana revoca; luego `GET /expedientes/101` | 200 y 401 | 200 y **200 con datos** ❌ | 200 y 401 ✅ |
| MP-08 | Sin encabezado / token inventado | 401 | 401 ✅ | 401 ✅ |

## C.3 Revisión estática con lista de comprobación

Se revisó el código base (`75b3565`) línea por línea contra cinco puntos de control. Referencias: `src/lab.py` (L) y `servidor.py` (S) del código base.

| Control | Pregunta | Resultado en el código base | Hallazgo |
| --- | --- | --- | --- |
| **Permisos** | ¿Se comprueba rol, sede y dueño en cada operación? | **No.** La lectura no autoriza nada (L46-48). El cambio solo mira el rol docente (L58) y no la sede (L62). | D-01, D-02 |
| **Sesiones** | ¿Se rechazan sesiones revocadas, expiradas y ya revocadas? | **No.** `autenticar` ignora `revocada` y `expirada` (L32-36) y `revocar_sesion` acepta sesiones inválidas (L69-73). | D-03 |
| **Validación** | ¿Se valida tipo, rango y valores especiales de la nota? ¿Y la entrada HTTP? | **No.** Solo `isinstance(int, float)` (L60): acepta `True`, `NaN`, `inf`, 150, -1. `Content-Length` negativo bloquea el hilo (S43). Las rutas se resuelven con `startswith/endswith/split` (S28, S38, S49). | D-04, D-05, D-06 |
| **Errores** | ¿Los errores son genéricos y sin datos? | **Sí** en la API: solo la clave `error`, mismo mensaje 401 para token ausente, inventado, revocado o expirado, y `Cache-Control: no-store`. Se conserva y se prueba (SEC-05). | — |
| **Exposición de datos** | ¿Algún secreto en respuestas o logs? | La bitácora guarda el **token completo** (L47, L64). El log del servidor no imprime encabezados. | D-07 |
| **Auditoría** | ¿Se registran intentos permitidos y denegados, con quién/qué/resultado? | **No.** Solo éxitos y con `token` en lugar de usuario (L47, L64); revocaciones y 401/403 no se registran. | D-07, D-08 |

## C.4 Defectos confirmados y corregidos

Cada defecto está **confirmado** por una prueba que falla sobre el código base y pasa tras la corrección (columnas de evidencia). Sirve como entrada para `hallazgos.csv` de la Fase F.

| ID | Amenaza / req. | Defecto | Severidad | Pruebas que lo confirman | Corrección (commit) |
| --- | --- | --- | --- | --- | --- |
| D-01 | R-01 · SEC-01 | Lectura de expedientes ajenos (IDOR horizontal y entre sedes): no hay política de autorización de lectura | Crítica | TC-04, TC-05, API-TC04, MP-02 | `puede_leer` (`e535029`) |
| D-02 | R-02 · SEC-02 | Un docente cambia notas de otra sede: solo se valida el rol | Crítica | TC-06, API-TC06, MP-03 | `puede_modificar_nota` (`e535029`) |
| D-03 | R-03 · SEC-03 | Sesiones revocadas y expiradas siguen siendo válidas; se puede revocar una sesión inválida | Alta | TC-08, TC-09, API-TC08, MP-06, MP-07 | `autenticar` y `revocar_sesion` (`0fbcaac`) |
| D-04 | R-04 · SEC-04 | La nota no se valida (rango, `bool`, `NaN`, `inf`) | Alta | TC-11, TC-12, API-TC11, API-TC12, MP-04 | `_nota_valida` (`0fbcaac`) |
| D-05 | R-07 · SEC-07 | `Content-Length: -1` deja el hilo bloqueado esperando datos (DoS local) | Media | API-SEC07 (cabecera inválida) | Rechazo 400 si `< 0` (`0fbcaac`) |
| D-06 | R-02 · SEC-07 | Ruta ambigua `POST /expedientes/101/x/nota` se resuelve como actualización del 101 | Media | API-SEC07 (rutas ambiguas) | Rutas por segmentos exactos (`0fbcaac`) |
| D-07 | R-05 · SEC-06 | La bitácora almacena el token completo y no el usuario | Media | TC-02, TC-04, API-SEC06 | `_auditar` (`e535029`) |
| D-08 | R-08 · SEC-06 | No se auditan denegaciones (403), intentos con sesión inválida (401) ni revocaciones | Media | TC-04, API-SEC06, `test_SEC06_*` | `_auditar` y `_resolver` (`e535029`, `d9a5781`) |

## C.5 Observaciones no corregidas y riesgo residual

No se confirmaron con prueba o quedan fuera del alcance del laboratorio; deben aparecer en el dictamen de la Fase F:

1. **Estado compartido sin sincronización.** `ThreadingHTTPServer` atiende en hilos y `estado` es un `dict` global sin `Lock`. Con esta carga no se observó ningún problema, pero no se probó concurrencia.
2. **Enumeración de IDs.** Un usuario autenticado distingue `404` (no existe) de `403` (existe pero ajeno). El orden está documentado en la Fase A (A.3) y se mantuvo.
3. **Los 400 y 404 no se auditan** (solo las lecturas, cambios y revocaciones permitidos o denegados por 401/403).
4. **Sin límite de intentos** ni bloqueo ante repetición de accesos denegados.
5. **Bitácora en memoria**, sin límite de tamaño y sin integridad (no persiste ni está firmada).
6. **Tokens estáticos y sin TLS**: fuera del alcance (A.1); el laboratorio no demuestra seguridad de autenticación.

Las pruebas automatizadas demuestran que los controles probados funcionan para los casos y valores diseñados; **no demuestran ausencia de defectos**.
