"""
MixResearch Agent - Fase 1: Exemplo de Uso Básico

Este script demonstra como usar a classe PesquisadorBasico
para realizar pesquisas em qualquer tema.

Execute: python examples/basic_research.py
"""

import json  # Para formatar a saída JSON
import sys  # Para manipular caminhos
from pathlib import Path  # Para trabalhar com caminhos de arquivo

# Adiciona src ao path para permitir imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

# Importa a classe PesquisadorBasico
from researcher import PesquisadorBasico


def main() -> None:
    """
    Demonstra a funcionalidade básica de pesquisa.

    Este exemplo mostra:
    1. Criar uma instância do PesquisadorBasico
    2. Chamar o método pesquisar com um tema
    3. Manipular a resposta JSON estruturada
    """
    print("=" * 60)
    print("MixResearch Agent - Exemplo de Pesquisa Básica")
    print("=" * 60)
    print()

    # Cria a instância do pesquisador
    pesquisador = PesquisadorBasico()

    # Define o tema a pesquisar
    tema = "Novidades do Python 3.12"

    print(f"Pesquisando tema: {tema}")
    print("-" * 60)
    print()

    # Realiza a pesquisa
    resultado = pesquisador.pesquisar(tema)

    # Verifica se houve erro
    if "erro" in resultado:
        print(f"Erro: {resultado['erro']}")
        return

    # Mostra os resultados em formato legível
    print(f"Tema: {resultado['topico']}")
    print(f"Confiança: {resultado['confianca']}")
    print()
    print("Descobertas:")
    print("-" * 60)

    # Itera sobre cada descoberta e mostra formatado
    for i, descoberta in enumerate(resultado["descobertas"], 1):
        print(f"\n{i}. {descoberta['titulo']}")
        print(f"   {descoberta['explicacao']}")

    print()
    print("=" * 60)
    print("Saída JSON crua:")
    print("-" * 60)
    print(json.dumps(resultado, indent=2, ensure_ascii=False))


# Permite rodar diretamente ou importar
if __name__ == "__main__":
    main()