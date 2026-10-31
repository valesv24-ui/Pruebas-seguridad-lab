Windows PowerShell
Copyright (C) Microsoft Corporation. All rights reserved.

PS C:\Users\valsa\Pruebas-seguridad-lab> cd C:\Users\valsa\Pruebas-seguridad-lab\laboratorio_seguridad
PS C:\Users\valsa\Pruebas-seguridad-lab\laboratorio_seguridad> python --version
Python 3.14.6
PS C:\Users\valsa\Pruebas-seguridad-lab\laboratorio_seguridad> python -m unittest discover -s tests -v
test_API_SEC03_peticion_sin_token_o_con_esquema_incorrecto (test_api.PruebasApi.test_API_SEC03_peticion_sin_token_o_con_esquema_incorrecto) ... [LAB] "GET /expedientes/101 HTTP/1.1" 401 -
[LAB] "GET /expedientes/101 HTTP/1.1" 401 -
[LAB] "GET /expedientes/101 HTTP/1.1" 401 -
ok
test_API_SEC06_bitacora_sin_tokens_tras_varias_peticiones (test_api.PruebasApi.test_API_SEC06_bitacora_sin_tokens_tras_varias_peticiones) ... [LAB] "GET /expedientes/101 HTTP/1.1" 200 -
[LAB] "GET /expedientes/202 HTTP/1.1" 403 -
[LAB] "POST /expedientes/101/nota HTTP/1.1" 200 -
ok
test_API_SEC07_cuerpo_demasiado_grande (test_api.PruebasApi.test_API_SEC07_cuerpo_demasiado_grande) ... [LAB] "POST /expedientes/101/nota HTTP/1.1" 413 -
[LAB] "POST /expedientes/101/nota HTTP/1.1" 413 -
ok
test_API_SEC07_cuerpo_en_el_limite_de_1024_bytes_se_acepta (test_api.PruebasApi.test_API_SEC07_cuerpo_en_el_limite_de_1024_bytes_se_acepta) ... [LAB] "POST /expedientes/101/nota HTTP/1.1" 200 -
ok
test_API_SEC07_entrada_malformada_responde_400 (test_api.PruebasApi.test_API_SEC07_entrada_malformada_responde_400) ... [LAB] "POST /expedientes/101/nota HTTP/1.1" 400 -
[LAB] "POST /expedientes/101/nota HTTP/1.1" 400 -
[LAB] "POST /expedientes/101/nota HTTP/1.1" 400 -
[LAB] "POST /expedientes/101/nota HTTP/1.1" 400 -
ok
test_API_SEC07_rutas_ambiguas_no_se_resuelven (test_api.PruebasApi.test_API_SEC07_rutas_ambiguas_no_se_resuelven) ... [LAB] "GET /expedientes/101/extra HTTP/1.1" 404 -
[LAB] "GET /expedientes/101/nota HTTP/1.1" 404 -
[LAB] "POST /expedientes/101/x/nota HTTP/1.1" 404 -
[LAB] "POST /expedientes/101/nota/extra HTTP/1.1" 404 -
[LAB] "POST /expedientes//nota HTTP/1.1" 404 -
ok
test_API_TC01_lectura_legitima_por_http (test_api.PruebasApi.test_API_TC01_lectura_legitima_por_http) ... [LAB] "GET /expedientes/101 HTTP/1.1" 200 -
ok
test_API_TC04_lectura_horizontal_denegada_sin_filtrar (test_api.PruebasApi.test_API_TC04_lectura_horizontal_denegada_sin_filtrar) ... [LAB] "GET /expedientes/202 HTTP/1.1" 403 -
ok
test_API_TC06_cambio_entre_sedes_denegado_y_estado_intacto (test_api.PruebasApi.test_API_TC06_cambio_entre_sedes_denegado_y_estado_intacto) ... [LAB] "POST /expedientes/202/nota HTTP/1.1" 403 -
ok
test_API_TC08_revocar_por_endpoint_invalida_la_sesion (test_api.PruebasApi.test_API_TC08_revocar_por_endpoint_invalida_la_sesion) ... [LAB] "POST /sesiones/revocar HTTP/1.1" 200 -
[LAB] "GET /expedientes/101 HTTP/1.1" 401 -
[LAB] "POST /sesiones/revocar HTTP/1.1" 401 -
ok
test_API_TC11_nota_fuera_de_rango_por_http (test_api.PruebasApi.test_API_TC11_nota_fuera_de_rango_por_http) ... [LAB] "POST /expedientes/101/nota HTTP/1.1" 400 -
ok
test_API_TC12_valores_especiales_en_json (test_api.PruebasApi.test_API_TC12_valores_especiales_en_json) ... [LAB] "POST /expedientes/101/nota HTTP/1.1" 400 -
[LAB] "POST /expedientes/101/nota HTTP/1.1" 400 -
[LAB] "POST /expedientes/101/nota HTTP/1.1" 400 -
[LAB] "POST /expedientes/101/nota HTTP/1.1" 400 -
[LAB] "POST /expedientes/101/nota HTTP/1.1" 400 -
[LAB] "POST /expedientes/101/nota HTTP/1.1" 400 -
ok
test_docente_actualiza_nota_en_su_sede (test_laboratorio.SeguridadExpedientes.test_docente_actualiza_nota_en_su_sede) ... ok
test_estudiante_consulta_expediente_propio (test_laboratorio.SeguridadExpedientes.test_estudiante_consulta_expediente_propio) ... ok
test_rojo_estudiante_no_consulta_expediente_ajeno (test_laboratorio.SeguridadExpedientes.test_rojo_estudiante_no_consulta_expediente_ajeno) ... ok
test_rojo_sesion_revocada_no_permita_lecturas (test_laboratorio.SeguridadExpedientes.test_rojo_sesion_revocada_no_permita_lecturas) ... ok
test_SEC06_revocacion_queda_auditada (test_unidad.CasosAuditoriaComplementarios.test_SEC06_revocacion_queda_auditada) ... ok
test_SEC06_sesion_invalida_se_audita_sin_token (test_unidad.CasosAuditoriaComplementarios.test_SEC06_sesion_invalida_se_audita_sin_token) ... ok
test_TC10_limites_validos_0_y_100_se_aceptan (test_unidad.CasosFrontera.test_TC10_limites_validos_0_y_100_se_aceptan) ... ok
test_TC11_valores_justo_fuera_del_rango_se_rechazan (test_unidad.CasosFrontera.test_TC11_valores_justo_fuera_del_rango_se_rechazan) ... ok
test_TC12_valores_especiales_de_tipo_se_rechazan (test_unidad.CasosFrontera.test_TC12_valores_especiales_de_tipo_se_rechazan) ... ok
test_TC04_estudiante_no_lee_expediente_ajeno_ni_se_filtra (test_unidad.CasosNegativos.test_TC04_estudiante_no_lee_expediente_ajeno_ni_se_filtra) ... ok
test_TC05_docente_no_lee_expediente_de_otra_sede (test_unidad.CasosNegativos.test_TC05_docente_no_lee_expediente_de_otra_sede) ... ok
test_TC06_docente_no_modifica_nota_de_otra_sede (test_unidad.CasosNegativos.test_TC06_docente_no_modifica_nota_de_otra_sede) ... ok
test_TC07_roles_sin_permiso_de_cambio_no_modifican_notas (test_unidad.CasosNegativos.test_TC07_roles_sin_permiso_de_cambio_no_modifican_notas) ... ok
test_TC08_sesion_revocada_no_permite_leer (test_unidad.CasosNegativos.test_TC08_sesion_revocada_no_permite_leer) ... ok
test_TC09_sesion_expirada_no_lee_ni_modifica (test_unidad.CasosNegativos.test_TC09_sesion_expirada_no_lee_ni_modifica) ... ok
test_TC01_estudiante_lee_su_propio_expediente (test_unidad.CasosPositivos.test_TC01_estudiante_lee_su_propio_expediente) ... ok
test_TC02_docente_actualiza_nota_de_su_sede_y_audita (test_unidad.CasosPositivos.test_TC02_docente_actualiza_nota_de_su_sede_y_audita) ... ok
test_TC03_administrador_lee_expedientes_de_ambas_sedes (test_unidad.CasosPositivos.test_TC03_administrador_lee_expedientes_de_ambas_sedes) ... ok

----------------------------------------------------------------------
Ran 30 tests in 6.205s

OK
PS C:\Users\valsa\Pruebas-seguridad-lab\laboratorio_seguridad>