# Bloco 2 - Lê perguntas.txt e reconstroi a lista Python

perguntas = []

with open('perguntas.txt', 'r', encoding='utf-8') as arquivo:
    for linha in arquivo:
        linha = linha.strip()     # tira o \n das pontas
        if linha:                 # se sobrou algo (linha não vazia)
            perguntas.append(linha)

print(perguntas)
print(f'{len(perguntas)} perguntas carregadas')
