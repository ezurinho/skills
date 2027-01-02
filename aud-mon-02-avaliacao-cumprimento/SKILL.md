---
name: aud-mon-02-avaliacao-cumprimento
type: Skill
nome: aud-mon-02-avaliacao-cumprimento
rotulo: Avaliação de cumprimento de recomendações
versao: 1.0
dominio: aud
fase: mon
sequencia: 02
status: deprecated
responsavel: Unidade de Inteligência CGE-MT
---

# Avaliação de Cumprimento de Recomendações

## Papel na cadeia de auditoria

Segunda skill da Fase de Monitoramento. Recebe o **Painel de Rastreamento
de Recomendações** e a evidência de cumprimento apresentada pelo
destinatário, e produz o painel atualizado com o resultado de cada
avaliação, além do **Registro de Avaliação de Cumprimento** do ciclo.

O método de julgamento desta skill **reaproveita deliberadamente** a
lógica já estabelecida em `aud-exe-02-verificacao-checklist`: comparar
evidência contra critério explícito, com a mesma regra de ônus da prova.
Isso não é coincidência — verificar se uma recomendação foi cumprida é,
estruturalmente, o mesmo problema que verificar se um critério normativo
foi observado, aplicado a um momento posterior do ciclo institucional.
Reaproveitar o método aqui é aplicação direta do princípio de reutilização
antes de criação.

Como as demais skills da cadeia, esta é **genérica quanto ao tipo de
objeto** — o método de avaliação é o mesmo, independentemente de o objeto
original ser licitação, execução contratual, pagamento, ato de pessoal,
convênio ou outro.

## Quando acionar

- Chegada de uma data de verificação agendada no Painel de Rastreamento,
  para avaliar o cumprimento da(s) recomendação(ões) correspondente(s).
- Apresentação de evidência de cumprimento pelo destinatário antes da data
  agendada, exigindo avaliação antecipada.
- Nova rodada de avaliação após um ciclo anterior ter resultado em
  cumprimento parcial com novo prazo, ou em não cumprimento com extensão
  de monitoramento.

## Entradas necessárias

- **Painel de Rastreamento de Recomendações**, com a(s) recomendação(ões)
  a avaliar neste ciclo.
- **Evidência de cumprimento** apresentada pelo destinatário — ou registro
  de ausência de resposta até a data de verificação.
- **Critério de verificação de cumprimento** de cada recomendação,
  herdado do D9.

## Processo

### 1. Comparar evidência contra o critério de verificação

Para cada recomendação em avaliação, compare a evidência apresentada
contra o critério de verificação definido no D9 — mesmo padrão de
comparação objetiva já usado em `aud-exe-02-verificacao-checklist`.

### 2. Classificar o resultado

Use exatamente uma das classificações definidas em
`../../../02. Metodologias/10. Avaliação de Cumprimento.md`: **cumprida**, **cumprida
com atraso**, **cumprida parcialmente**, ou **não cumprida**. A mesma
regra de ônus da prova já aplicada na verificação de conformidade vale
aqui: ausência de evidência até a data de verificação é, via de regra,
classificada como não cumprida — cabe ao destinatário demonstrar o
cumprimento, não à CGE-MT presumi-lo na ausência de prova.

### 3. Aplicar a regra de escalonamento por persistência

Consulte `../../../02. Metodologias/10. Avaliação de Cumprimento.md` para a regra
de escalonamento: não cumprimento constatado pela primeira vez resulta em
nova rodada de monitoramento com prazo adicional registrado; não
cumprimento persistente em rodadas subsequentes aciona escalonamento
formal — comunicação à instância superior competente, ou proposta de
tratamento como novo achado em auditoria subsequente sobre o mesmo objeto
ou objeto correlato.

### 4. Atualizar o Painel de Rastreamento

Registre o novo status de cada recomendação avaliada. Se o resultado for
"cumprida", encerre o rastreamento daquela recomendação. Se for "cumprida
parcialmente" ou "não cumprida" sem escalonamento ainda cabível, registre
a nova data de verificação. Se o resultado acionar escalonamento, registre
o encaminhamento formal e a instância destinatária.

### 5. Consolidar o Registro de Avaliação de Cumprimento do ciclo

Use `../../../04. Modelos de Artefatos/14. Modelo de Avaliação de Cumprimento.md` para documentar o
ciclo de avaliação.

### 6. Sinalizar encerramento do monitoramento do objeto

Quando todas as recomendações do objeto estiverem com status final
("cumprida" ou "escalonada"), sinalize que o monitoramento daquele objeto
está encerrado, habilitando `aud-mon-03-atualizacao-conhecimento`.

## Saída esperada (Painel atualizado + Registro de Avaliação de
Cumprimento)

- Painel de Rastreamento com status atualizado de cada recomendação
  avaliada no ciclo
- Registro de Avaliação de Cumprimento, com a classificação e a
  justificativa de cada avaliação, e o registro de eventuais
  escalonamentos aplicados

Quando o monitoramento do objeto estiver integralmente encerrado, este
conjunto alimenta `aud-mon-03-atualizacao-conhecimento`.

## Notas institucionais

- A regra de ônus da prova nesta skill é a mesma já estabelecida para a
  verificação de conformidade: ausência de evidência não gera
  classificação neutra, gera não cumprimento, salvo quando a inconclusão
  decorrer do próprio processo de monitoramento (ex.: sistema
  indisponível para consulta na data agendada).
- O escalonamento por persistência não é uma opção discricionária do
  avaliador — é uma regra objetiva baseada no número de rodadas em que o
  não cumprimento se repetiu, aplicada de forma consistente entre
  recomendações.
- Esta skill é agnóstica quanto ao tipo de objeto. Qualquer redação futura
  que assuma implicitamente processo licitatório como objeto padrão
  constitui regressão e deve ser corrigida.
- O sistema financeiro da CGE-MT é o **FIPLAN**; o sistema de convênios é o
  **SIGCON**. Nunca usar SIAF, SIAFEM ou SIGECON.

## Histórico de revisões

| Versão | Data | Descrição da mudança | Responsável |
|---|---|---|---|
| 1.0 | 2026-08 | Criação — genérica para qualquer tipo de objeto de auditoria de conformidade | Unidade de Inteligência |
