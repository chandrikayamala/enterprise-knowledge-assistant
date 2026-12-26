# import os
# import chromadb
# from pypdf import PdfReader
# from sentence_transformers import SentenceTransformer

# model = SentenceTransformer("all-MiniLM-L6-v2")
# client = chromadb.PersistentClient(path="chroma_db")
# collection = client.get_or_create_collection("docs")


# def read_file(path):
#     if path.endswith(".pdf"):
#         return "\n".join(page.extract_text() or "" for page in PdfReader(path).pages)
#     with open(path, encoding="utf-8") as f:
#         return f.read()


# def chunk_text(text, size=800, overlap=100):
#     chunks, start = [], 0
#     while start < len(text):
#         chunks.append(text[start:start + size])
#         start += size - overlap
#     return chunks


# def ingest_file(path, department):
#     filename = os.path.basename(path)
#     chunks = chunk_text(read_file(path))
#     if not chunks:
#         return 0
#     embeddings = model.encode(chunks).tolist()
#     collection.upsert(
#         ids=[f"{department}-{filename}-{i}" for i in range(len(chunks))],
#         documents=chunks,
#         embeddings=embeddings,
#         metadatas=[{"department": department, "source": filename} for _ in chunks],
#     )
#     return len(chunks)


# if __name__ == "__main__":
#     for department in os.listdir("data"):
#         folder = os.path.join("data", department)
#         if not os.path.isdir(folder):
#             continue
#         for filename in os.listdir(folder):
#             n = ingest_file(os.path.join(folder, filename), department)
#             print(f"Ingested {department}/{filename} ({n} chunks)")

import os
import chromadb
from pypdf import PdfReader
from google import genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize Gemini client
# client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY is missing in .env file")

client = genai.Client(api_key=API_KEY)
# Initialize ChromaDB
db_client = chromadb.PersistentClient(path="chroma_db")
collection = db_client.get_or_create_collection("docs")

# Gemini embedding model
EMBEDDING_MODEL = "gemini-embedding-001"


def read_file(path):
    if path.lower().endswith(".pdf"):
        return "\n".join(
            page.extract_text() or ""
            for page in PdfReader(path).pages
        )

    with open(path, encoding="utf-8") as file:
        return file.read()


def chunk_text(text, size=800, overlap=100):
    chunks = []
    start = 0

    while start < len(text):
        chunk = text[start:start + size].strip()

        if chunk:
            chunks.append(chunk)

        start += size - overlap

    return chunks


# def generate_embeddings(texts):
#     response = client.models.embed_content(
#         model=EMBEDDING_MODEL,
#         contents=texts
#     )

#     return [item.values for item in response.embeddings]
from google.genai import types

def generate_embeddings(texts):

    response = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=texts,
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_DOCUMENT"
        )
    )

    return [
        item.values
        for item in response.embeddings
    ]

def ingest_file(path, department):
    filename = os.path.basename(path)

    text = read_file(path)
    chunks = chunk_text(text)

    if not chunks:
        return 0

    embeddings = generate_embeddings(chunks)

    collection.upsert(
        ids=[
            f"{department}-{filename}-{i}"
            for i in range(len(chunks))
        ],
        documents=chunks,
        embeddings=embeddings,
        metadatas=[
            {"department": department, "source": filename}
            for _ in chunks
        ],
    )

    return len(chunks)


if __name__ == "__main__":
    for department in os.listdir("data"):
        folder = os.path.join("data", department)

        if not os.path.isdir(folder):
            continue

        for filename in os.listdir(folder):
            path = os.path.join(folder, filename)

            if not os.path.isfile(path):
                continue

            count = ingest_file(path, department)

            print(
                f"Ingested {department}/{filename} "
                f"({count} chunks)"
            )