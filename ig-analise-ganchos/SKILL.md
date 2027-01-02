---
name: ig-analise-ganchos
description: Analisa os ganchos e aberturas dos Reels — primeiros segundos, tipo de gancho, por que para o scroll, padrões repetidos do criador. Use com transcrições ou pasta de transcrições.
---

# Análise de Ganchos — Primeiros Segundos

Leia primeiro o skill `ig-contexto` para calibrar a régua certa antes de analisar.

## O que este skill faz

Foca exclusivamente nos **primeiros 2–4 segundos** de cada vídeo (as primeiras 1–3 linhas da transcrição). Identifica o tipo de gancho, explica o mecanismo psicológico que o faz funcionar e mapeia os padrões que o criador repete.

## Como receber o input

**Opção A — texto direto:**
O usuário cola uma ou mais transcrições no prompt. Analise cada uma.

**Opção B — pasta de transcrições:**
O usuário aponta uma pasta. Leia todos os arquivos `.txt` da pasta, junte o conteúdo e analise os padrões do conjunto — não vídeo a vídeo, mas os padrões recorrentes do criador.

Para ler a pasta, use o Bash tool:
```bash
cat /caminho/para/pasta/*.txt
```

## Processo de análise

### 1. Extrair os ganchos
Para cada transcrição, isole as primeiras 1–3 frases. Essas são as que foram ditas nos primeiros segundos do vídeo.

### 2. Classificar cada gancho

| Tipo | Sinal na transcrição |
|------|----------------------|
| **Afirmação provocativa** | Diz algo contraintuitivo ou que desafia crença comum |
| **Promessa de entrega** | "Vou te mostrar", "você vai aprender", promete resultado claro |
| **Curiosidade incompleta** | Começa uma história ou dado sem resolver |
| **Identificação** | Espelha situação/sentimento da audiência ("se você já...") |
| **Dado/número chocante** | Estatística, percentual, valor que surpreende |
| **Pergunta direta** | Faz pergunta retórica ou real para a audiência |
| **Urgência/escassez** | Algo que o espectador não pode perder |

### 3. Explicar o mecanismo
Para cada gancho: por que esse tipo de abertura para o scroll? Qual gatilho psicológico ativa?

### 4. Mapear padrões recorrentes
Quais tipos de gancho aparecem mais? O criador tem uma "assinatura de abertura"? Varia ou é previsível?

## Formato de saída

```
## Ganchos Identificados

### [Transcrição / Vídeo N]
**Abertura:** "[primeiras palavras exatas]"
**Tipo:** [categoria]
**Mecanismo:** [por que funciona]

---

## Padrões do Criador

**Tipo dominante:** [...]
**Variação:** [alto/médio/baixo — e o que isso significa]
**Assinatura:** [o que é recorrente nas aberturas]
**Ponto forte:** [o que funciona bem]
**Oportunidade:** [o que poderia ser mais forte]
```

Seja específico. Use as palavras exatas da transcrição. Nada genérico.
