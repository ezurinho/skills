---
type: Skill
name: aud-rel-02-revisao-envio-preliminar
description: Revisar e autorizar o envio do relatório preliminar para manifestação.
status: draft
generated:
  by: human:unidade-inteligencia-cge-mt
  at: 2026-08-26T00:00:00-04:00
stale_after: 2027-01-01
---

# aud-rel-02-revisao-envio-preliminar

## Resultado obrigatório

Produza **D11 — Relatório Preliminar Revisado e Registro de Envio**.

## Procedimento essencial

Revisor distinto verifica completude, coerência, rastreabilidade, linguagem e sigilo. Submeta ao H4. Registre versão, destinatários, meio, data e prazo.

## Procedimento operacional

1. Revisor distinto aplica o checklist ao D10 e reconcilia conteúdo com D2, D5, D7, D8 e D9.
2. Verifique o resumo executivo contra o corpo e confirme que finalidade, escopo, resultados, números e recomendações são completos, concisos e reconciliados.
3. Aplique `aud-rel-comunicacao-clara-construtiva` e seu checklist ao resumo, títulos, achados, recomendações e comunicação de envio; verifique também limitações, dados protegidos, anexos, numeração, versão e ausência de marcas internas indevidas.
4. Devolva falha material à skill de origem e repita a revisão da versão corrigida; ajuste exclusivamente editorial deve ficar documentado.
5. Submeta a versão fechada ao H4 e registre `aprovar_e_autorizar_envio` (Aprovar e autorizar envio preliminar), `devolver` (Devolver para correção), `suspender` (Suspender decisão ou envio) ou `rejeitar_envio` (Rejeitar envio preliminar). Em `devolver`, registre exatamente um motivo: `corrigir_relatorio_preliminar`, `corrigir_achado_ou_recomendacao`, `corrigir_avaliacao`, `corrigir_evidencia`, `corrigir_programa`, `corrigir_questao_ou_criterio` ou `recompor_risco_ou_norma`. Sem o primeiro código, não envie.
6. Após H4 `aprovar_e_autorizar_envio`, registre em D11 destinatários, meio, data, prazo, instruções de manifestação e prova de ciência.

## Cadeia

Predecessora: `aud-rel-01-sintese-relatorio-preliminar`. Sucessora: `aud-rel-03-analise-manifestacao-unidade-auditada`.

## Regras comuns

A decisão humana prevalece sobre a IA. Use normas vigentes como obrigação; minutas e referenciais externos são subsidiários. Preserve rastreabilidade, supervisão, papéis de trabalho, confidencialidade e versões. Consulte [Requisitos Institucionais Transversais](/references/bases/requisitos-institucionais-transversais.md).

## Entradas obrigatórias

D10 e D0–D9 para conferência.

## Saídas e critérios de aceite

D11 com decisão H4 `aprovar_e_autorizar_envio` e envio comprovado. O registro deve identificar responsável, data, versão, referências aos depósitos anteriores e decisão humana aplicável.

## Controles e exceções

Não envie sem H4 `aprovar_e_autorizar_envio`. Falha ou condição material exige `devolver` ou `suspender` e nova decisão depois do saneamento; `rejeitar_envio` impede o envio e exige deliberação humana. Registre prazo, destinatários e prova de ciência. Erro de destinatário, falha de entrega ou alteração posterior invalida o registro até saneamento humano.

## Referência específica

Aplique o [Checklist de Revisão do Relatório](/references/bases/checklist-de-revisao-do-relatorio.md), adaptando o estado preliminar, e o [Checklist de Comunicação Clara, Assertiva e Construtiva](/references/bases/checklist-de-comunicacao-clara-assertiva-e-construtiva.md).

## Modelo operacional

Use `D11` e o(s) modelo(s) `22. Modelo D11 Revisão e Envio Preliminar.md` em `../../../../Auditoria Assistida por IA/04. Modelos de Artefatos/`. Consulte também o [Mapa Metodológico D0–D13](/methods/mapa-metodologico-d0-a-d13.md).
