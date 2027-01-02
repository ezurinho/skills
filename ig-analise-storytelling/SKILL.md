---
name: ig-analise-storytelling
description: Analisa a construção narrativa dos Reels — arco da história, personagens, loops abertos, estrutura de argumento, batidas emocionais, específico vs abstrato. Use com transcrições ou pasta.
---

# Análise de Storytelling

Leia primeiro o skill `ig-contexto` para calibrar a régua certa antes de analisar.

## O que este skill faz

Analisa como o criador **constrói narrativa e argumento** — o esqueleto que sustenta o conteúdo. Não é sobre o tema do vídeo, é sobre como a história ou o raciocínio é montado para criar impacto.

## Como receber o input

**Opção A — texto direto:**
O usuário cola uma ou mais transcrições. Analise cada uma.

**Opção B — pasta de transcrições:**
O usuário aponta uma pasta. Leia todos os `.txt`, junte e analise os padrões do conjunto.

```bash
cat /caminho/para/pasta/*.txt
```

## Processo de análise

### 1. Identificar a estrutura narrativa

Qual esqueleto o vídeo usa?

| Estrutura | Sinal |
|-----------|-------|
| **Problema → Solução** | Apresenta dor/problema, depois resolve |
| **Jornada pessoal** | "Eu fiz X, aconteceu Y, aprendi Z" |
| **Antes/Depois** | Contraste entre dois estados |
| **Lista** | N itens sequenciais com lógica interna |
| **Tese + Argumentos** | Afirmação central + evidências |
| **Caso/Exemplo + Lição** | História concreta que ilustra princípio |
| **Paradoxo** | "Parece X, mas na verdade é Y" |
| **Revelação progressiva** | Camadas de informação que aumentam impacto |

### 2. Uso de personagens e exemplos

- O criador usa a **si mesmo** como personagem? (primeira pessoa, vivência)
- Usa **terceiros** (clientes, conhecidos, famosos)?
- Os exemplos são **concretos** (nomes, valores, situações específicas) ou **abstratos** (genéricos, sem âncora)?
- Os exemplos são **identificáveis** para a audiência-alvo?

### 3. Loops abertos e payoffs

- O vídeo abre uma expectativa e a entrega no fim? (loop fechado)
- Deixa algo em aberto propositalmente? (loop aberto — induz salvar, voltar, comentar)
- O payoff está na altura do setup? (frustração se prometer muito e entregar pouco)

### 4. Batidas emocionais

Storytelling que prende usa emoção antes de lógica. Identifique:
- Qual emoção é ativada no início? (medo, curiosidade, raiva, esperança, identificação)
- Há variação emocional ao longo do vídeo?
- A emoção serve ao argumento ou é só ornamento?

### 5. Específico vs. Abstrato

Conteúdo abstrato não prende. Conteúdo específico cria realidade.
- O criador ancora ideias com dados, nomes, valores concretos?
- Ou fica em generalidades ("muita gente faz isso", "é muito importante")?

### 6. Estrutura de argumento

Para vídeos educativos/informativos:
- A lógica é clara de seguir?
- Há hierarquia (ideia principal → suporte)?
- As transições entre pontos são naturais?

## Formato de saída

```
## Análise de Storytelling

### [Transcrição / Vídeo N]
**Estrutura:** [tipo identificado]
**Uso de personagem:** [como o criador se posiciona na história]
**Exemplo mais forte:** "[trecho exato]" — [por que funciona]
**Batida emocional principal:** [emoção + momento]
**Específico vs abstrato:** [predominância + exemplo]
**Loop:** [aberto/fechado + efeito]

---

## Padrões do Criador

**Estrutura favorita:** [...]
**Relação com exemplos concretos:** [usa bem/usa pouco/exagera]
**Assinatura narrativa:** [o que é único e reconhecível no jeito de contar]
**Ponto forte:** [o que o criador domina em storytelling]
**Oportunidade:** [onde a narrativa perde força]
```

Cite trechos reais. Análise sem evidência é opinião, não dado.
