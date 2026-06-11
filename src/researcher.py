"""
MixResearch Agent - Fase 1: Sistema Básico de Pesquisa

Este módulo contém a classe PesquisadorBasico que fornece
um assistente de pesquisa simples usando a API do aibee.cloud.

Atualizado para funcionar com aibee.cloud
"""

import json  # Para trabalhar com dados JSON
import os   # Para variáveis de ambiente
from typing import Any, Optional  # Para type hints mais específicos

from anthropic import Anthropic, APIError  # Cliente da Anthropic
from dotenv import load_dotenv  # Para carregar variáveis de ambiente

# Carrega as variáveis do arquivo .env (API key e base URL)
load_dotenv()


class PesquisadorBasico:
    """
    Assistente de pesquisa básico que usa a API do aibee.cloud para pesquisar temas.

    Esta classe fornece uma interface simples para gerar
    resultados de pesquisa estruturados em qualquer tema usando o modelo Claude.

    Atributos:
        cliente: Instância do cliente da API da Anthropic.
        modelo: Identificador do modelo usado para pesquisa.
    """

    # Este é o prompt do sistema - instrui o Claude como responder
    PROMPT_SISTEMA = """Você é um assistente de pesquisa especialista com conhecimento
aprofundado em múltiplas áreas. Sua tarefa é pesquisar o tema dado e fornecer
uma resposta em JSON estruturado.

IMPORTANTE: Você DEVE retornar APENAS JSON válido, sem texto adicional.

O JSON deve ter exatamente esta estrutura:
{
    "topico": "a string do tema original",
    "descobertas": [
        {
            "titulo": "Título breve da descoberta 1",
            "explicacao": "Explicação detalhada de 2-3 linhas"
        },
        ... (exatamente 5 descobertas)
    ],
    "confianca": "alta|media|baixa"
}

Regras:
- Retorne exatamente 5 descobertas
- Cada descoberta deve ter um "titulo" (string) e "explicacao" (2-3 linhas)
- A confianca deve refletir quão confiante você está nas descobertas:
  - "alta" = bem documentado, múltiplas fontes
  - "media" = alguma incerteza ou fontes limitadas
  - "baixa" = tema especulativo ou novo
- O tema deve ser preservado exatamente como foi dado
- NÃO adicione nenhum texto fora do JSON
- NÃO use blocos de código markdown"""

    def __init__(self) -> None:
        """
        Inicializa o PesquisadorBasico com um cliente da API do aibee.cloud.

        O cliente é configurado usando as variáveis de ambiente:
        - ANTHROPIC_API_KEY: Sua chave de API
        - ANTHROPIC_BASE_URL: URL base da API (https://api.aibee.cloud)

        Levanta um erro se as variáveis de ambiente não estiverem configuradas.
        """
        api_key = os.getenv("ANTHROPIC_API_KEY")
        base_url = os.getenv("ANTHROPIC_BASE_URL")

        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY não está configurada no .env")
        if not base_url:
            raise ValueError("ANTHROPIC_BASE_URL não está configurada no .env")

        # ✅ CRIA CLIENTE COM AIBEE.CLOUD
        self.cliente = Anthropic(
            api_key=api_key,
            base_url=base_url
        )
        self.modelo = "claude-sonnet-4-6"  # Modelo disponível no aibee.cloud

    def _extrair_texto(self, response) -> str:
        """
        Extrai texto da resposta, tratando diferentes tipos de blocos.

        Suporta TextBlock, ThinkingBlock e outros tipos de conteúdo.
        """
        for block in response.content:
            if hasattr(block, 'text'):
                return block.text
        return ""

    def pesquisar(self, tema: str) -> dict[str, Any]:
        """
        Pesquisa um tema e retorna descobertas estruturadas.

        Args:
            tema: O tema de pesquisa a investigar.

        Returns:
            Um dicionário contendo:
                - topico: A string do tema original
                - descobertas: Lista de 5 dicionários com titulo/explicacao
                - confianca: Nível de confiança (alta/media/baixa)
                - erro: Mensagem de erro se algo deu errado (opcional)

        Example:
            >>> pesquisador = PesquisadorBasico()
            >>> resultado = pesquisador.pesquisar("Machine Learning básico")
            >>> resultado["descobertas"][0]["titulo"]
            'Aprendizado Supervisionado'
        """
        try:
            # Faz a chamada para a API do aibee.cloud
            resposta = self.cliente.messages.create(
                model=self.modelo,
                max_tokens=2048,  # Limite de tokens na resposta
                system=self.PROMPT_SISTEMA,  # Instruções para o modelo
                messages=[
                    {
                        "role": "user",
                        "content": f"Pesquise este tema e retorne JSON: {tema}"
                    }
                ]
            )

            # Extrai o texto da resposta (trata ThinkingBlock)
            texto_resposta = self._extrair_texto(resposta).strip()

            if not texto_resposta:
                return {
                    "topico": tema,
                    "descobertas": [],
                    "confianca": "baixa",
                    "erro": "Resposta vazia recebida da API"
                }

            # Tenta converter o texto em JSON
            try:
                resultado = json.loads(texto_resposta)
            except json.JSONDecodeError:
                # Se falhou, tenta extrair JSON de blocos de código markdown
                resultado = self._extrair_json_de_markdown(texto_resposta, tema)

            # Garante que a estrutura tem todos os campos necessários
            if "descobertas" not in resultado:
                resultado["descobertas"] = []
            if "confianca" not in resultado:
                resultado["confianca"] = "media"
            if resultado.get("topico") != tema:
                resultado["topico"] = tema

            return resultado

        except APIError as e:
            # Erro específico da API
            mensagem_erro = str(e)
            if "401" in mensagem_erro or "invalid" in mensagem_erro.lower():
                mensagem_erro = "Erro de autenticação. Verifique ANTHROPIC_API_KEY e ANTHROPIC_BASE_URL no .env"
            elif "not supported" in mensagem_erro.lower():
                mensagem_erro = f"Modelo '{self.modelo}' não suportado. Use: claude-opus-4-8, claude-sonnet-4-6, etc"

            return {
                "topico": tema,
                "descobertas": [],
                "confianca": "baixa",
                "erro": f"Erro da API: {mensagem_erro[:100]}"
            }

        except Exception as e:
            # Algo deu errado na requisição (ex: sem internet, API key inválida)
            return {
                "topico": tema,
                "descobertas": [],
                "confianca": "baixa",
                "erro": f"Requisição à API falhou: {type(e).__name__}: {str(e)[:100]}"
            }

    def _extrair_json_de_markdown(self, texto: str, tema: str) -> dict[str, Any]:
        """
        Tenta extrair JSON de blocos de código markdown.

        Procura por ```json...``` ou ```...```
        """
        if "```json" in texto:
            # Extrai conteúdo entre ```json e ```
            inicio = texto.find("```json") + 7
            fim = texto.find("```", inicio)
            if fim > inicio:
                try:
                    return json.loads(texto[inicio:fim].strip())
                except json.JSONDecodeError:
                    pass

        elif "```" in texto:
            # Extrai conteúdo entre ``` e ```
            inicio = texto.find("```") + 3
            fim = texto.find("```", inicio)
            if fim > inicio:
                try:
                    return json.loads(texto[inicio:fim].strip())
                except json.JSONDecodeError:
                    pass

        # Não conseguiu extrair JSON
        return {
            "topico": tema,
            "descobertas": [],
            "confianca": "baixa",
            "erro": "Falha ao analisar resposta JSON da API"
        }


# Permite rodar o arquivo diretamente para testar
if __name__ == "__main__":
    # Teste rápido
    try:
        pesquisador = PesquisadorBasico()
        resultado = pesquisador.pesquisar("Novidades do Python 3.12")
        print(json.dumps(resultado, indent=2, ensure_ascii=False))
    except ValueError as e:
        print(f"❌ Erro de configuração: {e}")
        print("\n📝 Configure seu arquivo .env assim:")
        print("  ANTHROPIC_API_KEY=sk-kpa-...")
        print("  ANTHROPIC_BASE_URL=https://api.aibee.cloud")
