# ============================================================
# PASSO 10: RAG (RETRIEVAL AUGMENTED GENERATION)
# ============================================================
#
# OBJETIVO: Aprender a buscar informações em documentos locais
#
# CONCEITO: RAG = Retrieval Augmented Generation
#           (Geração Aumentada por Recuperação)
#
# O que é?
# - O modelo busca informações em documentos locais
# - Usa essas informações para gerar respostas
# - Combine busca semântica + geração de texto
#
# Por que isso é importante?
# - Permite usar conhecimento específico (seus documentos)
# - Respostas mais precisas e contextuais
# - Não depende apenas do conhecimento do modelo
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
import json
from pathlib import Path
from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()

cliente = Anthropic(
    api_key=os.getenv("ANTHROPIC_API_KEY"),
    base_url=os.getenv("ANTHROPIC_BASE_URL")
)

# -----------------------------------------
# 2. O QUE É RAG?
# -----------------------------------------
"""
RAG = Retrieval Augmented Generation (Geração Aumentada por Recuperação)

O fluxo tradicional de um modelo de IA:
┌─────────────┐
│   PERGUNTA │
└─────┬──────┘
      ↓
┌─────────────┐
│   MODELO    │  ← Só conhece o que aprendeu no treinamento
│ (treinado) │
└─────┬──────┘
      ↓
┌─────────────┐
│  RESPOSTA   │  ← Pode não ter info atual ou específica
└─────────────┘

O fluxo com RAG:
┌─────────────┐
│   PERGUNTA  │
└─────┬───────┘
      ↓
┌─────────────┐
│   BUSCAR    │  ← Procura nos seus documentos
│ DOCUMENTOS  │
└─────┬───────┘
      ↓
┌─────────────┐
│ CONTEXTO   │  ← Encontra informações relevantes
│  (RAG)      │
└─────┬───────┘
      ↓
┌─────────────┐
│   MODELO    │  ← Responde usando o contexto encontrado
│  + RAG      │
└─────┬───────┘
      ↓
┌─────────────┐
│  RESPOSTA   │  ← Resposta baseada nos seus documentos
│  INFORMADA  │
└─────────────┘

EXEMPLO PRÁTICO:
- Você tem100 documentos sobre sua empresa
- Pergunta: "Qual a política de férias?"
- RAG busca nos documentos → encontra parágrafo relevante
- Modelo responde baseado nesse parágrafo
"""

# -----------------------------------------
# 3. SISTEMA SIMPLES DE RAG
# -----------------------------------------
"""
Para este exemplo educacional, vamos fazer um RAG SIMPLES:
1. Carregar documentos de uma pasta
2. Quebrar em pedaços (chunks)
3. Buscar por similaridade simples (palavras-chave)
4. Passar o contexto relevante para o modelo

Em produção, você usaria:
- Embeddings (vetores numéricos)
- Vector databases (Pinecone, Chroma, etc)
- Algoritmos de busca semântica sofisticados

Mas para APRENDER, vamos fazer a versão simples primeiro!
"""

# -----------------------------------------
# 4. CARREGAR DOCUMENTOS
# -----------------------------------------
def carregar_documentos(pasta="docs_rag"):
    """
    Carrega todos os arquivos .txt e .md de uma pasta.

    Parâmetros:
        pasta: nome da pasta com documentos

    Retorna:
        Lista de dicionários com {nome, conteudo}
    """
    documentos = []
    caminho_pasta = Path(pasta)

    # Se a pasta não existe, cria uma de exemplo
    if not caminho_pasta.exists():
        caminho_pasta.mkdir(exist_ok=True)
        criar_documentos_exemplo(caminho_pasta)

    # Carrega cada arquivo
    for arquivo in caminho_pasta.glob("*.txt"):
        conteudo = arquivo.read_text(encoding="utf-8")
        documentos.append({
            "nome": arquivo.name,
            "conteudo": conteudo
        })

    for arquivo in caminho_pasta.glob("*.md"):
        conteudo = arquivo.read_text(encoding="utf-8")
        documentos.append({
            "nome": arquivo.name,
            "conteudo": conteudo
        })

    return documentos


def criar_documentos_exemplo(pasta):
    """Cria documentos de exemplo para testar RAG."""
    # Documento 1: Sobre a empresa
    (pasta / "empresa.txt").write_text("""
Nossa Empresa XYZ
==================

A Empresa XYZ foi fundada em 2020 com o objetivo de democratizar
o acesso à tecnologia. Temos50 funcionários e estamos
localizados em São Paulo.

Nossos valores:
- Inovação constante
- Transparência
- Compromisso com o cliente
- Trabalho em equipe

Benefícios para funcionários:
- Plano de saúde
- Vale refeição
- Gympass
- Home office flexível
- Bonificação por resultados
    """, encoding="utf-8")

    # Documento 2: Política de férias
    (pasta / "ferias.txt").write_text("""
Política de Férias
===================

Todos os funcionários têm direito a 30 dias de férias após
12 meses de trabalho.

Regras:
- Férias podem ser divididas em até 3 períodos
- Um período deve ter no mínimo 10 dias
- Férias devem ser solicitadas com 30 dias de antecedência
- Acúmulo máximo de férias: 2 períodos

Durante as férias, o funcionário recebe:
- Salário normal do mês
- Adicional de 1/3 sobre o salário
- Benefícios continuam ativos
    """, encoding="utf-8")

    # Documento 3: Regulamento interno
    (pasta / "regulamento.txt").write_text("""
Regulamento Interno
====================

Horário de trabalho:
- Segunda a Sexta: 9h às 18h
- Intervalo para almoço: 12h às 13h
- Flexibilidade de30 minutos na entrada/saída

Normas de comportamento:
- Respeitar colegas e clientes
- Manter o ambiente limpo e organizado
- Não utilizar celular durante reuniões
- Vestir-se de forma profissional

Uso de equipamentos:
- Computadores são de uso pessoal
- Internet para fins profissionais
- Emails corporativos para comunicação oficial
- Senhas devem ser seguras e individuais
    """, encoding="utf-8")

    print("📁 Documentos de exemplo criados na pasta 'docs_rag'")


# -----------------------------------------
# 5. QUEBRAR EM CHUNKS
# -----------------------------------------
def quebrar_em_chunks(documentos, tamanho=200, sobreposicao=50):
    """
    Quebra documentos em pedaços menores (chunks).

    Parâmetros:
        documentos: lista de {nome, conteudo}
        tamanho: tamanho máximo de cada chunk (caracteres)
        sobreposicao: quantos caracteres sobrepõem entre chunks

    Retorna:
        Lista de {nome, chunk, chunk_id}
    """
    chunks = []

    for doc in documentos:
        conteudo = doc["conteudo"].strip()
        nome = doc["nome"]

        # Quebra por parágrafos primeiro
        paragrafos = conteudo.split("\n\n")

        chunk_atual = ""
        chunk_id = 0

        for paragrafo in paragrafos:
            # Se o parágrafo é muito grande, quebra em linhas
            if len(paragrafo) > tamanho:
                linhas = paragrafo.split("\n")
                for linha in linhas:
                    if len(chunk_atual) + len(linha) > tamanho:
                        if chunk_atual:
                            chunks.append({
                                "nome": nome,
                                "chunk": chunk_atual.strip(),
                                "chunk_id": chunk_id
                            })
                            chunk_id += 1
                            chunk_atual = linha + "\n"
                        else:
                            chunk_atual = linha + "\n"
                    else:
                        chunk_atual += linha + "\n"
            else:
                # Se adicionar parágrafo ultrapassa limite, salva chunk atual
                if len(chunk_atual) + len(paragrafo) > tamanho:
                    if chunk_atual:
                        chunks.append({
                            "nome": nome,
                            "chunk": chunk_atual.strip(),
                            "chunk_id": chunk_id
                        })
                        chunk_id += 1
                        chunk_atual = paragrafo + "\n\n"
                    else:
                        chunk_atual = paragrafo + "\n\n"
                else:
                    chunk_atual += paragrafo + "\n\n"

        # Salva último chunk
        if chunk_atual.strip():
            chunks.append({
                "nome": nome,
                "chunk": chunk_atual.strip(),
                "chunk_id": chunk_id
            })

    return chunks


# -----------------------------------------
# 6. BUSCAR POR SIMILARIDADE SIMPLES
# -----------------------------------------
def buscar_contexto(chunks, pergunta, top_k=3):
    """
    Busca chunks relevantes baseado na pergunta.

    Usa busca por palavras-chave simples:
    - Conta quantas palavras da pergunta aparecem no chunk
    - Retorna os top_k mais relevantes

    Parâmetros:
        chunks: lista de {nome, chunk, chunk_id}
        pergunta: texto da pergunta
        top_k: quantos resultados retornar

    Retorna:
        Lista dos top_k chunks mais relevantes
    """
    # Extrai palavras da pergunta (minusculo, sem palavras vazias)
    palavras_vazias = {"a", "o", "e", "de", "do", "da", "em", "no", "na", "um",
                       "uma", "é", "os", "as", "que", "para", "com", "por", "se",
                       "ao", "à", "mas", "ou", "também", "não", "sim", "mais",
                       "como", "qual", "quais", "o", "a", "sobre", "tem", "há"}

    palavras_pergunta = set(
        palavra.lower().strip("?!.,;:")
        for palavra in pergunta.split()
        if palavra.lower() not in palavras_vazias and len(palavra) > 2
    )

    # Calcula pontuação de relevância para cada chunk
    resultados = []
    for chunk in chunks:
        palavras_chunk = set(
            palavra.lower().strip("?!.,;:")
            for palavra in chunk["chunk"].split()
        )

        # Conta palavras em comum
        palavras_em_comum = palavras_pergunta & palavras_chunk
        pontuacao = len(palavras_em_comum)

        if pontuacao > 0:
            resultados.append({
                **chunk,
                "pontuacao": pontuacao
            })

    # Ordena por pontuação e retorna top_k
    resultados.sort(key=lambda x: x["pontuacao"], reverse=True)
    return resultados[:top_k]


# -----------------------------------------
# 7. MONTAR CONTEXTO PARA O MODELO
# -----------------------------------------
def montar_contexto(chunks_relevantes):
    """
    Monta o texto de contexto com os chunks relevantes.
    """
    if not chunks_relevantes:
        return "Nenhum contexto encontrado."

    contexto = "INFORMAÇÕES DOS DOCUMENTOS:\n\n"

    for i, chunk in enumerate(chunks_relevantes, 1):
        contexto += f"[Documento: {chunk['nome']}]\n"
        contexto += f"{chunk['chunk']}\n\n"

    return contexto


# -----------------------------------------
# 8. FUNÇÃO PRINCIPAL: RAG
# -----------------------------------------
def perguntar_com_rag(pergunta, pasta="docs_rag"):
    """
    Responde uma pergunta usando RAG (busca em documentos).

    Parâmetros:
        pergunta: a pergunta do usuário
        pasta: pasta onde estão os documentos

    Retorna:
        Resposta do modelo baseada nos documentos
    """
    print(f"\n🔍 Buscando em documentos...")

    # 1. Carrega documentos
    documentos = carregar_documentos(pasta)

    # 2. Quebra em chunks
    chunks = quebrar_em_chunks(documentos)

    # 3. Busca chunks relevantes
    chunks_relevantes = buscar_contexto(chunks, pergunta)

    # 4. Monta contexto
    contexto = montar_contexto(chunks_relevantes)

    print(f"📄 Encontrados {len(chunks_relevantes)} trechos relevantes")

    # 5. Monta prompt com contexto
    prompt_rag = f"""Você é um assistente que responde perguntas baseado em documentos fornecidos.

Use APENAS as informações dos documentos abaixo para responder.
Se a informação não estiver nos documentos, diga que não sabe.

{contexto}

PERGUNTA: {pergunta}

Responda de forma clara e cite de qual documento veio a informação."""

    # 6. Faz a pergunta ao modelo
    resultado = cliente.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt_rag}]
    )

    # 7. Extrai resposta
    texto = ""
    for bloco in resultado.content:
        if hasattr(bloco, 'text'):
            texto = bloco.text
            break

    return texto, chunks_relevantes


# -----------------------------------------
# 9. TESTES
# -----------------------------------------
print("=" * 50)
print("   TESTE DE RAG")
print("   Buscando informações em documentos!")
print("=" * 50)
print()

# ============================================
# TESTE 1: Pergunta sobre empresa
# ============================================
print("📝 TESTE 1: Pergunta sobre a empresa")
print("-" * 40)
pergunta1 = "Quantos funcionários a empresa tem?"
resposta1, contextos1 = perguntar_com_rag(pergunta1)
print(f"\n👤 Você: {pergunta1}")
print(f"\n🤖 Claude: {resposta1}")
print("\n📄 Fontes:")
for ctx in contextos1:
    print(f"   - {ctx['nome']} (relevância: {ctx['pontuacao']})")
print()

# ============================================
# TESTE 2: Pergunta sobre férias
# ============================================
print("📝 TESTE 2: Pergunta sobre férias")
print("-" * 40)
pergunta2 = "Quantos dias de férias tenho direito?"
resposta2, contextos2 = perguntar_com_rag(pergunta2)
print(f"\n👤 Você: {pergunta2}")
print(f"\n🤖 Claude: {resposta2}")
print("\n📄 Fontes:")
for ctx in contextos2:
    print(f"   - {ctx['nome']} (relevância: {ctx['pontuacao']})")
print()

# ============================================
# TESTE 3: Pergunta sobre horário
# ============================================
print("📝 TESTE 3: Pergunta sobre horário")
print("-" * 40)
pergunta3 = "Qual o horário de trabalho?"
resposta3, contextos3 = perguntar_com_rag(pergunta3)
print(f"\n👤 Você: {pergunta3}")
print(f"\n🤖 Claude: {resposta3}")
print("\n📄 Fontes:")
for ctx in contextos3:
    print(f"   - {ctx['nome']} (relevância: {ctx['pontuacao']})")
print()

# ============================================
# TESTE 4: Pergunta sem contexto
# ============================================
print("📝 TESTE 4: Pergunta que não tem nos documentos")
print("-" * 40)
pergunta4 = "Qual a cor da logo da empresa?"
resposta4, contextos4 = perguntar_com_rag(pergunta4)
print(f"\n👤 Você: {pergunta4}")
print(f"\n🤖 Claude: {resposta4}")
print("\n📄 Fontes:")
for ctx in contextos4:
    print(f"   - {ctx['nome']} (relevância: {ctx['pontuacao']})")
print()

print("=" * 50)
print("   FIM DOS TESTES")
print("=" * 50)

# -----------------------------------------
# 10. CONCEITOS-CHAVE (RESUMO)
# -----------------------------------------
"""
O QUE APRENDEMOS NESTE PASSO:

1. O QUE É RAG?
   - Retrieval Augmented Generation
   - Busca informações + Gera resposta
   - Combina seus documentos com o modelo

2. FLUXO DO RAG:
   - Pergunta → Busca → Contexto → Modelo → Resposta

3. COMPONENTES:
   - Carregador de documentos
   - Quebrador em chunks
   - Buscador de relevância
   - Montador de contexto
   - Modelo gerador

4. VERSÃO SIMPLES vs PRODUÇÃO:
   SIMPLES (neste passo):
   - Busca por palavras-chave
   - Sem embeddings
   - Sem vector DB

   PRODUÇÃO:
   - Embeddings (vetores)
   - Vector databases (Pinecone, Chroma)
   - Busca semântica sofisticada
   - Reranking

5. PRÓXIMOS PASSOS:
   - Passo 11: Context Window (limites de tokens)
   - Passo 12: Multimodal (imagens)
   - Projeto Final: Integrar tudo!
"""
