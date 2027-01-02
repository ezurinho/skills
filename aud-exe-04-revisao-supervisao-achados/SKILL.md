---
type: Skill
name: aud-exe-04-revisao-supervisao-achados
description: Revisar achados e recomendações e submetê-los à aprovação humana.
status: draft
generated:
  by: human:unidade-inteligencia-cge-mt
  at: 2026-08-26T00:00:00-04:00
stale_after: 2027-01-01
---

# aud-exe-04-revisao-supervisao-achados

## Resultado obrigatório

Produza **D9 — Parecer de Revisão e Conjunto Preliminar Aprovado**.

## Procedimento essencial

Revisor distinto confere D4–D8, evidência, SCCE, proporcionalidade, cobertura e sigilo. Submeta ao H3. Não avance com pendência material.

## Procedimento operacional

1. Assegure independência prática do revisor em relação à redação submetida e registre identidade e data.
2. Reconcilie D4–D8: critérios, testes, evidências, classificações, achados e recomendações devem formar cadeia completa.
3. Aplique integralmente o checklist de revisão por item; teste suporte da causa, efeito, severidade e proporcionalidade da recomendação.
4. Registre por item se está sem pendência ou se exige correção; documente nota, responsável e evidência do saneamento, sem tratar “aprovado com ajuste” como decisão final do portão.
5. Repita a revisão dos itens devolvidos e registre no H3 `aprovar` (Aprovar), `devolver` (Devolver para correção) ou `suspender` (Suspender decisão); preserve as versões no D9. Condição pendente não é aprovação.

## Cadeia

Predecessora: `aud-exe-03-achados-recomendacoes-preliminares`. Sucessora: `aud-rel-01-sintese-relatorio-preliminar`.

## Regras comuns

A decisão humana prevalece sobre a IA. Use normas vigentes como obrigação; minutas e referenciais externos são subsidiários. Preserve rastreabilidade, supervisão, papéis de trabalho, confidencialidade e versões. Consulte [Requisitos Institucionais Transversais](/references/bases/requisitos-institucionais-transversais.md).

## Entradas obrigatórias

D4–D8 e PTs.

## Saídas e critérios de aceite

D9 com decisão H3 `aprovar`, sem pendência material. O registro deve identificar responsável, data, versão, referências aos depósitos anteriores e decisão humana aplicável.

## Controles e exceções

Revisor não deve apenas confirmar sua própria redação; item sem evidência, critério ou resposta à questão exige `devolver` ou `suspender` e nova decisão depois do saneamento. Discordância técnica não resolvida deve ser escalada e registrada, não decidida silenciosamente pela IA.

## Referência específica

Aplique o [Checklist de Revisão de Achados](/references/bases/checklist-de-revisao-de-achados.md).

## Modelo operacional

Use `D9` e o(s) modelo(s) `07. Modelo de Parecer de Revisão de Achados.md` em `../../../../Auditoria Assistida por IA/04. Modelos de Artefatos/`. Consulte também o [Mapa Metodológico D0–D13](/methods/mapa-metodologico-d0-a-d13.md).
