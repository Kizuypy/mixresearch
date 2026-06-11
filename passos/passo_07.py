# ============================================================
# PASSO 07: TOOL DE BUSCA WEB
# ============================================================
#
# OBJETIVO: Ensinar o Claude a buscar informações na internet
#
# CONCEITO: Tool real que faz requisição HTTP
#           usando biblioteca duckduckgo-search
#
# NOTA: Esta ferramenta é FREE e não precisa de API key!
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
from duckduckgo_search import DDGS

load_dotenv()

cliente = Anthropic(
    api_key=os.getenv("ANTHROPIC_API_KEY"),
    base_url=os.getenv("ANTHROPIC_BASE_URL")
)

# -----------------------------------------
# 2. DEFINIR A FERRAMENTA DE BUSCA
# -----------------------------------------
ferramentas = [
    {
        "name": "buscar_na_web",
        "description": "Busca informações na internet usando DuckDuckGo. Use quando precisar de informações atuais ou não souber a resposta.",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "A pergunta ou termo de busca (ex: 'capital da França', 'criador do Python')"
                }
            },
            "required": ["query"]
        }
    }
]

# -----------------------------------------
# 3. FUNÇÃO QUE EXECUTA A BUSCA
# -----------------------------------------
def executar_busca(params):
    """
    Executa uma busca na web usando DuckDuckGo.

    Retorna os melhores resultados encontrados.
    """
    query = params["query"]

    try:
        # Usa o DDGS (DuckDuckGo Search) para buscar
        with DDGS() as ddgs:
            # Pega os primeiros 3 resultados
            resultados = list(ddgs.text(query, max_results=3))

        # Se não encontrou nada
        if not resultados:
            return f"Não encontrei resultados para: '{query}'"

        # Formata os resultados de forma legível
        texto_resultados = f"Resultados da busca por '{query}':\n\n"

        for i, resultado in enumerate(resultados, 1):
            titulo = resultado.get("title", "Sem título")
            link = resultado.get("href", "Sem link")
            snippet = resultado.get("body", "Sem descrição")

            texto_resultados += f"{i}. {titulo}\n"
            texto_resultados += f"   {snippet}\n"
            texto_resultados += f"   Link: {link}\n\n"

        return texto_resultados  # ← RETURN FORA do for loop!

    except Exception as e:
        return f"Erro na busca: {e}"

# -----------------------------------------
# 4. MAPA DE FERRAMENTAS
# -----------------------------------------
tabela_ferramentas = {
    "buscar_na_web": executar_busca  # ← Nome CORRETO (igual à ferramenta)
}

# -----------------------------------------
# 5. FUNÇÃO PRINCIPAL
# -----------------------------------------
def chat_com_busca(mensagens, nova_mensagem):
    """
    Envia mensagem e lida com busca web automaticamente.
    """
    # Adiciona mensagem do usuário
    mensagens.append({
        "role": "user",
        "content": nova_mensagem
    })

    # Faz a chamada COM a ferramenta de busca
    resposta = cliente.messages.create(
        model="claude-sonnet-4-6",  # ← Modelo correto
        max_tokens=1024,
        messages=mensagens,
        tools=ferramentas
    )

    # Processa a resposta
    for bloco in resposta.content:

        # ---- SE FOR TOOL USE ----
        if hasattr(bloco, 'name') and hasattr(bloco, 'input'):
            nome_tool = bloco.name
            params = bloco.input

            print(f"\n🔍 Buscando na web...")

            # Executa a busca (DENTRO do mesmo bloco if!)
            if nome_tool in tabela_ferramentas:
                resultado = tabela_ferramentas[nome_tool](params)
                print(f"📄 Resultados encontrados!")
                print(resultado)

                # Devolve resultado ao modelo
                mensagens.append({
                    "role": "user",
                    "content": f"Resultados da busca:\n{resultado}"
                })

                # Nova chamada para continuar
                resposta = cliente.messages.create(
                    model="claude-sonnet-4-6",
                    max_tokens=1024,
                    messages=mensagens,
                    tools=ferramentas
                )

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
# 6. TESTES
# -----------------------------------------
historico = []

print("=" * 50)
print("   TESTE DE BUSCA WEB")
print("   Claude pode buscar informações na internet!")
print("=" * 50)
print()

# Teste 1: Quem criou o Python?
print("👤 Você: Quem foi o criador da linguagem Python?")
chat_com_busca(historico, "Quem foi o criador da linguagem Python?")
print()

# Teste 2: Capital de um país
print("👤 Você: Qual é a capital do Japão?")
chat_com_busca(historico, "Qual é a capital do Japão?")
print()

# Teste 3: Tecnologia atual
print("👤 Você: O que é Retrieval Augmented Generation (RAG)?")
chat_com_busca(historico, "O que é Retrieval Augmented Generation (RAG)?")
print()

# Teste 4: Sem busca (pergunta geral)
print("👤 Você: Olá, como você está?")
chat_com_busca(historico, "Olá, como você está?")
print()

print("=" * 50)
print("   FIM DOS TESTES")
print("=" * 50)
