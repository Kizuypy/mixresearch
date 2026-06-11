# ============================================================
# PASSO 11: CONTEXT WINDOW (GERENCIAMENTO DE CONTEXTO)
# ============================================================
#
# OBJETIVO: Aprender a gerenciar os limites de tokens
#
# CONCEITO: Context Window = Janela de Contexto
#           O modelo tem um limite de tokens que pode processar
#
# O que é?
# - Cada modelo tem um limite máximo de tokens
# - Input + Output não podem ultrapassar esse limite
# - Quando excede, você precisa truncar ou resumir
#
# Por que isso é importante?
# - Conversas longas podem estourar o limite
# - Documentos grandes precisam ser cortados
# - Custo aumenta com mais tokens
#
# ============================================================

# -----------------------------------------
# 1. FIX DE ENCODING + IMPORTS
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


# -----------------------------------------
# 2. O QUE É CONTEXT WINDOW?
# -----------------------------------------
"""
Cada modelo de IA tem um LIMITE de tokens que pode processar.

Exemplo: claude-sonnet-4-6 tem ~200k tokens de contexto.

Como isso funciona na prática:

┌─────────────────────────────────────────────────────────────┐
│              JANELA DE CONTEXTO (200k tokens)              │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  [ System ] [ History ] [ Input ] [ Reserved ]      │
│  (prompts)   (chat)    (pergunta)        (resposta)         │
│                                                             │
│  ←───────────── Tudo que você envia ──────────────→        │
│                                                             │
│  Se ultrapassar 200k tokens = ERRO!                         │
└─────────────────────────────────────────────────────────────┘

PROBLEMAS COM CONTEXTO GRANDE:
1. ERRO: "Too many tokens" - ultrapassa o limite
2. CUSTO: Mais tokens = mais dinheiro
3. QUALIDADE: Contexto demais pode confundir o modelo

SOLUÇÕES:
1. Truncar - Cortar mensagens antigas
2. Resumir - Resumir o histórico
3. Windowing - Manter só últimas N mensagens
4. Chunking - Processar em partes
"""

# -----------------------------------------
# 3. LIMITES DOS MODELOS
# -----------------------------------------
"""
MODELOS DISPONÍVEIS E SEUS LIMITES:

claude-opus-4-8: ~200k tokens
claude-sonnet-4-6: ~200k tokens
claude-haiku-4-5: ~200k tokens

DICA: Para este exemplo, vamos usar limites menores
para demonstrar a técnica.
"""


# -----------------------------------------
# 4. CONTAR TOKENS
# -----------------------------------------


def contar_tokens(texto):
    """
    Estima o número de tokens em um texto.

    Regra aproximada: 1 token ≈ 4 caracteres em inglês
    Em português, é um pouco mais (por causa das acentuações)

    Para contagem real, use tiktoken ou a API.
    """
    # Estimativa simples: 1 token ≈ 4 caracteres
    # Em português, usamos 3.5 para compensar acentos
    return len(texto) // 3




def contar_tokens_historico(mensagens, system_prompt=""):


    """
    Conta tokens totais do histórico de mensagens.

    Parâmetros:
        mensagens: lista de mensagens
        system_prompt: prompt de sistema (opcional)

    Retorna:
        Total de tokens estimados
    """

    total = contar_tokens(system_prompt)

    for msg in mensagens:
        total += contar_tokens(msg.get("content", ""))

    return total


# -----------------------------------------
# 5. ESTRATÉGIAS DE GERENCIAMENTO
# -----------------------------------------


# -----------------------------------------
# 5.1. TRUNCAR HISTÓRICO
# -----------------------------------------


def truncar_historico(mensagens, max_tokens=1000):
    """
    Remove mensagens antigas até caber no limite.

    Parâmetros:
        mensagens: lista de mensagens
        max_tokens: limite máximo de tokens

    Retorna:
        Histórico truncado
    """


    historico = mensagens.copy()

    while contar_tokens_historico(historico) > max_tokens:
        if len(historico) > 1:
            historico.pop(1)
        else:
            break

    return historico

# -----------------------------------------
# 5.2. RESUMIR HISTÓRICO
# -----------------------------------------


def resumir_historico(mensagens, max_tokens=1500):

    """
    Resume o histórico mantendo apenas as últimas mensagens.

    Parâmetros:
        mensagens: lista de mensagens
        max_tokens: limite máximo de tokens

    Retorna:
        Histórico resumido
    """

    historico = mensagens.copy()

    total_tokens = contar_tokens_historico(historico)

    if total_tokens <= max_tokens:
        return historico

    msgs_importantes = []
    msgs_antigas = []

    for msg in reversed(historico):
        teste = [msg] + msgs_importantes

        if contar_tokens_historico(teste) <= max_tokens:
            msgs_importantes.insert(0, msg)
        else:
            msgs_antigas.append(msg)

    # Se ainda tiver muitas mensagens, pega só as últimas
    if msgs_importantes:
        # Pega só as 4 últimas mensagens
        return msgs_importantes[-4:] if len(msgs_importantes) > 4 else msgs_importantes

    return historico[-4:] # Padrão: últimas 4 mensagens


# -----------------------------------------
# 5.3. WINDOWING (JANELA DESLIZANTE)
# -----------------------------------------

def aplicar_windowing(mensagens, max_mensagens=10):
    """
    Mantém apenas as últimas N mensagens.

    Parâmetros:
        mensagens: lista de mensagens
        max_mensagens: número máximo de mensagens a manter

    Retorna:
        Lista com apenas as últimas mensagens
    """

    if len(mensagens) <= max_mensagens:
        return mensagens

    return mensagens[-max_mensagens:]


# -----------------------------------------
# 6. FUNÇÃO PRINCIPAL: CHAT COM LIMITE
# -----------------------------------------

def chat_com_limite(mensagens, nova_mensagem, max_tokens_contexto=3000):
    """
    Chat que gerencia automaticamente o limite de contexto.

    Parâmetros:
        mensagens: histórico de mensagens
        nova_mensagem: nova mensagem do usuário
        max_tokens_contexto: limite de tokens para o contexto

    Retorna:
        Tupla (resposta, mensagens_atualizadas)
    """

    mensagens.append({
        "role":"user",
        "content": nova_mensagem
    })


    #verifica tamanho do contexto

    tokens_atual = contar_tokens_historico(mensagens)
    print(f"📊 Tokens no contexto: ~{tokens_atual}")

    if tokens_atual > max_tokens_contexto:
        print(f"⚠️ Contexto muito grande ({tokens_atual} > {max_tokens_contexto})")
        print("🔧 Aplicando estratégia de gerenciamento...")


        # Aplica windowing (manter ultimas mensagens)

        mensagens = aplicar_windowing(mensagens, max_mensagens=8)


        tokens_novo = contar_tokens_historico(mensagens)
        print(f"✅ Novo tamanho: ~{tokens_novo} tokens")


        # Faz a chamada

    resposta = cliente.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        messages=mensagens
    )

    texto = ""
    for bloco in resposta.content:
        if hasattr(bloco, 'text'):
            texto = bloco.text
            break

    mensagens.append({
        "role": "assistant",
        "content": texto
    })

    return texto, mensagens


# -----------------------------------------
# 7. DEMONSTRAÇÃO DE LIMITES
# -----------------------------------------


def demonstrar_limites():
    """
    Demonstra como os limites funcionam na prática.
    """
    print("\n" + "=" * 50)
    print("   DEMONSTRAÇÃO DE LIMITES")
    print("=" * 50)


    # Texto de exemplo
    texto_grande = """
    Este é um texto de exemplo para demonstrar como funciona a contagem de tokens.
    Cada modelo tem um limite máximo de tokens que pode processar.
    Quando o contexto fica muito grande, precisamos gerenciar.
    Existem várias estratégias: truncar, resumir, windowing, chunking.
    A escolha da estratégia depende do caso de uso.
    """.strip()

    tokens = contar_tokens(texto_grande)
    print(f"\n📝 Texto: {texto_grande[:50]}...")
    print(f"📊 Caracteres: {len(texto_grande)}")
    print(f"📊 Tokens estimados: ~{tokens}")


# -----------------------------------------
# 8. TESTES
# -----------------------------------------
print("=" * 50)
print("   TESTE DE CONTEXT WINDOW")
print("   Gerenciando limites de tokens!")
print("=" * 50)
print()

# Demonstração de limites
demonstrar_limites()

print("\n" + "-" * 40)
print("📝 TESTE: Conversa com gerenciamento de contexto")
print("-" * 40)

# Histórico vazio
historico = []

# Pergunta 1
print("\n👤 Você: Me conte sobre Python")
resposta1, historico = chat_com_limite(historico, "Me conte sobre Python")
print(f"\n🤖 Claude: {resposta1}")

# Pergunta 2
print("\n👤 Você: E sobre JavaScript?")
resposta2, historico = chat_com_limite(historico, "E sobre JavaScript?")
print(f"\n🤖 Claude: {resposta2}")

# Pergunta 3
print("\n👤 Você: Quais são as diferenças entre eles?")
resposta3, historico = chat_com_limite(historico, "Quais são as diferenças entre eles?")
print(f"\n🤖 Claude: {resposta3}")

# Pergunta 4
print("\n👤 Você: E qual devo aprender primeiro?")
resposta4, historico = chat_com_limite(historico, "E qual devo aprender primeiro?")
print(f"\n🤖 Claude: {resposta4}")

# Mostrar tamanho final do histórico
print(f"\n📊 Histórico final: {len(historico)} mensagens")

print("\n" + "=" * 50)
print("   FIM DOS TESTES")
print("=" * 50)
