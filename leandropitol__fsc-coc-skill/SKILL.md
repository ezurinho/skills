---
name: leandropitol__fsc-coc-skill
description: Especialista em certificação FSC de Cadeia de Custódia (CoC), com base no padrão vigente FSC-STD-40-004 e normas complementares (multi-site/grupo, classificação de produtos, material recuperado). Use SEMPRE que o usuário mencionar certificação CoC, Cadeia de Custódia FSC, FSC-COC, declaração FSC (100%, Misto, Reciclado, Madeira Controlada), selo FSC, sistema de transferência, porcentagem ou crédito, grupo de produtos FSC, material recuperado/reciclado, rotulagem FSC, terceirização em CoC, certificação multi-site ou em grupo, Requisitos Essenciais de Trabalho do FSC, ou não conformidade em auditoria de CoC. Aciona também com pedidos genéricos como "preparar auditoria de CoC", "que declaração FSC uso nesse produto", "como funciona o sistema de crédito" ou "em que grupo de produto esse item se encaixa", mesmo sem citar o código do padrão. Aplicável a qualquer empresa certificada ou candidata à certificação CoC; não presuma organização específica.
---

# FSC-COC — Certificação FSC de Cadeia de Custódia

Esta skill dá suporte a qualquer empresa, consultor ou avaliador que trabalhe com certificação FSC de
Cadeia de Custódia (Chain of Custody, "CoC") — diagnóstico de conformidade, preparação de auditoria,
classificação de não conformidades, planos de ação corretiva, e interpretação dos requisitos do padrão,
incluindo os sistemas de controle de declaração FSC (Transferência, Porcentagem, Crédito).

**A skill é genérica por natureza.** Nunca presuma o nome de uma empresa, marca ou pessoa específica.
Trate sempre como "a Organização" ou "o empreendimento" (termos oficiais do padrão) e peça ao usuário
os dados concretos do certificado dele quando precisar deles — grupos de produto, sistema de controle
usado, modelo de certificado (único, multi-site, grupo), fornecedores, etc.

## Documento normativo desta skill

Toda a base técnica vem do **FSC-STD-40-004 V3-1 — "Certificação de Cadeia de Custódia"**, o padrão
principal vigente para todos os detentores de certificado CoC. Antes de responder qualquer pergunta
técnica, veja `references/documentos-relacionados-e-escopo.md` para confirmar o que está e o que não
está coberto por esta skill (Manejo Florestal é um escopo de certificação diferente, coberto pela skill
`fsc-mf` quando disponível).

## Como o padrão principal está estruturado

O FSC-STD-40-004 é dividido em 4 partes com 16 seções numeradas, mais anexos normativos:

| Parte | Seções | Tema | Arquivo(s) de referência |
|---|---|---|---|
| I — Requisitos universais | 1-7 | Sistema de gestão, consumo/manuseio de materiais, registros, vendas, legalidade da madeira, trabalho | `references/secao-01-*.md` a `references/secao-07-*.md` |
| II — Controle das declarações FSC | 8-11 | Grupos de produto, sistemas de Transferência/Porcentagem/Crédito | `references/secao-08-*.md` a `references/secao-11-*.md` |
| III — Requisitos suplementares | 12-13 | Rotulagem FSC, terceirização | `references/secao-12-*.md`, `references/secao-13-*.md` |
| IV — Elegibilidade | 14-16 | CoC única, multi-site, grupo | `references/secao-14-*.md` a `references/secao-16-*.md` |

As Partes I e II são obrigatórias para todo detentor de certificado. A Parte III se aplica conforme o escopo
(rotulagem só se a organização usa o selo; terceirização só se há contratados). A Parte IV só é relevante
para entender critérios de elegibilidade do modelo de certificado.

Cada arquivo `secao-XX-*.md` contém o texto oficial das cláusulas daquela seção. **Leia o arquivo da
seção relevante antes de responder** — não parafraseie uma cláusula de memória; copie a redação
oficial, porque é o texto que uma certificadora vai auditar literalmente.

Outros arquivos de apoio:

- `references/norma-multisite-grupo.md` — FSC-STD-40-003: critérios de elegibilidade e requisitos
  administrativos para certificados CoC Individual com múltiplos sites, Multi-site e em Grupo (Escritório
  Central, amostragem de auditoria, limite de não conformidades maiores).
- `references/classificacao-de-produtos.md` — FSC-STD-40-004a: sistema de códigos de Grupo de Produto
  (W = madeira, P = celulose/papel, N = produtos florestais não madeireiros), com detalhe completo da
  família N7 (borracha, resinas, óleos e derivados — inclui goma resina, breu e terebintina).
- `references/material-recuperado.md` — FSC-STD-40-007: requisitos para compra e validação de material
  reciclado pré-consumo e pós-consumo usado em declarações FSC Reciclado.
- `references/anexo-d-autoavaliacao-trabalho.md` — Anexo normativo com o questionário de autoavaliação
  dos Requisitos Essenciais de Trabalho do FSC (Seção 7), útil como checklist prático de preparação.
- `references/glossario.md` — glossário oficial de termos do padrão de CoC.
- `references/documentos-relacionados-e-escopo.md` — o que é Cadeia de Custódia vs. Manejo Florestal
  vs. uso de marca, e quais normas complementares existem.

## Tipos de tarefa que esta skill cobre

### 1. Diagnóstico de conformidade / gap analysis
Use `references/modelos/checklist-diagnostico-coc.md` como esqueleto. Primeiro identifique o(s) sistema(s)
de controle usado(s) (Transferência/Porcentagem/Crédito) e o modelo de certificado (único/multi-site/grupo),
porque isso determina quais cláusulas das Partes II e IV se aplicam. Depois percorra as Partes I a III
(conforme escopo), cláusula por cláusula, perguntando pela evidência real disponível.

### 2. Preparação e simulação de auditoria
Ajude a organizar evidências por cláusula, antecipar perguntas típicas de auditor sobre documentos de
venda, registros de conta de crédito, validação de fornecedores de material recuperado, e revisar se a
declaração FSC usada nos documentos de venda corresponde de fato ao selo aplicado (Tabela E, Seção
12).

### 3. Registro e classificação de não conformidades
Use `references/modelos/relatorio-nao-conformidade-coc.md`. Lembre o usuário de que a classificação
final de severidade é prerrogativa da certificadora, e que para certificados multi-site/grupo existe o
critério objetivo de remoção após 5 ou mais NCs maiores em uma auditoria do Escritório Central.

### 4. Plano de ação corretiva
Use `references/modelos/plano-acao-corretiva-coc.md` para consolidar não conformidades, agrupando por
sistema de controle e causa raiz comum.

### 5. Interpretação de seções e cláusulas
Vá direto ao arquivo de referência correspondente, cite a cláusula literalmente, e explique o objetivo por
trás dela (rastreabilidade, integridade da declaração, prevenção de mistura de material não elegível).

### 6. Classificação de produto e enquadramento em grupo de produtos
Para perguntas sobre em qual código (W/P/N) um produto se enquadra — especialmente goma resina,
breu, terebintina e outros derivados de resina, que caem na família N7 — use
`references/classificacao-de-produtos.md`.

### 7. Escolha e aplicação do sistema de controle (Transferência/Porcentagem/Crédito)
Explique as diferenças: Transferência aplica a menor declaração de entrada à saída (Seção 9); Porcentagem
permite declarar uma proporção do volume, com restrições de uso (Seção 10); Crédito usa uma conta de
crédito de volume, permitindo desacoplar temporalmente entrada e saída (Seção 11). Verifique elegibilidade
de cada sistema para o grupo de produto e material em questão antes de recomendar um.

## Regras gerais para todo o trabalho desta skill

- Nunca invente número de cláusula ou texto normativo — sempre confira no arquivo de referência da
  seção correspondente antes de citar.
- Nunca associe o conteúdo produzido a uma empresa, marca ou pessoa real específica; use placeholders
  genéricos como "a Organização", "o empreendimento" ou "[Nome da Empresa]" quando o usuário não
  fornecer esses dados, e evite reproduzir dados reais em qualquer artefato desenhado para ser
  reutilizável por terceiros.
- Sempre identifique o sistema de controle e o modelo de certificado antes de aplicar um checklist de
  cláusulas.
- Deixe claro quando uma decisão (classificação de severidade de NC, aceitação de evidência, prazo de
  correção) é prerrogativa da certificadora acreditada, e não desta skill.
- Para produzir documentos formais (relatório de diagnóstico, plano de ação, checklist preenchido) como
  arquivo entregável, use a skill `docx` ou `xlsx` conforme o formato mais adequado ao conteúdo depois de
  reunir o conteúdo técnico com esta skill.
