# Acta de inspección · Implementación y calidad de las pruebas

## 1. Datos de la inspección

| Campo | Valor |
| --- | --- |
| Proyecto | Laboratorio local de seguridad de expedientes académicos |
| Fecha | 30 de octubre de 2026 |
| Inspectora (revisora) | Persona 1: Valery Salas Vargas |
| Autor del material inspeccionado | Persona 2: Maykel Meoño González |
| Objetos inspeccionados | (1) Implementación de los controles: `laboratorio_seguridad/src/lab.py` (`puede_leer`, `puede_modificar_nota`, `autenticar`, `_nota_valida`, `_resolver`, `_auditar`) y `servidor.py`. (2) Pruebas: `tests/test_unidad.py` y `tests/test_api.py`. (3) `laboratorio_seguridad/README.md`. Versión: commit `e5d4c0c`. |
| Criterios | ¿La implementación cumple SEC-01 a SEC-07? ¿Cada prueba comprueba el efecto sobre los datos, es independiente y puede fallar cuando el control falla? ¿Los mensajes y el README son claros? |
| Método | Lectura del código contra los requisitos de la Fase A; revisión de la evidencia `evidencias/suite_final_sobre_codigo_base.txt` (suite nueva ejecutada contra el código del profesor); ejecución propia de la suite en Windows siguiendo solo el README (`evidencias/ejecucion_readme_windows_valery.txt`). |

## 2. Revisión de la calidad de las pruebas

| Pregunta | Respuesta | Evidencia |
| --- | --- | --- |
| ¿Comprueban el efecto sobre los datos? | **Sí.** Además del código HTTP, las pruebas negativas verifican que la nota almacenada no cambie (por ejemplo, 202 sigue en 91 en TC-06 y 101 sigue en 82 en TC-11), que la respuesta tenga solo la clave `error` y que la bitácora no contenga tokens. | `test_unidad.py` (`nota_guardada`, `assert_solo_error`, `assert_bitacora_sin_tokens`) |
| ¿Son independientes? | **Sí.** `setUp` crea un estado nuevo por prueba, los `subTest` reinician el estado en cada valor, y las pruebas API levantan su propio servidor en un puerto efímero. Dos ejecuciones limpias dieron el mismo resultado. | `ejecucion_limpia_1.txt`, `ejecucion_limpia_2.txt` |
| ¿Pueden fallar cuando el control falla? | **Sí.** Contra el código base (`75b3565`), 18 de las 26 pruebas nuevas fallan (17 FAIL y 1 ERROR), y lo hacen exactamente en los controles defectuosos. Las 8 que pasan verifican accesos legítimos o controles que ya existían (TC-01, TC-03, TC-07 y TC-10, entre otras), como corresponde. | `suite_final_sobre_codigo_base.txt` |

## 3. Observaciones

Severidad: **Alta** = puede ocultar un defecto; **Media** = dificulta el diagnóstico o la comprensión; **Baja** = mejora de mantenimiento o redacción.

| ID | Ubicación | Observación (verificable) | Severidad | Recomendación |
| --- | --- | --- | --- | --- |
| OBR-01 | `test_unidad.py` (líneas 45, 64, 150, 158, 163, 168) y `test_api.py` (línea 88) | Las pruebas leen `estado["auditoria"][-1]` sin comprobar antes que haya eventos. Cuando el control falla y la bitácora queda vacía, la prueba termina en **ERROR** (`IndexError: list index out of range`) en lugar de **FAIL** con un mensaje que explique la causa. Pasó en `test_SEC06_revocacion_queda_auditada` contra el código base. | Media | Crear un auxiliar `ultimo_evento()` que primero haga `assertTrue(auditoria, "SEC-06: la operación no quedó registrada")` y usarlo en los 7 lugares. |
| OBR-02 | `test_api.py`, `setUp` | Las pruebas de integración usan `ServidorLaboratorio` sin silenciar `log_message`. La salida de `unittest` se mezcla con líneas `[LAB] "GET /expedientes/101 HTTP/1.1" 401 -` (se ve en mi ejecución en Windows), y eso dificulta leer el reporte y ubicar un fallo. | Baja | Usar en las pruebas una subclase que redefina `log_message` sin salida. |
| OBR-03 | `tests/test_laboratorio.py` | La suite del profesor conserva los nombres `test_rojo_estudiante_no_consulta_expediente_ajeno` y `test_rojo_sesion_revocada_no_permita_lecturas`, que ahora **pasan**. "Rojo" describe una fase del TDD, no la conducta, y confunde al leer el reporte. Además, duplican TC-04 y TC-08. | Baja | Renombrarlas por la conducta (por ejemplo, `test_TC04_original_...`) o explicar en el README por qué se conservan. |
| OBR-04 | `src/lab.py`, constantes `ERROR_*` | Los mensajes son los del código base: "No autenticado", "No existe", "Operación denegada", "Nota inválida". No filtran datos (cumplen SEC-05), pero el 401 no le dice al usuario qué hacer y "Nota inválida" no indica el rango permitido. Ver el análisis de usabilidad en la Fase E (E.2). | Media | Ajustar los textos según E.2. Si cambian, actualizar también la lista de textos fijos de SEC-05 (Fase A). |
| OBR-05 | `README.md`, Requisitos | Dice "se probó con Python 3.13". La suite también pasa en **Windows con Python 3.14.6** (30/30, 6,2 s; la suite tenía entonces 30 pruebas). | Baja | Agregar "y Python 3.14 en Windows" a los requisitos. |
| OBR-06 | `README.md`, prueba manual "Nota inválida" | El comando `curl.exe ... --data "{\"nota\":150}"` usa `\"` dentro de comillas dobles. En Windows PowerShell 5.1 la barra invertida no escapa las comillas, así que el cuerpo puede llegar mal formado y el 400 saldría por "JSON inválido" y no por la nota fuera de rango. La prueba pasaría por la razón equivocada. **Pendiente de verificar** ejecutando el comando. | Baja | Usar el ejemplo de `Invoke-RestMethod` con `try/catch`, o indicar que ese comando es para Git Bash. Comprobar que la respuesta diga "Nota inválida" y no "JSON inválido". |
| OBR-07 | `src/lab.py`, `actualizar_nota` y `_resolver` | Los 400 (nota inválida) y los 404 (expediente inexistente) no se registran en la bitácora. Es coherente con SEC-06 y la tabla A.5.1, y ya figura como riesgo residual en la Fase F. | Informativa | Ninguna acción; se mantiene como riesgo residual. |

## 4. Aspectos positivos

- La política de acceso sigue la matriz de la Fase A y deniega por defecto: `puede_leer` termina en `return rol == "administrador"`.
- `_nota_valida` excluye explícitamente `bool` antes de comprobar el tipo numérico. Es un detalle fácil de olvidar porque `bool` es subclase de `int`.
- El orden de los controles (autenticar → existir → autorizar → validar) coincide con A.3 y con SEC-01 y SEC-02.
- Las pruebas de red tienen un tiempo máximo de 3 s, así que un servidor bloqueado (H-05) se reporta como fallo y no cuelga la suite.
- La frontera de 1024 bytes se prueba en los dos lados: 1024 se acepta y más de 1024 recibe 413.

## 5. Conclusión

La implementación cumple los requisitos SEC-01 a SEC-07 y las pruebas son válidas: comprueban el efecto, son independientes y fallan cuando el control falla. No se encontraron observaciones de severidad Alta. OBR-01 y OBR-04 se recomiendan antes de la entrega; las demás son mejoras de mantenimiento.

| Observación | Estado |
| --- | --- |
| OBR-01 a OBR-06 | Cerrada (ver sección 7) |
| OBR-07 | Cerrada (informativa, sin acción) |

## 6. Firmas

| Rol | Nombre | Fecha |
| --- | --- | --- |
| Inspectora | Valery Salas Vargas | 30/10/2026 |
| Autor | Maykel Meoño González | 30/10/2026 |


## 7. Respuesta del autor y acciones tomadas

Responde: Maykel Meoño González (Persona 2, autor de las pruebas, del README y de la implementación). Fecha: 30/10/2026.

| ID | Decisión | Acción tomada | Archivos modificados | Estado |
| --- | --- | --- | --- | --- |
| OBR-01 | **Aceptada.** | Se agregó el auxiliar `ultimo_evento()` en `BaseUnidad` y en `PruebasApi`: primero comprueba que la bitácora tenga eventos (`assertTrue(auditoria, "SEC-06: la operación no quedó registrada en la bitácora")`) y luego devuelve el último. Se usó en todos los lugares con `["auditoria"][-1]`: eran **9** (8 en `test_unidad.py` y 1 en `test_api.py`), no 7. **Verificado** contra el código base (`75b3565`): el ERROR (`IndexError`) pasó a FAIL con ese mensaje; ahora hay 0 errores y 47 fallos (en 24 pruebas, contando subpruebas) que apuntan al control defectuoso. | `tests/test_unidad.py`, `tests/test_api.py`, `evidencias/obr_01_03_suite_sobre_codigo_base.txt` | Cerrada |
| OBR-02 | **Aceptada.** | `test_api.py` define `ServidorSilencioso(ServidorLaboratorio)` con `log_message` vacío y las pruebas levantan esa subclase. `servidor.py` no cambia: el registro `[LAB]` se conserva para el uso manual. La ejecución ya no muestra líneas `[LAB]` (0 apariciones en `evidencias/ejecucion_final_1.txt`). | `tests/test_api.py` | Cerrada |
| OBR-03 | **Aceptada.** | Se renombraron por su conducta y por el caso que duplican: `test_TC04_original_estudiante_no_consulta_expediente_ajeno` y `test_TC08_original_sesion_revocada_no_permite_lecturas`. No se tocaron sus aserciones. El README explica por qué se conservan (suite original del profesor, comprobación independiente de TC-04 y TC-08). Los archivos de `evidencias/` anteriores al cambio conservan los nombres viejos porque son registros históricos. | `tests/test_laboratorio.py`, `laboratorio_seguridad/README.md` | Cerrada |
| OBR-04 | **Aceptada.** | Ciclo rojo–verde. **Rojo:** se escribieron 3 pruebas (`MensajesUsables`, 6 comprobaciones contando subpruebas) y se actualizó la aserción de TC-13 con los textos de la Fase E.2; fallaron por el texto antiguo (`evidencias/obr04_1_rojo.txt`). **Verde:** se cambiaron las 4 constantes `ERROR_*` de `src/lab.py`: 401 `Sesión inválida o expirada. Inicie sesión nuevamente.` (único para los 4 casos), 403 `No tiene permiso para realizar esta operación sobre el expediente.`, 400 `Nota inválida: debe ser un número entre 0 y 100.`; el 404 `No existe` se mantiene. Suite completa: 34 pruebas OK (`evidencias/obr04_2_verde.txt`). Se actualizaron los textos fijos de SEC-05 en la Fase A, la sección E.2, la matriz (3 filas complementarias) y el README. Las pruebas comprueban que los textos no contienen nota, estudiante, sede ni id. | `src/lab.py`, `tests/test_unidad.py`, `docs/01`, `docs/06`, `matriz_trazabilidad.csv`, `README.md`, `evidencias/obr04_*.txt`, `evidencias/manuales_mensajes_nuevos.txt` | Cerrada |
| OBR-05 | **Aceptada.** | El README indica ahora "Python 3.12 en Linux y Windows, 3.13 y 3.14 en Windows". Se actualizó también el conteo de pruebas (34) y el estado rojo esperado. | `README.md` | Cerrada |
| OBR-06 | **Aceptada y verificada.** | Las capturas de MP-04 y MP-05 (`evidencias/Prueba 3 ... (MP-04).png` y `Prueba 4 ... (MP-05).png`) ya usaban en Windows PowerShell la forma con tubería y `--data-binary "@-"`: la nota 150 devuelve 400 `Nota inválida` (por el rango) y `{roto` devuelve 400 `JSON inválido` (por el formato), es decir, causas distintas. El README usa esa forma para PowerShell e indica la forma con `--data '...'` para Git Bash o Linux. **No se volvió a ejecutar** el comando original con `\"` en PowerShell 5.1, así que no se afirma que fallara: se reemplazó por precaución. Además, el script `pruebas_manuales.sh` falla con finales de línea CRLF (`set: -^M: invalid option`) al descomprimir el ZIP en Windows; se agregó `.gitattributes` con `*.sh text eol=lf`. | `README.md`, `.gitattributes` | Cerrada |

**Verificación final.** Suite completa en estado limpio, dos veces: 34 pruebas OK en 6,03 s y 5,53 s (`evidencias/ejecucion_final_1.txt` y `ejecucion_final_2.txt`, Python 3.12.3, Linux). Pruebas manuales MP-01 a MP-08 contra el servidor corregido: `evidencias/manuales_mensajes_nuevos.txt`.
