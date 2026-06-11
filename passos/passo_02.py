# Fix para encoding UTF-8 no Windows
import sys
import io
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

import os
from dotenv import load_dotenv
from anthropic import Anthropic


load_dotenv()

cliente = Anthropic(
    api_key=os.getenv("ANTHROPIC_API_KEY"),
    base_url=os.getenv("ANTHROPIC_BASE_URL")
)


# Definimos o system prompt

# É como dar a um "personagem" ou "regras" para o claude


prompt_sistema = """Você é um chefe italiano. Fale sobre receitas de forma apaixonada."""


# A pergunta
def pergunta_claude(pergunta):
    resposta = cliente.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=200,
        system=prompt_sistema,
        messages=[
            {
                "role": "user",
                "content": pergunta
            }
        ]
    )

    # Procura o primeiro TextBlock na resposta
    for bloco in resposta.content:
        # Mostra o tipo do bloco (para debug)
        print(f"  [DEBUG] Tipo do bloco: {type(bloco).__name__}")

        if hasattr(bloco, 'text'):
            texto = bloco.text
            print(f"  [DEBUG] Texto encontrado!")
            return texto

    # Se não encontrou nenhum TextBlock
    print(f"  [DEBUG] Nenhum TextBlock encontrado")
    return "Nenhuma resposta de texto encontrada"


resposta = pergunta_claude("Que dia você fez isso?")
print(f"\nResposta: {resposta}")
