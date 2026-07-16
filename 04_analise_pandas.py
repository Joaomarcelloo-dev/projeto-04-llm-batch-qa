# Bloco 5 - Lê resultados.csv com Pandas e analisa

import pandas as pd 

df = pd.read_csv('resultados.csv')

print('--- Primeiras linhas ---')    
print(df.head())                   
falhas = df[df['erro'].notna()]            # filtra linhas onde a coluna erro tem algo
sucessos = df[df['erro'].isna()]          # o contrário

print(f'Perguntas processadas: {len(df)}')
print(f'Sucessos: {len(sucessos)} | Falhas: {len(falhas)}') 
print(f'Tempo médio por resposta: {df['tempo_s'].mean():.2f}s')
print(f'Tempo total do lote: {df['tempo_s'].sum():.2f}s')

mais_longa = df.loc[df['tamanho_resposta'].idxmax()]
print(f'Resposta mais longa ({mais_longa['tamanho_resposta']} caracteres): {mais_longa['pergunta']}')
 
if  len(falhas) > 0:
    print('\nPerguntas para reprocessar: ')
    for p in falhas['pergunta']:
        print(f'  -{p}')

