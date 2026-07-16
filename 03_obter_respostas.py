# Bloco 3 - Obtém resposta do Gemini para cada pergunta
import csv
import os 
import time 
from dotenv import load_dotenv
from google import genai

load_dotenv()
client =genai.Client(api_key=os.getenv('GEMINI_API_KEY'))

MODELO = 'gemini-2.5-flash'
INSTRUCAO = 'Você é um consultor de IA para pequenas empresas. Responda em até 3 frases, de forma prática: '

# --- Etapa 1 ler as perguntas (mesmo codigo bloco 2) --- 

perguntas = []
with open('perguntas.txt', 'r', encoding='utf-8') as arquivo:
    for linha in arquivo: 
        linha = linha.strip()
        if  linha:
            perguntas.append(linha)

# --- Etapa 2: perguntar ao llm, uma por uma ---
resultados = []

for i, pergunta in enumerate(perguntas, start=1):
    print(f'[{i}/{len(perguntas)}] {pergunta}')

    inicio = time.time()
    texto = ""
    erro = ""
    for tentativa in range(3):               # até 3 tentativas
        try:
            resposta = client.models.generate_content(
                model=MODELO,
                contents=INSTRUCAO + pergunta
            )
            texto = resposta.text.strip()
            erro = ''
            break                      # deu certo: sai do loop de tentativas

        except Exception as e:
            erro = str(e)
            espera = 10 * (2 ** tentativa)      #10s, 20s, 40s
            print(f'     Tentativa {tentativa + 1 } falhou, aguardando {espera}s...')
            time.sleep(espera)

    tempo = round(time.time() - inicio, 2)

    resultados.append({
        'pergunta': pergunta,
        'resposta': texto,
        'tempo_s': tempo,
        'tamanho_resposta': len(texto),
        'erro': erro,
    })

    time.sleep(2)

# --- Etapa 3: salvar em csv ---
colunas = ['pergunta', 'resposta', 'tempo_s', 'tamanho_resposta', "erro"]

with open('resultados.csv', 'w', encoding='utf-8-sig', newline='') as arquivo:
    escritor = csv.DictWriter(arquivo, fieldnames=colunas)
    escritor.writeheader()
    escritor.writerows(resultados)

print(f'\nConcluído: {len(resultados)} respostas salvas em resultados.csv')