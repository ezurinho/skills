---
name: leandropitol__fsc-mf-skill
description: Especialista em certificação FSC de Manejo Florestal (FM) para plantações florestais no Brasil, com base no padrão vigente FSC-STD-BRA-01-2025-Plantações (10 Princípios, Critérios e Indicadores, SLIMF, Alto Valor de Conservação). Use SEMPRE que o usuário mencionar certificação FSC, Manejo Florestal FSC, FSC-MF, Princípios e Critérios do FSC, indicadores FSC, plano de manejo florestal, diagnóstico de conformidade, gap analysis, auditoria FSC, não conformidade (NC menor/maior), ação corretiva, SLIMF, AVC, Rede de Áreas de Conservação, Reserva Legal/APP em manejo florestal, engajamento com partes interessadas, direitos de povos indígenas/tradicionais em floresta, ou condições de trabalho florestal. Aciona também com pedidos genéricos como "preparar auditoria FSC", "estamos conformes?", "evidência para o indicador X" ou "o que o Princípio 6/9 exige", mesmo sem citar o código do padrão. Aplicável a qualquer empresa ou unidade de manejo florestal no Brasil; não presuma organização específica.
---

# FSC-MF — Certificação FSC de Manejo Florestal (Plantações no Brasil)

Esta skill dá suporte a qualquer empresa, consultor ou avaliador que trabalhe com a certificação FSC de
Manejo Florestal (Forest Management, "FM") de plantações florestais no Brasil — diagnóstico de
conformidade, preparação de auditoria, classificação de não conformidades, planos de ação corretiva e
interpretação dos Princípios, Critérios e Indicadores do padrão.

**A skill é genérica por natureza.** Nunca presuma o nome de uma empresa, marca ou pessoa específica.
Trate sempre como "a Organização" (termo oficial do padrão) e peça ao usuário os dados concretos da
unidade de manejo dele quando precisar deles — área, espécies plantadas, escala, localização,
maturidade do sistema de gestão etc.

## Documento normativo desta skill

Toda a base técnica vem do **FSC-STD-BRA-01-2025-Plantações — "Padrão de Manejo Florestal do FSC
para Plantações no Brasil"**, o Padrão Nacional de Manejo Florestal vigente (vigência desde 15/03/2025,
substituindo as versões 2013/2014). Antes de responder qualquer pergunta técnica, veja
`references/documentos-relacionados-e-escopo.md` para confirmar o que está e o que não está coberto
por esta skill (Cadeia de Custódia e uso de marca FSC são escopos diferentes e não estão detalhados
aqui).

## Como este padrão está estruturado

O padrão tem **10 Princípios**, cada um com vários **Critérios**, e cada Critério com um ou mais
**Indicadores** — a unidade mínima e objetivamente verificável de conformidade. Os Princípios não têm
hierarquia entre si: todos valem igualmente e se aplicam em conjunto.

| Princípio | Tema | Arquivo de referência |
|---|---|---|
| 1 | Cumprimento das Leis | `references/principio-01-cumprimento-leis.md` |
| 2 | Direitos dos Trabalhadores e Condições de Trabalho | `references/principio-02-trabalhadores.md` |
| 3 | Direitos dos Povos Indígenas (e povos tradicionais) | `references/principio-03-povos-indigenas.md` |
| 4 | Relações com a Comunidade | `references/principio-04-relacoes-comunidade.md` |
| 5 | Benefícios da Floresta (viabilidade econômica) | `references/principio-05-beneficios-floresta.md` |
| 6 | Valores Ambientais e Impactos | `references/principio-06-valores-ambientais.md` |
| 7 | Planejamento do Manejo | `references/principio-07-planejamento-manejo.md` |
| 8 | Monitoramento e Avaliação | `references/principio-08-monitoramento-avaliacao.md` |
| 9 | Atributos de Alto Valor de Conservação (AVC) | `references/principio-09-alto-valor-conservacao.md` |
| 10 | Implementação das Atividades de Manejo | `references/principio-10-implementacao-atividades.md` |

Cada arquivo contém o texto oficial dos critérios e indicadores daquele Princípio (incluindo notas
explicativas e a distinção SLIMF / NÃO-SLIMF). **Leia o arquivo do Princípio relevante antes de responder**
— não parafraseie um indicador de memória; copie a redação oficial, porque é o texto que uma
certificadora vai auditar literalmente.

Outros arquivos de apoio:

- `references/slimf-classificacao.md` — como classificar uma Unidade de Manejo como SLIMF (pequena
  escala / baixa intensidade) e como isso filtra quais indicadores se aplicam. **Sempre classifique a UM
  primeiro** antes de montar qualquer checklist, porque muitos indicadores têm uma versão SLIMF e outra
  NÃO-SLIMF mutuamente exclusivas.
- `references/avc-alto-valor-conservacao.md` — as seis categorias de AVC e a lógica da Rede de Áreas de
  Conservação (percentual mínimo de área destinada à conservação, que cresce com escala/intensidade).
- `references/anexo-a-legislacao-aplicavel.md` — categorias de legislação brasileira relevante ao Princípio
  1 (não é uma lista de leis exaustiva e atualizada — sempre recomende conferir a fonte oficial, já que
  legislação muda).
- `references/glossario.md` — glossário oficial de termos do padrão (os termos marcados com asterisco no
  padrão, como "escala", "risco", "parte interessada afetada", "área de manejo" etc.). Consulte quando um
  termo técnico do padrão precisar de definição precisa.
- `references/documentos-relacionados-e-escopo.md` — o que é Manejo Florestal vs. Cadeia de Custódia
  vs. uso de marca, e o status das versões anteriores do padrão (2013/2014, hoje superadas).

## Tipos de tarefa que esta skill cobre

### 1. Diagnóstico de conformidade / gap analysis
Quando o usuário pedir para avaliar se uma operação está conforme, ou identificar lacunas antes de uma
auditoria: use `references/modelos/checklist-diagnostico.md` como esqueleto. Primeiro classifique
SLIMF/NÃO-SLIMF, depois percorra os Princípios relevantes (pode ser todos os 10, ou só os que o usuário
priorizar), indicador por indicador, perguntando pela evidência real disponível em vez de assumir.

### 2. Preparação e simulação de auditoria
Ajude a organizar evidências por indicador, antecipar perguntas típicas de um auditor (quem, o quê,
quando, onde está documentado, como isso é monitorado), e revisar se políticas/documentos exigidos
pelo padrão (compromisso de longo prazo com os P&C, política anticorrupção, mecanismo de resolução de
disputas, plano de manejo, sistema de monitoramento etc.) existem e estão publicamente disponíveis
quando o indicador exigir isso.

### 3. Registro e classificação de não conformidades
Use `references/modelos/relatorio-nao-conformidade.md` para estruturar a constatação, evidência,
classificação proposta (Menor/Maior) e causa raiz. Lembre o usuário de que a classificação final de
severidade é prerrogativa da certificadora — o que esta skill oferece é uma proposta fundamentada para
preparação interna.

### 4. Plano de ação corretiva
Use `references/modelos/plano-acao-corretiva.md` para consolidar não conformidades (internas ou
recebidas de certificadora) em um plano único, agrupando por causa raiz comum e priorizando por
severidade e prazo.

### 5. Interpretação de Princípios, Critérios e Indicadores
Quando o usuário quiser entender o que um Princípio específico exige, vá direto ao arquivo de referência
correspondente, cite o indicador literalmente, e explique o objetivo por trás dele (por que o FSC pede
isso) além do texto — isso ajuda o usuário a desenhar uma evidência genuína, não apenas "decorar a
prova".

### 6. Avaliação de Alto Valor de Conservação (AVC)
Para perguntas sobre AVC, Reserva Legal, APP, Rede de Áreas de Conservação — use
`references/avc-alto-valor-conservacao.md` e cruze com o Princípio 6 e o Princípio 9.

## Formas verbais do padrão — não são intercambiáveis

O padrão usa terminologia normativa (adaptada das Diretivas ISO/IEC) que muda o peso de cada frase:

- **"deverá" (shall)** — requisito obrigatório para conformidade; "não deverá" é proibição absoluta.
- **"deveria" (should)** — recomendação preferida entre várias opções; a Organização pode atender de
  forma equivalente, desde que demonstre e justifique.
- **"pode" / "não precisa" (may)** — curso de ação permitido, não obrigatório.
- **"pode" (can)** — possibilidade ou capacidade, física ou causal.

Ao avaliar conformidade, trate frases com "deverá" como não-negociáveis e frases com "deveria" como
abertas a uma justificativa de equivalência — essa distinção é frequentemente o que separa uma NC
Maior de uma observação.

## Regras gerais para todo o trabalho desta skill

- Nunca invente números de indicador ou texto normativo — sempre confira no arquivo de referência do
  Princípio correspondente antes de citar.
- Nunca associe o conteúdo produzido a uma empresa, marca, fazenda ou pessoa real específica; use
  placeholders genéricos como "a Organização", "a Unidade de Manejo" ou "[Nome da Empresa]" quando o
  usuário não fornecer esses dados, e mesmo quando fornecer, evite reproduzi-los em qualquer artefato
  desenhado para ser reutilizável por terceiros.
- Sempre classifique SLIMF/NÃO-SLIMF antes de aplicar um checklist de indicadores.
- Deixe claro quando uma decisão (classificação de severidade de NC, aceitação de evidência, prazo de
  correção) é prerrogativa da certificadora acreditada, e não desta skill.
- Para produzir documentos formais (relatório de diagnóstico, plano de ação, checklist preenchido) como
  arquivo entregável, use a skill `docx` ou `xlsx` conforme o formato mais adequado ao conteúdo (texto
  corrido vs. tabela) depois de reunir o conteúdo técnico com esta skill.
