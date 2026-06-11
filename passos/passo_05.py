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
# 2. DEFINIR AS FERRAMENTAS
# -----------------------------------------
# Tools são definidas como uma lista de dicionários
# Cada tool tem: name, description, input_schema

ferramentas = [
    {
        "name": "calcular",
        "description": "Calcula uma expressão matemática simples",
        "input_schema": {
            "type": "object",
            "properties": {
                "expressao": {
                    "type": "string",
                    "description": "Expressão matemática (ex: '2 + 2', '10 * 5')"
                }
            },
            "required": ["expressao"]
        }
    }
]
# -----------------------------------------
# 3. FUNÇÃO QUE EXECUTA A FERRAMENTA
# -----------------------------------------
def executar_calcular(params):
    """
    Executa a ferramenta 'calcular'.
    Esta função é CHAMADA POR VOCÊ quando o modelo pedir.
    """
    expressao = params["expressao"]

    try:
        # Importante: eval pode ser perigoso em código real!
        # Aqui é só pra aprendizado, tá?
        resultado = eval(expressao)
        return f"O resultado de '{expressao}' é {resultado}"
    except Exception as e:
        return f"Erro ao calcular '{expressao}': {e}"

# -----------------------------------------
# 4. MAPA DE FERRAMENTAS
# -----------------------------------------
# Mapeia o nome da ferramenta → função a executar
# Isso facilita chamar a função certa depois

tabela_ferramentas = {
    "calcular": executar_calcular
}

# -----------------------------------------
# 5. FUNÇÃO PRINCIPAL
# -----------------------------------------
def chat_com_tools(mensagens, nova_mensagem):
    """
    Envia mensagem e lida com tools automaticamente.

    Se o modelo pedir para usar uma ferramenta,
    nós executamos e devolvemos o resultado.
    """
    # Adiciona mensagem do usuário
    mensagens.append({
        "role": "user",
        "content": nova_mensagem
    })

    # Faz a chamada COM as ferramentas
    resposta = cliente.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        messages=mensagens,
        tools=ferramentas  # ← Ferramentas disponíveis
    )

    # -----------------------------------------
    # 6. VERIFICAR SE HÁ TOOL USE    # -----------------------------------------
    # O conteúdo pode ter:
    # - TextBlock (resposta normal)
    # - ToolUseBlock (modelo quer chamar uma ferramenta)

    for bloco in resposta.content:
        # Se for um tool use, executa a ferramenta
        if hasattr(bloco, 'name') and hasattr(bloco, 'input'):
            nome_tool = bloco.name
            params = bloco.input

            print(f"🔧 Ferramenta chamada: {nome_tool}")
            print(f"📥 Parâmetros: {params}")

            # Executa a função correspondente
            if nome_tool in tabela_ferramentas:
                resultado = tabela_ferramentas[nome_tool](params)
                print(f"📤 Resultado: {resultado}")

                # Devolve o resultado ao modelo
                mensagens.append({
                    "role": "user",
                    "content": f"Resultado da ferramenta '{nome_tool}': {resultado}"
                })

                # Faz nova chamada para continuar a conversa
                resposta = cliente.messages.create(
                    model="claude-sonnet-4-6",
                    max_tokens=1024,
                    messages=mensagens,
                    tools=ferramentas
                )

        # Se for texto normal, mostra a resposta
        if hasattr(bloco, 'text'):
            texto = bloco.text
            print(f"🤖 Claude: {texto}")

            mensagens.append({
                "role": "assistant",
                "content": texto
            })
            return texto

    return ""


# -----------------------------------------
# 7. TESTE
# -----------------------------------------
historico = []

print("=" * 50)
print("   TESTE DE TOOL USE")
print("   Pergunte algo que precise de cálculo!")
print("=" * 50)
print()

# Teste 1: Pergunta que ativa a ferramenta
print("👤 Você: Quanto é 15 + 27?")
chat_com_tools(historico, "Quanto é 15 + 27?")
print()

# Teste 2: Pergunta normal (sem tool)
print("👤 Você: O que você acha de matemática?")
chat_com_tools(historico, "O que você acha de matemática?")
print()

# Teste 3: Mais um cálculo
print("👤 Você: Calcule 100 dividido por 4")
chat_com_tools(historico, "Calcule 100 dividido por 4")
print()

print("=" * 50)
print("   FIM DO TESTE")
print("=" * 50)
