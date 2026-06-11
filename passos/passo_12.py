# ============================================================
# PASSO 12: MULTIMODAL (IMAGENS)
# ============================================================
#
# OBJETIVO: Aprender a enviar e receber imagens
#
# CONCEITO: Multimodal = Modelo que entende múltiplos tipos
#           de conteúdo (texto + imagens)
#
# O que é?
# - Claude pode receber imagens e entender o conteúdo
# - Pode gerar/responder sobre imagens
# - Útil para análise de documentos, screenshots, fotos
#
# Por que isso é importante?
# - Análise de documentos (OCR-like)
# - Screenshot debugging
# - Descrição de imagens
# - Extração de texto de imagens
#
# ============================================================

# -----------------------------------------
# 1. FIX DE ENCODING + IMPORTS
# -----------------------------------------
import sys
import io
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
from PIL import Image, ImageDraw, ImageFont
import os
import base64  # Para converter imagem para base64
from pathlib import Path
from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()

cliente = Anthropic(
    api_key=os.getenv("ANTHROPIC_API_KEY"),
    base_url=os.getenv("ANTHROPIC_BASE_URL")
)

# -----------------------------------------
# 2. O QUE É MULTIMODAL?
# -----------------------------------------
"""
MODELOS TRADICIONAIS vs MULTIMODAL:

TRADICIONAL (só texto):
┌─────────────┐     ┌─────────────┐
│   TEXTO     │ ──▶ │   TEXTO     │
│  (input)    │     │  (output)   │
└─────────────┘     └─────────────┘

MULTIMODAL (texto + imagens):
┌─────────────┐     ┌─────────────┐
│   TEXTO     │     │   TEXTO     │
│ + IMAGEM   │ ──▶ │ + ANÁLISE  │
│  (input)    │     │  (output)   │
└─────────────┘     └─────────────┘

TIPOS DE IMAGENS SUPORTADAS:
- PNG (.png)
- JPEG (.jpg, .jpeg)
- GIF (.gif)
- WebP (.webp)

LIMITES:
- Tamanho máximo: 10MB por imagem
- Recomendado: até 5MB para melhor performance
- Resolução: funciona melhor com imagens menores
"""

# -----------------------------------------
# 3. CARREGAR IMAGEM EM BASE64
# -----------------------------------------
def carregar_imagem_base64(caminho):
    """
    Carrega uma imagem e converte para base64.

    Parâmetros:
        caminho: caminho do arquivo de imagem

    Retorna:
        String base64 da imagem
    """
    with open(caminho, "rb") as imagem:
        dados = imagem.read()
        base64_dados = base64.b64encode(dados).decode("utf-8")

    return base64_dados


def get_tipo_mime(caminho):
    """
    Retorna o tipo MIME baseado na extensão do arquivo.
    """
    extensoes = {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".gif": "image/gif",
        ".webp": "image/webp"
    }

    extensao = Path(caminho).suffix.lower()
    return extensoes.get(extensao, "image/png")


# -----------------------------------------
# 4. ANALISAR IMAGEM
# -----------------------------------------
def analisar_imagem(caminho_imagem, pergunta="O que você vê nesta imagem?"):
    """
    Analisa uma imagem usando o Claude.

    Parâmetros:
        caminho_imagem: caminho do arquivo de imagem
        pergunta: pergunta sobre a imagem

    Retorna:
        Resposta do modelo sobre a imagem
    """
    # Carrega a imagem em base64
    imagem_base64 = carregar_imagem_base64(caminho_imagem)
    tipo_mime = get_tipo_mime(caminho_imagem)

    # Monta a mensagem com imagem
    mensagem = {
        "role": "user",
        "content": [
            {
                "type": "image",
                "source": {
                    "type": "base64",
                    "media_type": tipo_mime,
                    "data": imagem_base64
                }
            },
            {
                "type": "text",
                "text": pergunta
            }
        ]
    }

    # Faz a chamada
    resultado = cliente.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        messages=[mensagem]
    )

    # Extrai resposta
    texto = ""
    for bloco in resultado.content:
        if hasattr(bloco, 'text'):
            texto = bloco.text
            break

    return texto


# -----------------------------------------
# 5. ANALISAR MÚLTIPLAS IMAGENS
# -----------------------------------------
def analisar_multiplas_imagens(caminhos, pergunta):
    """
    Analisa múltiplas imagens usando o Claude.

    Parâmetros:
        caminhos: lista de caminhos de imagens
        pergunta: pergunta sobre as imagens

    Retorna:
        Resposta do modelo
    """
    conteudo = []

    # Adiciona cada imagem
    for caminho in caminhos:
        imagem_base64 = carregar_imagem_base64(caminho)
        tipo_mime = get_tipo_mime(caminho)

        conteudo.append({
            "type": "image",
            "source": {
                "type": "base64",
                "media_type": tipo_mime,
                "data": imagem_base64
            }
        })

    # Adiciona a pergunta
    conteudo.append({
        "type": "text",
        "text": pergunta
    })

    # Faz a chamada
    resultado = cliente.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        messages=[{"role": "user", "content": conteudo}]
    )

    # Extrai resposta
    texto = ""
    for bloco in resultado.content:
        if hasattr(bloco, 'text'):
            texto = bloco.text
            break

    return texto


# -----------------------------------------
# 6. EXTRAIR TEXTO DE IMAGEM (OCR SIMPLES)
# -----------------------------------------
def extrair_texto_imagem(caminho_imagem):
    """
    Extrai texto de uma imagem (como OCR simples).

    Parâmetros:
        caminho_imagem: caminho do arquivo de imagem

    Retorna:
        Texto extraído da imagem
    """
    return analisar_imagem(
        caminho_imagem,
        "Extraia todo o texto visível nesta imagem. Retorne apenas o texto, sem comentários."
    )


# -----------------------------------------
# 7. CRIAR IMAGEM DE TESTE
# -----------------------------------------
def criar_imagem_teste():
    """
    Cria uma imagem de teste simples com texto.
    """
    # Cria pasta de imagens
    pasta_imagens = Path("imagens_teste")
    pasta_imagens.mkdir(exist_ok=True)

    # Cria imagem com texto
    img = Image.new('RGB', (500, 200), color='lightblue')
    d = ImageDraw.Draw(img)

    # Texto para adicionar
    texto = "MixResearch Agent\nPython e muito legal!\nAnthropic API"

    # Desenha o texto (usa fonte padrão)
    d.text((20, 50), texto, fill='black')

    # Salva a imagem
    caminho = pasta_imagens / "teste.png"
    img.save(caminho)

    print(f"✅ Imagem de teste criada: {caminho}")
    return str(caminho)


# -----------------------------------------
# 8. TESTES
# -----------------------------------------
print("=" * 50)
print("   TESTE DE MULTIMODAL")
print("   Analisando imagens!")
print("=" * 50)
print()

# Cria pasta de imagens
criar_imagem_teste()

print("\n" + "-" * 40)
print("📝 TESTE 1: Analisar uma imagem")
print("-" * 40)

# Verifica se existe imagem de teste
pasta_imagens = Path("imagens_teste")
imagens = list(pasta_imagens.glob("*.png")) + \
 list(pasta_imagens.glob("*.jpg")) + \
          list(pasta_imagens.glob("*.jpeg"))

if imagens:
    # Usa a primeira imagem encontrada
    caminho_imagem = str(imagens[0])
    print(f"\n📷 Imagem: {caminho_imagem}")

    # Analisa a imagem
    resultado = analisar_imagem(caminho_imagem, "Descreva esta imagem em detalhes.")
    print(f"\n🤖 Claude: {resultado}")

    # Extrai texto
    print("\n📝 Extraindo texto da imagem...")
    texto = extrair_texto_imagem(caminho_imagem)
    print(f"📄 Texto extraído: {texto if texto else '(nenhum texto encontrado)'}")

else:
    print("\n⚠️ Nenhuma imagem encontrada na pasta 'imagens_teste'")
    print("   Adicione uma imagem para testar!")

print("\n" + "-" * 40)
print("📝 TESTE 2: Análise de screenshot (conceito)")
print("-" * 40)

print("""
💡 Para testar com screenshot:
1. Tire um screenshot da sua tela
2. Salve como 'screenshot.png' na pasta 'imagens_teste'
3. Use este código:

from pathlib import Path

# Lista imagens disponíveis
pasta = Path("imagens_teste")
for img in pasta.glob("*"):
    if img.suffix.lower() in ['.png', '.jpg', '.jpeg', '.gif', '.webp']:
        print(f"📷 {img.name}")

# Analisa uma imagem específica
resultado = analisar_imagem("imagens_teste/screenshot.png", "O que está acontecendo nesta tela?")
print(resultado)
""")

print("\n" + "-" * 40)
print("📝 EXEMPLO: Código para múltiplas imagens")
print("-" * 40)

print("""
# Analisar múltiplas imagens
caminhos = [
    "imagens_teste/foto1.jpg",
    "imagens_teste/foto2.jpg"
]

resultado = analisar_multiplas_imagens(
    caminhos,
    "Compare estas duas imagens. Quais são as diferenças?"
)
print(resultado)
""")

print("\n" + "=" * 50)
print("   FIM DOS TESTES")
print("=" * 50)

# -----------------------------------------
# 9. CONCEITOS-CHAVE (RESUMO)
# -----------------------------------------
"""
O QUE APRENDEMOS NESTE PASSO:

1. O QUE É MULTIMODAL?
   - Modelo que entende texto + imagens
   - Pode analisar, descrever, extrair texto
   - Útil para OCR, análise de screenshots, etc

2. COMO ENVIAR IMAGENS:
   - Converter imagem para base64
   - Montar estrutura de conteúdo
   - Enviar junto com texto

3. ESTRUTURA DA MENSAGEM:
   content: [
       {type: "image", source: {...}},
       {type: "text", text: "pergunta"}
   ]

4. TIPOS SUPORTADOS:
   - PNG, JPEG, GIF, WebP
   - Máximo 10MB por imagem
   - Recomendado até 5MB

5. CASOS DE USO:
   - Análise de documentos
   - Debug de screenshots
   - Extração de texto (OCR)
   - Descrição de imagens
   - Comparação de imagens

6. PRÓXIMOS PASSOS:
   - Projeto Final: Integrar tudo que aprendemos!
   - Ferramentas combinadas
   - Interface completa
"""

# -----------------------------------------
# 10. PRÓXIMO PASSO: PROJETO FINAL
# -----------------------------------------

