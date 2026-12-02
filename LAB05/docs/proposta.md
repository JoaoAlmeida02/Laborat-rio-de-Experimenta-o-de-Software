# LAB05 — Proposta (Sprint 1)

**Título:** Corrigir o PHP2Shell custa desempenho? E quanto tempo a correção levou para chegar a quem usa?

**Grupo:** Lucas Ferreira (A — Planejamento e Método) · Vitor Veiga (B — Instrumentação e Operação) · João Almeida (C — Análise e Impacto)

**Versão:** 1ª versão (S01), com as 7 categorias revisadas na S03 (seção 7) e o método executado ao final.

---

## 1. Software estudado e contexto

O objeto de estudo é o **PHP**, o interpretador que executa a maior parte das aplicações web do mundo, em **operação** — não o seu repositório.

Em 21/10/2026, o projeto PHP publicou correções para duas vulnerabilidades críticas de execução remota de código sem autenticação, apelidadas de **PHP2Shell**:

- **CVE-2026-109618:** corrupção de memória durante o tratamento de falta de memória.
- **CVE-2026-109619:** estado de uma requisição sobrevive após ser liberado e pode ser reaproveitado por outra requisição no mesmo processo.

As duas têm nota CVSS v4.0 de 9.2 e entraram, em 26/10/2026, na lista da CISA de vulnerabilidades exploradas ativamente. Em 23/10/2026 foi divulgada uma terceira falha, a **CVE-2026-115560**, cuja mitigação recomendada até a próxima correção é `session.upload_progress.enabled=0`.

## 2. Evidências dos três critérios

Data de acesso de todas as fontes: **17/11/2026**. Os números do php.net, do endoflife.date e do Docker Hub são coletados por [`scripts/evidencias_php.py`](../scripts/evidencias_php.py) e ficam em [`dados/evidencias_php.csv`](../dados/evidencias_php.csv) e [`dados/evidencias_docker.csv`](../dados/evidencias_docker.csv). Os números do W3Techs foram registrados manualmente, porque os termos do site não permitem extração automatizada.

| Critério | Evidência | Fonte |
|---|---|---|
| **Real** | Linguagem e interpretador oficiais, com site, documentação e downloads mantidos pelo projeto PHP | [php.net](https://www.php.net/) |
| **Em operação** | Quatro ramos mantidos (8.2, 8.3, 8.4 e 8.5); último release em 21/10/2026 (8.5.12, 8.4.27, 8.3.36 e 8.2.35) | [API de releases do php.net](https://www.php.net/releases/active.php) |
| **Em operação** | 8.4 e 8.5 em suporte ativo; 8.2 e 8.3 só com correções de segurança (8.2 até 31/12/2026) | [endoflife.date](https://endoflife.date/php) |
| **Em operação** | AWS e Google Cloud publicaram boletins próprios sobre o PHP2Shell para seus runtimes PHP | [AWS](https://aws.amazon.com/security/security-bulletins/2026-143-aws/) · [Google Cloud](https://cloud.google.com/blog/products/identity-security/responding-to-core-php-vulnerabilities-cve-2026-109618-cve-2026-109619) |
| **Alto impacto** | O PHP é usado por **68,1%** dos sites cuja linguagem de servidor é conhecida | [W3Techs — PHP](https://w3techs.com/technologies/details/pl-php) |
| **Alto impacto** | O WordPress (escrito em PHP) roda em **38,5% de todos os sites** | [W3Techs — WordPress](https://w3techs.com/technologies/details/cm-wordpress) |
| **Alto impacto** | Imagens oficiais no Docker Hub: `php` com **1,40 bilhão** de downloads e `wordpress` com **1,51 bilhão** | [Docker Hub](https://hub.docker.com/_/php) |
| **Alto impacto** | Mais de **22,6 milhões** de instâncias expostas potencialmente vulneráveis ao PHP2Shell | [Palo Alto Unit 42](https://unit42.paloaltonetworks.com/cve-2026-109618-cve-2026-109619/) |

**Dado que reforça a relevância da RQ3:** segundo o W3Techs, **32,2%** dos sites com PHP ainda usam a versão 7 ou anterior, e mais **12,4%** usam 8.0 ou 8.1. São cerca de **44,6%** dos sites PHP em ramos que **não receberam correção oficial** da CVE-2026-109618. O W3Techs só enxerga sites que expõem a versão, então esse número é uma estimativa (ver ameaças, seção 11).

## 3. Perguntas de pesquisa

| Pergunta | Caminho | Tipo de estudo |
|---|---|---|
| **RQ1:** A correção do PHP2Shell (8.4.26 → 8.4.27) altera o desempenho de uma aplicação PHP real (WordPress)? | Rodar o software no ambiente do grupo | Experimento controlado |
| **RQ2:** A mitigação temporária `session.upload_progress.enabled=0` altera o desempenho? | Rodar o software no ambiente do grupo | Experimento controlado (2º fator) |
| **RQ3:** Quanto tempo distribuições Linux, provedores de nuvem e painéis de hospedagem levaram para publicar a correção? | Analisar dados de operação | Observacional (análise de sobrevivência) |

**Por que combinar caminhos:** o experimento (RQ1/RQ2) responde se corrigir tem custo; os dados de operação (RQ3) respondem quanto tempo a correção levou para ficar disponível a quem usa. Juntos, contam a história completa da correção, do lançamento pelo php.net até o servidor do usuário.

## 4. GQM

### Objetivo G1 (experimento)

> **Analisar** o interpretador PHP 8.4 (versão vulnerável 8.4.26 e corrigida 8.4.27)
> **com o propósito de** avaliar
> **com respeito ao** desempenho (vazão, latência e memória)
> **do ponto de vista de** quem opera aplicações PHP em produção (empresas de hospedagem e equipes de infraestrutura)
> **no contexto de** uma aplicação WordPress executada em contêineres Docker, com carga gerada localmente.

### Objetivo G2 (dados de operação)

> **Analisar** a publicação da correção do PHP2Shell por distribuidores do PHP
> **com o propósito de** caracterizar
> **com respeito ao** tempo até a correção ficar disponível
> **do ponto de vista de** quem usa PHP por meio de distribuições Linux, nuvens e painéis de hospedagem
> **no contexto dos** boletins e bases públicas de segurança, a partir de 21/10/2026.

### Perguntas e métricas

| Pergunta | Métrica | Entidade · atributo | Medida | Escala |
|---|---|---|---|---|
| Q1 (G1): A versão corrigida atende menos requisições? | Requisições por segundo | Produto · externo | Direta | Razão |
| Q2 (G1): A versão corrigida responde mais devagar, inclusive no pior caso? | Latência p50, p95 e p99 (ms) | Produto · externo | Direta | Razão |
| Q3 (G1): A versão corrigida consome mais memória? | Pico de memória do PHP-FPM (MB) | Recurso · externo | Direta | Razão |
| Q4 (G1): A mitigação altera as métricas acima? | Q1–Q3 com e sem mitigação | Produto · externo | Direta | Razão |
| Q5 (G1): A correção quebra a aplicação? | Taxa de erro HTTP (%) | Produto · externo | Derivada | Razão (proporção) |
| Q6 (G2): Quanto tempo cada distribuidor levou para publicar a correção? | Dias entre 21/10/2026 e a publicação | Processo · externo | Derivada | Razão |
| Q7 (G2): Distribuidores comerciais corrigem mais rápido que os comunitários? | Tempo até a correção por grupo | Processo · externo | Derivada | Razão (tempo) × nominal (grupo) |
| Q8 (G2): Que fração dos distribuidores ainda não corrigiu? | Proporção de censurados | Processo · externo | Derivada | Razão (proporção) |

## 5. Hipóteses

**RQ1 — efeito da correção (teste de equivalência, TOST, margem de ±5%):**
- H0: a diferença de desempenho entre 8.4.26 e 8.4.27 é de **5% ou mais** (as versões não são equivalentes).
- H1: a diferença é **menor que 5%** (as versões são equivalentes na prática).

Também é feito o teste de diferença tradicional (ANOVA fatorial 2×2):
- H0: a versão do PHP não altera a média do log da latência.
- H1: a versão do PHP altera a média do log da latência.

**RQ2 — efeito da mitigação:** mesmas hipóteses da RQ1, trocando a versão pela mitigação. Também é testada a **interação** versão × mitigação (H0: o efeito da mitigação é o mesmo nas duas versões).

**RQ3 — tempo até a correção:**
- H0: as curvas de tempo até a correção são iguais entre os grupos (comunitário, comercial, nuvem, hospedagem).
- H1: ao menos um grupo tem curva diferente.

## 6. Variáveis e desenho do experimento (RQ1 e RQ2)

| Elemento | Definição |
|---|---|
| **Variáveis independentes (fatores)** | Versão do PHP (8.4.26 × 8.4.27); mitigação (`session.upload_progress.enabled` 1 × 0) |
| **Variáveis dependentes** | Requisições/s; latência p50, p95 e p99; pico de memória do PHP-FPM; taxa de erro |
| **Variáveis controladas** | Máquina, versões do Nginx, do MariaDB, do WordPress e do k6; configuração do PHP-FPM e do OPcache; conteúdo do banco; núcleos de CPU separados para carga e servidor |
| **Objetos** | Três endpoints do WordPress: página inicial, API REST e um endpoint com sessão e upload |
| **Design** | Fatorial 2×2 completo, k repetições por tratamento, ordem aleatória com semente fixa |
| **Operação** | Em cada repetição: reiniciar os contêineres, aquecer por 30 s, medir por 60 s |
| **Instrumentação** | Docker Compose; k6 para carga e latência; `docker stats` para memória |

O valor de **k** sai da análise de poder feita com os dados do piloto (S01, João), como no LAB04.

## 7. As 7 categorias da pesquisa (versão revisada na S03)

O estudo combina dois caminhos do enunciado: **rodar o software no ambiente do grupo** (RQ1 e RQ2) e **analisar dados de operação** (RQ3). Por isso, várias categorias têm uma classificação para cada parte. A coluna "O que mudou" registra o que a execução real alterou em relação à 1ª versão (S01).

| Categoria | Classificação | Justificativa | O que mudou desde a S01 |
|---|---|---|---|
| **Natureza** | Aplicada | O estudo responde a uma decisão prática de quem opera PHP: atualizar para a versão corrigida, ou ligar a mitigação, tem custo de desempenho? E em quanto tempo a correção fica disponível? | Nada. Os resultados foram traduzidos em recomendação (ver `docs/impacto.md`) |
| **Objetivos** | Explicativa (RQ1/RQ2); descritiva com comparação exploratória (RQ3) | RQ1/RQ2 investigam se a correção e a mitigação **causam** mudança de desempenho. RQ3 descreve o tempo até a correção e compara grupos de distribuidores sem intenção causal | A RQ3 ganhou a comparação entre grupos (log-rank), mas com 14 distribuidores ela é **exploratória**, não confirmatória |
| **Abordagem** | Quantitativa | Todas as variáveis são numéricas (requisições/s, ms, MB, dias) ou categóricas de agrupamento, analisadas com estatística descritiva e inferencial | Parte dos dados da RQ3 (9 fontes) foi **lida em documentos** (boletins e changelogs) e registrada à mão, com link e data de acesso. A leitura é qualitativa, mas o dado final é uma data, então a abordagem segue quantitativa |
| **Procedimentos** | Experimental (RQ1/RQ2); documental *ex post facto* (RQ3) | RQ1/RQ2: experimento fatorial 2×2 completo, com os dois fatores manipulados pelo grupo, 24 repetições por tratamento e ordem aleatória. RQ3: registros públicos que já existiam antes do estudo (avisos de segurança de 16 distribuidores), coletados por API e à mão | O número de repetições foi definido pela análise de poder (k = 24, 96 execuções) |
| **Tempo** | Transversal (RQ1/RQ2); longitudinal retrospectivo (RQ3) | O experimento mediu os quatro tratamentos numa única janela de coleta de cerca de 3h45 (02/12/2026, 01:37 a 05:22 UTC). A RQ3 acompanha cada distribuidor de 21/10/2026 até a data de corte (24/11/2026), com censura à direita de quem não corrigiu | A data de corte foi fixada (24/11/2026) para que a análise seja reproduzível |
| **Controle** | Alto, em laboratório (RQ1/RQ2); nenhum (RQ3) | RQ1/RQ2: versão e mitigação manipuladas, imagens fixadas por versão, contêineres e banco recriados a cada execução, ordem aleatória com semente fixa. RQ3: o grupo só observa o que os distribuidores já publicaram | O controle não foi total: carga (k6) e servidor rodaram no mesmo notebook de 4 núcleos, com cotas de CPU e não núcleos fixos (ameaças I3 e E1); o piloto rodou em outra máquina (I7) |
| **Nível de evidência** | Experimento controlado randomizado em laboratório (RQ1/RQ2); estudo observacional descritivo com amostra pequena (RQ3) | RQ1/RQ2 têm o nível mais alto entre os tipos de estudo usados, porque a randomização permite inferência causal no ambiente testado. RQ3 só permite associação (grupo × tempo), sem causalidade, e com baixo poder | Na prática, a evidência da RQ1/RQ2 é forte para afirmar que **nenhum efeito foi detectado** e que a memória é equivalente, mas **insuficiente para afirmar equivalência** de latência e vazão dentro de ±5% (variabilidade maior que a do piloto, ameaça C1). Na RQ3, a diferença Linux × nuvem depende de uma data aproximada (ameaça K9) |

## 8. Plano de coleta

**Experimento (responsável: Vitor):**
1. Subir o ambiente com Docker Compose e conferir os 4 tratamentos.
2. Registrar o ambiente da máquina (CPU, RAM, sistema, versão do Docker).
3. **Piloto:** 2 repetições por tratamento, para medir duração e variabilidade.
4. **Coleta completa (S02):** k repetições por tratamento, em ordem aleatória, com retomada em caso de interrupção.

**Dados de operação (responsável: Lucas):**
1. Distribuidores e fontes listados em [`dados/rq3_fontes.csv`](../dados/rq3_fontes.csv): 16 distribuidores em 5 grupos, mais 3 fontes de referência (php.net, NVD e OSV).
2. Na S01, o João testa quais APIs trazem a data da correção.
3. Na S02, o script `scripts/coleta_correcoes.py` coleta as datas das fontes com API, e as demais são preenchidas à mão, com link e data de acesso.
4. Distribuidor sem correção na data da coleta entra como **censurado**.

## 9. Plano de análise

| RQ | Análise |
|---|---|
| RQ1/RQ2 | Descritiva (mediana e IQR por tratamento); ANOVA fatorial 2×2 sobre o log da latência (ART-ANOVA se os pressupostos falharem); TOST com margem de ±5%; tamanho do efeito (η² parcial) |
| RQ3 | Curva de Kaplan-Meier; tempo mediano até a correção; teste log-rank entre grupos |

Como a RQ3 terá poucos distribuidores (cerca de 16), a análise de poder do LAB04 será usada para deixar claro quanto o teste log-rank consegue detectar com essa amostra.

## 10. Armadilhas de medição

- **Lei de Goodhart:** se o grupo olhasse só a latência média, uma correção poderia "passar" mesmo piorando o pior caso. Por isso medimos p95 e p99.
- **Falácia de McNamara:** medir só desempenho ignora o que não é medido — a segurança. Uma versão mais rápida e vulnerável não é "melhor"; o estudo mede o custo, não decide sozinho.
- **Escalas:** latência e vazão são de razão, então médias, razões e percentuais são válidos; o grupo de distribuidor é nominal, então só entra como fator de comparação.

## 11. Ameaças à validade (primeira lista)

A lista completa, com mitigações, será feita na S02 em `docs/ameacas_validade.md`.

| Tipo | Ameaça inicial |
|---|---|
| **Conclusão** | Variabilidade entre execuções; poucos distribuidores na RQ3 |
| **Interna** | Ruído da máquina (outros processos, temperatura da CPU); ordem dos tratamentos |
| **Construto** | Carga sintética do k6 pode não representar o tráfego real; a data de publicação no boletim pode não ser a data em que o pacote ficou disponível |
| **Externa** | Uma máquina, uma aplicação (WordPress) e um ramo (8.4); W3Techs só enxerga sites que expõem a versão do PHP |

## 12. Ética

- Nenhum exploit é executado, nem localmente: o estudo mede o **custo da correção**, não explora a falha.
- Teste de carga **somente** nos contêineres do grupo.
- Coletas externas com no máximo 1 requisição por segundo, User-Agent genérico, respeitando termos de uso e robots.txt. O W3Techs não é coletado por script.
- Nenhum dado pessoal é coletado.

## 13. Reaproveitamento dos laboratórios anteriores

| Laboratório | O que é reaproveitado |
|---|---|
| LAB01 | Coleta automatizada via API (evidências e RQ3) e Kanban no GitHub Projects |
| LAB03 | Lead time e recuperação (DORA) aplicados ao tempo até a correção; tratamento de dados censurados |
| LAB04 | Análise de poder por simulação para definir k; escolha do teste; dashboard em Streamlit |

## 14. Coleta piloto

*A preencher pelo Vitor depois do piloto:* data, máquina, duração de cada execução e principais observações.

---

## Método e ambiente executados (Sprint 3)

### RQ1 e RQ2

O experimento controlado usou um desenho fatorial completo 2×2. Os fatores foram a versão do PHP (8.4.26 ou 8.4.27) e a mitigação (desligada ou ligada, com `session.upload_progress.enabled` em `1` ou `0`, respectivamente). T1 e T2 usaram PHP 8.4.26, e T3 e T4 usaram PHP 8.4.27. A mitigação estava ligada em T2 e T4. Conferiu-se a configuração efetiva antes da carga.

A unidade experimental foi a execução completa de um tratamento. Cada tratamento teve k repetições em ordem embaralhada com semente 42. Antes de cada execução, os contêineres e os volumes do experimento foram recriados. O k6 usou 10 usuários virtuais, com 30 s de aquecimento e 60 s de medição. As métricas do k6 foram consolidadas somente na fase de medição. A carga percorreu a página inicial do WordPress, a API REST de posts (`/wp-json/wp/v2/posts`) e o endpoint de sessão e upload benigno (`/?lab05_upload=1`). Em cada execução, registraram-se vazão em req/s, latências p50, p95 e p99 em ms e proporção de erros, por endpoint e no agregado. A memória média e de pico do PHP-FPM foi amostrada via `docker stats` e registrada por execução.

A análise descritiva resume a distribuição por tratamento e endpoint. A ANOVA fatorial 2×2 estima os efeitos de versão, mitigação e interação. Quando os pressupostos falham, usa-se ART-ANOVA. Reporta-se η² parcial, interpretado na escala dos postos no caso de ART. O TOST avalia equivalência prática na escala original com margem de ±5% da mediana de referência. A correção de Holm é aplicada às famílias de testes. Valores extremos são sinalizados pelo critério de 1,5×IQR na reprodução e mantidos na análise.

### RQ3

A análise observacional mede o tempo até a primeira publicação de uma correção nos canais dos distribuidores. A origem temporal é 21/10/2026 e os registros sem evento observado até a data de corte são censurados à direita. Kaplan–Meier estima a probabilidade de permanecer sem a primeira correção. O log-rank compara as curvas, com ajuste de Holm nas comparações par a par. A análise principal compara distribuições Linux, nuvem e hospedagem. A análise exploratória compara as distribuições Linux comerciais e comunitárias.

### Ética e ambiente

A carga foi enviada exclusivamente aos contêineres locais do grupo. O endpoint recebeu apenas um arquivo benigno de 10 KiB, descartado após a contagem dos bytes. Nenhum exploit foi escrito ou executado. A RQ3 usou registros públicos.

O ambiente do piloto foi registrado em [ambiente_maquina.json](../dados/piloto/ambiente_maquina.json).

| Componente | Registro do piloto |
| --- | --- |
| CPU | Intel Core i5-1235U de 12ª geração, 10 núcleos físicos e 12 lógicos |
| RAM | 7,71 GB |
| Sistema operacional | Windows 11 AMD64, versão 10.0.26200 |
| Ferramentas | Docker 28.1.1 (build 4eba377), Docker Compose v2.35.1-desktop.1, Python 3.12.3 e k6 v2.4.0 executado localmente |
| Imagens | `php:8.4.26-fpm`, `php:8.4.27-fpm`, `nginx:1.27.5-alpine`, `mariadb:11.4.13` e `wordpress:6.9.4-fpm`. `grafana/k6:1.0.0` era a alternativa em contêiner |
| Ambiente da coleta definitiva | Intel Core i5-11300H de 11ª geração (4 núcleos físicos, 8 lógicos), 7,79 GB de RAM, Windows 11 AMD64 10.0.26200, Docker 29.10.1, Docker Compose v5.8.1, Python 3.13.5 e k6 1.0.0 em contêiner (`grafana/k6:1.0.0`). Mesmas imagens fixadas do piloto. Nginx exposto na porta 8081, porque a 8080 estava ocupada por outro serviço da máquina ([ambiente_maquina.json](../dados/brutos/ambiente_maquina.json)) |

### Resultados e limitações

**Coleta definitiva e k.** O `scripts/poder.py`, alimentado pela variabilidade do piloto (endpoint agregado `geral`), indicou k mínimo de 14 para vazão, 13 para p50 e 24 para p95 com poder de 80% e margem de ±5%. Para o p99 nenhum k até 40 atingiu 80% (77,7% em k=40). Adotou-se **k = 24 repetições por tratamento** (96 execuções, ordem embaralhada com semente 42), que cobre vazão, p50 e p95. O p99 fica com poder de cerca de 42% para equivalência em ±5%, então suas conclusões de equivalência devem ser lidas com cautela. A coleta completou 96 execuções sem falhas, o `scripts/validar_dados.py` não apontou problemas (384 linhas) e a taxa de erro HTTP foi 0% em todas as execuções.

**RQ1 e RQ2 (agregado `geral`).** Nenhum efeito de desempenho foi detectado na ANOVA após Holm para vazão, p50, p95, p99 e memória média. A exceção é o pico de memória do PHP-FPM, em que a versão teve efeito (η² parcial = 0,12; p ajustado = 0,040), com diferença de cerca de +1,5 MB (8.4.27 maior que 8.4.26). A diferença é equivalente na prática pelo TOST, assim como a memória média. O TOST confirmou equivalência de ±5% para memória média e de pico, e para a versão em p50. Para vazão, p95 e p99, o TOST ficou inconclusivo: não há evidência de diferença, mas o intervalo de confiança ultrapassa a margem de ±5%. Para a mitigação, houve equivalência em p99 e em memória, e as demais métricas ficaram inconclusivas. Medianas do p95 por tratamento: T1 744 ms, T2 742 ms, T3 748 ms e T4 750 ms. Ausência de efeito detectado não equivale a efeito nulo. [Resumo RQ1/RQ2](../resultados/rq1_rq2_resumo.md)

**RQ3.** A mediana do tempo até a primeira correção foi de zero dia em distribuições Linux (9 de 9 corrigiram) e em hospedagem (2 de 2), e de nove dias em nuvem (IC de 95% de 1 dia a limite superior não estimável; 2 de 3 corrigiram, 1 censurado). O log-rank multigrupo foi significativo (p = 0,0097) e Linux × Nuvem permaneceu significativo após Holm (p ajustado = 0,015). Hospedagem × Nuvem (p ajustado = 0,091) e Linux comercial × comunitário (p ajustado = 0,37) não foram. Com 14 distribuidores e poucos eventos por grupo, o poder é baixo e as conclusões são exploratórias. Os boletins indicam quando a primeira correção ficou disponível. O estudo não mede quando ela foi instalada nem a exposição efetiva dos servidores. [Resumo RQ3](../resultados/rq3_resumo.md)

**Limitações.** As medições de desempenho representam uma máquina (notebook com 4 núcleos físicos e 7,79 GB de RAM, carga e servidor no mesmo equipamento), uma instalação WordPress, o ramo 8.4 e o perfil de carga do k6 (10 usuários virtuais). A validade externa é limitada para outras aplicações PHP, configurações, equipamentos e cargas de produção. O piloto foi coletado em outra máquina (i5-1235U) e serviu apenas para estimar a variabilidade. Houve variação entre execuções, em especial no p99, o que limita a capacidade de confirmar equivalência de ±5% nessa métrica.
