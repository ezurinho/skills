---
name: ig-perfil-comunicacao
description: Gera o perfil de comunicação de um influenciador do Instagram — consolida análises de ganchos, vocabulário, storytelling e retenção num documento Markdown prescritivo e reutilizável para escrever copy na voz do criador. Dispara em: "perfil de comunicação", "perfil de voz", "guia de estilo", "juntar análises", "escrever copy no estilo de", "consolidar análise".
---

# Skill: ig-perfil-comunicacao

## O que esta skill faz

Pega dimensões de análise de vídeos de um influenciador (ganchos, vocabulário, storytelling, retenção) e sintetiza tudo num único **perfil de comunicação** — um documento Markdown prescritivo, autossuficiente e reutilizável. O perfil é uma ferramenta: ele pode ser colado numa conversa nova (sem acesso às transcrições nem às outras skills) para guiar a reescrita de qualquer copy na voz daquele criador.

---

## Passo 0 — Carregar a lente de plataforma

Antes de qualquer análise ou síntese, leia o skill `ig-contexto`. Ele define a régua certa: o que funciona no Instagram BR não é o que funciona num texto formal. Toda avaliação de traços do criador passa por essa lente.

---

## Passo 1 — Entender o input

O input chega de dois jeitos:

### A) Análises já prontas
O usuário trouxe os resultados das skills `ig-analise-ganchos`, `ig-analise-retencao`, `ig-analise-storytelling` e `ig-analise-vocabulario`. Vá direto para o **Passo 3 — Síntese**.

### B) Transcrições brutas (sem análises prévias)
O usuário trouxe texto de transcrições ou apontou uma pasta com arquivos `.txt`.

Se pasta, leia os arquivos:
```bash
cat /caminho/para/pasta/*.txt
```

Então execute as quatro dimensões de análise antes de sintetizar (Passo 2).

---

## Passo 2 — Produzir as quatro análises (só se input for transcrições brutas)

Execute mentalmente cada dimensão aplicando a lente do `ig-contexto`:

**Ganchos** — Para cada transcrição: isole as primeiras 1–3 frases, classifique o tipo de gancho, explique o mecanismo, identifique padrões repetidos.

**Retenção** — Identifique lacunas de curiosidade, pattern interrupts, re-ganchos, cliffhangers, listas numeradas, loops, CTAs de fechamento. Mapeie o que o criador usa sistematicamente.

**Storytelling** — Identifique a estrutura narrativa dominante, uso de personagens e exemplos concretos, loops abertos/fechados, batidas emocionais, equilíbrio específico/abstrato.

**Vocabulário** — Liste gírias, bordões e expressões recorrentes; forme de tratamento; complexidade sintática; palavrões; referências culturais; intensificadores.

> **Regra de consistência:** traço que aparece uma vez é acidente. O que se repete em vários vídeos é assinatura. Só entra no perfil o que é sistemático.

---

## Passo 3 — Síntese e resolução de sobreposições

Antes de escrever o perfil:

1. **Listar todos os traços** encontrados nas quatro dimensões
2. **Eliminar duplicatas** — cada traço entra uma única vez, na seção onde tem mais força
3. **Priorizar o que diferencia** — o que é inconfundível nessa voz vs. o que qualquer criador de nicho parecido faria
4. **Separar padrões de exceções** — só entra o que é sistemático
5. **Selecionar citações literais** — pelo menos 2–3 exemplos reais por seção como âncoras de calibração

---

## Passo 4 — Escrever o perfil

Use o template abaixo. Substitua os colchetes com conteúdo real. Não deixe seção vazia — se não há dado suficiente, diga explicitamente o que não foi possível determinar e por quê.

---

```markdown
# Perfil de Comunicação — [Nome do Criador]

> Documento gerado a partir de [N] transcrições de vídeos.
> Uso: cole este perfil numa conversa nova junto de qualquer copy para reescrever na voz deste criador.

---

## 1. Resumo da Voz

[3–5 frases que capturam a essência da comunicação deste criador. Tom, posicionamento, relação com audiência, e o que o torna reconhecível. Escrito como se fosse uma briefing rápido para um redator que nunca o viu.]

---

## 2. Princípios da Voz

Regras curtas, cada uma com seu porquê. São os mandamentos da voz — o que nunca pode faltar.

| # | Regra | Por quê funciona |
|---|-------|-----------------|
| 1 | [regra curta, acionável] | [razão estratégica] |
| 2 | ... | ... |
| 3 | ... | ... |
| 4 | ... | ... |
| 5 | ... | ... |

---

## 3. Gancho e Abertura

**Tipo dominante:** [categoria de gancho mais usada]

**Fórmula de abertura:** [descreva o padrão em 1–2 frases — o que quase sempre aparece nos primeiros segundos]

**Exemplos literais:**
- "[citação exata de abertura 1]"
- "[citação exata de abertura 2]"
- "[citação exata de abertura 3]"

**O que NUNCA fazer na abertura:**
- [anti-padrão 1]
- [anti-padrão 2]

---

## 4. Vocabulário e Tom

**Forma de tratamento:** [como chama a audiência + tom]

**Gírias e linguagem informal recorrente:**
- "[expressão]" — [função/contexto]
- "[expressão]" — [função/contexto]

**Bordões (aparecem em múltiplos vídeos):**
- "[bordão]" — [frequência estimada + função]
- "[bordão]" — [frequência estimada + função]

**Complexidade sintática:** [frases curtas/longas, parataxe/subordinação, ritmo]

**Palavrões/linguagem forte:** [usa/não usa + frequência + função]

**Referências culturais recorrentes:** [tipos de referência + exemplos]

**Evitar sempre:**
- [palavra, expressão ou registro que destoa da voz]
- [palavra, expressão ou registro que destoa da voz]
- [tom ou estilo incompatível]

---

## 5. Estrutura Narrativa

**Estrutura dominante:** [ex: Problema → Solução, Jornada pessoal, Lista com tese central]

**Uso de personagens:** [como o criador se posiciona + uso de terceiros]

**Exemplos concretos:** [usa muito/pouco, tipo de âncoras preferidas — dados, nomes, valores]

**Loop:** [como abre e fecha expectativas — padrão]

**Batida emocional típica:** [qual emoção domina + em qual momento do vídeo]

**Exemplos literais de storytelling:**
- "[trecho que exemplifica o jeito de contar]"
- "[trecho que exemplifica o jeito de contar]"

---

## 6. Retenção e Ritmo

**Mecanismos dominantes:** [lista dos recursos mais usados]

**Estrutura típica do meio do vídeo:** [o que acontece entre o gancho e o fechamento]

**CTA padrão:** [como costuma fechar — pedido, pergunta, loop]

**Ritmo:** [velocidade, densidade de informação, pausa dramática — como é o fluxo]

**Exemplos literais de retenção:**
- "[trecho que mostra mecanismo de retenção]"
- "[trecho que mostra mecanismo de retenção]"

---

## 7. Banco de Exemplos Literais

Citações âncora para calibrar qualquer reescrita. Use como régua: se o texto novo não soa como esses exemplos, ainda não está na voz.

### Abertura
> "[exemplo completo de abertura forte]"

### Meio — transição/retenção
> "[exemplo de passagem que segura atenção]"

### Fechamento/CTA
> "[exemplo de como conclui e convoca ação]"

### Voz — trecho que concentra todos os traços
> "[trecho que melhor representa a voz completa do criador]"

---

## 8. Como Aplicar a uma Copy

### Passo a passo

1. **Leia o resumo da voz** (seção 1) para ter a imagem mental do criador
2. **Monte a abertura** seguindo a fórmula da seção 3 — o gancho é inegociável
3. **Aplique os princípios** (seção 2) como checklist enquanto escreve
4. **Substitua palavras formais** pelas gírias e bordões da seção 4
5. **Estruture o meio** conforme a narrativa dominante da seção 5
6. **Feche com o CTA padrão** da seção 6
7. **Passe no checklist** abaixo antes de entregar

### Checklist de Conformidade

Marque cada item antes de considerar a copy aprovada:

- [ ] A abertura para o scroll em menos de 3 segundos (gancho presente)
- [ ] A forma de tratamento está correta (ex: "você", "galera")
- [ ] Pelo menos [N] bordões/expressões recorrentes do criador aparecem naturalmente
- [ ] Nenhuma palavra da lista "evitar" está presente
- [ ] A estrutura narrativa segue o padrão dominante
- [ ] Existe pelo menos um exemplo concreto/específico (número, nome, situação real)
- [ ] O fechamento tem CTA no estilo do criador
- [ ] Lido em voz alta soa como o criador falando, não como texto escrito

---

*Gerado por ig-perfil-comunicacao | [data]*
```

---

## Passo 5 — Salvar o arquivo

Determine o nome do arquivo:
- Se o usuário especificou um nome no prompt, use esse nome (adicione `.md` se não tiver)
- Caso contrário, use `perfil-comunicacao-<nome-do-criador>.md` em minúsculas com hífens

Salve no diretório atual usando o Write tool. Informe o caminho completo onde foi salvo.

---

## Regras de qualidade

**Prescritivo, não descritivo.** Não escreva "o criador usa frases curtas". Escreva "use frases de no máximo 12 palavras — frases longas diluem o impacto".

**Ancorado em evidência.** Cada afirmação deve ter pelo menos um exemplo literal tirado das transcrições. Sem citação, não entra.

**Autossuficiente.** O perfil deve funcionar colado numa conversa nova, sem acesso às transcrições, sem as outras skills. Quem ler o perfil deve conseguir escrever na voz do criador sem precisar de nada mais.

**Sem sobreposição.** Se um traço aparece em mais de uma dimensão, escolha a seção onde ele tem mais força e coloque apenas lá.
