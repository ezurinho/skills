---
name: ig-analise-vocabulario
description: Analisa o jeito de falar do criador — gírias, bordões, formas de tratamento, complexidade das frases, palavrões, referências culturais, expressões recorrentes. Use com transcrições ou pasta.
---

# Análise de Vocabulário

Leia primeiro o skill `ig-contexto` para calibrar a régua certa antes de analisar.

## O que este skill faz

Analisa a **linguagem e o estilo de fala** do criador — o vocabulário, o tom, as expressões recorrentes, a complexidade sintática. O objetivo é entender a "voz" do criador: o que é inconfundível nele, o que cria proximidade com a audiência.

## Como receber o input

**Opção A — texto direto:**
O usuário cola uma ou mais transcrições. Analise cada uma.

**Opção B — pasta de transcrições:**
O usuário aponta uma pasta. Leia todos os `.txt`, junte e analise os padrões do conjunto — aqui o valor está nos padrões repetidos, não em um vídeo isolado.

```bash
cat /caminho/para/pasta/*.txt
```

## Processo de análise

### 1. Formas de tratamento

- Como o criador chama a audiência? ("você", "galera", "pessoal", nome de nicho específico)
- Tom: íntimo, professoral, de igual para igual, aspiracional?
- Muda o tratamento ao longo do vídeo?

### 2. Gírias e linguagem informal

Liste as gírias, expressões coloquiais e palavras do momento que aparecem. Para cada:
- É amplamente conhecida ou de nicho específico?
- Soa natural ou forçado no contexto?
- Qual subcultura ela sinaliza? (tech, empreendedorismo, finanças, internet BR geral)

### 3. Bordões e expressões recorrentes

Palavras ou frases que aparecem em múltiplos vídeos. São a "assinatura verbal" do criador.
- Liste com frequência estimada
- Explicite a função: credibilidade, proximidade, humor, ênfase, transição

### 4. Complexidade sintática

- Frases curtas e diretas, ou longas e elaboradas?
- Usa subordinadas encadeadas ou parataxe (frases simples justapostas)?
- O nível de complexidade é consistente com o público esperado?

### 5. Vocabulário técnico vs. popular

- Usa jargão do nicho (tech, negócios, IA)? Como introduz termos difíceis?
- Simplifica conceitos complexos? Com quais recursos (analogia, exemplo, metáfora)?
- Há um equilíbrio entre credibilidade técnica e acessibilidade?

### 6. Palavrões e linguagem forte

- Usa palavrões? Com que frequência e em quais contextos?
- Tem função (ênfase, humor, proximidade) ou é ruído?
- Coerente com o posicionamento da marca pessoal?

### 7. Referências culturais

- Memes, eventos recentes, personagens públicos, filmes, séries
- Quão datadas são as referências? (evergreen vs. moment-specific)
- Conectam com a audiência ou podem alienar?

### 8. Palavras de ênfase e intensificadores

- "Cara", "sério", "de verdade", "absurdo", "incrível", "muito louco"
- Qual é o "jeito de enfatizar" do criador?

## Formato de saída

```
## Análise de Vocabulário

### Forma de tratamento
[como chama a audiência + tom + exemplos]

### Gírias e linguagem informal
[lista com exemplos reais e contexto]

### Bordões e expressões recorrentes
| Expressão | Frequência | Função |
|-----------|-----------|--------|
| "..."     | alta/média | ... |

### Complexidade sintática
[curto/longo + padrão + exemplos]

### Vocabulário técnico vs popular
[equilíbrio + recursos de simplificação + exemplos]

### Palavrões
[uso + função + frequência]

### Referências culturais
[lista + datação + conexão com audiência]

### Voz do criador — síntese
[o que é inconfundível nessa linguagem, o que cria a identidade verbal]

### Ponto forte
[o que o vocabulário faz bem pela conexão com audiência]

### Oportunidade
[o que poderia ser mais consistente ou eficaz]
```

Cite as palavras e expressões exatas das transcrições. Generalizar a linguagem de alguém sem citar o que eles disseram não tem valor.
