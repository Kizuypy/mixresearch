# ============================================================
# PASSO 09: EVALS (AVALIAÇÃO DE RESPOSTAS)
# ============================================================
#
# OBJETIVO: Aprender a avaliar a qualidade das respostas
#
# CONCEITO: Evals = Avaliações automatizadas
#           Medir se uma resposta está boa ou não
#
# Por que isso é importante?
# - Você pode medir a qualidade do seu sistema
# - Pode comparar diferentes versões
# - Pode automatizar testes de qualidade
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
import json  # Para converter JSON
from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()

cliente = Anthropic(
    api_key=os.getenv("ANTHROPIC_API_KEY"),
    base_url=os.getenv("ANTHROPIC_BASE_URL")
)



# -----------------------------------------
# 2. O QUE SÃO EVALS?
# -----------------------------------------
"""
EVALS são avaliações sistemáticas das respostas de um modelo.

Existem diferentes tipos de avaliação:

1. AVALIAÇÃO POR REGRAS (Rule-based)
   - Verifica se a resposta contém certas palavras
   - Verifica se o formato está correto
   - Exemplo: "A resposta tem pelo menos 50 caracteres?"

2. AVALIAÇÃO POR MODELO (Model-based)
   - O próprio Claude avalia a resposta
   - Mais flexível e inteligente
   - Exemplo: "A resposta está correta e completa?"

3. AVALIAÇÃO POR COMPARAÇÃO (Reference-based)
   - Compara com uma resposta "ideal"
   - Usa métricas como similaridade
   - Exemplo: "Quão perto está da resposta perfeita?"

Neste passo, vamos fazer AVALIAÇÃO POR MODELO,
pois é a mais poderosa e flexível.
"""



# 3. DEFINIR OS CRITÉRIOS DE AVALIAÇÃO
# -----------------------------------------
"""
Um eval precisa ter:
1. Uma PERGUNTA (input)
2. Uma RESPOSTA (output a avaliar)
3. CRITÉRIOS de avaliação
4. Um SISTEMA DE PONTUAÇÃO

Vamos criar um sistema que avalia:
- Clareza (a resposta é clara?)
- Precisão (a resposta está correta?)
- Completude (a resposta está completa?)
- Formato (está bem formatado?)
"""



# Prompt de sistema para o avaliador
PROMPT_AVALIADOR = """Você é um avaliador especialista em respostas de IA.

Sua tarefa é avaliar a qualidade de uma resposta com base nos seguintes critérios:

1. CLAREZA (0-10): A resposta é clara e fácil de entender?
2. PRECISÃO (0-10): A resposta está factualmente correta?
3. COMPLETUDE (0-10): A resposta responde completamente à pergunta?
4. FORMATO (0-10): A resposta está bem formatada?

IMPORTANTE:
- Retorne APENAS JSON válido com este formato:
{
    "clareza": número de 0 a 10,
    "precisao": número de 0 a 10,
    "completude": número de 0 a 10,
    "formato": número de 0 a 10,
    "nota_geral": média dos 4 critérios,
    "comentario": "breve comentário sobre a resposta"
}

- Seja honesto na avaliação
- 0 = muito ruim, 10 = perfeito
- Se não souber avaliar a precisão, marque 5 (neutro)
"""


# -----------------------------------------
# 4. FUNÇÃO DE AVALIAÇÃO
# -----------------------------------------
def avaliar_resposta(pergunta, resposta):
    """
    Avalia uma resposta usando o modelo Claude.

    Parâmetros:
        pergunta: A pergunta original
        resposta: A resposta a ser avaliada

    Retorna:
        Um dicionário com as notas e comentários
    """
    # Monta a mensagem para o avaliador
    mensagem_avaliacao = f"""Avalie a seguinte resposta:

PERGUNTA: {pergunta}

RESPOSTA A EVALUAR: {resposta}

Retorne a avaliação em JSON com os critérios solicitados."""


    try:
        # Faz a chamada para o modelo avaliar
        resultado = cliente.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=500,
            system=PROMPT_AVALIADOR,
            messages=[{"role": "user", "content": mensagem_avaliacao}]
        )


        texto = ""
        for bloco in resultado.content:
            if hasattr(bloco, 'text'):
                texto = bloco.text
                break

        try:
            avaliacao = json.loads(texto)
            return avaliacao
        except json.JSONDecodeError:
            # Se falhar, tenta extrair de markdown
            if "```json" in texto:
                inicio = texto.find("```json") + 7
                fim = texto.find("```", inicio)
                if fim > inicio:
                    avaliacao = json.loads(texto[inicio:fim].strip())
                    return avaliacao

            return {
                "erro": "Não foi possível avalizar",
                "texto_recebido" : texto
            }
    except Exception as e:
        return {"erro": str(e)}


# -----------------------------------------
# 5. FUNÇÃO PARA EXIBIR RESULTADOS BONITOS
# -----------------------------------------
def mostrar_avaliacao(avaliacao):
    """Exibe a avaliação de forma formatada."""
    print("\n" + "=" * 50)
    print("   📊 RESULTADO DA AVALIAÇÃO")
    print("=" * 50)

    if "erro" in avaliacao:
        print(f"❌ Erro na avaliação: {avaliacao['erro']}")
        return

    # Nota geral com cor
    nota = avaliacao.get("nota_geral", 0)
    if nota >= 8:
        emoji = "🟢"
        texto_nota = "Excelente"
    elif nota >= 6:
        emoji = "🟡"
        texto_nota = "Bom"
    elif nota >= 4:
        emoji = "🟠"
        texto_nota = "Regular"
    else:
        emoji = "🔴"
        texto_nota = "Ruim"

    print(f"\n{emoji} NOTA GERAL: {nota}/10 - {texto_nota}")

    print("\n📋 Critérios:")
    print(f"   Clareza:    {avaliacao.get('clareza', 'N/A')}/10")
    print(f"   Precisão:   {avaliacao.get('precisao', 'N/A')}/10")
    print(f"   Completude: {avaliacao.get('completude', 'N/A')}/10")
    print(f"   Formato:    {avaliacao.get('formato', 'N/A')}/10")

    print(f"\n💬 Comentário:")
    print(f"   {avaliacao.get('comentario', 'Sem comentário')}")

    print("\n" + "=" * 50)



# -----------------------------------------
# 6. TESTES
# -----------------------------------------
print("=" * 50)
print("   TESTE DE EVALS")
print("   Avaliando qualidade das respostas!")
print("=" * 50)
print()

# ============================================
# TESTE 1: Resposta boa
# ============================================
print("📝 TESTE 1: Avaliando uma boa resposta")
print("-" * 40)

pergunta1 = "O que é Python?"
resposta1 = """Python é uma linguagem de programação de alto nível,
criada por Guido van Rossum em 1991. É conhecida por sua sintaxe
limpa e legível, sendo usada em desenvolvimento web, ciência de
dados, IA, automação e muito mais.

Principais características:
- Fácil de aprender
- Versátil (múltiplos用途)
- Grande comunidade
- Muitas bibliotecas"""

avaliacao1 = avaliar_resposta(pergunta1, resposta1)
mostrar_avaliacao(avaliacao1)

# ============================================
# TESTE 2: Resposta ruim
# ============================================
print("\n📝 TESTE 2: Avaliando uma resposta incompleta")
print("-" * 40)

pergunta2 = "O que é Python?"
resposta2 = "Python é uma linguagem."

avaliacao2 = avaliar_resposta(pergunta2, resposta2)
mostrar_avaliacao(avaliacao2)

# ============================================
# TESTE 3: Resposta média
# ============================================
print("\n📝 TESTE 3: Avaliando uma resposta média")
print("-" * 40)

pergunta3 = "O que é Python?"
resposta3 = """Python é uma linguagem de programação popular criada por Guido van Rossum.
É usada para muitas coisas como sites, apps, e inteligência artificial."""

avaliacao3 = avaliar_resposta(pergunta3, resposta3)
mostrar_avaliacao(avaliacao3)

# ============================================
# TESTE 4: Resposta com formato ruim
# ============================================
print("\n📝 TESTE 4: Avaliando resposta com formato ruim")
print("-" * 40)

pergunta4 = "O que é Python?"
resposta4 = "python linguagem legal feita por guido. serve pra tudo. bom demais."

avaliacao4 = avaliar_resposta(pergunta4, resposta4)
mostrar_avaliacao(avaliacao4)

print("\n" + "=" * 50)
print("   FIM DOS TESTES")
print("=" * 50)
