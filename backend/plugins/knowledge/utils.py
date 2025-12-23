import os
import django
import chromadb
from chromadb.utils import embedding_functions
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import (
    PyPDFLoader, Docx2txtLoader, UnstructuredPowerPointLoader, TextLoader, UnstructuredExcelLoader
)
from .models import Document, DocumentChunk
from django.conf import settings

# Initialize ChromaDB
CHROMA_PERSIST_DIR = os.path.join(settings.BASE_DIR, "chroma_db")
client = chromadb.PersistentClient(path=CHROMA_PERSIST_DIR)
# Use a simple embedding function for now (e.g., SentenceTransformer)
# If unavailable, Chroma uses a default one (all-MiniLM-L6-v2)
emb_fn = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")

def get_collection(kb_id):
    return client.get_or_create_collection(
        name=f"kb_{kb_id}",
        embedding_function=emb_fn
    )

def process_document(doc_id):
    try:
        doc = Document.objects.get(id=doc_id)
        doc.status = 1 # Processing
        doc.save()

        file_path = doc.file.path
        ext = doc.ext

        text = ""
        if ext == ".pdf":
            loader = PyPDFLoader(file_path)
            pages = loader.load()
            text = "\n".join([p.page_content for p in pages])
        elif ext in [".docx", ".doc"]:
            loader = Docx2txtLoader(file_path)
            pages = loader.load()
            text = "\n".join([p.page_content for p in pages])
        elif ext == ".txt":
            loader = TextLoader(file_path, encoding='utf-8')
            pages = loader.load()
            text = "\n".join([p.page_content for p in pages])
        elif ext in [".ppt", ".pptx"]:
             loader = UnstructuredPowerPointLoader(file_path)
             pages = loader.load()
             text = "\n".join([p.page_content for p in pages])
        elif ext in [".xlsx", ".xls"]:
             loader = UnstructuredExcelLoader(file_path)
             pages = loader.load()
             text = "\n".join([p.page_content for p in pages])
        else:
            raise Exception("Unsupported file format")

        # Chunking
        splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        chunks = splitter.split_text(text)

        # Save chunks and Embed
        collection = get_collection(doc.kb.id)

        ids = []
        documents = []
        metadatas = []

        for i, chunk_text in enumerate(chunks):
            chunk_obj = DocumentChunk.objects.create(
                document=doc,
                content=chunk_text,
                chunk_index=i,
                dept_belong_id=doc.dept_belong_id,
                creator=doc.creator,
                modifier=doc.modifier
            )
            ids.append(str(chunk_obj.id))
            documents.append(chunk_text)
            metadatas.append({"doc_id": str(doc.id), "chunk_index": i})

        if ids:
            collection.add(
                ids=ids,
                documents=documents,
                metadatas=metadatas
            )

        doc.status = 2 # Completed
        doc.save()

    except Exception as e:
        print(f"Error processing document {doc_id}: {e}")
        if 'doc' in locals():
            doc.status = 3 # Failed
            doc.error_message = str(e)
            doc.save()

def answer_question(kb_id, question):
    collection = get_collection(kb_id)

    # 1. Retrieval
    results = collection.query(
        query_texts=[question],
        n_results=3
    )

    context_list = results['documents'][0]
    context = "\n\n".join(context_list)

    # 2. Generation (Mock for now or use a real LLM if api key provided)
    # Since I cannot rely on an external API key being present in environment,
    # I will construct the prompt and return it, or simulate a response.
    # Ideally, I would use OpenAI or similar here.

    prompt = f"""
    You are a helpful assistant. Answer the question based on the context below.

    Context:
    {context}

    Question: {question}

    Answer:
    """

    # Placeholder for LLM call.
    # In a real scenario, we would do: response = openai.ChatCompletion.create(...)
    return f"[Simulated Answer based on context]: {context[:200]}..."
