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

# ============ DEFINIÇÃO DO SYSTEM PROMPT ============

prompt_sistema = """Você é um assistente prestativo e amigável que responde em portugues Brasileiro."""


# ============ FUNÇÃO PARA ENVIAR MENSAGEM ============


def enviar_mensagem(mensagens, nova_mensagem):
    """
    Adiciona mensagem do usuário e retorna a resposta.
    'mensagens' é uma lista que guarda todo o histórico.
    """

  # 1. Adiciona a nova mensagem do usuário na lista
    mensagens.append({
      "role": "user",
      "content": nova_mensagem
  })


 # 2. Envia TODA a lista de mensagens para a API

    resposta = cliente.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=200,
        system=prompt_sistema,
        messages=mensagens

    )


# 3. Extrai o texto da resposta

    texto = ""
    for bloco in resposta.content:
        if hasattr(bloco, 'text'):
            texto = bloco.text
            break

# 4. Adiciona a resposta do assistente na lista (para manter contexto)

    mensagens.append({
        "role": "assistant",
        "content": texto
    })

    return texto


historico = []


print("=== Conversa com Multi-turn ===\n")


resposta1 = enviar_mensagem(historico, "Qual a capital do Brasil?")
print(f"Você: Qual a capital do Brasil?")
print(f"Claude: {resposta1}\n")


resposta2 = enviar_mensagem(historico, "E qual é a população dela?")

print(f"Você: E qual é a população dela?")
print(f"Claude: {resposta2}\n")


resposta3 = enviar_mensagem(historico, "E qual é a beleza dessa cidade? e porque ela é importante?")

print(f"Você: E qual é a beleza dessa cidade? e porque ela é importante?")
print(f"Claude: {resposta3}\n")


resposta4 = enviar_mensagem(historico, "E quem mora lá é o que? em termos de chamado")

print(f"Você: ", historico[-2]["content"])
print(f"Claude: {resposta4}\n")

