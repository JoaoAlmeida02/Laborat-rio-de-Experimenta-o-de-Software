# Reprodução LAB05

- Data UTC: 2026-12-02T05:25:39.815908+00:00
- Python: 3.13.5

## Bibliotecas

- numpy: 2.5.5
- pandas: 2.3.3
- scipy: 1.18.1
- statsmodels: 0.15.0
- lifelines: 0.30.3
- matplotlib: 3.11.2
- seaborn: 0.13.2

## Entradas

- Desempenho: `C:\Users\joaog\Documents\lab\Laborat-rio-de-Experimenta-o-de-Software\LAB05\dados\brutos\dados.csv` · SHA-256: `0b5e23a999c1a9a902bb95f7125a623a8f3cb471e330be29d3aea40a9d5758e9`
- Correções (RQ3): `C:\Users\joaog\Documents\lab\Laborat-rio-de-Experimenta-o-de-Software\LAB05\dados\rq3_correcoes.csv` · SHA-256: `d782d0631cc25d0b34182554b0d4c738e7ee216ca0f5b15399b98ffedeab9379`
- Ambiente: `C:\Users\joaog\Documents\lab\Laborat-rio-de-Experimenta-o-de-Software\LAB05\dados\brutos\ambiente_maquina.json` · SHA-256: `f0ae552fb178f81712c1033fad2b21e5e395104e1c1a67376528c977b933c168`
- Poder estatistico: `C:\Users\joaog\Documents\lab\Laborat-rio-de-Experimenta-o-de-Software\LAB05\resultados\poder_k.csv` · SHA-256: `7bffb08beab230016f4ca45ad467b12cc07cd1897f0ca5597d0aa994fbcc47a6`
- Evidências PHP: `C:\Users\joaog\Documents\lab\Laborat-rio-de-Experimenta-o-de-Software\LAB05\dados\evidencias_php.csv` · SHA-256: `051164fc1df14b190e4c138774db61dc3d5782f1e49ecdc9f38194fef0f45ea2`
- Evidências Docker: `C:\Users\joaog\Documents\lab\Laborat-rio-de-Experimenta-o-de-Software\LAB05\dados\evidencias_docker.csv` · SHA-256: `b28da4fcca517ab163b89fcafaae8cba5ed7519e57af6cf95dc578176c8bf8c7`

## Etapas

| Etapa | Resultado | Tempo | Arquivos |
| --- | --- | ---: | --- |
| validar_dados | sucesso | 0.45 s | — |
| analise_rq1_rq2 | sucesso | 5.12 s | rq1_rq2_anova.csv, rq1_rq2_descritiva.csv, rq1_rq2_resumo.md, rq1_rq2_tost.csv |
| analise_rq3 | sucesso | 3.94 s | rq3_km_tabela.csv, rq3_logrank.csv, rq3_resumo.md |
| graficos | sucesso | 15.19 s | rq1_rq2_01_mem_php_media_mb.png, rq1_rq2_01_mem_php_pico_mb.png, rq1_rq2_01_p50_ms.png, rq1_rq2_01_p95_ms.png, rq1_rq2_01_p99_ms.png, rq1_rq2_01_rps.png, rq1_rq2_01_taxa_erro.png, rq1_rq2_02_mem_php_media_mb.png, rq1_rq2_02_mem_php_pico_mb.png, rq1_rq2_02_p50_ms.png, rq1_rq2_02_p95_ms.png, rq1_rq2_02_p99_ms.png, rq1_rq2_02_rps.png, rq1_rq2_02_taxa_erro.png, rq1_rq2_03_mem_php_media_mb.png, rq1_rq2_03_mem_php_pico_mb.png, rq1_rq2_03_p50_ms.png, rq1_rq2_03_p95_ms.png, rq1_rq2_03_p99_ms.png, rq1_rq2_03_rps.png, rq1_rq2_03_taxa_erro.png, rq1_rq2_04_mem_php_media_mb.png, rq1_rq2_04_mem_php_pico_mb.png, rq1_rq2_04_p50_ms.png, rq1_rq2_04_p95_ms.png, rq1_rq2_04_p99_ms.png, rq1_rq2_04_rps.png, rq1_rq2_04_taxa_erro.png, rq3_km_01.png, rq3_km_02.png |
| impacto | sucesso | 1.31 s | impacto.csv |
