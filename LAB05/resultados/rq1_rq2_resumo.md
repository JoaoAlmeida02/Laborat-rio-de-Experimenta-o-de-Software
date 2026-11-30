# RQ1 e RQ2 — Desempenho

> DADOS DO PILOTO: sem poder estatístico; não use para conclusões

> O k é provisório: a análise de poder usa variabilidade assumida.

> status desconhecido; linhas tratadas como ok

Execuções inteiramente descartadas: 0. Linhas descartadas por status: nenhuma. Linhas com métricas ausentes ou inválidas: 0.

A análise mantém os outliers. RPS e latências usam log natural quando estritamente positivos na ANOVA. Taxa de erro é uma proporção por execução. Quando os pressupostos falham, o ART alinha separadamente cada efeito antes do ranqueamento.

O TOST usa diferenças de médias na escala original. A margem vem da mediana de referência. Os ICs de 90% são nominais. Holm é aplicado separadamente às famílias ANOVA, TOST e testes de diferença além da margem.

## RQ1 — Correção

Entre 24 testes estimáveis, 0 detectaram efeito após Holm (α = 0.05).
- geral / rps (T1 vs T3): Δ -0.875 req/s, p TOST ajustado 1, inconclusivo.
- geral / rps (versao): Δ -0.7 req/s, p TOST ajustado 1, inconclusivo.
- geral / p50_ms (T1 vs T3): Δ 27.92 ms, p TOST ajustado 1, inconclusivo.
- geral / p50_ms (versao): Δ 17.11 ms, p TOST ajustado 1, inconclusivo.
- geral / p95_ms (T1 vs T3): Δ -37.98 ms, p TOST ajustado 1, inconclusivo.
- geral / p95_ms (versao): Δ -6.914 ms, p TOST ajustado 1, inconclusivo.
- geral / p99_ms (T1 vs T3): Δ -111.3 ms, p TOST ajustado 1, inconclusivo.
- geral / p99_ms (versao): Δ -60.8 ms, p TOST ajustado 1, inconclusivo.
- geral / mem_php_media_mb (T1 vs T3): Δ 0.3875 MB, p TOST ajustado 1, inconclusivo.
- geral / mem_php_media_mb (versao): Δ -0.1617 MB, p TOST ajustado 0.383, inconclusivo.
- geral / mem_php_pico_mb (T1 vs T3): Δ -1.4 MB, p TOST ajustado 1, inconclusivo.
- geral / mem_php_pico_mb (versao): Δ -0.85 MB, p TOST ajustado 0.389, inconclusivo.
- geral / taxa_erro (T1 vs T3): Δ 0 proporção, p TOST ajustado indisponível, inconclusivo.
- geral / taxa_erro (versao): Δ 0 proporção, p TOST ajustado indisponível, inconclusivo.
- home / rps (T1 vs T3): Δ -0.2916 req/s, p TOST ajustado 1, inconclusivo.
- home / rps (versao): Δ -0.2333 req/s, p TOST ajustado 1, inconclusivo.
- home / p50_ms (T1 vs T3): Δ 45.92 ms, p TOST ajustado 1, inconclusivo.
- home / p50_ms (versao): Δ 25.34 ms, p TOST ajustado 1, inconclusivo.
- home / p95_ms (T1 vs T3): Δ -102.8 ms, p TOST ajustado 1, inconclusivo.
- home / p95_ms (versao): Δ -50.72 ms, p TOST ajustado 1, inconclusivo.
- home / p99_ms (T1 vs T3): Δ -159.7 ms, p TOST ajustado 1, inconclusivo.
- home / p99_ms (versao): Δ -135.8 ms, p TOST ajustado 1, inconclusivo.
- home / mem_php_media_mb (T1 vs T3): Δ 0.3875 MB, p TOST ajustado 1, inconclusivo.
- home / mem_php_media_mb (versao): Δ -0.1617 MB, p TOST ajustado 0.383, inconclusivo.
- home / mem_php_pico_mb (T1 vs T3): Δ -1.4 MB, p TOST ajustado 1, inconclusivo.
- home / mem_php_pico_mb (versao): Δ -0.85 MB, p TOST ajustado 0.389, inconclusivo.
- home / taxa_erro (T1 vs T3): Δ 0 proporção, p TOST ajustado indisponível, inconclusivo.
- home / taxa_erro (versao): Δ 0 proporção, p TOST ajustado indisponível, inconclusivo.
- rest_posts / rps (T1 vs T3): Δ -0.2916 req/s, p TOST ajustado 1, inconclusivo.
- rest_posts / rps (versao): Δ -0.2333 req/s, p TOST ajustado 1, inconclusivo.
- rest_posts / p50_ms (T1 vs T3): Δ 43.66 ms, p TOST ajustado 1, inconclusivo.
- rest_posts / p50_ms (versao): Δ 23.76 ms, p TOST ajustado 1, inconclusivo.
- rest_posts / p95_ms (T1 vs T3): Δ -41.13 ms, p TOST ajustado 1, inconclusivo.
- rest_posts / p95_ms (versao): Δ -20.47 ms, p TOST ajustado 1, inconclusivo.
- rest_posts / p99_ms (T1 vs T3): Δ -54.5 ms, p TOST ajustado 1, inconclusivo.
- rest_posts / p99_ms (versao): Δ -22.98 ms, p TOST ajustado 1, inconclusivo.
- rest_posts / mem_php_media_mb (T1 vs T3): Δ 0.3875 MB, p TOST ajustado 1, inconclusivo.
- rest_posts / mem_php_media_mb (versao): Δ -0.1617 MB, p TOST ajustado 0.383, inconclusivo.
- rest_posts / mem_php_pico_mb (T1 vs T3): Δ -1.4 MB, p TOST ajustado 1, inconclusivo.
- rest_posts / mem_php_pico_mb (versao): Δ -0.85 MB, p TOST ajustado 0.389, inconclusivo.
- rest_posts / taxa_erro (T1 vs T3): Δ 0 proporção, p TOST ajustado indisponível, inconclusivo.
- rest_posts / taxa_erro (versao): Δ 0 proporção, p TOST ajustado indisponível, inconclusivo.
- sessao_upload / rps (T1 vs T3): Δ -0.2916 req/s, p TOST ajustado 1, inconclusivo.
- sessao_upload / rps (versao): Δ -0.2333 req/s, p TOST ajustado 1, inconclusivo.
- sessao_upload / p50_ms (T1 vs T3): Δ 2.854 ms, p TOST ajustado 1, inconclusivo.
- sessao_upload / p50_ms (versao): Δ 1.638 ms, p TOST ajustado 1, inconclusivo.
- sessao_upload / p95_ms (T1 vs T3): Δ -4.24 ms, p TOST ajustado 1, inconclusivo.
- sessao_upload / p95_ms (versao): Δ -3.316 ms, p TOST ajustado 1, inconclusivo.
- sessao_upload / p99_ms (T1 vs T3): Δ -9.96 ms, p TOST ajustado 1, inconclusivo.
- sessao_upload / p99_ms (versao): Δ -6.583 ms, p TOST ajustado 1, inconclusivo.
- sessao_upload / mem_php_media_mb (T1 vs T3): Δ 0.3875 MB, p TOST ajustado 1, inconclusivo.
- sessao_upload / mem_php_media_mb (versao): Δ -0.1617 MB, p TOST ajustado 0.383, inconclusivo.
- sessao_upload / mem_php_pico_mb (T1 vs T3): Δ -1.4 MB, p TOST ajustado 1, inconclusivo.
- sessao_upload / mem_php_pico_mb (versao): Δ -0.85 MB, p TOST ajustado 0.389, inconclusivo.
- sessao_upload / taxa_erro (T1 vs T3): Δ 0 proporção, p TOST ajustado indisponível, inconclusivo.
- sessao_upload / taxa_erro (versao): Δ 0 proporção, p TOST ajustado indisponível, inconclusivo.

## RQ2 — Mitigação

Entre 24 testes estimáveis, 0 detectaram efeito após Holm (α = 0.05).
- geral / rps (T1 vs T2): Δ 0.325 req/s, p TOST ajustado 1, inconclusivo.
- geral / rps (mitigacao): Δ 0.5 req/s, p TOST ajustado 1, inconclusivo.
- geral / p50_ms (T1 vs T2): Δ 6.601 ms, p TOST ajustado 1, inconclusivo.
- geral / p50_ms (mitigacao): Δ -4.206 ms, p TOST ajustado 1, inconclusivo.
- geral / p95_ms (T1 vs T2): Δ -62.4 ms, p TOST ajustado 1, inconclusivo.
- geral / p95_ms (mitigacao): Δ -31.33 ms, p TOST ajustado 1, inconclusivo.
- geral / p99_ms (T1 vs T2): Δ -105.3 ms, p TOST ajustado 1, inconclusivo.
- geral / p99_ms (mitigacao): Δ -54.82 ms, p TOST ajustado 1, inconclusivo.
- geral / mem_php_media_mb (T1 vs T2): Δ 0.8 MB, p TOST ajustado 1, inconclusivo.
- geral / mem_php_media_mb (mitigacao): Δ 0.2507 MB, p TOST ajustado 0.383, inconclusivo.
- geral / mem_php_pico_mb (T1 vs T2): Δ -0.35 MB, p TOST ajustado 1, inconclusivo.
- geral / mem_php_pico_mb (mitigacao): Δ 0.2 MB, p TOST ajustado 0.371, inconclusivo.
- geral / taxa_erro (T1 vs T2): Δ 0 proporção, p TOST ajustado indisponível, inconclusivo.
- geral / taxa_erro (mitigacao): Δ 0 proporção, p TOST ajustado indisponível, inconclusivo.
- home / rps (T1 vs T2): Δ 0.1084 req/s, p TOST ajustado 1, inconclusivo.
- home / rps (mitigacao): Δ 0.1667 req/s, p TOST ajustado 1, inconclusivo.
- home / p50_ms (T1 vs T2): Δ 1.169 ms, p TOST ajustado 1, inconclusivo.
- home / p50_ms (mitigacao): Δ -19.41 ms, p TOST ajustado 1, inconclusivo.
- home / p95_ms (T1 vs T2): Δ -133.9 ms, p TOST ajustado 1, inconclusivo.
- home / p95_ms (mitigacao): Δ -81.74 ms, p TOST ajustado 1, inconclusivo.
- home / p99_ms (T1 vs T2): Δ -38.91 ms, p TOST ajustado 1, inconclusivo.
- home / p99_ms (mitigacao): Δ -15.07 ms, p TOST ajustado 1, inconclusivo.
- home / mem_php_media_mb (T1 vs T2): Δ 0.8 MB, p TOST ajustado 1, inconclusivo.
- home / mem_php_media_mb (mitigacao): Δ 0.2507 MB, p TOST ajustado 0.383, inconclusivo.
- home / mem_php_pico_mb (T1 vs T2): Δ -0.35 MB, p TOST ajustado 1, inconclusivo.
- home / mem_php_pico_mb (mitigacao): Δ 0.2 MB, p TOST ajustado 0.371, inconclusivo.
- home / taxa_erro (T1 vs T2): Δ 0 proporção, p TOST ajustado indisponível, inconclusivo.
- home / taxa_erro (mitigacao): Δ 0 proporção, p TOST ajustado indisponível, inconclusivo.
- rest_posts / rps (T1 vs T2): Δ 0.1084 req/s, p TOST ajustado 1, inconclusivo.
- rest_posts / rps (mitigacao): Δ 0.1667 req/s, p TOST ajustado 1, inconclusivo.
- rest_posts / p50_ms (T1 vs T2): Δ 2.015 ms, p TOST ajustado 1, inconclusivo.
- rest_posts / p50_ms (mitigacao): Δ -17.88 ms, p TOST ajustado 1, inconclusivo.
- rest_posts / p95_ms (T1 vs T2): Δ -45.21 ms, p TOST ajustado 1, inconclusivo.
- rest_posts / p95_ms (mitigacao): Δ -24.54 ms, p TOST ajustado 1, inconclusivo.
- rest_posts / p99_ms (T1 vs T2): Δ -69.51 ms, p TOST ajustado 1, inconclusivo.
- rest_posts / p99_ms (mitigacao): Δ -37.99 ms, p TOST ajustado 1, inconclusivo.
- rest_posts / mem_php_media_mb (T1 vs T2): Δ 0.8 MB, p TOST ajustado 1, inconclusivo.
- rest_posts / mem_php_media_mb (mitigacao): Δ 0.2507 MB, p TOST ajustado 0.383, inconclusivo.
- rest_posts / mem_php_pico_mb (T1 vs T2): Δ -0.35 MB, p TOST ajustado 1, inconclusivo.
- rest_posts / mem_php_pico_mb (mitigacao): Δ 0.2 MB, p TOST ajustado 0.371, inconclusivo.
- rest_posts / taxa_erro (T1 vs T2): Δ 0 proporção, p TOST ajustado indisponível, inconclusivo.
- rest_posts / taxa_erro (mitigacao): Δ 0 proporção, p TOST ajustado indisponível, inconclusivo.
- sessao_upload / rps (T1 vs T2): Δ 0.1084 req/s, p TOST ajustado 1, inconclusivo.
- sessao_upload / rps (mitigacao): Δ 0.1667 req/s, p TOST ajustado 1, inconclusivo.
- sessao_upload / p50_ms (T1 vs T2): Δ 0.281 ms, p TOST ajustado 1, inconclusivo.
- sessao_upload / p50_ms (mitigacao): Δ -0.9348 ms, p TOST ajustado 1, inconclusivo.
- sessao_upload / p95_ms (T1 vs T2): Δ -2.567 ms, p TOST ajustado 1, inconclusivo.
- sessao_upload / p95_ms (mitigacao): Δ -1.644 ms, p TOST ajustado 1, inconclusivo.
- sessao_upload / p99_ms (T1 vs T2): Δ -6.815 ms, p TOST ajustado 1, inconclusivo.
- sessao_upload / p99_ms (mitigacao): Δ -3.438 ms, p TOST ajustado 1, inconclusivo.
- sessao_upload / mem_php_media_mb (T1 vs T2): Δ 0.8 MB, p TOST ajustado 1, inconclusivo.
- sessao_upload / mem_php_media_mb (mitigacao): Δ 0.2507 MB, p TOST ajustado 0.383, inconclusivo.
- sessao_upload / mem_php_pico_mb (T1 vs T2): Δ -0.35 MB, p TOST ajustado 1, inconclusivo.
- sessao_upload / mem_php_pico_mb (mitigacao): Δ 0.2 MB, p TOST ajustado 0.371, inconclusivo.
- sessao_upload / taxa_erro (T1 vs T2): Δ 0 proporção, p TOST ajustado indisponível, inconclusivo.
- sessao_upload / taxa_erro (mitigacao): Δ 0 proporção, p TOST ajustado indisponível, inconclusivo.
