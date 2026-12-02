# RQ1 e RQ2 — Desempenho

> status desconhecido; linhas tratadas como ok

Execuções inteiramente descartadas: 0. Linhas descartadas por status: nenhuma. Linhas com métricas ausentes ou inválidas: 0.

A análise mantém os outliers. RPS e latências usam log natural quando estritamente positivos na ANOVA. Taxa de erro é uma proporção por execução. Quando os pressupostos falham, o ART alinha separadamente cada efeito antes do ranqueamento.

O TOST usa diferenças de médias na escala original. A margem vem da mediana de referência. Os ICs de 90% são nominais. Holm é aplicado separadamente às famílias ANOVA, TOST e testes de diferença além da margem.

## RQ1 — Correção

Entre 24 testes estimáveis, 4 detectaram efeito após Holm (α = 0.05).
- geral / rps (T1 vs T3): Δ -0.5521 req/s, p TOST ajustado 1, inconclusivo.
- geral / rps (versao): Δ -0.4365 req/s, p TOST ajustado 1, inconclusivo.
- geral / p50_ms (T1 vs T3): Δ -1.072 ms, p TOST ajustado 1, inconclusivo.
- geral / p50_ms (versao): Δ 1.694 ms, p TOST ajustado 0.0304, equivalente.
- geral / p95_ms (T1 vs T3): Δ 16.52 ms, p TOST ajustado 1, inconclusivo.
- geral / p95_ms (versao): Δ 14.72 ms, p TOST ajustado 0.534, inconclusivo.
- geral / p99_ms (T1 vs T3): Δ 24.19 ms, p TOST ajustado 1, inconclusivo.
- geral / p99_ms (versao): Δ 16.8 ms, p TOST ajustado 0.349, inconclusivo.
- geral / mem_php_media_mb (T1 vs T3): Δ 0.7827 MB, p TOST ajustado 1.94e-23, equivalente.
- geral / mem_php_media_mb (versao): Δ 0.604 MB, p TOST ajustado 2.33e-47, equivalente.
- geral / mem_php_pico_mb (T1 vs T3): Δ 2.075 MB, p TOST ajustado 1.06e-07, equivalente.
- geral / mem_php_pico_mb (versao): Δ 1.535 MB, p TOST ajustado 5.07e-20, equivalente.
- geral / taxa_erro (T1 vs T3): Δ 0 proporção, p TOST ajustado indisponível, inconclusivo.
- geral / taxa_erro (versao): Δ 0 proporção, p TOST ajustado indisponível, inconclusivo.
- home / rps (T1 vs T3): Δ -0.184 req/s, p TOST ajustado 1, inconclusivo.
- home / rps (versao): Δ -0.1455 req/s, p TOST ajustado 1, inconclusivo.
- home / p50_ms (T1 vs T3): Δ 5.314 ms, p TOST ajustado 1, inconclusivo.
- home / p50_ms (versao): Δ 7.968 ms, p TOST ajustado 0.371, inconclusivo.
- home / p95_ms (T1 vs T3): Δ 22.67 ms, p TOST ajustado 1, inconclusivo.
- home / p95_ms (versao): Δ 22.77 ms, p TOST ajustado 1, inconclusivo.
- home / p99_ms (T1 vs T3): Δ 33.88 ms, p TOST ajustado 1, inconclusivo.
- home / p99_ms (versao): Δ 27.34 ms, p TOST ajustado 1, inconclusivo.
- home / mem_php_media_mb (T1 vs T3): Δ 0.7827 MB, p TOST ajustado 1.94e-23, equivalente.
- home / mem_php_media_mb (versao): Δ 0.604 MB, p TOST ajustado 2.33e-47, equivalente.
- home / mem_php_pico_mb (T1 vs T3): Δ 2.075 MB, p TOST ajustado 1.06e-07, equivalente.
- home / mem_php_pico_mb (versao): Δ 1.535 MB, p TOST ajustado 5.07e-20, equivalente.
- home / taxa_erro (T1 vs T3): Δ 0 proporção, p TOST ajustado indisponível, inconclusivo.
- home / taxa_erro (versao): Δ 0 proporção, p TOST ajustado indisponível, inconclusivo.
- rest_posts / rps (T1 vs T3): Δ -0.184 req/s, p TOST ajustado 1, inconclusivo.
- rest_posts / rps (versao): Δ -0.1455 req/s, p TOST ajustado 1, inconclusivo.
- rest_posts / p50_ms (T1 vs T3): Δ 5.28 ms, p TOST ajustado 1, inconclusivo.
- rest_posts / p50_ms (versao): Δ 8.461 ms, p TOST ajustado 1, inconclusivo.
- rest_posts / p95_ms (T1 vs T3): Δ 16.48 ms, p TOST ajustado 1, inconclusivo.
- rest_posts / p95_ms (versao): Δ 9.373 ms, p TOST ajustado 0.0883, inconclusivo.
- rest_posts / p99_ms (T1 vs T3): Δ 22.67 ms, p TOST ajustado 1, inconclusivo.
- rest_posts / p99_ms (versao): Δ 16.13 ms, p TOST ajustado 0.387, inconclusivo.
- rest_posts / mem_php_media_mb (T1 vs T3): Δ 0.7827 MB, p TOST ajustado 1.94e-23, equivalente.
- rest_posts / mem_php_media_mb (versao): Δ 0.604 MB, p TOST ajustado 2.33e-47, equivalente.
- rest_posts / mem_php_pico_mb (T1 vs T3): Δ 2.075 MB, p TOST ajustado 1.06e-07, equivalente.
- rest_posts / mem_php_pico_mb (versao): Δ 1.535 MB, p TOST ajustado 5.07e-20, equivalente.
- rest_posts / taxa_erro (T1 vs T3): Δ 0 proporção, p TOST ajustado indisponível, inconclusivo.
- rest_posts / taxa_erro (versao): Δ 0 proporção, p TOST ajustado indisponível, inconclusivo.
- sessao_upload / rps (T1 vs T3): Δ -0.184 req/s, p TOST ajustado 1, inconclusivo.
- sessao_upload / rps (versao): Δ -0.1455 req/s, p TOST ajustado 1, inconclusivo.
- sessao_upload / p50_ms (T1 vs T3): Δ -0.0845 ms, p TOST ajustado 6.65e-07, equivalente.
- sessao_upload / p50_ms (versao): Δ -0.007604 ms, p TOST ajustado 5.82e-16, equivalente.
- sessao_upload / p95_ms (T1 vs T3): Δ 3.884 ms, p TOST ajustado 1, inconclusivo.
- sessao_upload / p95_ms (versao): Δ 1.859 ms, p TOST ajustado 0.0128, equivalente.
- sessao_upload / p99_ms (T1 vs T3): Δ 4.329 ms, p TOST ajustado 1, inconclusivo.
- sessao_upload / p99_ms (versao): Δ 1.84 ms, p TOST ajustado 0.0083, equivalente.
- sessao_upload / mem_php_media_mb (T1 vs T3): Δ 0.7827 MB, p TOST ajustado 1.94e-23, equivalente.
- sessao_upload / mem_php_media_mb (versao): Δ 0.604 MB, p TOST ajustado 2.33e-47, equivalente.
- sessao_upload / mem_php_pico_mb (T1 vs T3): Δ 2.075 MB, p TOST ajustado 1.06e-07, equivalente.
- sessao_upload / mem_php_pico_mb (versao): Δ 1.535 MB, p TOST ajustado 5.07e-20, equivalente.
- sessao_upload / taxa_erro (T1 vs T3): Δ 0 proporção, p TOST ajustado indisponível, inconclusivo.
- sessao_upload / taxa_erro (versao): Δ 0 proporção, p TOST ajustado indisponível, inconclusivo.

## RQ2 — Mitigação

Entre 24 testes estimáveis, 0 detectaram efeito após Holm (α = 0.05).
- geral / rps (T1 vs T2): Δ -0.7187 req/s, p TOST ajustado 1, inconclusivo.
- geral / rps (mitigacao): Δ -0.6031 req/s, p TOST ajustado 1, inconclusivo.
- geral / p50_ms (T1 vs T2): Δ 5.235 ms, p TOST ajustado 1, inconclusivo.
- geral / p50_ms (mitigacao): Δ 8 ms, p TOST ajustado 0.815, inconclusivo.
- geral / p95_ms (T1 vs T2): Δ 16.12 ms, p TOST ajustado 1, inconclusivo.
- geral / p95_ms (mitigacao): Δ 14.32 ms, p TOST ajustado 0.464, inconclusivo.
- geral / p99_ms (T1 vs T2): Δ 13.47 ms, p TOST ajustado 1, inconclusivo.
- geral / p99_ms (mitigacao): Δ 6.077 ms, p TOST ajustado 0.0237, equivalente.
- geral / mem_php_media_mb (T1 vs T2): Δ 0.1379 MB, p TOST ajustado 1.18e-29, equivalente.
- geral / mem_php_media_mb (mitigacao): Δ -0.04075 MB, p TOST ajustado 2.82e-50, equivalente.
- geral / mem_php_pico_mb (T1 vs T2): Δ 0.8625 MB, p TOST ajustado 9.32e-11, equivalente.
- geral / mem_php_pico_mb (mitigacao): Δ 0.3229 MB, p TOST ajustado 1.61e-25, equivalente.
- geral / taxa_erro (T1 vs T2): Δ 0 proporção, p TOST ajustado indisponível, inconclusivo.
- geral / taxa_erro (mitigacao): Δ 0 proporção, p TOST ajustado indisponível, inconclusivo.
- home / rps (T1 vs T2): Δ -0.2396 req/s, p TOST ajustado 1, inconclusivo.
- home / rps (mitigacao): Δ -0.201 req/s, p TOST ajustado 1, inconclusivo.
- home / p50_ms (T1 vs T2): Δ 8.314 ms, p TOST ajustado 1, inconclusivo.
- home / p50_ms (mitigacao): Δ 10.97 ms, p TOST ajustado 0.816, inconclusivo.
- home / p95_ms (T1 vs T2): Δ 6.824 ms, p TOST ajustado 1, inconclusivo.
- home / p95_ms (mitigacao): Δ 6.93 ms, p TOST ajustado 0.126, inconclusivo.
- home / p99_ms (T1 vs T2): Δ 26.61 ms, p TOST ajustado 1, inconclusivo.
- home / p99_ms (mitigacao): Δ 20.07 ms, p TOST ajustado 1, inconclusivo.
- home / mem_php_media_mb (T1 vs T2): Δ 0.1379 MB, p TOST ajustado 1.18e-29, equivalente.
- home / mem_php_media_mb (mitigacao): Δ -0.04075 MB, p TOST ajustado 2.82e-50, equivalente.
- home / mem_php_pico_mb (T1 vs T2): Δ 0.8625 MB, p TOST ajustado 9.32e-11, equivalente.
- home / mem_php_pico_mb (mitigacao): Δ 0.3229 MB, p TOST ajustado 1.61e-25, equivalente.
- home / taxa_erro (T1 vs T2): Δ 0 proporção, p TOST ajustado indisponível, inconclusivo.
- home / taxa_erro (mitigacao): Δ 0 proporção, p TOST ajustado indisponível, inconclusivo.
- rest_posts / rps (T1 vs T2): Δ -0.2396 req/s, p TOST ajustado 1, inconclusivo.
- rest_posts / rps (mitigacao): Δ -0.201 req/s, p TOST ajustado 1, inconclusivo.
- rest_posts / p50_ms (T1 vs T2): Δ 6.795 ms, p TOST ajustado 1, inconclusivo.
- rest_posts / p50_ms (mitigacao): Δ 9.976 ms, p TOST ajustado 1, inconclusivo.
- rest_posts / p95_ms (T1 vs T2): Δ 12.14 ms, p TOST ajustado 1, inconclusivo.
- rest_posts / p95_ms (mitigacao): Δ 5.027 ms, p TOST ajustado 0.016, equivalente.
- rest_posts / p99_ms (T1 vs T2): Δ 11.15 ms, p TOST ajustado 1, inconclusivo.
- rest_posts / p99_ms (mitigacao): Δ 4.614 ms, p TOST ajustado 0.00617, equivalente.
- rest_posts / mem_php_media_mb (T1 vs T2): Δ 0.1379 MB, p TOST ajustado 1.18e-29, equivalente.
- rest_posts / mem_php_media_mb (mitigacao): Δ -0.04075 MB, p TOST ajustado 2.82e-50, equivalente.
- rest_posts / mem_php_pico_mb (T1 vs T2): Δ 0.8625 MB, p TOST ajustado 9.32e-11, equivalente.
- rest_posts / mem_php_pico_mb (mitigacao): Δ 0.3229 MB, p TOST ajustado 1.61e-25, equivalente.
- rest_posts / taxa_erro (T1 vs T2): Δ 0 proporção, p TOST ajustado indisponível, inconclusivo.
- rest_posts / taxa_erro (mitigacao): Δ 0 proporção, p TOST ajustado indisponível, inconclusivo.
- sessao_upload / rps (T1 vs T2): Δ -0.2396 req/s, p TOST ajustado 1, inconclusivo.
- sessao_upload / rps (mitigacao): Δ -0.201 req/s, p TOST ajustado 1, inconclusivo.
- sessao_upload / p50_ms (T1 vs T2): Δ 0.4082 ms, p TOST ajustado 2.57e-06, equivalente.
- sessao_upload / p50_ms (mitigacao): Δ 0.4851 ms, p TOST ajustado 2.38e-14, equivalente.
- sessao_upload / p95_ms (T1 vs T2): Δ 3.87 ms, p TOST ajustado 1, inconclusivo.
- sessao_upload / p95_ms (mitigacao): Δ 1.844 ms, p TOST ajustado 0.0128, equivalente.
- sessao_upload / p99_ms (T1 vs T2): Δ 4.424 ms, p TOST ajustado 1, inconclusivo.
- sessao_upload / p99_ms (mitigacao): Δ 1.936 ms, p TOST ajustado 0.00941, equivalente.
- sessao_upload / mem_php_media_mb (T1 vs T2): Δ 0.1379 MB, p TOST ajustado 1.18e-29, equivalente.
- sessao_upload / mem_php_media_mb (mitigacao): Δ -0.04075 MB, p TOST ajustado 2.82e-50, equivalente.
- sessao_upload / mem_php_pico_mb (T1 vs T2): Δ 0.8625 MB, p TOST ajustado 9.32e-11, equivalente.
- sessao_upload / mem_php_pico_mb (mitigacao): Δ 0.3229 MB, p TOST ajustado 1.61e-25, equivalente.
- sessao_upload / taxa_erro (T1 vs T2): Δ 0 proporção, p TOST ajustado indisponível, inconclusivo.
- sessao_upload / taxa_erro (mitigacao): Δ 0 proporção, p TOST ajustado indisponível, inconclusivo.
