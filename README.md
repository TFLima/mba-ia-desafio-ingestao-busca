# Desafio MBA Engenharia de Software com IA - Full Cycle

## Descrição

Sistema de RAG (Retrieval-Augmented Generation) que permite fazer perguntas sobre documentos PDF usando busca vetorial e LLM. O sistema utiliza PostgreSQL com pgvector para armazenar embeddings e OpenAI para gerar respostas contextualizadas.

## Pré-requisitos

- Python 3.10 ou superior
- Docker e Docker Compose
- Conta OpenAI com API key

## Instalação

1. Clone o repositório (ou navegue até o diretório do projeto)

2. Crie e ative o ambiente virtual:
```bash
python3 -m venv venv
source venv/bin/activate  # No Windows: venv\Scripts\activate
```

3. Instale as dependências:
```bash
pip install -r requirements.txt
```

## Configuração

1. Crie um arquivo `.env` na raiz do projeto com as seguintes variáveis:

```env
OPENAI_API_KEY=sua_chave_openai_aqui
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
DATABASE_URL=postgresql+psycopg://postgres:postgres@127.0.0.1:5430/rag?sslmode=disable
PG_VECTOR_COLLECTION_NAME=desafio_mba
PDF_PATH=/caminho/para/seu/documento.pdf
```

**Nota:** Ajuste o `PDF_PATH` para o caminho completo do arquivo PDF que deseja processar.

## Como Executar

### 1. Iniciar o Banco de Dados

Inicie o PostgreSQL com pgvector usando Docker Compose:

```bash
docker compose up -d
```

Isso irá:
- Iniciar o PostgreSQL na porta 5430
- Criar a extensão `vector` automaticamente
- Criar o banco de dados `rag`

### 2. Ingerir o Documento PDF

Execute o script de ingestão para processar o PDF e armazenar os embeddings:

```bash
python3 src/ingest.py
```

O script irá:
- Carregar o PDF especificado em `PDF_PATH`
- Dividir o documento em chunks
- Gerar embeddings usando o modelo OpenAI
- Armazenar os documentos e embeddings no banco vetorial

**Saída esperada:**
```
Inseridos X chunks na coleção 'desafio_mba'.
```

### 3. Iniciar o Chat Interativo

Execute o chat para fazer perguntas sobre o documento:

```bash
python3 src/chat.py
```

O sistema irá:
1. Vetorizar a pergunta do usuário
2. Buscar os 10 resultados mais relevantes no banco vetorial
3. Montar o prompt com o contexto encontrado
4. Chamar a LLM para gerar a resposta
5. Retornar a resposta ao usuário

**Exemplo de uso:**
```
Chat inicializado. Digite sua pergunta (ou 'sair' para encerrar):
Você: Qual o faturamento da Empresa SuperTechIABrazil?
Assistente: SuperTechIABrazil R$ 10.000.000,00 2025

Você: sair
```

### 4. Parar o Banco de Dados

Para parar os containers Docker:

```bash
docker compose down
```

## Estrutura do Projeto

```
.
├── src/
│   ├── ingest.py      # Script de ingestão de documentos
│   ├── search.py      # Funções de busca vetorial e geração de respostas
│   └── chat.py        # Interface de chat interativo
├── docker-compose.yml # Configuração do PostgreSQL com pgvector
├── requirements.txt   # Dependências Python
├── .env              # Variáveis de ambiente (não versionado)
└── README.md         # Este arquivo
```

## Funcionalidades

- **Ingestão de PDFs**: Processa documentos PDF e os armazena como embeddings vetoriais
- **Busca Semântica**: Busca documentos relevantes usando similaridade vetorial
- **Respostas Contextualizadas**: Gera respostas baseadas apenas no contexto do documento
- **Chat Interativo**: Interface de linha de comando para fazer perguntas

## Dependências Principais

- `langchain-openai`: Integração com OpenAI (embeddings e LLM)
- `langchain-community`: Integração com PGVector
- `pgvector`: Extensão PostgreSQL para vetores
- `psycopg`: Driver PostgreSQL
- `python-dotenv`: Carregamento de variáveis de ambiente