# LLM Batch Q&A Pipeline

Pipeline em Python que processa texto em lote com a API do Google Gemini, com dois casos de uso: **responder perguntas de negócio** e **classificar sentimento de feedbacks de clientes**. Tudo com tratamento de falhas, métricas por chamada, resultados em `.csv` e análise com Pandas.

> Contexto de negócio: IA aplicada a pequenas empresas — um consultor virtual respondendo dúvidas frequentes (marketing, automação, chatbots) e a análise automática do que os clientes de um e-commerce estão dizendo.

## Caso de uso 1 — Q&A em lote

```
lista Python → perguntas.txt → API Gemini → resultados.csv → análise Pandas
   (01)            (02)           (03)          (03)             (04)
```

1. **`01_gerar_perguntas.py`** — grava uma lista de perguntas em `perguntas.txt`
2. **`02_ler_perguntas.py`** — lê o `.txt` de volta para uma lista Python (limpando `\n`)
3. **`03_obter_respostas.py`** — envia cada pergunta ao Gemini e salva `resultados.csv` com:
   - `pergunta`, `resposta`, `tempo_s` (latência), `tamanho_resposta`, `erro`
4. **`04_analise_pandas.py`** — lê o CSV com Pandas e reporta: taxa de sucesso/falha, tempo médio e total do lote, resposta mais longa e quais perguntas precisam de reprocessamento

## Caso de uso 2 — Classificação de sentimento

```
reviews.csv → API Gemini (few-shot) → validação da saída → reviews_classificados.csv
                                (05)
```

5. **`05_classificar_sentimento.py`** — lê 40 feedbacks de clientes de um e-commerce (`reviews.csv`, dataset sintético em PT-BR com casos ambíguos de propósito) e classifica cada um como **Positivo, Negativo ou Neutro**, adicionando a classificação como nova coluna do DataFrame.

Dois pontos de engenharia aqui:

- **Few-shot prompting** — o prompt inclui exemplos de entrada → saída, ancorando o formato da resposta do modelo.
- **Validação da saída do LLM** — como a resposta alimenta código (e não um humano), ela é restrita a um conjunto fechado de rótulos e validada; respostas fora do padrão viram `Indefinido` em vez de sujar os dados. LLM é probabilístico; pipeline não pode ser.

## Decisões técnicas

- **Falha parcial não destrói o lote** — cada chamada é protegida por `try/except`; erros são registrados na coluna `erro` do CSV em vez de derrubar o programa. Se a pergunta 47 de 100 falhar, as outras 99 sobrevivem e a falha fica auditável.
- **Retry com backoff exponencial** — falhas transitórias (ex.: `503 UNAVAILABLE`) são retentadas até 3 vezes com esperas de 10s → 20s → 40s, o padrão da indústria para rate limits.
- **Métricas por resposta** — latência (`tempo_s`) e tamanho da resposta são capturados na origem, permitindo análise de desempenho depois.
- **CSV compatível com Excel no Windows** — `encoding="utf-8-sig"` (acentos corretos no Excel) e `newline=""` (sem linhas em branco extras).
- **Chave de API fora do código** — carregada de `.env` com `python-dotenv`; o `.env` está no `.gitignore`.

## Aprendizados (erros reais encontrados)

- **`503 UNAVAILABLE`** (servidor sobrecarregado): erro transitório — retry resolve.
- **`429 RESOURCE_EXHAUSTED`** (cota do free tier): quando é o limite por minuto, backoff resolve; quando é a cota diária, não há retry que salve — o correto é interromper e voltar depois. Retry trata erro transitório, não erro terminal.
- **Cota diária menor que o lote**: na classificação dos 40 feedbacks, a cota do free tier acabou no meio do lote. As falhas ficaram registradas no CSV (auditáveis) e o restante sobreviveu — na prática, o motivo de o pipeline precisar de checkpoint e reprocessamento incremental (ver Próximas melhorias).

## Como rodar

```bash
# 1. Clone e entre na pasta
git clone https://github.com/Joaomarcelloo-dev/llm-batch-qa-pipeline.git
cd llm-batch-qa-pipeline

# 2. Crie o ambiente virtual e instale as dependências
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt

# 3. Crie um arquivo .env com sua chave (https://aistudio.google.com/apikey)
# GEMINI_API_KEY=sua_chave_aqui

# 4. Rode o caso de uso 1 (Q&A) na ordem
python 01_gerar_perguntas.py
python 02_ler_perguntas.py
python 03_obter_respostas.py
python 04_analise_pandas.py

# 5. Rode o caso de uso 2 (classificação de sentimento)
python 05_classificar_sentimento.py
```

## Exemplo de saída da análise

```
Perguntas processadas: 5
Sucessos: 4 | Falhas: 1
Tempo médio por resposta: 4.39s
Tempo total do lote: 21.94s
Resposta mais longa (421 caracteres): Como a IA pode ajudar uma pequena empresa a vender mais?

Perguntas para reprocessar:
  - Vale a pena automatizar o atendimento no WhatsApp?
```

Classificação de sentimento (a coluna `sentimento` vira insight imediato com `value_counts()`):

```
--- Distribuição de sentimentos ---
Negativo    11
Positivo    10
Neutro       2
```

## Tecnologias

Python · Google Gemini API (`google-genai`) · Pandas · `csv.DictWriter` · `python-dotenv`

## Próximas melhorias

- [ ] Distinguir erro transitório de erro terminal (parar retry quando a cota diária acabar)
- [ ] Reprocessamento com checkpoint: reprocessar apenas os itens que falharam, sem gastar cota com o que já deu certo
- [ ] Salvar resultados incrementalmente (a cada N itens), para interrupções não perderem o lote em memória
- [ ] Aceitar o arquivo de entrada como argumento de linha de comando

---

Feito por **João Marcello** — projeto de estudo do portfólio de AI Engineering.
