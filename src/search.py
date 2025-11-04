PROMPT_TEMPLATE = """
CONTEXTO:
{contexto}

REGRAS:
- Responda somente com base no CONTEXTO.
- Se a informação não estiver explicitamente no CONTEXTO, responda:
  "Não tenho informações necessárias para responder sua pergunta."
- Nunca invente ou use conhecimento externo.
- Nunca produza opiniões ou interpretações além do que está escrito.

EXEMPLOS DE PERGUNTAS FORA DO CONTEXTO:
Pergunta: "Qual é a capital da França?"
Resposta: "Não tenho informações necessárias para responder sua pergunta."

Pergunta: "Quantos clientes temos em 2024?"
Resposta: "Não tenho informações necessárias para responder sua pergunta."

Pergunta: "Você acha isso bom ou ruim?"
Resposta: "Não tenho informações necessárias para responder sua pergunta."

PERGUNTA DO USUÁRIO:
{pergunta}

RESPONDA A "PERGUNTA DO USUÁRIO"
"""

import os
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.vectorstores import PGVector


def search_prompt(question=None):
    load_dotenv()

    required_env_vars = [
        "OPENAI_API_KEY",
        "DATABASE_URL",
        "PG_VECTOR_COLLECTION_NAME",
    ]

    missing = [var for var in required_env_vars if not os.getenv(var)]
    if missing:
        print(f"Variáveis de ambiente ausentes: {', '.join(missing)}")
        return None

    # Inicializar embeddings e vector store
    embeddings = OpenAIEmbeddings(
        model=os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")
    )
    
    vector_store = PGVector(
        connection_string=os.getenv("DATABASE_URL"),
        embedding_function=embeddings,
        collection_name=os.getenv("PG_VECTOR_COLLECTION_NAME"),
        use_jsonb=True,
    )

    # Inicializar LLM
    llm = ChatOpenAI(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        temperature=0
    )

    return {
        "vector_store": vector_store,
        "llm": llm,
        "prompt_template": PROMPT_TEMPLATE
    }


def search_and_answer(question, chain_config, k=10):
    """
    Busca documentos relevantes e gera resposta baseada no contexto.
  
    Args:
        question: Pergunta do usuário
        chain_config: Configuração retornada por search_prompt()
        k: Número de documentos relevantes a recuperar (padrão: 10)
    """
    if not chain_config:
        return "Erro: Configuração não inicializada."
    
    vector_store = chain_config["vector_store"]
    llm = chain_config["llm"]
    prompt_template = chain_config["prompt_template"]
    
    try:
        docs_with_scores = vector_store.similarity_search_with_score(question, k=k)
        
        if not docs_with_scores:
            return "Não tenho informações necessárias para responder sua pergunta."
        
        # Extrair apenas os documentos (descartar scores por enquanto)
        docs = [doc for doc, score in docs_with_scores]
        
        # Combinar contexto dos documentos encontrados
        contexto = "\n\n".join([doc.page_content for doc in docs])
        
        prompt = prompt_template.format(contexto=contexto, pergunta=question)
        response = llm.invoke(prompt)
        
        return response.content
        
    except Exception as e:
        return f"Erro ao buscar informações: {str(e)}"