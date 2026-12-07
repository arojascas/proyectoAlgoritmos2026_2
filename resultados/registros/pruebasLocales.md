# Pruebas locales: A, B, C y figuras

Comando: python -B -X utf8 -m unittest discover -s codigo -p test_*.py -v

```text
testBusquedaPareadaCS (test_experimentoC.PruebasC.testBusquedaPareadaCS) ... ok
testCoberturaDeLosCincoTamanosYPresupuestos (test_experimentoC.PruebasC.testCoberturaDeLosCincoTamanosYPresupuestos) ... ok
testCostosSH (test_experimentoC.PruebasC.testCostosSH) ... ok
testCsvConservaResultados (test_experimentoC.PruebasC.testCsvConservaResultados) ... ok
testDetectaVecinoMejorEnQPeroNoEnLaMuestra (test_experimentoC.PruebasC.testDetectaVecinoMejorEnQPeroNoEnLaMuestra) ... ok
testDiagnosticaTrampaLocalSinConsultarDuranteBusqueda (test_experimentoC.PruebasC.testDiagnosticaTrampaLocalSinConsultarDuranteBusqueda) ... ok
testNoCambiaRandomGlobal (test_experimentoC.PruebasC.testNoCambiaRandomGlobal) ... ok
testOmisionesSinCostosInventados (test_experimentoC.PruebasC.testOmisionesSinCostosInventados) ... ok
testOptimoCero (test_experimentoC.PruebasC.testOptimoCero) ... ok
testOptimosCConEnumeracionIndependiente (test_experimentoC.PruebasC.testOptimosCConEnumeracionIndependiente) ... ok
testProtocoloCompleto (test_experimentoC.PruebasC.testProtocoloCompleto) ... ok
testReproduceHeuristicosYDiagnosticosPublicados (test_experimentoC.PruebasC.testReproduceHeuristicosYDiagnosticosPublicados) ... ok
testValidadorRechazaDiagnosticoAlterado (test_experimentoC.PruebasC.testValidadorRechazaDiagnosticoAlterado) ... ok
testCalidadPublicadaConConjuntosDeReglas (test_experimentos.PruebasExperimentos.testCalidadPublicadaConConjuntosDeReglas) ... ok
testCasoComparteDatosYColumnas (test_experimentos.PruebasExperimentos.testCasoComparteDatosYColumnas) ... ok
testCostosMedidosYTeoricos (test_experimentos.PruebasExperimentos.testCostosMedidosYTeoricos) ... ok
testCsvConservaTipos (test_experimentos.PruebasExperimentos.testCsvConservaTipos) ... ok
testCsvPublicadosCubrenProtocolo (test_experimentos.PruebasExperimentos.testCsvPublicadosCubrenProtocolo) ... ok
testCsvRegistraMotivoYVacios (test_experimentos.PruebasExperimentos.testCsvRegistraMotivoYVacios) ... ok
testDetectaAlgoritmoDuplicado (test_experimentos.PruebasExperimentos.testDetectaAlgoritmoDuplicado) ... ok
testDetectaConsultasCorruptas (test_experimentos.PruebasExperimentos.testDetectaConsultasCorruptas) ... ok
testDetectaExactosEnDesacuerdo (test_experimentos.PruebasExperimentos.testDetectaExactosEnDesacuerdo) ... ok
testDetectaNotacionConfundida (test_experimentos.PruebasExperimentos.testDetectaNotacionConfundida) ... ok
testDetectaOmisionInjustificada (test_experimentos.PruebasExperimentos.testDetectaOmisionInjustificada) ... ok
testEstadisticasMuestrales (test_experimentos.PruebasExperimentos.testEstadisticasMuestrales) ... ok
testHalvingConRedondeos (test_experimentos.PruebasExperimentos.testHalvingConRedondeos) ... ok
testInicioAleatorioRegistrado (test_experimentos.PruebasExperimentos.testInicioAleatorioRegistrado) ... ok
testInicioDeCeros (test_experimentos.PruebasExperimentos.testInicioDeCeros) ... ok
testLectorRechazaCasoDuplicado (test_experimentos.PruebasExperimentos.testLectorRechazaCasoDuplicado) ... ok
testLectorRechazaFilasTruncadas (test_experimentos.PruebasExperimentos.testLectorRechazaFilasTruncadas) ... ok
testOmisionConKImpar (test_experimentos.PruebasExperimentos.testOmisionConKImpar) ... ok
testOmisionNoEsMedicionCero (test_experimentos.PruebasExperimentos.testOmisionNoEsMedicionCero) ... ok
testOptimoCeroSinDivisionPorCero (test_experimentos.PruebasExperimentos.testOptimoCeroSinDivisionPorCero) ... ok
testOptimosPublicadosConEnumeracionIndependiente (test_experimentos.PruebasExperimentos.testOptimosPublicadosConEnumeracionIndependiente) ... ok
testProtocoloA (test_experimentos.PruebasExperimentos.testProtocoloA) ... ok
testProtocoloB (test_experimentos.PruebasExperimentos.testProtocoloB) ... ok
testReproduceBusquedaPublicadaSinCompararTiempos (test_experimentos.PruebasExperimentos.testReproduceBusquedaPublicadaSinCompararTiempos) ... ok
testReproducibleSinAlterarRandomGlobal (test_experimentos.PruebasExperimentos.testReproducibleSinAlterarRandomGlobal) ... ok
testResumenSeRehaceSinBuscar (test_experimentos.PruebasExperimentos.testResumenSeRehaceSinBuscar) ... ok
testFigurasPublicadasAbrenYTienenResolucion (test_graficas.PruebasGraficas.testFigurasPublicadasAbrenYTienenResolucion) ... ok
testHuellasDeLosDatosGraficados (test_graficas.PruebasGraficas.testHuellasDeLosDatosGraficados) ... ok
testIdentidadesDeConsultas (test_graficas.PruebasGraficas.testIdentidadesDeConsultas) ... ok
testOmisionesNoSonCeros (test_graficas.PruebasGraficas.testOmisionesNoSonCeros) ... ok
testAlgoritmosRechazanParametrosInvalidos (test_prompt_opt.PruebasPrompt.testAlgoritmosRechazanParametrosInvalidos) ... ok
testCoincideConCodigoOriginal (test_prompt_opt.PruebasPrompt.testCoincideConCodigoOriginal) ... ok
testConvergenciaEsOptimoDelVecindario (test_prompt_opt.PruebasPrompt.testConvergenciaEsOptimoDelVecindario) ... ok
testCostoCoordinateSearch (test_prompt_opt.PruebasPrompt.testCostoCoordinateSearch) ... ok
testCsvYReemplazoDeResultados (test_prompt_opt.PruebasPrompt.testCsvYReemplazoDeResultados) ... ok
testEjecucionDesdeConsola (test_prompt_opt.PruebasPrompt.testEjecucionDesdeConsola) ... ok
testEstructuraDeInstanciaInvalida (test_prompt_opt.PruebasPrompt.testEstructuraDeInstanciaInvalida) ... ok
testExactosEnVariasInstancias (test_prompt_opt.PruebasPrompt.testExactosEnVariasInstancias) ... ok
testExtremosDelModelo (test_prompt_opt.PruebasPrompt.testExtremosDelModelo) ... ok
testGeneradorRechazaParametrosInvalidos (test_prompt_opt.PruebasPrompt.testGeneradorRechazaParametrosInvalidos) ... ok
testGeneradorReproducible (test_prompt_opt.PruebasPrompt.testGeneradorReproducible) ... ok
testHalvingConRedondeo (test_prompt_opt.PruebasPrompt.testHalvingConRedondeo) ... ok
testHalvingPotenciasDeDos (test_prompt_opt.PruebasPrompt.testHalvingPotenciasDeDos) ... ok
testHalvingUnaConfiguracion (test_prompt_opt.PruebasPrompt.testHalvingUnaConfiguracion) ... ok
testLimiteDePasadasNoEsConvergencia (test_prompt_opt.PruebasPrompt.testLimiteDePasadasNoEsConvergencia) ... ok
testMascarasInvalidas (test_prompt_opt.PruebasPrompt.testMascarasInvalidas) ... ok
testMismaEstructuraYCalidadMedida (test_prompt_opt.PruebasPrompt.testMismaEstructuraYCalidadMedida) ... ok
testMuestraInvalidaFallaAntesDeConsultar (test_prompt_opt.PruebasPrompt.testMuestraInvalidaFallaAntesDeConsultar) ... ok
testNoAlteraAleatoriedadGlobal (test_prompt_opt.PruebasPrompt.testNoAlteraAleatoriedadGlobal) ... ok
testNoModificaInstanciaNiInicio (test_prompt_opt.PruebasPrompt.testNoModificaInstanciaNiInicio) ... ok
testOptimoLocalSuboptimo (test_prompt_opt.PruebasPrompt.testOptimoLocalSuboptimo) ... ok
testOraculoTodoONada (test_prompt_opt.PruebasPrompt.testOraculoTodoONada) ... ok
testPodaEnTodasLasCoberturasPequenas (test_prompt_opt.PruebasPrompt.testPodaEnTodasLasCoberturasPequenas) ... ok
testPruebaRechazaListasVacias (test_prompt_opt.PruebasPrompt.testPruebaRechazaListasVacias) ... ok
testSemillasRepitenBusqueda (test_prompt_opt.PruebasPrompt.testSemillasRepitenBusqueda) ... ok

----------------------------------------------------------------------
Ran 68 tests in 16.380s

OK
```
