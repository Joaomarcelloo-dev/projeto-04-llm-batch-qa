# Caso de uso 2 - Classifica sentimento de feedbacks de clientes com LLM (few-shot)

import os  
import time 
from dotenv import load_dotenv
from google import genai 
import pandas as pd

load_dotenv()
client = genai.Client(api_key=os.getenv('GEMINI_API_KEY'))

MODELO = 'gemini-2.5-flash'
 
INSTRUCAO = ''' Classifique o sentimento do feedback do cliente abaixo.
Responda APENAS com uma das palavras: Positivo, Negativo ou Neutro.

Exemplos:
'Chegou rapido e o produto e otimo' -> Positivo
'Produto ok, nada de especial' -> Neutro 
'Veio errado e ninguem responde' -> Negativo 

Feedback: '''

VALIDAS = {'Positivo', 'Negativo', 'Neutro'}

# Etapa 1: Carregar o CSV com Pandas

df = pd.read_csv('reviews.csv')


# Etapa 2: Classificar cada feedback 

sentimentos = []
for i, texto in enumerate(df['feedback'], start=1):
    print(f'[{i}/{len(df)}] {str(texto)[:60]}...')

    sentimento = 'Erro'
    for tentativa in range(3):
        try:
            resposta = client.models.generate_content(
                model=MODELO,
                contents=INSTRUCAO + str(texto)
            )
            sentimento = resposta.text.strip()
            break   
        except Exception as e:
            espera = 10 * (2 ** tentativa)
            print(f'    Tentativa {tentativa + 1} falhou: {str(e)[:90]}')
            print(f'    aguardando {espera}s...')
            time.sleep(espera)
        
    if sentimento not in VALIDAS and sentimento != "Erro":
        sentimento = 'Indefinido'

    sentimentos.append(sentimento)
    print(f'     -> {sentimento}')
    time.sleep(2)

# Etapa 3: adicionar a coluna nova e salvar 

df["sentimento"] = sentimentos 
df.to_csv('reviews_classificados.csv', index=False, encoding='utf-8-sig')

print('\n---Distribuição de sentimentos ---')
print(df['sentimento'].value_counts())
print('\nSalvo em reviews_classificados.csv')