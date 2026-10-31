# Fase F · Análisis de resultados y dictamen

Responsable de la fase: Valery Salas Vargas. Fuente de los datos: ejecuciones reales de la Fase C (`docs/02_fase_BC_implementacion_y_ejecucion.md` y la carpeta `evidencias/`). El código base es el commit `75b3565`; la versión corregida evaluada, el `b603473` (el código fuente no cambia en los commits posteriores, que solo agregan documentos y evidencias).

## F.1 Consolidación de los 13 casos

| Caso | Tipo | Requisito | Código base (`75b3565`) | Versión corregida (`b603473`) | Evidencia |
| --- | --- | --- | --- | --- | --- |
| TC-01 | Positivo | SEC-01 | Aprobado | Aprobado | `suite_final_sobre_codigo_base.txt`, `ejecucion_final_1/2.txt` |
| TC-02 | Positivo | SEC-02, SEC-06 | **Fallido** | Aprobado | ídem |
| TC-03 | Positivo | SEC-01 | Aprobado | Aprobado | ídem |
| TC-04 | Negativo | SEC-01, SEC-05, SEC-06 | **Fallido** | Aprobado | ídem + MP (API) |
| TC-05 | Negativo | SEC-01, SEC-05 | **Fallido** | Aprobado | ídem + MP-02 |
| TC-06 | Negativo | SEC-02, SEC-05 | **Fallido** | Aprobado | ídem + MP-03 |
| TC-07 | Negativo | SEC-02 | Aprobado | Aprobado | ídem |
| TC-08 | Negativo | SEC-03, SEC-05 | **Fallido** | Aprobado | ídem + MP-07 |
| TC-09 | Negativo | SEC-03, SEC-05 | **Fallido** | Aprobado | ídem + MP-06 |
| TC-10 | Frontera | SEC-04 | Aprobado | Aprobado | ídem |
| TC-11 | Frontera | SEC-04, SEC-05 | **Fallido** | Aprobado | ídem + MP-04 |
| TC-12 | Frontera | SEC-04 | **Fallido** | Aprobado | ídem |
| TC-13 | Negativo | SEC-02, SEC-04, SEC-05 | **Fallido** | Aprobado | Prueba `test_OBS07_...` ejecutada contra `75b3565` (12 subcasos fallan) y contra la versión corregida (34/34 en `b603473`) |

| Estado | Código base | Versión corregida |
| --- | --- | --- |
| Aprobado | 4 | 13 |
| Fallido | 9 | 0 |
| Bloqueado | 0 | 0 |
| No ejecutado | 0 | 0 |
| **Planificados** | **13** | **13** |

TC-13 se agregó después de la inspección cruzada (OBS-07): verifica que la autorización se evalúe antes que la validación. Contra el código base falla, porque un docente de otra sede recibe 200 o 400 en lugar de 403.

Los 4 casos que aprueban en el código base (TC-01, TC-03, TC-07 y TC-10) verifican controles que ya existían o que la corrección no debía volver demasiado restrictivos. Que pasen antes y después muestra que las correcciones no rompieron los accesos legítimos.

## F.2 Indicadores

**Sobre los 13 casos diseñados (12 originales + TC-13):**

| Indicador | Fórmula | Código base | Versión corregida |
| --- | --- | --- | --- |
| Tasa de aprobación | aprobados / (aprobados + fallidos) × 100 | 4 / (4 + 9) × 100 = **30,8 %** | 13 / (13 + 0) × 100 = **100 %** |
| Avance | (aprobados + fallidos) / planificados × 100 | (4 + 9) / 13 × 100 = **100 %** | (13 + 0) / 13 × 100 = **100 %** |
| Cobertura de requisitos | requisitos con ≥1 prueba válida / requisitos definidos × 100 | 7 / 7 × 100 = **100 %** | 7 / 7 × 100 = **100 %** |

**Datos complementarios:**

| Conjunto | Código base | Versión corregida |
| --- | --- | --- |
| Suite automatizada nueva (26 pruebas) | 8 aprobadas, 18 fallidas (17 FAIL + 1 ERROR) → 30,8 % | 26 / 26 |
| Suite completa (26 + 4 del profesor), histórico en `154d6a3` | — | 30 / 30, en 2 corridas limpias idénticas |
| Suite completa tras OBS-06 y OBS-07 (27 + 4) | — | 31 / 31 |
| Suite completa tras OBR-01 a OBR-06 (30 + 4) | 24 de 34 pruebas fallan, 0 ERROR (`evidencias/obr_01_03_suite_sobre_codigo_base.txt`) | 34 / 34, en 2 corridas limpias (`evidencias/ejecucion_final_1.txt` y `_2.txt`) |
| Pruebas manuales (MP-01 a MP-08) | 3 aprobadas, 5 fallidas → 37,5 % | 8 / 8 → 100 % |

Una "prueba válida" para la cobertura es una que se ejecuta, tiene un oráculo explícito y **se demostró que falla cuando el control falla** (corrida contra `75b3565`). La cobertura es igual en ambas versiones porque mide si las pruebas existen, no si pasan.

> **Advertencia de interpretación.** El 100 % de aprobación no autoriza por sí solo la liberación: solo dice que los escenarios diseñados se comportan como se esperaba. Con el código base, en cambio, uno solo de los fallos críticos (H-01 o H-02) bastaba para bloquearla, cualquiera fuera la tasa.

## F.3 Registro de hallazgos

El detalle completo está en `../hallazgos.csv`, con la plantilla del Anexo A.2. Los IDs H-01 a H-08 equivalen a D-01 a D-08 de la Fase C.

| ID | Severidad | Requisito | Hallazgo | Estado final |
| --- | --- | --- | --- | --- |
| H-01 | Crítica | SEC-01 | Lectura de expedientes ajenos y de otra sede | Corregido y verificado |
| H-02 | Crítica | SEC-02 | Docente cambia notas de otra sede | Corregido y verificado |
| H-03 | Alta | SEC-03 | Sesiones revocadas y expiradas siguen siendo válidas | Corregido y verificado |
| H-04 | Alta | SEC-04 | Nota sin validar (rango, `bool`, `NaN`, `inf`) | Corregido y verificado |
| H-05 | Media | SEC-07 | `Content-Length: -1` bloquea el hilo del servidor | Corregido y verificado |
| H-06 | Media | SEC-07 | Ruta ambigua `/expedientes/101/x/nota` modifica el 101 | Corregido y verificado |
| H-07 | Media | SEC-06 | La bitácora guarda el token completo | Corregido y verificado |
| H-08 | Media | SEC-06 | No se auditan denegaciones, intentos con sesión inválida ni revocaciones | Corregido y verificado |
| H-09 | Baja | SEC-05 | 404 frente a 403 permite enumerar los IDs existentes | Aceptado como riesgo residual |
| H-10 | Por determinar | SEC-02 | Estado compartido sin `Lock` en un servidor con hilos | Por investigar (no concluyente) |
| FP-01 | Informativa | SEC-06 | Sospecha de que el log imprime el encabezado `Authorization` | Falso positivo |

**Explicación técnica de los casos no confirmados:**
- **FP-01 (falso positivo):** `log_message` del servidor solo recibe la línea de solicitud (método, ruta y protocolo) y el código de respuesta; los encabezados nunca se le pasan. Por eso el token no puede aparecer en la consola.
- **H-10 (no concluyente):** `ThreadingHTTPServer` atiende cada petición en un hilo y `estado` es un `dict` sin sincronización. En las ejecuciones no se observó ningún problema, pero ninguna prueba ejerce concurrencia, así que no se puede afirmar ni descartar una pérdida de actualización.

**Fallos del producto frente a fallos de la prueba:** los 18 fallos de la suite contra el código base son **del producto**, y H-01 a H-04 se reproducen también por HTTP sin usar la suite (MP-02 a MP-07). Un caso merece distinguirse: `test_SEC06_revocacion_queda_auditada` aparece como **ERROR** (`IndexError: list index out of range`) y no como FAIL. La causa sigue siendo el producto, porque la bitácora está vacía (H-08), pero la prueba accede a `auditoria[-1]` sin comprobar antes que haya eventos. Se registra como observación de calidad de la prueba en el acta (Fase D), no como un defecto adicional.

## F.4 Dictamen de liberación

**Decisión: LIBERAR CON CONDICIONES**, solo para uso como laboratorio local con datos sintéticos.
**Para cualquier entorno con datos reales: NO LIBERAR.**

Fundamento:

1. Los dos hallazgos críticos (H-01 y H-02) y los dos altos (H-03 y H-04) están corregidos. Cada uno se confirmó con una prueba que falla en `75b3565` y pasa en `d9a5781`, y con pruebas manuales por HTTP.
2. No quedan defectos confirmados abiertos de severidad crítica, alta ni media.
3. La autenticación es **simulada** (tokens estáticos y legibles, sin contraseñas ni caducidad por tiempo). Ningún resultado de esta campaña demuestra la seguridad de un mecanismo de autenticación real.

Condiciones:

- **C-1.** Ejecutar solo en `127.0.0.1` y solo con los datos de `estado_inicial()`.
- **C-2.** Correr la suite completa (34 pruebas en verde) antes de cada cambio o entrega.
- **C-3.** Mantener el aviso "NO apto para producción" en el README y en el código.
- **C-4.** Investigar H-10 con una prueba concurrente antes de cualquier uso con varios usuarios simultáneos.

**Defectos abiertos:** ninguno confirmado. Quedan H-09 (aceptado) y H-10 (por investigar).

**Riesgo residual:**

| Riesgo | Por qué queda | Tratamiento sugerido si el sistema evolucionara |
| --- | --- | --- |
| Enumeración de IDs (H-09) | Decisión de diseño justificada; no expone contenido | Responder 404 a quien no tenga permiso sobre el recurso |
| Concurrencia sin sincronizar (H-10) | No se probó | `threading.Lock` alrededor de las escrituras y una prueba con hilos simultáneos |
| Las respuestas 400 y 404 no se auditan | Fuera de los requisitos priorizados | Registrar también los datos inválidos y los recursos inexistentes |
| Sin límite de intentos | Fuera de alcance | Limitar los intentos por token y alertar ante denegaciones repetidas |
| Bitácora en memoria, sin límite ni integridad | Laboratorio sin persistencia | Almacenamiento de solo-anexión, con marca de tiempo y protegido |
| Tokens estáticos y sin TLS | Autenticación simulada (alcance A.1) | Autenticación real, sesiones con caducidad y TLS fuera de loopback |

**Limitaciones del estudio:** las pruebas cubren los valores y escenarios diseñados, no todo el espacio de entradas. No hubo DAST automatizado ni pruebas de concurrencia. Las corridas históricas se hicieron en Linux con Python 3.13 y las finales con Python 3.12.3; Windows se valida en la prueba de reproducibilidad de la Fase E. Las pruebas demuestran que los controles probados funcionan; **no demuestran ausencia de defectos**.

**Responsable de la decisión (hipotético):** Valery Salas Vargas, Líder de QA del equipo. Fecha: 2026-10-30.
