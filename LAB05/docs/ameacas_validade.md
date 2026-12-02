# LAB05 — Ameaças à Validade

*Versão final (S03), atualizada depois da coleta completa: k = 24 repetições por tratamento, 96 execuções.*

Este documento lista as ameaças dos quatro tipos para as duas partes do estudo: o **experimento** (RQ1 e RQ2, custo da correção e da mitigação) e os **dados de operação** (RQ3, tempo até a correção). Cada ameaça traz a mitigação e a situação final:

- ✅ **mitigada:** a mitigação foi aplicada no código, nos dados ou na análise.
- ⚠️ **residual:** não foi possível eliminar; está nas limitações e muda como os resultados devem ser lidos.

Referências: [`docs/proposta.md`](proposta.md) (seção "Método e ambiente executados"), [`resultados/rq1_rq2_resumo.md`](../resultados/rq1_rq2_resumo.md), [`resultados/rq3_resumo.md`](../resultados/rq3_resumo.md), [`resultados/poder_k.csv`](../resultados/poder_k.csv), [`dados/brutos/ambiente_maquina.json`](../dados/brutos/ambiente_maquina.json).

### As três ameaças que mais pesam nas conclusões

1. **C1 — variabilidade real maior que a do piloto.** O k = 24 foi calculado com um ruído menor que o observado na coleta final. Por isso o TOST ficou **inconclusivo** para vazão, p95 e p99: não dá para afirmar que a correção é "de graça", só que nenhum efeito foi detectado.
2. **K9 — data da AWS é um limite superior.** A diferença entre Linux e nuvem na RQ3 depende dela: com a AWS no dia 0, o log-rank deixa de ser significativo (p = 0,0097 → p = 0,10).
3. **I3/E1 — um notebook de 4 núcleos com carga e servidor juntos.** Os valores absolutos (ex.: p95 ≈ 744 ms) não representam um servidor de produção; só as diferenças relativas entre tratamentos têm sentido.

---

## 1. Validade de conclusão

*As conclusões estatísticas estão corretas?*

| # | Ameaça | RQ | Mitigação | Situação |
|---|---|---|---|---|
| C1 | **Poder menor que o planejado.** O `poder.py` usou a variabilidade do piloto e indicou k = 24 (cobre vazão, p50 e p95 com 80% de poder). Na coleta final, a variabilidade foi **maior**: σ dos logs no agregado `geral` de 0,064 (vazão), 0,075 (p50) e 0,080 (p95), contra 0,039, 0,037 e 0,051 no piloto. No p50 e na vazão, passou até do limite superior que o script usou por segurança. Para o p99, nenhum k até 40 atingia 80% de poder (~42% com k = 24) | RQ1, RQ2 | k definido por simulação a partir do piloto, usando o limite superior de um IC de 80% de σ; resultados de equivalência lidos como "inconclusivos", nunca como "sem efeito" | ⚠️ residual: explica por que vazão, p95 e p99 ficaram inconclusivos |
| C2 | **Comparações múltiplas.** 2 fatores + interação, 4 endpoints, 7 métricas e 4 contrastes no TOST | RQ1, RQ2 | Holm aplicado separadamente às famílias ANOVA, TOST e teste de diferença além da margem. O impacto usa o p95 e a vazão do agregado `geral` como métricas principais. Efeito colateral: com famílias grandes, o Holm é conservador; no efeito principal da versão no p95, o IC 90% nominal (−0,2% a +4,1%) cabe na margem, mas o p ajustado (0,53) não confirma a equivalência | ✅ mitigada / ⚠️ deixa o TOST mais conservador |
| C3 | **Pressupostos da ANOVA.** Latências são assimétricas e com variância diferente entre tratamentos | RQ1, RQ2 | Log nas métricas de vazão e latência; Shapiro–Wilk e Levene antes de cada teste; ART-ANOVA quando os pressupostos falham (foi o caso de todas as métricas do agregado, exceto o pico de memória) | ✅ mitigada |
| C4 | **Percentis altos instáveis.** O p99 de uma janela de 60 s depende de poucas requisições lentas | RQ1, RQ2 | p99 reportado, mas a leitura principal usa p95 (ver C1: poder ~42% para o p99) | ✅ mitigada / ⚠️ p99 com baixo poder |
| C5 | **Amostra pequena na RQ3.** Entram 14 distribuidores, com 13 eventos e 1 censura. Nuvem e hospedagem têm dois eventos cada | RQ3 | Kaplan–Meier com IC da mediana; baixo poder do log-rank sinalizado na comparação principal (Linux, nuvem e hospedagem) e na exploratória (Linux comunitário e comercial); testes tratados como exploratórios | ✅ mitigada na apresentação dos resultados |
| C6 | **Empates em zero dias.** Com resolução de dia, 10 dos 14 distribuidores corrigiram no próprio dia 21/10 | RQ3 | Registrar também a data da **última** correção (cobertura completa), que varia mais: até 21 dias no Red Hat e 23 no Rocky | ✅ mitigada |
| C7 | **Valores extremos mantidos.** No p95 do agregado `geral`, 9 das 96 execuções estão fora de 1,5×IQR do próprio tratamento (ex.: uma execução do T1 com 366 ms, contra mediana de 744 ms) | RQ1, RQ2 | Valores sinalizados na reprodução e **mantidos** (não há motivo técnico para descartá-los); testes baseados em postos (ART) são pouco sensíveis a eles | ✅ mitigada / ⚠️ aumentam a variância e contribuem para C1 |

## 2. Validade interna

*A diferença observada é mesmo causada pelo tratamento?*

| # | Ameaça | RQ | Mitigação | Situação |
|---|---|---|---|---|
| I1 | **Ordem dos tratamentos.** Aquecimento da máquina ou tarefas em segundo plano favorecendo quem roda por último | RQ1, RQ2 | 96 execuções em ordem aleatória com semente fixa (42) | ✅ mitigada |
| I2 | **Estado residual entre execuções.** Sessões, OPcache e banco de uma repetição afetando a seguinte | RQ1, RQ2 | Contêineres e volumes recriados a cada execução (`down -v`), banco recriado com 50 posts determinísticos, 30 s de aquecimento descartados, configuração efetiva conferida antes da carga | ✅ mitigada |
| I3 | **Disputa de CPU entre a carga e o servidor.** Os contêineres usam **cotas** de CPU (`cpus`), e não **núcleos fixos** (`cpuset`). A coleta final rodou num notebook de **4 núcleos físicos** (8 lógicos), onde as cotas somadas dos contêineres e do k6 passam do número de núcleos físicos | RQ1, RQ2 | Cotas iguais em todos os tratamentos e ordem aleatória: a disputa afeta todos os tratamentos da mesma forma, mas aumenta o ruído (ver C1) | ⚠️ residual |
| I4 | **Ruído da máquina.** Windows + Docker Desktop + WSL2, antivírus, indexação e modo de energia | RQ1, RQ2 | Ambiente registrado em `dados/brutos/ambiente_maquina.json`; imagens fixadas por versão; 0% de erro HTTP e nenhuma falha nas 96 execuções (`validar_dados.py`) | ✅ mitigada / ⚠️ residual |
| I5 | **Diferenças entre as imagens além da correção.** `php:8.4.26-fpm` e `php:8.4.27-fpm` podem diferir em outras correções | RQ1 | A diferença medida é atribuída à **release** 8.4.27 como um todo (ver K1) | ⚠️ residual |
| I6 | **Exclusões na RQ3.** Alpine (corrigido, mas sem data) e Docker Hub (sem data de primeira publicação) ficam fora | RQ3 | Google Cloud e Plesk verificados nas fontes oficiais e incluídos; exclusões listadas em `dados/rq3_correcoes.csv` | ✅ mitigada / ⚠️ residual |
| I7 | **Piloto em outra máquina.** O piloto rodou num i5-1235U (10 núcleos físicos) e a coleta final num i5-11300H (4 núcleos físicos). A variabilidade usada para escolher k veio de uma máquina diferente da final | RQ1, RQ2 | O piloto serviu só para estimar k; nenhum resultado do piloto entra nas conclusões | ⚠️ residual (causa provável de C1) |

## 3. Validade de construto

*As métricas medem mesmo o que queremos medir?*

| # | Ameaça | RQ | Mitigação | Situação |
|---|---|---|---|---|
| K1 | **"Custo da correção" = custo da release.** A 8.4.27 traz a correção do PHP2Shell e outras mudanças | RQ1 | Conclusão formulada como "atualizar de 8.4.26 para 8.4.27", que é a decisão real de quem opera o PHP | ✅ mitigada |
| K2 | **Carga sintética.** O k6 com 10 usuários virtuais e 3 endpoints não representa o tráfego de um site real (cache de página, mídia, plugins) | RQ1, RQ2 | WordPress real (6.9.4) com conteúdo determinístico e três tipos de rota; a carga exercita de fato o recurso afetado pela mitigação (campo `PHP_SESSION_UPLOAD_PROGRESS` no upload) | ✅ mitigada / ⚠️ residual |
| K3 | **Lei de Goodhart.** Olhar só a média ou a vazão esconderia uma piora no pior caso | RQ1, RQ2 | p50, p95, p99, memória e taxa de erro medidos, não só a média | ✅ mitigada |
| K4 | **Margem de equivalência arbitrária.** ±5% é uma escolha do grupo | RQ1, RQ2 | Margem fixada **antes** da coleta (proposta, S01) e não alterada depois dos resultados; os intervalos de confiança são reportados, para o leitor aplicar a própria margem | ✅ mitigada / ⚠️ residual |
| K5 | **Cada fonte tem um significado de "data".** Ubuntu: aviso USN. Red Hat e Rocky: release do RHSA/RLSA. OSV (AlmaLinux, SUSE): `published` do aviso. Fedora: `date_stable`. Páginas manuais: data do boletim | RQ3 | Sempre a data do **aviso do próprio distribuidor** (nunca a data da CVE); campo de cada fonte documentado em `rq3_fontes.csv` | ✅ mitigada |
| K6 | **Divulgação coordenada.** Distribuições recebem aviso antecipado (embargo) do projeto PHP | RQ3 | O dia 0 é interpretado como **participação na divulgação coordenada**, não como velocidade de reação (ver `docs/impacto.md`) | ✅ mitigada |
| K7 | **"Primeira correção" ≠ "todos protegidos".** Red Hat: 21/10 a 11/11; AlmaLinux: até 11/11; Rocky: até 13/11. Amazon Linux: 2 produtos com "No Fix Planned"; Azure Windows: fim de vida | RQ3 | Evento principal = 1ª correção, mais as colunas de última correção e de produtos pendentes | ✅ mitigada |
| K8 | **Ausência de evidência ≠ ausência de correção.** O Azure está censurado porque não há data publicada de conclusão | RQ3 | Situação registrada como `sem_correcao_publicada`, com link e data de acesso | ✅ mitigada |
| K9 | **Data aproximada da AWS.** O boletim não informa quando o Elastic Beanstalk foi corrigido; usamos 30/10 (9 dias) como limite superior. **Análise de sensibilidade:** com a AWS no dia 0, a mediana da nuvem cai de 9 para 1 dia e o log-rank multigrupo passa de p = 0,0097 para p = 0,10 | RQ3 | Coluna `precisao_data = limite_superior` e análise de sensibilidade; a diferença entre Linux e nuvem é apresentada como **dependente dessa data** | ✅ mitigada / ⚠️ a conclusão Linux × nuvem não é robusta |
| K10 | **Fuso horário.** Datas automáticas em UTC; um aviso do Rocky às 00:08 UTC de 22/10 conta como 1 dia; notas do Google no fuso do Pacífico (EUA) | RQ3 | UTC nas fontes automáticas e fuso das manuais registrado | ✅ mitigada / ⚠️ residual |
| K11 | **Fontes que se corrigem ou se contradizem.** Nota do App Engine de 21/10 marcada pelo Google como incorreta; fórum do Plesk contradizendo o changelog oficial | RQ3 | Só fontes **oficiais** do distribuidor; quando a fonte se corrige, vale a versão corrigida | ✅ mitigada |

## 4. Validade externa

*Os resultados valem fora do nosso cenário?*

| # | Ameaça | RQ | Mitigação | Situação |
|---|---|---|---|---|
| E1 | **Uma máquina, um sistema.** A coleta final rodou no notebook do João (i5-11300H, 4 núcleos físicos, 7,79 GB de RAM, Windows 11 + Docker Desktop), com carga e servidor no mesmo equipamento | RQ1, RQ2 | Ambiente completo registrado; resultados lidos como diferença **relativa** (%) entre tratamentos, nunca como valor absoluto de produção | ⚠️ residual |
| E2 | **Um ramo e uma aplicação.** Só PHP 8.4 e WordPress. Outros ramos (8.2, 8.3, 8.5) e aplicações (Laravel, Drupal) podem reagir diferente | RQ1, RQ2 | A repetição na linha 8.3, prevista como opcional, não foi feita | ⚠️ residual |
| E3 | **Amostra de distribuidores por conveniência.** 16 distribuidores escolhidos por serem conhecidos e terem fontes públicas | RQ3 | Conclusões restritas às "principais distribuições e plataformas", não a todo o ecossistema | ⚠️ residual |
| E4 | **Disponível ≠ instalado.** A RQ3 mede quando a correção ficou **disponível**, não quando os servidores foram atualizados | RQ3 | Explícito em `docs/impacto.md`, na seção do que não é possível afirmar | ✅ mitigada / ⚠️ residual |
| E5 | **Estimativa de sites expostos.** O W3Techs só enxerga a versão do PHP em sites que a revelam; ~44,6% de sites PHP em ramos sem correção oficial é uma estimativa | Impacto | Citada como estimativa, com fonte e data de acesso; backports (cPanel, Plesk, Red Hat) citados como contraponto | ✅ mitigada |
