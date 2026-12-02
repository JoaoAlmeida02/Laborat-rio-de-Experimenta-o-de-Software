# LAB05 — Impacto: o que o resultado significa para quem usa PHP

Os números deste documento saem de [`resultados/impacto.csv`](../resultados/impacto.csv), gerado por [`scripts/impacto.py`](../scripts/impacto.py), e das tabelas [`rq1_rq2_tost.csv`](../resultados/rq1_rq2_tost.csv), [`rq1_rq2_anova.csv`](../resultados/rq1_rq2_anova.csv) e [`rq3_resumo.md`](../resultados/rq3_resumo.md). Os percentuais de desempenho são do agregado `geral` (os três endpoints juntos), com k = 24 repetições por tratamento.

## Em três frases (para quem decide)

1. **Atualizar não mostrou custo mensurável:** nenhum efeito de desempenho foi detectado, a aplicação não quebrou (0% de erro) e a memória subiu só ~1,5%. Mas o experimento **não conseguiu provar** que o custo é menor que 5% na latência e na vazão: no pior cenário plausível, o p95 sobe até ~6% e a vazão cai até ~7%.
2. **A correção chegou rápido a quem distribui PHP:** 10 de 14 distribuidores a publicaram no mesmo dia do anúncio (21/10/2026), e 12 de 14 em até uma semana.
3. **O risco maior está em quem não recebe correção:** cerca de 44,6% dos sites PHP rodam ramos sem correção oficial do php.net, e a falha está sendo explorada ativamente (CISA, 26/10/2026). Diante disso, um custo de até alguns pontos percentuais de desempenho não justifica adiar a atualização.

---

## 1. Quem está exposto

| Indicador | Valor | Fonte |
|---|---|---|
| Sites (com linguagem de servidor conhecida) que usam PHP | 68,1% | W3Techs, acesso em 17/11/2026 |
| Sites PHP em ramos **sem correção oficial** do php.net (PHP 7, 5, 4, 8.0 e 8.1) | **~44,6%** | W3Techs + `dados/evidencias_php.csv` |
| O mesmo, em relação a todos os sites com linguagem conhecida | ~30,4% | 68,1% × 44,6% |
| Instâncias expostas potencialmente vulneráveis | **mais de 22,6 milhões** | Palo Alto Unit 42, acesso em 28/11/2026 |
| Sites que usam WordPress (a aplicação do experimento) | 38,5% de todos os sites | W3Techs, acesso em 17/11/2026 |
| Downloads das imagens oficiais no Docker Hub | `php`: 1,41 bilhão · `wordpress`: 1,51 bilhão | Docker Hub, coleta de 17/11/2026 |

"Sem correção oficial" não quer dizer "sem correção disponível": cPanel, Plesk e Red Hat publicaram **backports** da correção para ramos em fim de vida (7.4, 8.0 e 8.1). Quem usa esses ramos depende de um distribuidor que faça o backport.

## 2. Quanto custa atualizar (RQ1: 8.4.26 → 8.4.27)

Comparação direta entre a versão vulnerável e a corrigida, ambas sem mitigação (T1 × T3):

| Métrica | Melhor estimativa | Intervalo de 90% | Conclusão (TOST, margem ±5%) |
|---|---|---|---|
| Latência p95 | +2,2% (+16,5 ms) | −1,8% a +6,2% | Inconclusivo |
| Vazão (requisições/s) | −2,1% | −7,4% a +3,2% | Inconclusivo |
| Memória média do PHP-FPM | +0,6% (+0,8 MB) | +0,3% a +0,9% | **Equivalente** |
| Pico de memória do PHP-FPM | +1,5% (+2,1 MB) | +0,7% a +2,3% | **Equivalente** |
| Taxa de erro HTTP | 0% em todas as 96 execuções | — | A atualização não quebrou a aplicação |

**Como ler:**
- **Nenhuma diferença de desempenho foi detectada** na ANOVA (após Holm) para vazão e latências. A única diferença detectada foi no pico de memória (+1,5 MB; η² parcial = 0,12), e ela é pequena o bastante para ser equivalente na prática.
- **"Inconclusivo" não é "sem custo":** o intervalo de confiança da latência e da vazão passa da margem de ±5%. A variabilidade entre execuções foi maior do que o piloto indicou (ver ameaça C1).
- **Tradução para capacidade:**
  - na melhor estimativa, a queda de 2,1% na vazão pede cerca de **2% a mais de capacidade** para atender a mesma carga;
  - no pior cenário plausível (−7,4%), cerca de **8% a mais**.

**Recomendação:** atualizar. O custo mais provável é pequeno, o pior cenário plausível é de poucos pontos percentuais, e o risco de não atualizar é uma execução remota de código sem autenticação, já explorada ativamente. Medir só desempenho e decidir por ele seria cair na **Falácia de McNamara**: o que não foi medido no experimento (a segurança) é justamente o que está em jogo.

## 3. Quanto custa a mitigação temporária (RQ2: `session.upload_progress.enabled=0`)

Para quem **não pode atualizar já** (ramos sem correção, plataformas que ainda não publicaram a correção), a mitigação temporária recomendada é desligar o `session.upload_progress`. Comparação na versão vulnerável, sem e com mitigação (T1 × T2):

| Métrica | Melhor estimativa | Intervalo de 90% | Conclusão |
|---|---|---|---|
| Latência p95 | +2,2% | −1,8% a +6,2% | Inconclusivo |
| Vazão | −2,7% | −8,0% a +2,5% | Inconclusivo |
| Memória média e pico | ≤ +0,6% | dentro de ±2% | **Equivalente** |
| Latência p99 (efeito principal da mitigação) | +0,7% | −1,3% a +2,7% | **Equivalente** |

**Como ler:** assim como na correção, nenhum efeito foi detectado e a memória é equivalente. O custo provável é pequeno, mas não dá para garantir que fique abaixo de 5% na latência e na vazão. A mitigação **não substitui** a atualização: ela é uma ponte até a correção chegar.

## 4. Quanto tempo a correção levou para chegar a quem usa (RQ3)

| Indicador | Valor |
|---|---|
| Distribuidores que publicaram a correção no dia do anúncio (21/10) | **10 de 14 (71%)** |
| Distribuidores que corrigiram em até 7 dias | 12 de 14 (86%) |
| Mediana até a 1ª correção: distribuições Linux (9) e hospedagem (2) | 0 dia |
| Mediana até a 1ª correção: nuvem (3) | 9 dias (IC 95%: de 1 dia a não estimável) |
| Maior tempo até a 1ª correção | 9 dias (AWS, limite superior: a data exata não foi publicada) |
| Maior tempo até cobrir **todos** os produtos | 23 dias (Rocky Linux); 21 dias (Red Hat) |
| Sem correção publicada na data de corte (24/11/2026) | Azure App Service |
| Produtos marcados como sem correção prevista | 2 (Amazon Linux); o PHP embutido do Azure no Windows também não terá correção |

**Como ler:**
- **Dia 0 é divulgação coordenada, não velocidade de reação.** Distribuições Linux e painéis de hospedagem recebem o aviso antes do anúncio público e publicam junto com o php.net. Quem fica fora desse círculo (nuvens) aparece depois.
- **Corrigir o primeiro produto é rápido, cobrir todos não.** Red Hat e AlmaLinux levaram 21 dias, e o Rocky 23, para cobrir todas as versões e produtos.
- **A diferença entre Linux e nuvem é frágil.** O log-rank deu significativo (p = 0,0097), mas depende da data da AWS, que é um limite superior. Com a AWS no dia 0, a mediana da nuvem cai para 1 dia e o teste deixa de ser significativo (p = 0,10). Com 14 distribuidores, a comparação entre grupos é exploratória.

## 5. Juntando as três respostas

A correção foi **barata até onde conseguimos medir** e **chegou rápido aos distribuidores**. O tempo de exposição de um servidor, então, tende a depender menos do PHP e dos distribuidores e mais de **quem opera o servidor**:
- se atualiza logo;
- se está num ramo que ainda recebe correção;
- se o seu provedor publicou a correção.

Esta última parte é uma hipótese: o estudo não mediu quando os servidores foram de fato atualizados.

## 6. O que NÃO é possível afirmar

- **Que a correção não tem custo de desempenho.** Só que nenhum custo foi detectado e que, no pior cenário plausível, ele fica em poucos pontos percentuais. A equivalência dentro de ±5% só foi confirmada para a memória (e para o p50 no efeito principal da versão).
- **Os valores absolutos.** O p95 de ~744 ms é de um notebook de 4 núcleos com carga e servidor na mesma máquina, com 10 usuários virtuais. Só as diferenças **relativas** entre tratamentos têm sentido.
- **Que o resultado vale para outros ramos ou aplicações.** O experimento usou só PHP 8.4 e WordPress.
- **Quando os servidores foram atualizados.** A RQ3 mede quando a correção ficou **disponível**, não quando foi instalada. Usar esses dias como "tempo de exposição" subestima a exposição real.
- **Que distribuidores comerciais corrigem mais rápido que os comunitários,** ou que nuvens são mais lentas que distribuições Linux. A amostra é pequena e por conveniência (16 distribuidores), e a diferença Linux × nuvem depende de uma data aproximada.
- **Que o Azure não corrigiu.** Só que não encontramos correção publicada até 24/11/2026.
- **Quantos dos 22,6 milhões de servidores continuam vulneráveis hoje.** O número da Unit 42 é do momento da publicação, e os percentuais do W3Techs só contam sites que revelam a versão do PHP.

## 7. Como reproduzir

A partir da pasta `LAB05`:

```powershell
python scripts/impacto.py
```

O script lê os resultados das análises e os números públicos (registrados no próprio script, com fonte e data de acesso) e gera `resultados/impacto.csv`, que aparece na aba **Impacto** do dashboard. Cada linha traz a frase em linguagem simples, como foi calculada, a fonte e a limitação.
