# Portada, aportes por integrante y uso de IA

## Datos de la entrega

| Campo | Valor |
| --- | --- |
| Curso | Pruebas de Software (Unidad IV · Creación de Pruebas de Seguridad) |
| Código de curso | ISW-622-III26-SC02 |
| Grupo | 2 |
| Integrantes | Maykel Andres Meoño Gonzalez; Valery Salas Vargas |
| Fecha de entrega | 30 de octubre de 2026 |
| Proyecto | Laboratorio local de seguridad de expedientes académicos |
| Versión del proyecto | 1.0 (versión corregida, commit `b603473`) |
| Repositorio | https://github.com/valesv24-ui/Pruebas-seguridad-lab |

## Aporte de cada integrante

| Integrante | Responsabilidades principales | Commits (por día, hasta `b603473`) |
| --- | --- | --- |
| Valery Salas Vargas (QA) | Fase A (activos, amenazas, requisitos, criterios, matriz); diseño de los casos; Fase F (hallazgos, indicadores, dictamen); acta de inspección de la implementación y de las pruebas (`docs/05`); prueba de reproducibilidad con el README en Windows (Fase E.1) | 26/10: 2 · 30/10: 12 |
| Maykel Andres Meoño Gonzalez | Implementación y corrección del código (`src/lab.py`, `servidor.py`); automatización de las pruebas y ciclos TDD rojo–verde–refactor; README; pruebas manuales; acta de inspección de la política de acceso (`docs/04`); respuesta a OBR-01 a OBR-06 | 29/10: 11 · 30/10: 3 |

Cada integrante tiene al menos 2 commits en al menos 2 días distintos. Las dos identidades de Maykel en el historial (`maykelmg03` y `andres meoño gonzalez`) corresponden a la misma persona; el archivo `.mailmap` las unifica en `git shortlog` y `git log`. Los totales se obtienen con `git shortlog -sne` y `git log --format='%aN %ad' --date=short`.

## Uso de inteligencia artificial

Se usó Claude (Anthropic) como asistente. Usos relevantes:

- Revisar el repositorio contra la rúbrica y la lista de comprobación de la tarea, y detectar inconsistencias entre documentos, CSV y evidencias (cifras de pruebas desactualizadas, hash de un commit inexistente, `.gitattributes` mal nombrado).
- Proponer redacción y aplicar correcciones de documentación.
- Armar el informe técnico en PDF a partir de los documentos y evidencias del repositorio.

Los resultados de las pruebas provienen de ejecuciones reales registradas en `evidencias/`. El equipo ejecutó, verificó y es responsable de las pruebas, de los hallazgos y del dictamen. Ninguna aserción se alteró para ocultar un fallo confirmado: las pruebas nuevas se ejecutaron contra el código original del profesor (`75b3565`) y fallaron por la causa esperada.
