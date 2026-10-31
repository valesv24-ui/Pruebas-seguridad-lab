# Fase E · Usabilidad y reproducibilidad

## E.1 Prueba de reproducibilidad con el README

La persona que ejecutó la prueba **no escribió el README**: lo redactó la Persona 2 y lo ejecutó la Persona 1, como indica el reparto de tareas.

| Campo | Valor |
| --- | --- |
| Ejecutó | Valery Salas Vargas (Persona 1) |
| Fecha | 30/10/2026 |
| Equipo | Computadora personal con Windows; consola Windows PowerShell |
| Python | 3.14.6 (el README pide 3.10 o superior y dice que se probó con 3.13) |
| Instrucción | Ejecutar la suite usando únicamente `laboratorio_seguridad/README.md` |
| Evidencia | `evidencias/ejecucion_readme_windows_valery.txt` |

| Paso del README | Comando ejecutado | Resultado | ¿Suficiente sin ayuda? | Dificultad u observación |
| --- | --- | --- | --- | --- |
| Instalación: entrar a la carpeta | `cd ...\Pruebas-seguridad-lab\laboratorio_seguridad` | Correcto | Sí | El README indica claramente que todos los comandos se ejecutan desde `laboratorio_seguridad/`. |
| Verificar la versión | `python --version` | `Python 3.14.6` | Sí | La versión es más nueva que la probada (3.13); funcionó sin cambios (OBR-05). |
| Ejecutar toda la suite | `python -m unittest discover -s tests -v` | `Ran 30 tests in 6.205s — OK` | Sí | Coincide con el resultado esperado del README en ese momento ("Ran 30 tests ... OK, unos 6 segundos"; hoy la suite tiene 34 pruebas y el README dice 34). No hizo falta instalar paquetes ni levantar el servidor. |
| Lectura del reporte | — | — | Parcialmente | Las líneas `[LAB] "GET ..." 401 -` del servidor se mezclan con los nombres de las pruebas y el reporte cuesta más de leer (OBR-02). |

**Conclusión:** los pasos del README fueron **suficientes** para reproducir la suite completa en Windows con una versión de Python distinta de la usada por el autor, sin pasos adicionales. Las mejoras propuestas (OBR-02, OBR-05 y OBR-06) son de claridad, no bloqueantes.

## E.2 Usabilidad de los mensajes del control

| Situación | Mensaje actual | Claridad para el usuario legítimo | Divulgación de información | Propuesta |
| --- | --- | --- | --- | --- |
| **Sesión inválida** (sin token, token inexistente, revocado o expirado) → 401 | `{"error": "No autenticado"}` | **Baja.** A quien tenía una sesión que expiró o revocó, "No autenticado" no le explica qué pasó ni qué hacer. | **Correcta.** Es el mismo mensaje para los cuatro casos: no revela si el token existió, fue revocado o expiró, información que serviría a quien prueba tokens robados. | `"Sesión inválida o expirada. Inicie sesión nuevamente."` Mantiene un único mensaje para los cuatro casos y agrega la acción a seguir. |
| **Acceso denegado** (rol o sede incorrectos) → 403 | `{"error": "Operación denegada"}` | **Media.** Se distingue bien del 401 (la sesión es válida, falta el permiso), pero no dice sobre qué se denegó. | **Correcta.** No revela de quién es el expediente, su sede ni su nota. Las pruebas verifican que la respuesta tenga solo la clave `error`. | `"No tiene permiso para realizar esta operación sobre el expediente."` Más claro, sin agregar datos protegidos. |

**Compromiso entre claridad y seguridad:** para alguien que nunca envió token, "Sesión inválida o expirada" es menos preciso que "Se requiere autenticación". Aun así se recomienda un mensaje único: distinguir los casos daría pistas sobre el estado de un token, y el costo de usabilidad es bajo porque la acción correcta es la misma en todos (iniciar sesión).

**Acción realizada (OBR-04):** la Persona 2 adoptó los textos propuestos en la columna "Propuesta" y, además, hizo que el 400 de nota indique el rango: `Nota inválida: debe ser un número entre 0 y 100.` Se hizo con ciclo rojo–verde (`evidencias/obr04_1_rojo.txt` y `obr04_2_verde.txt`) y se actualizaron los textos fijos de SEC-05 en la Fase A (`docs/01`). Se mantiene un único 401 para los cuatro casos de sesión inválida, de modo que no se revela el estado del token. El 404 conserva `No existe`: no hay acción útil que sugerir y el texto no revela datos. Comprobado también por HTTP real: `evidencias/manuales_mensajes_nuevos.txt` (MP-02 a MP-08).

## E.3 Ajuste de nombres y oráculos de las pruebas (mínimo 2)

Realizado por la Persona 2 en el commit `e5d4c0c`:

| Antes | Después | Mejora |
| --- | --- | --- |
| `test_TC02_docente_actualiza_nota_en_su_sede_y_queda_auditado` | `test_TC02_docente_actualiza_nota_de_su_sede_y_audita` | Nombre más corto que conserva el caso y la conducta. |
| `test_API_SEC07_cuerpo_malformado_o_cabecera_invalida` | `test_API_SEC07_entrada_malformada_responde_400` | El nombre dice qué resultado se espera (400), no solo qué se envía. |
| `test_SEC06_intentos_con_sesion_invalida_quedan_auditados_sin_token` | `test_SEC06_sesion_invalida_se_audita_sin_token` | Más corto y directo. |
| `assertNotIn("lab-", str(auditoria))` | `assert_bitacora_sin_tokens()`, que recorre los tokens reales de `estado["sesiones"]` | El oráculo deja de depender del formato del token (respuesta a OBS-02 de la inspección de la Persona 2). |
| Llamadas repetidas a `self.estado["auditoria"][-1]` en 9 lugares (8 en `test_unidad.py`, 1 en `test_api.py`) | Auxiliar `ultimo_evento()`, que primero comprueba que la bitácora no esté vacía | Si el control falla y no hay evento, la prueba da FAIL con la causa ("SEC-06: la operación no quedó registrada") y no `IndexError` (OBR-01). |
| `ServidorLaboratorio` con salida `[LAB] ...` en las pruebas de integración | Subclase `ServidorSilencioso` en `test_api.py` | El reporte de `unittest` queda limpio y es más fácil ubicar un fallo (OBR-02). |
| `test_rojo_estudiante_no_consulta_expediente_ajeno` y `test_rojo_sesion_revocada_no_permita_lecturas` | `test_TC04_original_estudiante_no_consulta_expediente_ajeno` y `test_TC08_original_sesion_revocada_no_permite_lecturas` | El nombre describe la conducta y el caso que duplican, no una fase del TDD (OBR-03). |

Las tres últimas filas responden a OBR-01, OBR-02 y OBR-03 de la `docs/05`; ya no queda ningún ajuste pendiente de esta fase. Las observaciones OBR-05 y OBR-06 se resolvieron en el README.
