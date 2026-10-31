# Fase A · Requisitos, amenazas y trazabilidad

Proyecto: *Laboratorio local de seguridad de expedientes académicos*. Entorno: Python 3.10+ en `127.0.0.1:8765`, solo con datos sintéticos.

## A.1 Alcance

Incluye la lógica de negocio (`src/lab.py`), la API HTTP local (`servidor.py`) y la suite de pruebas (`tests/`). Quedan fuera la autenticación real (los tokens son estáticos y sintéticos), la persistencia en disco, el transporte cifrado (TLS) y cualquier despliegue fuera de la máquina local.

## A.2 Inventario de activos

| ID | Activo | Dónde vive | Propiedad que se protege | Por qué importa |
| --- | --- | --- | --- | --- |
| A-01 | Expedientes académicos (id, estudiante, sede) | `estado["expedientes"]` | Confidencialidad | Identifican a la persona y su sede: son datos personales. |
| A-02 | Notas | Campo `nota` de cada expediente | Integridad y confidencialidad | Una nota alterada tiene consecuencias académicas directas. |
| A-03 | Sesiones / tokens | `estado["sesiones"]` | Autenticidad y validez | Cualquiera que tenga un token actúa como su dueño. |
| A-04 | Bitácora de auditoría | `estado["auditoria"]` | Integridad y no repudio; no debe guardar secretos | Permite reconstruir quién hizo qué y detectar abusos. |
| A-05 | Política de permisos (roles y sedes) | `USUARIOS`, `puede_leer`, `puede_modificar_nota` | Correctitud | Un error en la política anula los demás controles. |
| A-06 | Disponibilidad del servicio HTTP | `servidor.py` | Disponibilidad | Si un hilo queda bloqueado, otros usuarios no reciben servicio. |
| A-07 | Mensajes de error | Respuestas 4xx | No divulgación | No deben revelar notas, dueños ni el estado interno de la sesión. |

## A.3 Flujo de datos

```
 [Cliente: curl / PowerShell / test_api]
        │  HTTP en 127.0.0.1:8765  (encabezado Authorization: Bearer <token>, ruta, cuerpo JSON)
════════╪════════════════  LÍMITE DE CONFIANZA 1: toda entrada es no confiable  ═════════════
        ▼
 servidor.py
   1. Interpreta la ruta en segmentos estrictos  (/expedientes/{id}, /expedientes/{id}/nota, /sesiones/revocar)
   2. Extrae el token del encabezado Bearer
   3. POST: valida Content-Length (≥0, ≤1024) y que el cuerpo sea un objeto JSON
        │  llamada a función (token, id, nota)
        ▼
 src/lab.py
   4. autenticar()  ──lee──▶ A-03 Sesiones           → 401 si no existe, está revocada o expiró
   5. buscar        ──lee──▶ A-01 Expedientes        → 404 si no existe
   6. autorizar     ──usa──▶ A-05 Política           → 403 si el rol o la sede no corresponden
   7. validar nota (solo en POST)                    → 400 si no es número finito en [0,100]
   8. persistir     ──escribe──▶ A-02 Notas
   9. _auditar()    ──escribe──▶ A-04 Bitácora  (usuario, acción, id, resultado; NUNCA el token)
        │  (código, dict)
        ▼
 servidor.py → respuesta JSON + Cache-Control: no-store → Cliente
```

El orden importa. La autenticación va antes de la búsqueda, para que un anónimo no pueda sondear qué IDs existen, y la autorización va antes de la validación, para que un usuario sin permiso no use los mensajes de validación como oráculo.

## A.4 Amenazas priorizadas

Prioridad = Impacto (1–3) × Probabilidad (1–3). 9 = Crítica, 6 = Alta, 3–4 = Media, 1–2 = Baja. La probabilidad se estimó para el código **base**, antes de las correcciones.

| ID | Actor | Acción de abuso | Activo | Impacto | I | P | Prioridad | Razonamiento |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R-01 | Estudiante autenticado (Ana) | Cambia el ID en `GET /expedientes/{id}` para leer el expediente de otra persona (IDOR horizontal) | A-01, A-02 | Divulgación de datos personales y notas de terceros | 3 | 3 | **Crítica (9)** | Los IDs son secuenciales y basta editar la URL; el código base no compara al dueño. |
| R-02 | Docente de una sede (María) | Envía `POST /expedientes/202/nota` sobre un expediente de la otra sede | A-02 | Alteración de calificaciones fuera de su competencia | 3 | 3 | **Crítica (9)** | Cualquier docente puede hacerlo con una sola petición; el código base solo revisa el rol. |
| R-03 | Quien obtiene un token viejo (equipo compartido, token copiado) | Reutiliza una sesión revocada o expirada | A-03 → A-01, A-02 | Suplantación después del cierre de sesión | 3 | 2 | **Alta (6)** | Requiere conseguir el token, pero `autenticar()` ignora los indicadores de revocada y expirada. |
| R-04 | Docente (malintencionado o por error) o cliente manipulado | Envía notas fuera de dominio: `150`, `-1`, `true`, `NaN`, `Infinity` | A-02 | Datos corruptos: promedios y reportes inválidos | 2 | 3 | **Alta (6)** | Sin validación de rango; además, `bool` es subclase de `int` en Python y JSON acepta `NaN`. |
| R-05 | Persona con acceso a la bitácora (soporte u operación) | Copia tokens registrados y suplanta usuarios | A-04, A-03 | Toma de cuentas a partir de los registros | 3 | 1 | **Media (3)** | Hace falta acceso a la bitácora, pero el código base guarda el token completo. |
| R-06 | Administrador o estudiante | Intenta cambiar notas (escalamiento vertical) | A-02 | Cambio de nota por un rol no autorizado | 3 | 1 | **Media (3)** | El control de rol ya existe en la base; se prueba para evitar una regresión. |
| R-07 | Cualquier cliente, incluso sin autenticar | Envía `Content-Length: -1` y deja el hilo esperando datos | A-06 | Denegación de servicio local | 2 | 2 | **Media (4)** | `rfile.read(-1)` espera hasta que el cliente cierre la conexión. |
| R-08 | Atacante que prueba accesos | Repite intentos denegados que no quedan registrados | A-04 | No se pueden detectar ni investigar abusos (repudio) | 2 | 2 | **Media (4)** | La base solo registra las operaciones exitosas. |
| R-09 | Usuario autenticado (cualquier rol) | Recorre IDs secuenciales y distingue `404` (no existe) de `403` (existe pero es ajeno) | A-01 (existencia del expediente) | Enumeración de qué expedientes existen, sin acceso a su contenido | 1 | 2 | **Baja (2)** | Consecuencia del orden autenticar → existir → autorizar (A.3). Se agregó por la observación OBS-01 de la inspección. |

## A.5 Requisitos de seguridad verificables

| ID | Categoría | Requisito (observable) | Amenazas |
| --- | --- | --- | --- |
| **SEC-01** | Autorización | Una lectura solo se permite si (a) el usuario es estudiante y dueño del expediente, (b) es docente de la misma sede o (c) es administrador. En cualquier otro caso el servicio responde **403**, no incluye datos del expediente y no modifica ningún registro. Si el expediente **no existe**, responde **404** antes de evaluar la autorización (precedencia: 401 → 404 → 403 → 400); la enumeración de IDs que esto permite se acepta como riesgo residual (R-09, H-09). | R-01, R-09 |
| **SEC-02** | Integridad | Un cambio de nota solo se permite a un docente de la misma sede del expediente. Cualquier otro intento recibe **403** y la nota almacenada queda **idéntica** a la anterior. La autorización se evalúa **antes** de validar la nota: un docente de otra sede que envía una nota inválida recibe 403, no 400. | R-02, R-06 |
| **SEC-03** | Sesiones | Una petición sin token, con un token inexistente, revocado o expirado recibe **401** sin datos protegidos, tanto en lectura como en escritura. Revocar una sesión ya inválida también responde 401. | R-03 |
| **SEC-04** | Validación | Una nota solo es válida si es un número real **finito** dentro de **[0, 100]**; se excluyen `bool`, `NaN`, `±Infinity`, cadenas y `null`. Una nota inválida recibe **400** y no se persiste. | R-04 |
| **SEC-05** | Confidencialidad | Toda respuesta de error (400, 401, 403, 404, 413) contiene **solo** la clave `error`. El mensaje es **genérico**, es decir: (a) es un texto fijo por tipo de error (401 = "Sesión inválida o expirada. Inicie sesión nuevamente.", 403 = "No tiene permiso para realizar esta operación sobre el expediente.", 404 = "No existe" o "Ruta inexistente", 400 = "Nota inválida: debe ser un número entre 0 y 100." o el error de formato, 413 = "Solicitud demasiado grande"); (b) no contiene nota, estudiante, sede ni token; y (c) el 401 es idéntico para token ausente, inexistente, revocado o expirado. Las respuestas llevan `Cache-Control: no-store`. | R-01, R-02, R-03, R-04, R-08 |
| **SEC-06** | Trazabilidad | Cada lectura, cambio y revocación, **permitidos o denegados** (200, 401 y 403), genera un evento con `accion`, `usuario`, `id` y `resultado`, con los valores de la tabla A.5.1. La bitácora **nunca** contiene un token: ningún token de `estado["sesiones"]` ni ningún token enviado en la petición aparece en ella. | R-05, R-08 |
| **SEC-07** | Robustez de la API | Un cuerpo con `Content-Length` negativo o no numérico, un JSON malformado o que no sea objeto recibe **400**; un cuerpo mayor a 1024 bytes recibe **413**; una ruta ambigua recibe **404**. Ninguno de estos casos bloquea el servidor ni altera datos. | R-07 |

### A.5.1 Valores permitidos en la bitácora (SEC-06)

| Campo | Valores | Observación |
| --- | --- | --- |
| `accion` | `lectura`, `actualizacion`, `revocacion` | Una por operación de la API |
| `usuario` | id del usuario (`ana`, `maria`, …) o `null` | `null` cuando la sesión no es válida: no se confía en el token |
| `id` | id del expediente, o `null` en `revocacion` | |
| `resultado` | `permitido` (200) o `denegado` (401 o 403) | Los 400 y 404 no se registran (riesgo residual documentado en la Fase F) |

## A.6 Criterios de aceptación (Dado–Cuando–Entonces)

**CA-01 (SEC-01, SEC-05):**
*Dado* que Ana tiene una sesión válida (`lab-ana`) y el expediente 202 pertenece a Luis,
*cuando* Ana solicita `GET /expedientes/202`,
*entonces* recibe 403, el cuerpo es exactamente `{"error": <mensaje genérico>}` sin `nota`, `estudiante` ni `sede`, y la bitácora registra un evento `lectura / ana / 202 / denegado`.

**CA-02 (SEC-02):**
*Dado* que María es docente de Central y el expediente 202 (Pacífico) tiene nota 91,
*cuando* María envía `POST /expedientes/202/nota` con `{"nota": 10}`,
*entonces* recibe 403 y la nota del expediente 202 sigue en 91.

**CA-03 (SEC-03):**
*Dado* que Ana revocó su sesión con `POST /sesiones/revocar`,
*cuando* vuelve a usar `lab-ana` para `GET /expedientes/101`,
*entonces* recibe 401 sin datos del expediente.

**CA-04 (SEC-04):**
*Dado* que María tiene permiso sobre el expediente 101 (nota 82),
*cuando* envía una nota de `100.01`, `-1`, `true` o `NaN`,
*entonces* recibe 400 y la nota sigue en 82; y *cuando* envía `0` o `100`, recibe 200 y el valor se guarda.

**CA-05 (SEC-06):**
*Dado* un estado limpio,
*cuando* se ejecutan una lectura permitida, una lectura denegada y un cambio permitido,
*entonces* la bitácora contiene exactamente 3 eventos y ningún token de las sesiones aparece en ella.

## A.7 Matriz de trazabilidad

La matriz completa está en `../matriz_trazabilidad.csv`, con una fila por par requisito–caso. Resumen:

| Requisito | Amenazas | Casos | Hallazgos |
| --- | --- | --- | --- |
| SEC-01 | R-01, R-09 | TC-01, TC-03, TC-04, TC-05 · MP-02 | ver `hallazgos.csv` |
| SEC-02 | R-02, R-06 | TC-02, TC-06, TC-07 · MP-03 | ver `hallazgos.csv` |
| SEC-03 | R-03 | TC-08, TC-09 · MP-06, MP-07, MP-08 | ver `hallazgos.csv` |
| SEC-04 | R-04 | TC-10, TC-11, TC-12 · MP-04 | ver `hallazgos.csv` |
| SEC-05 | R-01, R-02, R-03, R-04, R-08 | TC-04, TC-05, TC-06, TC-08, TC-09, TC-11 | ver `hallazgos.csv` |
| SEC-06 | R-05, R-08 | TC-02, TC-04 · API-SEC06 | ver `hallazgos.csv` |
| SEC-07 | R-07 | API-SEC07 (3 pruebas) · MP-05 | ver `hallazgos.csv` |
