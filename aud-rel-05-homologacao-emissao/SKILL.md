---
type: Skill
name: aud-rel-05-homologacao-emissao
description: Revisar, homologar e emitir o relatório final, encerrando o fluxo.
status: draft
generated:
  by: human:unidade-inteligencia-cge-mt
  at: 2026-08-26T00:00:00-04:00
stale_after: 2027-01-01
---

# aud-rel-05-homologacao-emissao

## Resultado obrigatório

Produza **Relatório Final Homologado e Emitido**.

## Procedimento essencial

Revisor distinto confere D0–D13. Submeta ao H5. Registre assinatura, versão, processo, destinatários, meio e data. A IA não substitui a autoridade.

## Procedimento operacional

1. Revisor distinto aplica os checklists técnico e comunicacional ao D13 e verifica cadeia D0–D13, H0–H4, manifestação da unidade auditada, resumo executivo e resolução das pendências.
2. Confirme versão, número/processo, classificação de acesso, dados protegidos, anexos e autoridade competente.
3. Registre no parecer se o relatório está sem pendência ou deve retornar; ajuste menor deve estar efetivamente incorporado antes do H5 e não constitui resultado final condicionado.
4. Submeta D13 ao H5. A autoridade registra `homologar_e_autorizar_emissao` (Homologar e autorizar emissão final), `devolver` (Devolver para correção), `rejeitar_homologacao` (Rejeitar homologação) ou `suspender` (Suspender decisão ou emissão); a IA apenas prepara e registra a decisão recebida.
5. Somente depois de H5 `homologar_e_autorizar_emissao`, preencha o registro terminal associado ao D13: autoridade e decisão de homologação, número e versão emitidos, assinatura, processo, destinatários autorizados, meio, data/hora, responsável e prova verificável de emissão/recebimento. Não crie D14. Este registro encerra o projeto.

## Cadeia

Predecessora: `aud-rel-04-relatorio-final`. Sucessora: `nenhuma`.

## Regras comuns

A decisão humana prevalece sobre a IA. Use normas vigentes como obrigação; minutas e referenciais externos são subsidiários. Preserve rastreabilidade, supervisão, papéis de trabalho, confidencialidade e versões. Consulte [Requisitos Institucionais Transversais](/references/bases/requisitos-institucionais-transversais.md).

## Entradas obrigatórias

D0–D13, checklist final e dados de registro.

## Saídas e critérios de aceite

H5 com decisão `homologar_e_autorizar_emissao` documentada; relatório assinado, registrado e emitido. O registro terminal deve vincular D13, decisão humana, responsável, data/hora, versão e prova verificável de emissão/recebimento, sem criar D14.

## Controles e exceções

Pendência ou condição material exige `devolver` ou `suspender` e nova decisão; `rejeitar_homologacao` impede emissão. IA não assina, homologa ou define destinatário institucional por conta própria. Falha de emissão deve ser saneada e registrada; não cria fase de monitoramento.

## Referência específica

Aplique o [Checklist de Revisão do Relatório](/references/bases/checklist-de-revisao-do-relatorio.md) e o [Checklist de Comunicação Clara, Assertiva e Construtiva](/references/bases/checklist-de-comunicacao-clara-assertiva-e-construtiva.md).

## Modelo operacional

Use `Relatório emitido` e os modelos `12. Modelo de Parecer de Revisão do Relatório.md` e `25. Modelo de Registro Terminal de Homologação e Emissão.md` em `../../../../Auditoria Assistida por IA/04. Modelos de Artefatos/`. Consulte também o [Mapa Metodológico D0–D13](/methods/mapa-metodologico-d0-a-d13.md).
