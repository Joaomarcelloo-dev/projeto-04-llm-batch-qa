# LLM Batch Q&A Pipeline

Pipeline em Python que processa perguntas de negócio em lote com a API do Google Gemini: lê perguntas de um arquivo `.txt`, obtém respostas do LLM com tratamento de falhas, salva os resultados em `.csv` com métricas e analisa tudo com Pandas.

> Caso de uso: um consultor de IA para pequenas empresas respondendo dúvidas frequentes de clientes (marketing, automação, chatbots) — em lote, com custo e desempenho medidos.

## O que o pipeline faz

```
lista Python → perguntas.txt → API Gemini → resultados.csv → análise Pandas
   (01)            (02)           (03)          (03)             (04)
```

1. **`01_gerar_perguntas.py`** — grava uma lista de perguntas em `perguntas.txt`
2. **`02_ler_perguntas.py`** — lê o `.txt` de volta para uma lista Python (limpando `\n`)
3. **`03_obter_respostas.py`** — envia cada pergunta ao Gemini e salva `resultados.csv` com:
   - `pergunta`, `resposta`, `tempo_s` (latência), `tamanho_resposta`, `erro`
4. **`04_analise_pandas.py`** — lê o CSV com Pandas e reporta: taxa de sucesso/falha, tempo médio e total do lote, resposta mais longa e quais perguntas precisam de reprocessamento

## Decisões técnicas

- **Falha parcial não destrói o lote** — cada chamada é protegida por `try/except`; erros são registrados na coluna `erro` do CSV em vez de derrubar o programa. Se a pergunta 47 de 100 falhar, as outras 99 sobrevivem e a falha fica auditável.
- **Retry com backoff exponencial** — falhas transitórias (ex.: `503 UNAVAILABLE`) são retentadas até 3 vezes com esperas de 10s → 20s → 40s, o padrão da indústria para rate limits.
- **Métricas por resposta** — latência (`tempo_s`) e tamanho da resposta são capturados na origem, permitindo análise de desempenho depois.
- **CSV compatível com Excel no Windows** — `encoding="utf-8-sig"` (acentos corretos no Excel) e `newline=""` (sem linhas em branco extras).
- **Chave de API fora do código** — carregada de `.env` com `python-dotenv`; o `.env` está no `.gitignore`.

## Aprendizados (erros reais encontrados)

- **`503 UNAVAILABLE`** (servidor sobrecarregado): erro transitório — retry resolve.
- **`429 RESOURCE_EXHAUSTED`** (cota do free tier): quando é o limite por minuto, backoff resolve; quando é a cota diária, não há retry que salve — o correto é interromper e voltar depois. Retry trata erro transitório, não erro terminal.

## Como rodar

```bash
# 1. Clone e entre na pasta
git clone https://github.com/Joaomarcelloo-dev/llm-batch-qa.git
cd llm-batch-qa

# 2. Crie o ambiente virtual e instale as dependências
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt

# 3. Crie um arquivo .env com sua chave (https://aistudio.google.com/apikey)
# GEMINI_API_KEY=sua_chave_aqui

# 4. Rode o pipeline na ordem
python 01_gerar_perguntas.py
python 02_ler_perguntas.py
python 03_obter_respostas.py
python 04_analise_pandas.py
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

## Tecnologias

Python · Google Gemini API (`google-genai`) · Pandas · `csv.DictWriter` · `python-dotenv`

## Próximas melhorias

- [ ] Distinguir erro transitório de erro terminal (parar retry quando a cota diária acabar)
- [ ] Reprocessar automaticamente apenas as perguntas que falharam
- [ ] Aceitar o arquivo de perguntas como argumento de linha de comando

---

Feito por **João Marcello** — projeto de estudo do portfólio de AI Engineering.
