---
type: Skill
name: aud-pla-01-recepcao-formalizacao
description: Receber e formalizar um objeto de auditoria autorizado, antes de qualquer análise substantiva.
status: draft
generated:
  by: human:unidade-inteligencia-cge-mt
  at: 2026-08-26T00:00:00-04:00
stale_after: 2027-01-01
---

# aud-pla-01-recepcao-formalizacao

## Resultado obrigatório

Produza **D0 — Termo de Recepção e Formalização**.

## Procedimento essencial

Confirme demanda, competência, objeto, equipe, supervisor, restrições, independência e ordem de serviço. Submeta ao H0 — aceite humano.

## Procedimento operacional

1. Identifique demanda, processo, autoridade solicitante e ato que autoriza o trabalho.
2. Delimite objeto, unidade, período, produto esperado e prazo sem antecipar escopo técnico ainda não aprovado.
3. Confirme competência institucional, disponibilidade mínima da equipe e supervisor designado.
4. Colha declarações de independência; registre ameaça, salvaguarda ou impedimento por integrante.
5. Complete D0, controle a versão e submeta ao H0. Registre exatamente um código: `aceitar` (Aceitar), `devolver` (Devolver para complementação), `suspender` (Suspender decisão) ou `rejeitar` (Rejeitar objeto).

## Cadeia

Predecessora: `nenhuma`. Sucessora: `aud-pla-02-entendimento-riscos-normas`.

## Regras comuns

A decisão humana prevalece sobre a IA. Use normas vigentes como obrigação; minutas e referenciais externos são subsidiários. Preserve rastreabilidade, supervisão, papéis de trabalho, confidencialidade e versões. Consulte [Requisitos Institucionais Transversais](/references/bases/requisitos-institucionais-transversais.md).

## Entradas obrigatórias

Demanda ou OS; competência; objeto; unidade; prazo; equipe; supervisor; declarações de independência.

## Saídas e critérios de aceite

H0 com decisão `aceitar`. O registro deve identificar responsável, data, versão, referência de que D0 é o depósito inicial e decisão humana aplicável.

## Controles e exceções

Recuse avanço sem `aceitar`; use `suspender` para impedimento ou incerteza ainda sob análise, `devolver` para complementação e `rejeitar` quando o objeto não deva ser aceito. Após saneamento de condição pendente, registre nova decisão. Urgência não substitui H0.

## Modelo operacional

Use `D0` e o(s) modelo(s) `17. Modelo D0 Termo de Recepção e Formalização.md` em `../../../../Auditoria Assistida por IA/04. Modelos de Artefatos/`. Consulte também o [Mapa Metodológico D0–D13](/methods/mapa-metodologico-d0-a-d13.md).
