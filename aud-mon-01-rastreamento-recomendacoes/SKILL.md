---
name: aud-mon-01-rastreamento-recomendacoes
type: Skill
nome: aud-mon-01-rastreamento-recomendacoes
rotulo: Rastreamento de recomendações
versao: 1.0
dominio: aud
fase: mon
sequencia: 01
status: deprecated
responsavel: Unidade de Inteligência CGE-MT
referencia_normativa:
  - Herdada do Relatório de Conformidade definitivo e das Recomendações SMART revisadas (D9) do objeto em análise
predecessora: aud-rel-05-revisao-relatorio
sucessora: aud-mon-02-avaliacao-cumprimento
deposito_saida: Painel de Rastreamento de Recomendações
data_criacao: 2026-08
ultima_revisao: 2026-08
descricao: >
  Skill de criação do painel de rastreamento de recomendações a partir do
  Relatório de Conformidade definitivo, estabelecendo status inicial,
  agenda de acompanhamento e prioridade de monitoramento por recomendação,
  para qualquer tipo de objeto submetido a auditoria pela CGE-MT. Acionar
  sempre que um relatório de auditoria de conformidade for emitido em
  versão definitiva e for necessário abrir o rastreamento formal de suas
  recomendações. Também acionar quando uma nova recomendação precisar ser
  incorporada ao painel após emissão de relatório complementar sobre o
  mesmo objeto.
---

# Rastreamento de Recomendações

## Papel na cadeia de auditoria

Primeira skill da Fase de Monitoramento. Recebe o **Relatório de
Conformidade definitivo** e as **Recomendações SMART revisadas (D9)**, e
produz o **Painel de Rastreamento de Recomendações** — o registro que
mantém viva, após a emissão do relatório, a rastreabilidade de cada
recomendação até seu efetivo cumprimento ou não cumprimento.

Sem esta skill, a cadeia de auditoria terminaria na emissão do relatório —
e uma recomendação sem rastreamento não tem efeito prático além do papel.
O painel produzido aqui é o que permite à Unidade de Inteligência saber, a
qualquer momento, quantas recomendações estão pendentes, vencidas ou
cumpridas, sem depender de busca manual em relatórios individuais.

Como as demais skills da cadeia, esta é **genérica quanto ao tipo de
objeto** — o método de rastreamento é o mesmo, independentemente de o
objeto ser licitação, execução contratual, pagamento, ato de pessoal,
convênio ou outro.

## Quando acionar

- Emissão de um Relatório de Conformidade em versão definitiva (aprovado
  por `aud-rel-05-revisao-relatorio`), para abrir o rastreamento de suas
  recomendações.
- Emissão de relatório complementar sobre o mesmo objeto, com nova
  recomendação a incorporar ao painel já existente.

## Entradas necessárias

- **Relatório de Conformidade definitivo**, com a lista final de
  recomendações (Seção 8).
- **Recomendações SMART revisadas (D9)**, para recuperar destinatário,
  prazo e critério de verificação de cumprimento de cada recomendação.

## Processo

### 1. Criar um registro de rastreamento por recomendação

Para cada recomendação do relatório, crie uma linha no painel contendo:
identificador, enunciado sucinto, destinatário, prazo, critério de
verificação de cumprimento (herdado do D9) e status inicial **"pendente"**.

### 2. Definir a agenda de acompanhamento

Determine quando a primeira verificação de cumprimento deve ocorrer.
Consulte `../../../02. Metodologias/09. Agenda de Monitoramento.md` para a regra de
frequência conforme a severidade do(s) achado(s) de origem — recomendações
vinculadas a achados de severidade crítica ou alta recebem acompanhamento
mais frequente que recomendações de achados de severidade média ou baixa.

### 3. Vincular o mecanismo de notificação, quando disponível

Quando existir mecanismo institucional de alerta ou notificação já
disponível (ex.: comunicação automática ao destinatário e à Unidade de
Inteligência próxima ao vencimento do prazo), registre a vinculação. Na
ausência de mecanismo automatizado disponível para o objeto em questão, o
acompanhamento manual pela agenda definida no Passo 2 permanece válido e
obrigatório.

### 4. Priorizar o painel por urgência

Ordene o painel de forma que recomendações com prazo mais próximo e maior
severidade de origem apareçam em posição de destaque — o painel deve
permitir, a um relance, identificar o que exige atenção mais imediata.

### 5. Estruturar a saída

Use `../../../04. Modelos de Artefatos/13. Modelo de Painel de Rastreamento.md` para consolidar o painel.

## Saída esperada (Painel de Rastreamento de Recomendações)

Registro estruturado, para cada recomendação, contendo:

- Identificador, vinculado à recomendação no relatório definitivo (D9)
- Destinatário, prazo e critério de verificação de cumprimento
- Status inicial "pendente"
- Agenda de próxima verificação
- Prioridade de acompanhamento (derivada da severidade do achado de
  origem)

Este painel alimenta diretamente `aud-mon-02-avaliacao-cumprimento`, que
atualizará o status de cada recomendação a cada ciclo de verificação.

## Notas institucionais

- O painel é um registro vivo — permanece aberto até que cada recomendação
  seja formalmente encerrada (cumprida, cumprida parcialmente com novo
  prazo, ou não cumprida com encaminhamento cabível) por
  `aud-mon-02-avaliacao-cumprimento`.
- Esta skill não avalia se uma recomendação foi cumprida — apenas abre o
  rastreamento. A avaliação de cumprimento é responsabilidade exclusiva da
  skill seguinte.
- Esta skill é agnóstica quanto ao tipo de objeto. Qualquer redação futura
  que assuma implicitamente processo licitatório como objeto padrão
  constitui regressão e deve ser corrigida.
- O sistema financeiro da CGE-MT é o **FIPLAN**; o sistema de convênios é o
  **SIGCON**. Nunca usar SIAF, SIAFEM ou SIGECON.

## Histórico de revisões

| Versão | Data | Descrição da mudança | Responsável |
|---|---|---|---|
| 1.0 | 2026-08 | Criação — genérica para qualquer tipo de objeto de auditoria de conformidade | Unidade de Inteligência |
