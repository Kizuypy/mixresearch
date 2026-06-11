# ============================================================
# PASSO 04: STREAMING
# ============================================================
#
# OBJETIVO: Aprender a receber respostas "em tempo real"
#           enquanto o Claude ainda estÃ¡ "digitando"
#
# CONCEITO NOVO: Geradores (generators) e streaming
# ============================================================

# -----------------------------------------
# 1. FIX DE ENCODING (igual aos outros passos)
# -----------------------------------------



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


### Prompt ###

prompt_sistema = """Responda de forma bonita e inteligente e curta."""



def pergunta_com_streaming(mensagens, nova_mensagem):
    """
    Envia mensagem E recebe resposta em STREAMING.

    """


    mensagens.append({
        "role":"user",
        "content": nova_mensagem
    })


    cliente_completo = cliente.messages.stream(
        model="claude-opus-4-6",
        max_tokens=300,
        system=prompt_sistema,
        messages=mensagens
    )



    with cliente_completo as stream:
        texto_completo = ""

        streaming_completa = stream.text_stream

        print("🤖 Claude está digitando...", end="", flush=True)

        for pedaco in streaming_completa:
            print(pedaco, end="", flush=True)
            texto_completo += pedaco

        print() # Linha nova


        mensagens.append({
            "role":"assistant",
            "content": texto_completo
        })

        return texto_completo



historico = []

print("=" * 50)
print("   TESTE DE STREAMING")
print("   Veja o texto aparecendo aos poucos!")
print("=" * 50)
print()

# Pergunta 1
print("👤 Você: Me contre sobre streaming")
resposta1 = pergunta_com_streaming(historico, "Me contre sobre streaming")
print()


print("=" * 50)
print("   FIM DO TESTE")
print("=" * 50)
