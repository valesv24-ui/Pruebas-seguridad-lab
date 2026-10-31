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
| OBR-05 | `README.md`, Requisitos | Dice "se probó con Python 3.13". La suite también pasa en **Windows con Python 3.14.6** (30/30, 6,2 s). | Baja | Agregar "y Python 3.14 en Windows" a los requisitos. |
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
| OBR-01 a OBR-06 | Abierta (a la espera de respuesta de la Persona 2) |
| OBR-07 | Cerrada (informativa, sin acción) |

## 6. Firmas

| Rol | Nombre | Fecha |
| --- | --- | --- |
| Inspectora | Valery Salas Vargas | 30/10/2026 |
| Autor | Maykel Meoño González | |
