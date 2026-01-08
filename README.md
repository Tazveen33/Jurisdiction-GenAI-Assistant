# Shia Jurisdiction GenAI Assistant 🕌

A domain-specific AI assistant designed to answer questions regarding Shia Islamic Jurisprudence (Fiqh). This application uses **Retrieval-Augmented Generation (RAG)** to provide accurate rulings sourced directly from the Risalah (Code of Practice) of various Marjas (Scholars), minimizing hallucinations and ensuring strict adherence to the selected scholar's fatwas.

## 🚀 Features

* **Marja-Specific Context:** Users select their Marja (e.g., Ayatollah Sistani, Ayatollah Khamenei) upon signup. The AI strictly answers based on that scholar's rulings.
* **RAG Architecture:** Instead of relying solely on the AI's training data, the system searches through a local vector database of PDF rulings before answering.
* **Source Citations:** Every answer includes the specific filename/book used to derive the ruling.
* **Zero-Cost Embeddings:** Uses local HuggingFace embeddings (`all-MiniLM-L6-v2`) to process documents without API costs.
* **High-Speed Inference:** Powered by **Groq** (Llama-3.3) for near-instant responses.
* **User Authentication:** Secure Login/Signup system using SQLite to store user profiles and Taqleed preferences.

## 🛠️ Tech Stack

* **Frontend:** Streamlit (Python)
* **LLM Engine:** Groq API (`llama-3.3-70b-versatile`)
* **Embeddings:** HuggingFace (`sentence-transformers/all-MiniLM-L6-v2`)
* **Vector Database:** ChromaDB (Local persistence)
* **Orchestration:** LangChain
* **Database:** SQLite (User Auth)

## 📂 Project Structure

```text
Jurisdiction-GenAI-Assistant/
├── data/                       # Raw PDF files organized by Marja
│   ├── Ayatollah_Sistani/
│   └── Ayatollah_Khamenei/
├── vector_db/                  # Generated Vector Embeddings (AI Brain)
├── .env                        # API Keys (Not pushed to GitHub)
├── app.py                      # Main Streamlit Interface
├── ai_logic.py                 # RAG & LLM Logic
├── db_handler.py               # SQLite Database Logic
├── ingest.py                   # Script to process PDFs into Vector DB
└── requirements.txt            # Python Dependencies