# # import os
# # import chromadb
# # from dotenv import load_dotenv
# # from google import genai
# # from sentence_transformers import SentenceTransformer

# # load_dotenv()
# # model = SentenceTransformer("all-MiniLM-L6-v2")
# # collection = chromadb.PersistentClient(path="chroma_db").get_or_create_collection("docs")
# # llm = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# # # If you get a model-name error, check Google AI Studio for the current name.
# # MODEL_NAME = "gemini-2.5-flash"


# # def ask(question, allowed_departments):
# #     q_emb = model.encode([question]).tolist()
# #     # ACCESS CONTROL: only search departments this user is allowed to see
# #     results = collection.query(
# #         query_embeddings=q_emb,
# #         n_results=5,
# #         where={"department": {"$in": allowed_departments}},
# #     )
# #     chunks = results["documents"][0]
# #     if not chunks:
# #         return "I don't know based on the available documents.", []
# #     sources = sorted({m["source"] for m in results["metadatas"][0]})
# #     context = "\n\n".join(chunks)

# #     prompt = f"""Answer the question using ONLY the context below.
# # If the answer is not in the context, say "I don't know based on the available documents."

# # Context:
# # {context}

# # Question: {question}"""

# #     response = llm.models.generate_content(model=MODEL_NAME, contents=prompt)
# #     return response.text, sources


# # if __name__ == "__main__":
# #     answer, sources = ask("How many leave days do employees get?", ["HR"])
# #     print(answer)
# #     print("Sources:", sources)

# import os
# import chromadb

# from dotenv import load_dotenv
# from google import genai
# from google.genai import types

# load_dotenv()

# # Initialize Gemini
# llm = genai.Client(
#     api_key=os.getenv("GEMINI_API_KEY")
# )

# # Initialize ChromaDB
# db_client = chromadb.PersistentClient(
#     path="chroma_db"
# )

# collection = db_client.get_or_create_collection("docs")

# # Models
# EMBEDDING_MODEL = "gemini-embedding-001"
# MODEL_NAME = "gemini-2.5-flash"


# # Generate query embedding
# def generate_query_embedding(question):

#     response = llm.models.embed_content(
#         model=EMBEDDING_MODEL,
#         contents=question,
#         config=types.EmbedContentConfig(
#             task_type="RETRIEVAL_QUERY"
#         )
#     )

#     return response.embeddings[0].values


# # Ask question
# def ask(question, allowed_departments):

#     if not allowed_departments:
#         return "You don't have permission to access any departments.", []

#     # Generate embedding
#     q_emb = generate_query_embedding(question)

#     # Retrieve relevant documents
#     results = collection.query(
#         query_embeddings=[q_emb],
#         n_results=5,
#         where={
#             "department": {
#                 "$in": allowed_departments
#             }
#         }
#     )

#     chunks = results["documents"][0]

#     if not chunks:
#         return (
#             "I don't know based on the available documents.",
#             []
#         )

#     # Extract document sources
#     sources = sorted({
#         metadata["source"]
#         for metadata in results["metadatas"][0]
#     })

#     context = "\n\n".join(chunks)

#     # Prepare prompt
#     prompt = f"""
#     Answer the question using ONLY the context below.

#     If the answer is not available in the context,
#     say "I don't know based on the available documents."

#     Context:
#     {context}

#     Question:
#     {question}
#     """

#     # Generate answer
#     response = llm.models.generate_content(
#         model=MODEL_NAME,
#         contents=prompt
#     )

#     return response.text, sources


# if __name__ == "__main__":

#     answer, sources = ask(
#         "How many leave days do employees get?",
#         ["HR"]
#     )

#     print("Answer:", answer)
#     print("Sources:", sources)


import os
import chromadb

from dotenv import load_dotenv
from google import genai
from google.genai import types

# Load environment variables
load_dotenv()

# Validate API key
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY is missing in .env file")

# Initialize Gemini
llm = genai.Client(api_key=API_KEY)

# Initialize ChromaDB
db_client = chromadb.PersistentClient(path="chroma_db")

collection = db_client.get_or_create_collection("docs")

# Model configuration
EMBEDDING_MODEL = "gemini-embedding-001"
# MODEL_NAME = "gemini-2.5-flash"
MODEL_NAME = "gemini-3.5-flash-lite"


def generate_query_embedding(question):

    response = llm.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=question,
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_QUERY"
        )
    )

    return response.embeddings[0].values


def ask(question, allowed_departments):

    if not question or not question.strip():
        return "Please enter a valid question.", []

    if not allowed_departments:
        return "You don't have permission to access any departments.", []

    try:
        # Generate query embedding
        q_emb = generate_query_embedding(question)

        # Check whether documents exist
        if collection.count() == 0:
            return "No documents are available. Please upload PDFs first.", []

        # Retrieve relevant documents
        results = collection.query(
            query_embeddings=[q_emb],
            n_results=5,
            where={
                "department": {
                    "$in": allowed_departments
                }
            }
        )

        chunks = results["documents"][0] if results["documents"] else []
        print("\nRetrieved chunks:")
        for chunk in chunks:
           print("--------------------")
           print(chunk)

        if not chunks:
            return (
                "I don't know based on the available documents.",
                []
            )

        # Extract sources
        metadatas = results["metadatas"][0] or []

        sources = sorted({
            metadata["source"]
            for metadata in metadatas
            if metadata and "source" in metadata
        })

        # Prepare context
        context = "\n\n".join(chunks)

        # Prepare prompt
        prompt = f"""
Answer the question using ONLY the context below.

If the answer is not available in the context,
say "I don't know based on the available documents."

Context:
{context}

Question:
{question}
"""
#         prompt = f"""
# Answer the question using ONLY the context below.

# If the answer is not available in the context,
# say "I don't know based on the available documents."

# Context:
# {context}

# Question:
# {question}
# """

        # Generate answer using Gemini
        response = llm.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        answer = response.text or "Unable to generate an answer."

        return answer, sources

    except Exception as e:
        print(f"Error in ask(): {e}")
        return "Something went wrong while processing your question.", []


# if __name__ == "__main__":

#     answer, sources = ask(
#             "On which date are employee salaries paid?",
#             ["Finance"]
#     )
if __name__ == "__main__":

    answer, sources = ask(
        "How often should employees change their passwords?",
        ["IT"]
    )

    print("\nAnswer:", answer)
    print("Sources:", sources)
    # answer, sources = ask(
    #     "How many leave days do employees get?",
    #     ["Finance"]
    # )

    # print("\nAnswer:", answer)
    # print("Sources:", sources)
