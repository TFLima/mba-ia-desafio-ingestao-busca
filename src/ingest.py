import os
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import PGVector
from langchain_core.documents import Document

load_dotenv()

def ingest_pdf():
    # Validar variáveis de ambiente obrigatórias
    for k in ("OPENAI_API_KEY", "DATABASE_URL", "PG_VECTOR_COLLECTION_NAME", "PDF_PATH"):
      if not os.getenv(k):
        raise RuntimeError(f"Environment variable {k} is not set.")

    # Validar se o arquivo PDF existe
    pdf_path = os.getenv("PDF_PATH")
    if not pdf_path or not os.path.exists(pdf_path):
        raise RuntimeError(f"PDF file not found at path: {pdf_path}")

    docs = PyPDFLoader(pdf_path).load()

    splits = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=150,
        add_start_index=False
    ).split_documents(docs)

    if not splits:
        raise SystemExit(0)

    enriched = [
        Document(
            page_content=d.page_content,
            metadata={k: v for k, v in d.metadata.items() if v not in (None, "")}
        )
        for d in splits
    ]

    ids = [f"doc-{i+1}" for i in range(len(enriched))]

    embeddings = OpenAIEmbeddings(
        model=os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")
    )

    store = PGVector(
        connection_string=os.getenv("DATABASE_URL"),
        embedding_function=embeddings,
        collection_name=os.getenv("PG_VECTOR_COLLECTION_NAME"),
        use_jsonb=True,
    )

    store.add_documents(enriched, ids=ids)
    print(f"Inseridos {len(enriched)} chunks na coleção '{os.getenv('PG_VECTOR_COLLECTION_NAME')}'.")


if __name__ == "__main__":
    ingest_pdf()