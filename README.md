# 🔬 MixResearch Agent

> Um assistente inteligente de pesquisa que evolui através de 12 passos, demonstrando na prática os conceitos da API Claude da Anthropic.

[![Curso: Building with Claude API](https://img.shields.io/badge/Curso-Anthropic%20Academy-blue?style=flat-square)](https://docs.anthropic.com/)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-yellow?style=flat-square)](https://www.python.org/)
[![Modelo: Claude Sonnet 4.6](https://img.shields.io/badge/Modelo-Claude%20Sonnet%204.6-purple?style=flat-square)](https://www.anthropic.com/)

---

## 📖 Sobre o Projeto

**MixResearch Agent** é um projeto educacional que demonstra, passo a passo, como construir um assistente de pesquisa inteligente usando a API Claude.

O projeto foi criado durante o curso **"Building with Claude API"** da Anthropic Academy e serve como portfólio prático do aprendizado.

### 🎯 O que você vai aprender

| Passo | Conceito | Descrição |
|-------|---------|-----------|
| 01 | Requisição Básica | Fazer chamadas à API |
| 02 | System Prompts | Dar personalidade ao modelo |
| 03 | Multi-turn | Manter contexto de conversa |
| 04 | Streaming | Respostas em tempo real |
| 05 | Tool Use | Criar ferramentas externas |
| 06 | Múltiplas Tools | Combinar várias ferramentas |
| 07 | Busca Web | Buscar informações na internet |
| 08 | Leitor de Arquivos | Ler arquivos do computador |
| 09 | Evals | Avaliar qualidade das respostas |
| 10 | RAG | Busca em documentos locais |
| 11 | Context Window | Gerenciar limites de tokens |
| 12 | Multimodal | Enviar e receber imagens |

---

## 🚀 Quick Start

### 1. Clone o Repositório

```bash
git clone https://github.com/Ahiro/mixresearch.git
cd mixresearch
```

### 2. Instale as Dependências

```bash
pip install -r requirements.txt
```

### 3. Configure a API Key

```bash
cp .env.example .env
```

Edite o arquivo `.env`:
```env
ANTHROPIC_API_KEY=sk-ant-sua-chave-aqui
ANTHROPIC_BASE_URL=https://api.aibee.cloud
```

> ⚠️ Obtenha sua chave em: [console.anthropic.com](https://console.anthropic.com/)

### 4. Execute os Passos

```bash
# Passo 1: Primeira requisição
python passos/passo_01.py

# Passo 2: System prompts
python passos/passo_02.py

# ... e assim por diante!
```

---

## 📚 Estrutura do Projeto

```
mixresearch/
├── README.md              # Este arquivo
├── CLAUDE.md               # Documentação para Claude Code
├── LICENSE                # Licença MIT
├── requirements.txt        # Dependências Python
├── .env.example           # Template para variáveis de ambiente
│
├── src/                   # Código principal
│   ├── researcher.py      # Classe PesquisadorBasico
│   └── test_phase1.py     # Testes funcionais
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
│   ├── ARCHITECTURE.md    # Visão geral da arquitetura
│   └── PHASE_1.md         # Documentação da Fase 1
│
├── examples/              # Exemplos de uso
│   └── basic_research.py # Exemplo básico
│
└── imagens_teste/         # Imagens para teste (multimodal)
```

---

## 💡 Exemplo de Uso

```python
from src.researcher import PesquisadorBasico

# Criar instância
pesquisador = PesquisadorBasico()

# Fazer uma pesquisa
resultado = pesquisador.pesquisar("Novidades do Python 3.12")

# Ver resultado
print(resultado)
# {
#     "topico": "Novidades do Python 3.12",
#     "descobertas": [
#         {"titulo": "...", "explicacao": "..."},
#         ...
#     ],
#     "confianca": "alta"
# }
```

---

## 🛠️ Tecnologias

| Componente | Tecnologia |
|------------|------------|
| AI Model | Claude Sonnet 4.6 |
| SDK | Anthropic Python SDK |
| Env | python-dotenv |
| Busca Web | duckduckgo-search |
| Imagens | Pillow (PIL) |

---

## 📖 Roadmap de Aprendizado

```
PASSO 01 ─────────────────────────────────────────────────────
│  Requisição Básica │
│  Como fazer uma chamada simples à API │
└─────────────────────────────────────────────────────────────┘
           │
           ▼
PASSO 02 ─────────────────────────────────────────────────────
│  System Prompts                                             │
│  Definir personalidade e regras para o modelo             │
└─────────────────────────────────────────────────────────────┘
           │
           ▼
PASSO 03 ─────────────────────────────────────────────────────
│  Multi-turn                                                  │
│  Manter contexto entre mensagens │
└─────────────────────────────────────────────────────────────┘
           │
           ▼
PASSO 04 ─────────────────────────────────────────────────────
│  Streaming                                                   │
│  Receber respostas em tempo real                            │
└─────────────────────────────────────────────────────────────┘
           │
           ▼
PASSO 05-06 ──────────────────────────────────────────────────
│  Tool Use                                                    │
│  Criar ferramentas que o modelo pode chamar                │
└─────────────────────────────────────────────────────────────┘
           │
           ▼
PASSO 07-08 ──────────────────────────────────────────────────
│  Ferramentas Reais                                          │
│  Busca web e leitura de arquivos                            │
└─────────────────────────────────────────────────────────────┘
           │
           ▼
PASSO 09 ─────────────────────────────────────────────────────
│  Evals                                                       │
│  Avaliar qualidade das respostas                             │
└─────────────────────────────────────────────────────────────┘
           │
           ▼
PASSO 10 ─────────────────────────────────────────────────────
│  RAG                                                         │
│  Retrieval Augmented Generation                              │
└─────────────────────────────────────────────────────────────┘
           │
           ▼
PASSO 11 ─────────────────────────────────────────────────────
│  Context Window                                              │
│  Gerenciar limites de tokens                                │
└─────────────────────────────────────────────────────────────┘
           │
           ▼
PASSO 12 ─────────────────────────────────────────────────────
│  Multimodal                                                  │
│  Enviar e receber imagens                                   │
└─────────────────────────────────────────────────────────────┘
```

---

## 🤝 Como Contribuir

1. Fork o repositório
2. Crie uma branch (`git checkout -b feature/nova-funcionalidade`)
3. Commit suas mudanças (`git commit -m 'Adiciona nova funcionalidade'`)
4. Push para a branch (`git push origin feature/nova-funcionalidade`)
5. Abra um Pull Request

---

## 📝 Licença

Este projeto está sob a licença MIT. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.

---

## 📞 Contato

- **Autor**: Vinícius (Ahiro)
- **GitHub**: [@Ahiro](https://github.com/Ahiro)

---

*Construído com ❤️ durante o curso "Building with Claude API" da Anthropic Academy*
