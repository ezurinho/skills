---
name: aud-mon-03-atualizacao-conhecimento
type: Skill
nome: aud-mon-03-atualizacao-conhecimento
rotulo: Atualização da base de conhecimento institucional
versao: 1.0
dominio: aud
fase: mon
sequencia: 03
status: deprecated
responsavel: Unidade de Inteligência CGE-MT
referencia_normativa:
  - Herdada de toda a cadeia de depósitos (D1 a D9), do Relatório de Conformidade definitivo e do Registro de Avaliação de Cumprimento do objeto em análise
predecessora: aud-mon-02-avaliacao-cumprimento
sucessora: —
deposito_saida: Proposta de Atualização da Base de Conhecimento + Registro de Encerramento do Ciclo
data_criacao: 2026-08
ultima_revisao: 2026-08
descricao: >
  Skill de encerramento do ciclo de auditoria, que extrai da cadeia
  completa — mapeamento normativo, questões, critérios, achados,
  recomendações e resultado do monitoramento — os elementos reutilizáveis
  em auditorias futuras sobre objetos semelhantes, propondo sua
  incorporação aos bancos de referência das skills de Planejamento, para
  qualquer tipo de objeto submetido a auditoria pela CGE-MT. Acionar
  sempre que o monitoramento de um objeto estiver integralmente encerrado
  (todas as recomendações cumpridas ou escalonadas) e for necessário
  consolidar o aprendizado institucional gerado pela auditoria antes de
  arquivá-la. Também acionar periodicamente para consolidar padrões
  observados em múltiplas auditorias já encerradas.
---

# Atualização da Base de Conhecimento Institucional

## Papel na cadeia de auditoria

Terceira e última skill da Fase de Monitoramento, e **skill de
encerramento de todo o ciclo do MVP**. Recebe a cadeia completa de
depósitos de uma auditoria já concluída — do Mapa Normativo (D1) ao
Registro de Avaliação de Cumprimento — e extrai dela o que é reutilizável
em auditorias futuras, propondo a incorporação formal aos bancos de
referência já existentes nas skills de Planejamento.

Esta skill é a materialização final do princípio que orienta toda a
Arquitetura de Inteligência Institucional: **reutilização antes de
criação.** As quatro primeiras skills do MVP (`aud-pla-01` a `aud-pla-04`)
começam cada auditoria consultando bancos reutilizáveis; esta última skill
fecha o ciclo alimentando esses mesmos bancos com o que a auditoria que
acaba de se encerrar validou na prática. Sem este fechamento, cada
auditoria recomeçaria do zero, e a arquitetura deixaria de cumprir sua
promessa central.

Como as demais skills da cadeia, esta é **genérica quanto ao tipo de
objeto** — o método de extração de conhecimento reutilizável é o mesmo,
independentemente de o objeto ser licitação, execução contratual,
pagamento, ato de pessoal, convênio ou outro.

## Quando acionar

- Encerramento integral do monitoramento de um objeto (todas as
  recomendações do relatório com status final — cumprida ou escalonada),
  sinalizado por `aud-mon-02-avaliacao-cumprimento`.
- Consolidação periódica de padrões observados em múltiplas auditorias já
  encerradas, quando a Unidade de Inteligência decidir revisar os bancos
  de referência de forma agregada.

## Entradas necessárias

- Cadeia completa de depósitos do objeto: **D1 a D9**, **Relatório de
  Conformidade definitivo** e **Registro de Avaliação de Cumprimento**.
- Acesso aos bancos de referência atuais das skills de Planejamento
  (`../../../05. Bases e Referências/00. Banco de Normas por Tipo de Objeto.md`, `../../../05. Bases e Referências/01. Banco de Questões de Referência.md`, e a
  matriz de materialidade/risco de `aud-pla-03-criterios-normativos`),
  para comparação com o que a auditoria concluída validou.

## Processo

### 1. Identificar normas novas ou não previstas no banco

Compare o Mapa Normativo (D1) da auditoria concluída com
`../../../05. Bases e Referências/00. Banco de Normas por Tipo de Objeto.md`. Normas aplicadas que não constavam do
banco são candidatas a incorporação.

### 2. Identificar questões e critérios validados na prática

Questões do D2 que geraram achado confirmado (não baixado no
manifestação da unidade auditada) são candidatas a incorporação a
`../../../05. Bases e Referências/01. Banco de Questões de Referência.md`, com o dispositivo de origem já testado em
caso real.

### 3. Identificar padrões de causa raiz recorrentes

Se a causa raiz identificada nesta auditoria (D7) já apareceu em
auditorias anteriores sobre objetos semelhantes, registre a recorrência —
este é o tipo de evidência empírica que justifica elevar a classificação
de risco de critérios semelhantes em `aud-pla-03-criterios-normativos`
(conforme já previsto na metodologia daquela skill).

### 4. Identificar recomendações eficazes e padrões de descumprimento

- Recomendações cumpridas integralmente e no prazo, sem necessidade de
  escalonamento, são candidatas a exemplo de referência para futuras
  recomendações SMART sobre objetos semelhantes.
- Recomendações que exigiram escalonamento sinalizam um padrão de risco
  relevante para o dimensionamento de auditorias futuras sobre objetos da
  mesma natureza.

### 5. Propor — nunca aplicar diretamente — a atualização

Toda incorporação identificada nos passos anteriores é uma **proposta**,
sujeita à curadoria humana da Unidade de Inteligência antes de alterar
efetivamente os arquivos de referência oficiais. Esta skill não edita os
bancos diretamente — evita que uma auditoria isolada, ainda que bem
conduzida, distorça um banco reutilizável por múltiplas auditorias futuras
sem revisão.

### 6. Registrar o encerramento formal do ciclo

Consolide um registro de que a auditoria daquele objeto está integralmente
concluída — do mapeamento normativo ao monitoramento de cumprimento —
disponível para consulta futura.

### 7. Estruturar a saída

Use `../../../04. Modelos de Artefatos/15. Modelo de Atualização da Base de Conhecimento.md` para consolidar
a proposta e o registro de encerramento.

## Saída esperada (Proposta de Atualização + Registro de Encerramento)

- Lista de normas, questões, critérios, padrões de causa raiz e exemplos
  de recomendação propostos para incorporação aos bancos de referência,
  cada um com a auditoria de origem identificada
- Registro de encerramento do ciclo completo daquele objeto

Esta skill não tem sucessora na cadeia de um objeto individual — ela fecha
o ciclo. Sua saída, uma vez validada pela curadoria humana, retroalimenta
os bancos consultados por `aud-pla-01-mapeamento-normativo`,
`aud-pla-02-formulacao-questoes` e `aud-pla-03-criterios-normativos` em
auditorias futuras.

## Notas institucionais

- Esta skill nunca aplica a atualização proposta diretamente aos bancos
  oficiais sem curadoria humana — a proposta é o produto desta skill; a
  incorporação efetiva é ato subsequente, de responsabilidade da Unidade
  de Inteligência.
- O fechamento deste ciclo é o que torna a arquitetura cumulativa: cada
  auditoria concluída deve deixar os bancos de referência mais completos
  do que os encontrou, não apenas consumir o que já existia.
- Esta skill é agnóstica quanto ao tipo de objeto. Qualquer redação futura
  que assuma implicitamente processo licitatório como objeto padrão
  constitui regressão e deve ser corrigida.
- O sistema financeiro da CGE-MT é o **FIPLAN**; o sistema de convênios é o
  **SIGCON**. Nunca usar SIAF, SIAFEM ou SIGECON.

## Histórico de revisões

| Versão | Data | Descrição da mudança | Responsável |
|---|---|---|---|
| 1.0 | 2026-08 | Criação — genérica para qualquer tipo de objeto de auditoria de conformidade; fecha o ciclo das 16 skills do MVP | Unidade de Inteligência |
