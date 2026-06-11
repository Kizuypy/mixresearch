# ============================================================
# PASSO 06: MÚLTIPLAS TOOLS
# ============================================================
#
# OBJETIVO: Aprender a usar VÁRIAS ferramentas juntas
#
# CONCEITO: Cada ferramenta faz uma coisa diferente
#           O modelo escolhe qual usar baseado na pergunta
# ============================================================

# -----------------------------------------
# 1. FIX DE ENCODING + IMPORTS
# -----------------------------------------
import sys
import io
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

import os
from datetime import datetime
from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()

cliente = Anthropic(
    api_key=os.getenv("ANTHROPIC_API_KEY"),
    base_url=os.getenv("ANTHROPIC_BASE_URL")
)

# -----------------------------------------
# 2. DEFINIR TODAS AS FERRAMENTAS
# -----------------------------------------
# Lista com TODAS as ferramentas disponíveis
# O modelo vai escolher qual usar baseado na pergunta

ferramentas = [
    # ---- FERRAMENTA 1: CALCULADORA ----
    {
        "name": "calcular",
        "description": "Calcula uma expressão matemática simples (soma, subtração, multiplicação, divisão)",
        "input_schema": {
            "type": "object",
            "properties": {
                "expressao": {
                    "type": "string",
                    "description": "Expressão matemática (ex: '2 + 2', '10 * 5', '100 / 4')"
                }
            },
            "required": ["expressao"]
        }
    },

    # ---- FERRAMENTA 2: HORA ATUAL ----
    {
        "name": "hora_atual",
        "description": "Retorna a hora atual do sistema",
        "input_schema": {
            "type": "object",
            "properties": {
                "cidade": {
                    "type": "string",
                    "description": "Cidade para mostrar o fuso horário (opcional, padrão: local)"
                }
            },
            "required": []
        }
    },

    # ---- FERRAMENTA 3: INVERTER TEXTO ----
    {
        "name": "inverter_texto",
        "description": "Inverte um texto (primeira letra vira última, etc)",
        "input_schema": {
            "type": "object",
            "properties": {
                "texto": {
                    "type": "string",
                    "description": "O texto a ser invertido"
                }
            },
            "required": ["texto"]
        }
    },

    # ---- FERRAMENTA 4: CONTAR PALAVRAS ----
    {
        "name": "contar_palavras",
        "description": "Conta quantas palavras tem em um texto",
        "input_schema": {
            "type": "object",
            "properties": {
                "texto": {
                    "type": "string",
                    "description": "O texto para contar palavras"
                }
            },
            "required": ["texto"]
        }
    }
]

# -----------------------------------------
# 3. FUNÇÕES QUE EXECUTAM CADA FERRAMENTA
# -----------------------------------------
# Uma função para cada ferramenta

def executar_calcular(params):
    """Executa cálculos matemáticos."""
    expressao = params["expressao"]

    try:
        resultado = eval(expressao)
        return f"O resultado de '{expressao}' é {resultado}"
    except Exception as e:
        return f"Erro ao calcular '{expressao}': {e}"


def executar_hora_atual(params):
    """Retorna a hora atual."""
    cidade = params.get("cidade", None)
    agora = datetime.now()

    if cidade:
        return f"Hora atual (sistema): {agora.strftime('%H:%M:%S')}"
    return f"Hora atual: {agora.strftime('%H:%M:%S')}"


def executar_inverter_texto(params):
    """Inverte o texto informado."""
    texto = params["texto"]
    texto_invertido = texto[::-1]
    return f"Texto original: '{texto}'\nTexto invertido: '{texto_invertido}'"


def executar_contar_palavras(params):
    """Conta palavras em um texto."""
    texto = params["texto"]
    palavras = texto.split()
    quantidade = len(palavras)
    return f"O texto tem {quantidade} palavra(s): '{texto}'"


# -----------------------------------------
# 4. MAPA DE FERRAMENTAS
# -----------------------------------------
# Conecta nome da ferramenta → função correspondente

tabela_ferramentas = {
    "calcular": executar_calcular,
    "hora_atual": executar_hora_atual,
    "inverter_texto": executar_inverter_texto,
    "contar_palavras": executar_contar_palavras
}


# -----------------------------------------
# 5. FUNÇÃO PRINCIPAL
# -----------------------------------------
def chat_com_tools(mensagens, nova_mensagem):
    """
    Envia mensagem e lida com TOOL USE automaticamente.

    Esta função detecta se o modelo quer usar uma ferramenta,
    executa, e devolve o resultado para continuar a conversa.
    """
    # Adiciona mensagem do usuário
    mensagens.append({
        "role": "user",
        "content": nova_mensagem
    })

    # Faz a chamada COM todas as ferramentas
    resposta = cliente.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        messages=mensagens,
        tools=ferramentas
    )

    # -----------------------------------------
    # 6. PROCESSAR A RESPOSTA
    # -----------------------------------------
    for bloco in resposta.content:

        # ---- SE FOR TOOL USE ----
        if hasattr(bloco, 'name') and hasattr(bloco, 'input'):
            nome_tool = bloco.name
            params = bloco.input

            print(f"\n🔧 Ferramenta chamada: {nome_tool}")
            print(f"📥 Parâmetros: {params}")

            # Executa a função correta
            if nome_tool in tabela_ferramentas:
                resultado = tabela_ferramentas[nome_tool](params)
                print(f"📤 Resultado: {resultado}")

                # Devolve resultado ao modelo
                mensagens.append({
                    "role": "user",
                    "content": f"Resultado da ferramenta '{nome_tool}': {resultado}"
                })

                # Nova chamada para continuar
                resposta = cliente.messages.create(
                    model="claude-sonnet-4-6",
                    max_tokens=1024,
                    messages=mensagens,
                    tools=ferramentas
                )

                # Processa a nova resposta recursivamente
                return chat_com_tools(mensagens, "")

        # ---- SE FOR TEXTO ----
        if hasattr(bloco, 'text'):
            texto = bloco.text
            print(f"\n🤖 Claude: {texto}")

            mensagens.append({
                "role": "assistant",
                "content": texto
            })
            return texto

    return ""


# -----------------------------------------
# 7. TESTES
# -----------------------------------------
historico = []

print("=" * 50)
print("   TESTE DE MÚLTIPLAS TOOLS")
print("   4 ferramentas disponíveis!")
print("=" * 50)
print()

# Teste 1: Calculadora
print("👤 Você: Quanto é 25 + 37?")
chat_com_tools(historico, "Quanto é 25 + 37?")
print()

# Teste 2: Hora atual
print("👤 Você: Que horas são agora?")
chat_com_tools(historico, "Que horas são agora?")
print()

# Teste 3: Inverter texto
print("👤 Você: Inverta a palavra 'Python'")
chat_com_tools(historico, "Inverta a palavra 'Python'")
print()

# Teste 4: Contar palavras
print("👤 Você: Quantas palavras tem 'Olá mundo cruel'?")
chat_com_tools(historico, "Quantas palavras tem 'Olá mundo cruel'?")
print()

# Teste 5: Pergunta normal (sem tool)
print("👤 Você: O que você acha de programação?")
chat_com_tools(historico, "O que você acha de programação?")
print()

print("=" * 50)
print("   FIM DOS TESTES")
print("=" * 50)
