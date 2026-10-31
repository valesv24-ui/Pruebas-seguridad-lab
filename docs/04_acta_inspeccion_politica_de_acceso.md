# Acta de inspección · Política de acceso y casos TC-04 y TC-06

## 1. Datos de la inspección

| Campo | Valor |
| --- | --- |
| Proyecto | Laboratorio local de seguridad de expedientes académicos |
| Fecha | 30 de octubre de 2026 |
| Inspector (revisor) | Persona 2: Maykel Meoño González |
| Autor del material inspeccionado | Persona 1: Valery Salas Vargas |
| Objeto inspeccionado | Política de acceso de la Fase A (`docs/01_fase_A_requisitos_amenazas.md`, secciones A.3 a A.7) y los casos **TC-04** y **TC-06** de `casos_prueba.csv`, con su fila en `matriz_trazabilidad.csv` |
| Criterios de inspección | Claridad y verificabilidad del requisito; consistencia entre documento, casos y matriz; oráculos observables; cobertura de la amenaza asociada |
| Método | Lectura cruzada de los tres artefactos contra el README (reglas esperadas) y la política de acceso (rol, sede y dueño) |

## 2. Elementos inspeccionados

- **Política de acceso:** requisitos SEC-01 (lectura), SEC-02 (cambio de nota), SEC-05 (errores sin datos) y SEC-06 (bitácora); flujo de datos A.3; amenazas R-01, R-02 y R-08.
- **TC-04** (Negativo, Crítica): un estudiante no lee el expediente de otro estudiante (acceso horizontal).
- **TC-06** (Negativo, Crítica): un docente no cambia la nota de un expediente de otra sede.

## 3. Observaciones

Severidad: **Alta** = puede ocultar un defecto o hacer que una prueba pase sin verificar el control; **Media** = ambigüedad o inconsistencia que debe corregirse; **Baja** = mejora de redacción o cobertura.

| ID | Ubicación | Observación | Severidad | Recomendación |
| --- | --- | --- | --- | --- |
| OBS-01 | SEC-01 (A.5) frente a A.3 paso 5 | SEC-01 dice que "en cualquier otro caso el servicio responde 403". Pero el flujo A.3 devuelve **404** si el expediente no existe antes de autorizar. Un estudiante autenticado puede distinguir 404 (no existe) de 403 (existe pero ajeno) y enumerar identificadores. El requisito y el diseño se contradicen, y esa fuga no aparece como amenaza. | Alta | Decidir una regla y escribirla en SEC-01: o 404 genérico para ambos casos, o aceptar y documentar la enumeración como riesgo residual. Añadir un caso que pida un ID inexistente. |
| OBS-02 | TC-04, columna `oraculo`: "bitácora sin tokens" | La comprobación se define buscando la cadena `lab-` en la bitácora. Solo detecta tokens con ese prefijo y daría un falso aprobado si el token tuviera otro formato. El oráculo depende del formato y no del control. | Alta | Definir el oráculo como "ningún valor de `estado["sesiones"]` (las claves-token) aparece en la bitácora". Aplicarlo también a TC-02. |
| OBS-03 | SEC-05 (A.5), "mensaje genérico" | No se define qué es un mensaje genérico, ni se incluye el código 413 en la lista (400, 401, 403, 404), aunque SEC-07 lo usa. Un revisor no puede decidir si "Operación denegada" cumple o no. TC-04 y TC-06 solo verifican que la clave sea `error`, no su contenido. | Media | Fijar el texto exacto por código (por ejemplo 403 = "Operación denegada") o una regla comprobable ("no contiene `nota`, `estudiante`, `sede` ni el token"). Incluir 413 en SEC-05. |
| OBS-04 | SEC-06 (A.5) y TC-04/TC-02 | SEC-06 exige los campos `accion`, `usuario`, `id` y `resultado`, pero no define sus valores permitidos (`lectura`, `actualizacion`, `revocacion`; `permitido`, `denegado`). Los valores aparecen solo dentro de los oráculos de TC-02 y TC-04. Además, ningún caso diseñado cubre los eventos de **revocación** ni los intentos con **sesión inválida (401)**, que SEC-06 también exige. | Media | Añadir a SEC-06 la tabla de valores permitidos y un caso de auditoría para revocación y para 401. |
| OBS-05 | A.5 (SEC-05) y A.7 frente a `matriz_trazabilidad.csv` | A.5 y la tabla resumen A.7 asocian SEC-05 solo con R-01 y R-03. La matriz CSV lo relaciona también con R-02 (TC-06), R-04 (TC-11) y R-08 (TC-04). Documento y matriz no coinciden. | Media | Alinear ambos: o ampliar SEC-05 en A.5/A.7, o quitar las filas sobrantes de la matriz. |
| OBS-06 | TC-06, `datos_pasos` y cobertura | El caso usa el valor 10, que es válido, así que el 403 solo se puede atribuir a la sede y no a la validación. Es un buen diseño. Pero solo prueba el sentido María (Central) → Pacífico. No cubre Pedro (Pacífico) → Central, ni confirma que el intento denegado queda en la bitácora (SEC-06). Un control que compare mal las sedes en una sola dirección pasaría sin detectarse. | Media | Añadir el subcaso simétrico con `lab-pedro` y la comprobación del evento `actualizacion / denegado`. |
| OBS-07 | A.3 (prosa) y SEC-02 a SEC-04 | El orden de decisión (autenticar → existencia → autorizar → validar) solo está explicado en un párrafo de A.3. Ningún requisito dice qué ocurre con combinaciones, por ejemplo un docente de otra sede que envía una nota inválida (¿403 o 400?). | Baja | Subir la precedencia a un requisito y añadir un caso de combinación. |
| OBS-08 | `matriz_trazabilidad.csv`, filas MP-xx y "API (complementaria)" | Los casos manuales MP-01 a MP-08 y las pruebas complementarias de la API figuran en la matriz sin una definición propia (objetivo, pasos y oráculo). MP-08 solo dice "401", sin indicar la petición. | Baja | Definir los MP en una hoja o archivo con el mismo formato del Anexo A.1, y darle identificador propio a cada prueba complementaria. |

## 4. Aspectos positivos

- TC-04 combina varias comprobaciones observables en un mismo caso: código 403, cuerpo sin datos protegidos, evento `denegado` y bitácora sin secretos.
- Los oráculos de TC-04 y TC-06 son verificables en código y en HTTP (por ejemplo "la nota del 202 sigue en 91").
- La prioridad "Crítica" se justifica con la tabla de impacto × probabilidad de A.4, y la amenaza R-01 es coherente con el README.

## 5. Conclusión

La política de acceso y los dos casos son **utilizables, con correcciones pendientes**. Las dos observaciones de severidad Alta (OBS-01 y OBS-02) deben resolverse antes del dictamen de la Fase F, porque afectan a la verificabilidad de SEC-01 y de SEC-06. Las restantes pueden resolverse en la siguiente revisión del documento.

| Observación | Estado |
| --- | --- |
| OBS-01, OBS-02, OBS-03, OBS-04, OBS-05, OBS-08 | Cerrada (ver sección 7) |
| OBS-06, OBS-07 | Cerrada (diseño actualizado y automatizado por la Persona 2; ver sección 7) |

## 6. Firmas

| Rol | Nombre | Fecha |
| --- | --- | --- |
| Inspector | Maykel Meoño González | 30/10/2026 |
| Autor | Valery Salas Vargas | 30/10/2026 |


## 7. Respuesta del autor y acciones tomadas

Responde: Valery Salas Vargas (Persona 1, autora de la Fase A y del diseño de casos). Fecha: 30/10/2026.

| ID | Decisión | Acción tomada | Archivos modificados | Estado |
| --- | --- | --- | --- | --- |
| OBS-01 | **Aceptada.** Se mantiene el orden autenticar → existir → autorizar y se documenta la consecuencia. | SEC-01 ahora dice explícitamente que un ID inexistente recibe 404 antes de autorizar, con la precedencia 401 → 404 → 403 → 400. Se agregó la amenaza **R-09** (enumeración de IDs, prioridad Baja). La fuga se registra como riesgo residual **H-09** en la Fase F. Se propone a la Persona 2 una prueba complementaria con un ID inexistente. | `docs/01` (A.4, A.5, A.7) | Cerrada |
| OBS-02 | **Aceptada.** | El oráculo "sin tokens" de SEC-06, CA-05, TC-02 y TC-04 ya no depende del prefijo `lab-`: ahora exige que ningún token de `estado["sesiones"]` ni enviado en la petición aparezca en la bitácora. La Persona 2 ya adaptó las pruebas (`assert_bitacora_sin_tokens`, commit `e5d4c0c`). | `docs/01`, `casos_prueba.csv`, `matriz_trazabilidad.csv`, `hallazgos.csv` (H-07) | Cerrada |
| OBS-03 | **Aceptada.** | SEC-05 incluye el 413 y define "mensaje genérico" con una regla comprobable: texto fijo por código, sin nota, estudiante, sede ni token, y 401 idéntico en sus cuatro variantes. | `docs/01` (A.5) | Cerrada |
| OBS-04 | **Aceptada.** | Se agregó la tabla **A.5.1** con los valores permitidos de la bitácora. La revocación y los intentos con sesión inválida ya están cubiertos por `test_SEC06_revocacion_queda_auditada` y `test_SEC06_sesion_invalida_se_audita_sin_token`, que figuran en la matriz. También se corrigió la matriz, que decía `no_autenticado` cuando la implementación registra `denegado` con usuario `null`. | `docs/01`, `matriz_trazabilidad.csv`, `hallazgos.csv` (H-08) | Cerrada |
| OBS-05 | **Aceptada.** | SEC-05 se relaciona ahora con R-01, R-02, R-03, R-04 y R-08 en A.5 y A.7, igual que en la matriz. | `docs/01` (A.5, A.7) | Cerrada |
| OBS-06 | **Aceptada.** | Se agregó al diseño de TC-06 el subcaso simétrico (Pedro, de Pacífico, → expediente 101 de Central) y la comprobación del evento `actualizacion / denegado`. **Automatizado** por la Persona 2 como `subTest` en `test_TC06_docente_no_modifica_nota_de_otra_sede` (ambos sentidos, con comprobación del evento `actualizacion / denegado`). | `casos_prueba.csv` (TC-06), `tests/test_unidad.py` | Cerrada |
| OBS-07 | **Aceptada.** | La precedencia quedó escrita en SEC-01, y SEC-02 indica que la autorización se evalúa antes de validar la nota (otra sede + nota inválida → 403). Automatizado por la Persona 2 como nuevo caso **TC-13** (`test_OBS07_otra_sede_con_nota_invalida_responde_403_no_400`: 403 y no 400, nota intacta, evento `actualizacion / denegado`, en ambos sentidos). | `docs/01` (A.5), `casos_prueba.csv` (TC-13), `matriz_trazabilidad.csv`, `tests/test_unidad.py` | Cerrada |
| OBS-08 | **Aceptada parcialmente.** | Las pruebas manuales MP-01 a MP-08 ya están definidas con petición y resultado esperado en `docs/02_fase_BC_implementacion_y_ejecucion.md` (C.2), y las pruebas complementarias se identifican por el nombre del método. Se corrigió MP-08 en la matriz para indicar la petición completa. | `matriz_trazabilidad.csv` | Cerrada |
