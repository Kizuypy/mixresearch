import os
from dotenv import load_dotenv
from anthropic import Anthropic



# 1. Carregar variaveis de ambiente


load_dotenv()

# 2. Criar cliente da API


cliente = Anthropic(
    api_key=os.getenv("ANTHROPIC_API_KEY"),
    base_url=os.getenv("ANTHROPIC_BASE_URL")
)


# 3. Fazer uma pergunta simples

resposta = cliente.messages.create(
    model="claude-sonnet-4-6",
    max_tokens=100,
    messages=[{
        "role": "user",
        "content": "Diga apenas: Olá! Eu sou o claude."
        }
    ]
)


# 4. Extrair e mostrar a resposta


texto = ""
for bloco in resposta.content:
    if hasattr(bloco, 'textBlock'):  # É um TextBlock?
        texto = bloco.text
        break  # Para no primeiro texto encontrado

print(f"Claude disse: {texto}")
