# bloco 1 - Gera o arquivo perguntas.text a partir de uma lista Python

perguntas = [
    'Como a IA pode ajudar uma pequena empresa a vender mais?',
    'O que é um chatbot e quanto custa implementar um?',
    'Vale a pena automatizar o atendimento no WhatsApp?',
    'Como usar IA para criar conteúdo nas redes sociais?',
    'Quais tarefas de marketing podem ser automatizadas?',
]

with open ('perguntas.txt', 'w', encoding='utf-8') as arquivo:
    for pergunta in perguntas:
        arquivo.write(pergunta + "\n")

print (f'{len(perguntas)} perguntas salvas em perguntas.txt')

