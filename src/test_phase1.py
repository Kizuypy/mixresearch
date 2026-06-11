"""
MixResearch Agent - Fase 1: Suite de Testes

Este módulo contém testes funcionais para a classe PesquisadorBasico.
Execute com: python src/test_phase1.py

Atualizado para funcionar com aibee.cloud
"""

import json  # Para validar respostas JSON
import os   # Para variáveis de ambiente
import sys  # Para manipular caminhos de importação
from pathlib import Path  # Para trabalhar com caminhos de arquivo
from typing import Any

# Configura encoding UTF-8 para evitar erros no Windows
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

# Adiciona src ao path para permitir imports
sys.path.insert(0, str(Path(__file__).parent))

# Importa a classe que vamos testar
from researcher import PesquisadorBasico


def testar_inicializacao() -> bool:
    """Testa se o PesquisadorBasico pode ser instanciado corretamente."""
    try:
        pesquisador = PesquisadorBasico()

        # Verifica se o objeto foi criado
        assert pesquisador is not None, "Pesquisador não foi instanciado"

        # Verifica se o cliente foi inicializado
        assert pesquisador.cliente is not None, "Cliente não foi inicializado"

        # Verifica se o modelo está correto
        assert pesquisador.modelo == "claude-sonnet-4-6", f"Modelo incorreto: {pesquisador.modelo}"

        print("[OK] Teste de inicializacao passou")
        return True

    except Exception as e:
        print(f"[ERRO] Teste de inicializacao falhou: {e}")
        return False


def testar_validade_json(resultado: dict[str, Any]) -> bool:
    """Testa se o resultado pode ser serializado para JSON."""
    try:
        # Converte para string JSON
        json_str = json.dumps(resultado, indent=2, ensure_ascii=False)

        # Converte de volta para verificar integridade
        parsed = json.loads(json_str)
        assert parsed == resultado, "JSON não mantém integridade após serialização"

        print("[OK] Teste de validade JSON passou")
        return True

    except json.JSONDecodeError as e:
        print(f"[ERRO] JSON inválido: {e}")
        return False
    except Exception as e:
        print(f"[ERRO] Teste de validade JSON falhou: {e}")
        return False


def testar_estrutura(resultado: dict[str, Any]) -> bool:
    """Testa se o resultado tem a estrutura esperada."""
    erros = []

    # Verifica se há erro na resposta
    if "erro" in resultado and resultado["erro"]:
        erros.append(f"Erro na pesquisa: {resultado['erro']}")
        print("[ERRO] Validação de estrutura falhou:")
        for erro in erros:
            print(f"  - {erro}")
        return False

    # Verifica chaves obrigatórias
    chaves_obrigatorias = ["topico", "descobertas", "confianca"]
    for chave in chaves_obrigatorias:
        if chave not in resultado:
            erros.append(f"Falta chave obrigatória: {chave}")

    # Verifica se descobertas é uma lista com exatamente 5 itens
    if "descobertas" in resultado:
        if not isinstance(resultado["descobertas"], list):
            erros.append("'descobertas' deve ser uma lista")
        elif len(resultado["descobertas"]) != 5:
            erros.append(f"Esperado 5 descobertas, obteve {len(resultado['descobertas'])}")
        else:
            # Verifica cada descoberta tem as chaves necessárias
            for i, descoberta in enumerate(resultado["descobertas"]):
                if not isinstance(descoberta, dict):
                    erros.append(f"Descoberta {i} deve ser um dicionário")
                elif "titulo" not in descoberta:
                    erros.append(f"Descoberta {i} sem 'titulo'")
                elif "explicacao" not in descoberta:
                    erros.append(f"Descoberta {i} sem 'explicacao'")

    # Verifica se confianca tem um valor válido
    confiancas_validas = ["alta", "media", "baixa"]
    if "confianca" in resultado and resultado["confianca"] not in confiancas_validas:
        erros.append(f"Valor de confianca inválido: {resultado['confianca']}")

    if erros:
        print("[ERRO] Validação de estrutura falhou:")
        for erro in erros:
            print(f"  - {erro}")
        return False

    print("[OK] Validação de estrutura passou")
    return True


def validar_configuracao() -> bool:
    """Valida se as variáveis de ambiente estão configuradas."""
    from dotenv import load_dotenv

    load_dotenv()

    api_key = os.getenv("ANTHROPIC_API_KEY")
    base_url = os.getenv("ANTHROPIC_BASE_URL")

    erros = []

    if not api_key:
        erros.append("[X] ANTHROPIC_API_KEY não está configurada no .env")

    if not base_url:
        erros.append("[X] ANTHROPIC_BASE_URL não está configurada no .env")

    if erros:
        print("[AVISO]  ERROS DE CONFIGURAÇÃO:\n")
        for erro in erros:
            print(f"  {erro}")
        print("\n[i] Configure seu arquivo .env assim:")
        print("  ANTHROPIC_API_KEY=sk-kpa-...")
        print("  ANTHROPIC_BASE_URL=https://api.aibee.cloud")
        return False

    return True


def executar_testes() -> None:
    """Executa todos os testes e exibe os resultados."""
    print("\n" + "=" * 60)
    print("MixResearch Agent - Suite de Testes Fase 1")
    print("=" * 60)
    print()

    # Valida configuração
    if not validar_configuracao():
        print("\n[ERRO] Configuração inválida, não é possível continuar")
        return

    print("[OK] Configuração validada\n")

    # Testa inicialização
    if not testar_inicializacao():
        print("\n[ERRO] Inicialização falhou, não é possível continuar")
        return

    print()

    # Executa pesquisa de teste
    tema = "Novidades do Python 3.12"
    print(f"Pesquisando tema: '{tema}'...")
    print("-" * 60)
    print()

    pesquisador = PesquisadorBasico()
    resultado = pesquisador.pesquisar(tema)

    # Mostra o resultado
    print("Resultado:")
    print("-" * 60)
    print(json.dumps(resultado, indent=2, ensure_ascii=False))
    print("-" * 60)
    print()

    # Executa as validações
    print("Executando validações...")
    print("-" * 60)

    todos_passaram = True
    todos_passaram &= testar_validade_json(resultado)
    todos_passaram &= testar_estrutura(resultado)

    print()
    print("=" * 60)
    if todos_passaram:
        print("[OK] TODOS OS TESTES PASSARAM!")
    else:
        print("[ERRO] ALGUNS TESTES FALHARAM")
    print("=" * 60)
    print()


# Permite rodar diretamente ou importar
if __name__ == "__main__":
    executar_testes()
