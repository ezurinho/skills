---
name: ig-analise-retencao
description: Analisa o que segura o espectador do início ao fim — pattern interrupts, lacunas de curiosidade, re-ganchos, cliffhangers, ritmo, CTA de fechamento. Use com transcrições ou pasta.
---

# Análise de Retenção

Leia primeiro o skill `ig-contexto` para calibrar a régua certa antes de analisar.

## O que este skill faz

Analisa **o corpo e o fechamento** de cada vídeo — tudo que acontece depois do gancho e antes do CTA final. O objetivo é entender como o criador segura a atenção e maximiza o completion rate.

## Como receber o input

**Opção A — texto direto:**
O usuário cola uma ou mais transcrições. Analise cada uma.

**Opção B — pasta de transcrições:**
O usuário aponta uma pasta. Leia todos os `.txt`, junte e analise os padrões do conjunto.

```bash
cat /caminho/para/pasta/*.txt
```

## Processo de análise

### 1. Mapear a estrutura de atenção

Divida mentalmente cada transcrição em três partes:
- **Abertura (0–20%)** — gancho já tratado pela skill de ganchos; aqui verifique se há promessa explícita do que vem
- **Meio (20–80%)** — onde a retenção é mais difícil; identifique os mecanismos usados
- **Fechamento (80–100%)** — resolução, CTA, loop de volta ao início

### 2. Identificar mecanismos de retenção

Para cada transcrição, marque o que aparece:

**Lacuna de curiosidade**
- Promessa feita no início que só é entregue no final
- Pergunta aberta que fica sem resposta por um tempo
- "Mas antes disso..." / "Só que tem um detalhe..."

**Pattern interrupt**
- Na transcrição: mudança brusca de assunto, tom ou velocidade
- Palavras de virada: "Mas peraí", "Só que...", "Aí eu descobri", "O problema é..."

**Re-gancho no meio**
- Nova afirmação provocativa ou dado no meio do vídeo
- Reativação da atenção com nova promessa

**Cliffhanger**
- História interrompida antes da resolução
- "E aí aconteceu uma coisa que eu não esperava"
- Revelação adiada

**Lista com número**
- "3 razões", "5 erros", "2 coisas que" — o usuário fica para completar

**Especificidade que ancora**
- Nomes, valores, datas, lugares concretos — criam realidade e prendem atenção

**Loop/replay inducer**
- Final que remete ao início ou que não fecha completamente
- Cria sensação de que vale assistir de novo

**CTA de fechamento**
- Como o criador fecha: pergunta, pedido de comentário, salvar, seguir
- Existe transição clara do conteúdo para o CTA?

### 3. Avaliar o arco de tensão

O vídeo mantém tensão do início ao fim, ou cai no meio? A promessa do gancho é cumprida no fechamento?

### 4. Padrões do criador

Quais mecanismos são mais usados? O criador tem sequências típicas de retenção?

## Formato de saída

```
## Análise de Retenção

### [Transcrição / Vídeo N]
**Promessa do gancho:** [o que foi prometido]
**Mecanismos usados:** [lista]
**Ponto mais forte de retenção:** [momento específico, com trecho]
**Fechamento/CTA:** [como termina]
**Promessa cumprida?** [sim/parcialmente/não — e impacto]

---

## Padrões do Criador

**Mecanismos dominantes:** [...]
**Estrutura típica:** [como o criador organiza o meio dos vídeos]
**Ponto forte de retenção:** [o que funciona bem]
**Gap de retenção:** [onde os vídeos perdem atenção — se identificável]
**CTA padrão:** [como costuma fechar]
```

Use trechos exatos das transcrições como evidência.
