# LAB05 — Roteiro da Apresentação (10 minutos)

**Formato:** reunião simulada com o **CTO de uma empresa de hospedagem (fictícia)** que precisa decidir se atualiza todos os servidores PHP depois do PHP2Shell. O grupo apresenta como o time de engenharia que estudou o problema. Quem faz o papel do CTO é a plateia (o professor).

**Ordem das falas:**
- **Lucas:** contextualiza o tema.
- **Vitor:** explica como o estudo foi feito.
- **João:** apresenta os gráficos e os resultados.

**Apoio visual:** o dashboard ao vivo (`python -m streamlit run app.py`, na pasta `LAB05`), seguindo a ordem das abas.

**A pergunta do CTO, que abre e fecha a apresentação:** *"Atualizo todos os servidores agora? Isso vai deixar os sites mais lentos? E quanto tempo até a correção chegar para todo mundo?"*

## Divisão do tempo

| Bloco | Tempo | Quem | Aba do dashboard |
|---|---|---|---|
| 1. Contextualização: o tema e a pergunta do CTO | 0:00–1:45 | Lucas | O software |
| 2. Como o estudo foi feito | 1:45–5:00 | Vitor | Pergunta e método |
| 3. RQ1 e RQ2: custo da correção e da mitigação | 5:00–7:00 | João | RQ1 · Correção / RQ2 · Mitigação |
| 4. RQ3: tempo até a correção | 7:00–8:00 | João | RQ3 · Tempo até a correção |
| 5. Limites dos resultados | 8:00–8:45 | João | Ameaças e limitações |
| 6. Impacto, recomendação e resposta ao CTO | 8:45–10:00 | João | Impacto |

Tempo de fala: Lucas ~1min45 · Vitor ~3min15 · João ~5min.

---

## 1. Contextualização (Lucas, 1min45) — aba "O software"

- **O problema:** "Em 21 de outubro, o PHP publicou a correção de duas falhas críticas, o PHP2Shell. Elas permitem execução remota de código sem autenticação e têm nota 9.2. Cinco dias depois, a CISA confirmou que estavam sendo exploradas."
- **Por que o PHP (os três critérios do enunciado):**
  - **Real:** o interpretador oficial do PHP, em php.net.
  - **Em operação:** quatro ramos mantidos (8.2 a 8.5), todos corrigidos em 21/10/2026.
  - **Alto impacto:** PHP em 68,1% dos sites com linguagem conhecida, WordPress em 38,5% de todos os sites, mais de 22,6 milhões de instâncias expostas (Unit 42), e ~44,6% dos sites PHP em ramos **sem correção oficial**.
- **A pergunta do CTO** (ler a pergunta acima) e as três perguntas de pesquisa que saem dela:
  - **RQ1:** a correção (8.4.26 → 8.4.27) altera o desempenho?
  - **RQ2:** a mitigação temporária altera o desempenho?
  - **RQ3:** quanto tempo os distribuidores levaram para publicar a correção?
- **Transição:** "O Vitor vai mostrar como respondemos isso."

## 2. Como o estudo foi feito (Vitor, 3min15) — aba "Pergunta e método"

- **Dois caminhos combinados**, como o enunciado valoriza:
  - rodar o PHP no nosso ambiente (RQ1/RQ2);
  - analisar dados de operação (RQ3).

  Não estudamos o repositório do PHP, e sim o PHP rodando e os avisos de segurança publicados.
- **GQM em uma frase:** analisar o PHP 8.4 para avaliar o desempenho, do ponto de vista de quem opera servidores.
- **7 categorias (mostrar a tabela da proposta, seção 7):**
  - aplicada;
  - explicativa (RQ1/RQ2) e descritiva (RQ3);
  - quantitativa;
  - experimental e documental;
  - transversal e longitudinal retrospectiva;
  - controle alto e nenhum;
  - experimento controlado randomizado e observacional.
- **Experimento (RQ1/RQ2):**
  - **Ambiente:** WordPress real em Docker (Nginx, PHP-FPM e MariaDB), com carga gerada **localmente** pelo k6, 10 usuários virtuais e três rotas (página inicial, API REST e sessão com upload).
  - **Desenho fatorial 2×2:** versão (8.4.26 × 8.4.27) × mitigação (ligada × desligada), ou seja, T1 a T4.
  - **Quantas repetições:** o piloto mediu a variabilidade; a análise de poder, como no LAB04, indicou **k = 24**; foram **96 execuções** em ordem aleatória, com contêineres recriados a cada uma e **0% de erro**.
- **Dados de operação (RQ3):**
  - avisos de segurança de **16 distribuidores** (distribuições Linux, nuvens e painéis de hospedagem);
  - 6 coletados por API e 10 lidos à mão nas fontes oficiais, com link e data de acesso (2 ficaram fora por não terem data);
  - quem não corrigiu até 24/11 entra como **censurado**.
- **Ética:** nenhum exploit foi executado; carga só nos nossos contêineres; coletas externas a no máximo 1 requisição por segundo.
- **Reaproveitado dos labs anteriores:**
  - coleta por API e Kanban (LAB01);
  - lead time, recuperação e censura do DORA (LAB03);
  - poder, TOST e dashboard (LAB04).
- **Transição:** "O João vai mostrar o que os dados disseram."

## 3. RQ1 e RQ2 (João, 2 min) — abas "RQ1 · Correção" e "RQ2 · Mitigação"

**Demonstração ao vivo:** mostrar o **violino** do p95 por versão e explicar a caixa interna (mediana e quartis).

- **Primeiro resultado:** "Nenhuma diferença de desempenho foi detectada na ANOVA. A aplicação não quebrou: 0% de erro."
- **Correção (T1 × T3):**
  - p95 **+2,2%**, com intervalo de −1,8% a +6,2%;
  - vazão **−2,1%**, com intervalo de −7,4% a +3,2%.
- **Por que deu "inconclusivo":** o intervalo passa da margem de ±5%, então **não dá para afirmar** que o custo é menor que 5%.
- **Memória:** subiu ~1,5% (cerca de 2 MB) e é **equivalente** na prática.
- **Mitigação (T1 × T2):** o mesmo padrão. Nenhum efeito detectado, memória equivalente, latência e vazão inconclusivas.
- **Frase-chave:** "Ausência de efeito detectado não é prova de efeito zero."

## 4. RQ3 (João, 1 min) — aba "RQ3 · Tempo até a correção"

- **Os números:** 14 distribuidores analisados. **10 corrigiram no próprio dia 21/10** e 12 em até uma semana.
- **Mediana até a 1ª correção:**
  - 0 dia nas distribuições Linux e na hospedagem;
  - 9 dias na nuvem.
- **Dia 0 é divulgação coordenada:** as distribuições recebem o aviso antes e publicam junto com o php.net.
- **Primeira correção não é cobertura completa:** cobrir todos os produtos levou até 23 dias (Rocky).
- **O que ficou pendente:**
  - o Azure não tinha correção publicada em 24/11;
  - a Amazon tem 2 produtos sem correção prevista.

## 5. Limites dos resultados (João, 45 s) — aba "Ameaças e limitações"

As três ameaças que mais pesam:
1. **A variabilidade real foi maior que a do piloto** (que rodou em outra máquina). Por isso o k = 24 não bastou para confirmar equivalência de latência e vazão.
2. **Um notebook de 4 núcleos com carga e servidor juntos:** os valores absolutos (p95 ≈ 744 ms) não valem para produção; só as diferenças relativas.
3. **A data da AWS é um limite superior.** Se a AWS corrigiu no dia 0, a diferença entre Linux e nuvem some (p = 0,0097 → 0,10).

Dizer que a lista completa (conclusão, interna, construto e externa), com mitigações, está em `docs/ameacas_validade.md`.

## 6. Impacto, recomendação e resposta ao CTO (João, 1min15) — aba "Impacto"

- **Custo de atualizar:** a melhor estimativa é ~2% a mais de capacidade, e no pior cenário plausível ~8%.
- **Risco de não atualizar:** execução remota de código já explorada, com 22,6 milhões de instâncias expostas.
- **Falácia de McNamara:** "Se decidíssemos só pelo que medimos (desempenho), ignoraríamos o que está em jogo (segurança)."
- **Para quem não pode atualizar já:** ligar a mitigação como ponte, porque o custo provável é pequeno. Ela não substitui a atualização.
- **Resposta ao CTO, que responde também às duas perguntas do enunciado:**
  - **"O que o estudo mostrou?"** A correção não teve custo detectável, embora não dê para garantir que fica abaixo de 5%; e ela chegou aos distribuidores quase todos no mesmo dia.
  - **"O que isso significa para quem usa?"** Atualize agora. O gargalo provável não é o PHP nem os distribuidores, e sim quem opera o servidor: se atualiza e se está num ramo que ainda recebe correção.

---

## Perguntas prováveis do professor

Qualquer integrante pode ser chamado para qualquer uma, inclusive sobre partes que não apresentou.

| Pergunta | Resposta curta |
|---|---|
| Por que TOST, e não só ANOVA? | A ANOVA só testa se há diferença. Para dizer "não muda", é preciso um teste de equivalência, com margem definida antes (±5%) |
| Por que o resultado foi "inconclusivo" com 24 repetições? | A variabilidade real foi maior que a do piloto, e o Holm corrige muitos testes ao mesmo tempo. O intervalo de latência e vazão passa da margem |
| Inconclusivo quer dizer que a correção deixa o PHP mais lento? | Não. Nenhum efeito foi detectado. Só não conseguimos provar que o efeito é menor que 5% |
| Por que ART-ANOVA? | Os resíduos falharam no teste de normalidade (Shapiro–Wilk) ou no de igualdade de variâncias (Levene). O ART alinha e ranqueia os dados antes da ANOVA |
| Como o k = 24 foi escolhido? | Simulação de poder (como no LAB04) com a variabilidade do piloto: era o menor k com 80% de poder para vazão, p50 e p95 |
| Por que análise de sobrevivência na RQ3? | Porque há distribuidores que ainda não corrigiram (censura). Uma média simples ignoraria quem ainda não corrigiu |
| O que é censura aqui? | O Azure: até a data de corte não havia correção publicada. Sabemos só que o tempo dele é maior que 34 dias |
| Por que não testar o exploit? | Questão ética: a pergunta é sobre o custo da correção, não sobre explorar a falha |
| Isso não é minerar repositório? | Não. Rodamos o PHP em operação e lemos avisos de segurança publicados, não commits nem código-fonte |
| Onde aparece a Lei de Goodhart? | Medimos p95 e p99, não só a média: uma correção poderia piorar o pior caso sem mudar a média |
| Qual a escala das métricas? | Latência, vazão, memória e dias são de razão (médias e percentuais válidos); o grupo de distribuidor é nominal |
| Como reproduzir tudo? | `python scripts/reproduzir.py --entrada dados/brutos/dados.csv --repeticoes 24`, depois `python scripts/impacto.py` |

## Checklist antes de apresentar

- [ ] PR do João com o dashboard novo na `main`, e todos com a `main` atualizada.
- [ ] Dashboard aberto e testado na máquina da apresentação (`python -m streamlit run app.py`), com as abas na ordem do roteiro.
- [ ] Ensaio cronometrado: cada bloco no tempo, com 30 s de folga.
- [ ] Cada integrante leu `docs/proposta.md`, `docs/impacto.md` e `docs/ameacas_validade.md`.
