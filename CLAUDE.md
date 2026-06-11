# MixResearch Agent - Claude Code

## Visão Geral

Este é um projeto educacional que demonstra os conceitos da API Claude da Anthropic através de 12 passos práticos.

## Estrutura do Projeto

```
mixresearch/
├── src/                   # Código principal
│   ├── researcher.py      # Classe PesquisadorBasico
│   └── test_phase1.py     # Testes
│
├── passos/                # 12 passos de aprendizado
│   ├── passo_01.py # Requisição básica
│   ├── passo_02.py        # System prompts
│   ├── passo_03.py        # Multi-turn
│   ├── passo_04.py        # Streaming
│   ├── passo_05.py        # Tool Use
│   ├── passo_06.py        # Múltiplas Tools
│   ├── passo_07.py        # Busca Web
│   ├── passo_08.py        # Leitor de Arquivos
│   ├── passo_09.py        # Evals
│   ├── passo_10.py        # RAG
│   ├── passo_11.py        # Context Window
│   └── passo_12.py        # Multimodal
│
├── docs/                  # Documentação
├── examples/              # Exemplos
└── imagens_teste/         # Testes multimodais
```

## Como Trabalhar neste Projeto

### Executar um passo
```bash
python passos/passo_01.py
```

### Executar o código principal
```bash
python src/test_phase1.py
```

### Instalar dependências
```bash
pip install -r requirements.txt
```

## Configuração

O projeto usa `.env` para configurações:
- `ANTHROPIC_API_KEY`: Chave da API
- `ANTHROPIC_BASE_URL`: URL da API (padrão: api.aibee.cloud)

## Conceitos Aprendidos

1. **Requisição Básica** - Fazer chamadas à API
2. **System Prompts** - Personalidade do modelo
3. **Multi-turn** - Manter contexto
4. **Streaming** - Respostas em tempo real
5. **Tool Use** - Ferramentas externas
6. **Múltiplas Tools** - Combinar ferramentas
7. **Busca Web** - duckduckgo-search
8. **Leitor de Arquivos** - pathlib
9. **Evals** - Avaliação de respostas
10. **RAG** - Retrieval Augmented Generation
11. **Context Window** - Limites de tokens
12. **Multimodal** - Análise de imagens
