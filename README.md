# Enterprise Knowledge Management System

An AI-powered Enterprise Knowledge Assistant built using Python,
Streamlit, Gemini AI and ChromaDB.

## Features

- Role-based authentication
- Department-level document access
- Retrieval Augmented Generation (RAG)
- PDF document ingestion
- Gemini AI-powered answers
- Vector database using ChromaDB
- Source document references
- Admin document upload

## Technologies Used

- Python
- Streamlit
- Google Gemini API
- ChromaDB
- PyPDF
- Python-dotenv

## Demo Accounts

| Username | Password | Department |
|----------|----------|------------|
| alice | hr123 | HR |
| bob | fin123 | Finance |
| carol | it123 | IT |
| admin | admin123 | All Departments |

## Run Locally

Install dependencies:

pip install -r requirements.txt

Create a .env file:

GEMINI_API_KEY=your_api_key

Run the application:

streamlit run app.py
## 🚀 Live Demo

[Click here to use the application](https://enterprise-knowledge-assistant-gcsrzbnu4yfeczq4qenbxa.streamlit.app/)
