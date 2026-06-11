# ============================================================
# PASSO 08: TOOL DE LEITOR DE ARQUIVOS
# ============================================================
#
# OBJETIVO: Ensinar o Claude a ler arquivos do computador
#
# CONCEITO: Tool que usa pathlib para ler arquivos
#           e retorna o conteúdo para o modelo
#
# NOTA: Apenas leitura, segurança em primeiro lugar!
# ============================================================

# -----------------------------------------
# 1. FIX DE ENCODING + IMPORTS
# -----------------------------------------
import sys
import io
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

import os
from pathlib import Path  # ← Para ler arquivos
from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()

cliente = Anthropic(
    api_key=os.getenv("ANTHROPIC_API_KEY"),
    base_url=os.getenv("ANTHROPIC_BASE_URL")
)

# -----------------------------------------
# 2. DEFINIR A FERRAMENTA DE LEITURA
# -----------------------------------------
ferramentas = [
    {
        "name": "ler_arquivo",
        "description": "Lê o conteúdo de um arquivo de texto. Use quando o usuário quiser ver o conteúdo de um arquivo ou precisar de informações que estão em um arquivo local.",
        "input_schema": {
            "type": "object",
            "properties": {
                "caminho": {
                    "type": "string",
                    "description": "Caminho do arquivo a ser lido (ex: 'notas.txt', 'docs/relatorio.md', 'C:/Users/nome/arquivo.txt')"
                }
            },
            "required": ["caminho"]
        }
    }
]

# -----------------------------------------
# 3. FUNÇÃO QUE LÊ O ARQUIVO
# -----------------------------------------
def executar_ler_arquivo(params):
    """
    Lê o conteúdo de um arquivo de texto.

    Parâmetros:
        params: dicionário com 'caminho' do arquivo

    Retorna:
        O conteúdo do arquivo ou mensagem de erro
    """
    caminho = params["caminho"]

    try:
        arquivo = Path(caminho)

        # Se for caminho relativo, considera a partir do diretório do projeto
        if not arquivo.is_absolute():
            dir_projeto = Path(__file__).parent
            arquivo = dir_projeto / arquivo

        # Verifica se o arquivo existe
        if not arquivo.exists():
            return f"Erro: Arquivo não encontrado: {caminho}"

        # Verifica se é um arquivo (não é diretório)
        if not arquivo.is_file():
            return f"Erro: '{caminho}' não é um arquivo"

        # Verifica a extensão (apenas tipos seguros)
        extensoes_permitidas = ['.txt', '.md', '.py', '.json', '.csv', '.log', '.yml', '.yaml', '.xml', '.html', '.css', '.js']
        if arquivo.suffix.lower() not in extensoes_permitidas:
            return f"Erro: Extensão '{arquivo.suffix}' não permitida. Use: {', '.join(extensoes_permitidas)}"

        # Lê o conteúdo
        conteudo = arquivo.read_text(encoding="utf-8")

        # Limita o tamanho (10KB máximo para não sobrecarregar)
        if len(conteudo) > 10000:
            conteudo = conteudo[:10000] + "\n\n[... conteúdo truncado (muito grande) ...]"

        return f"Conteúdo do arquivo '{arquivo.name}':\n\n{conteudo}"

    except PermissionError:
        return f"Erro: Sem permissão para ler '{caminho}'"
    except Exception as e:
        return f"Erro ao ler '{caminho}': {e}"

# -----------------------------------------
# 4. MAPA DE FERRAMENTAS
# -----------------------------------------
tabela_ferramentas = {
    "ler_arquivo": executar_ler_arquivo
}

# -----------------------------------------
# 5. FUNÇÃO PRINCIPAL
# -----------------------------------------
def chat_com_leitura(mensagens, nova_mensagem):
    """
    Envia mensagem e lida com leitura de arquivos automaticamente.
    """
    # Adiciona mensagem do usuário
    mensagens.append({
        "role": "user",
        "content": nova_mensagem
    })

    # Faz a chamada COM a ferramenta de leitura
    resposta = cliente.messages.create(
        model="claude-sonnet-4-6",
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

            print(f"\n📂 Lendo arquivo...")

            # Executa a leitura (DENTRO do bloco if!)
            if nome_tool in tabela_ferramentas:
                resultado = tabela_ferramentas[nome_tool](params)
                print(f"📄 Conteúdo:")
                print(resultado)

                # Devolve resultado ao modelo
                mensagens.append({
                    "role": "user",
                    "content": f"Conteúdo do arquivo:\n{resultado}"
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
print("   TESTE DE LEITOR DE ARQUIVOS")
print("   Claude pode ler arquivos do seu computador!")
print("=" * 50)
print()

# Teste 1: Ler este próprio arquivo (passo_08)
print("👤 Você: Leia o arquivo passo_08_leitor_arquivos.py")
chat_com_leitura(historico, "Leia o arquivo passo_08_leitor_arquivos.py")
print()

# Teste 2: Ler o README
print("👤 Você: Leia o arquivo README.md")
chat_com_leitura(historico, "Leia o arquivo README.md")
print()

# Teste 3: Arquivo inexistente
print("👤 Você: Leia o arquivo arquivo_que_nao_existe.txt")
chat_com_leitura(historico, "Leia o arquivo arquivo_que_nao_existe.txt")
print()

# Teste 4: Pergunta normal
print("👤 Você: O que você acha de ler arquivos?")
chat_com_leitura(historico, "O que você acha de ler arquivos?")
print()

print("=" * 50)
print("   FIM DOS TESTES")
print("=" * 50)
