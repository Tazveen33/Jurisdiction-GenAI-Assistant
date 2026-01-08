import os
from dotenv import load_dotenv

from langchain.chains import RetrievalQA
from langchain_community.vectorstores import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_groq import ChatGroq

load_dotenv()


def get_rag_response(user_question, user_profile):
    marja_selection = user_profile["marja"]

    marja_map = {
        "Ayatollah Sistani": "Ayatollah_Sistani",
        "Ayatollah Khamenei": "Ayatollah_Khamenei",
        "Ayatollah Najafi": "Ayatollah_Najafi",
    }

    folder_name = marja_map.get(marja_selection)
    db_path = os.path.join("vector_db", folder_name)

    if not os.path.exists(db_path):
        return f"⚠️ I haven't processed the books for {marja_selection} yet."

    # 1. Embeddings
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

    try:
        vector_db = Chroma(
            persist_directory=db_path,
            embedding_function=embeddings,
        )
    except Exception as e:
        return f"Error loading database: {e}"

    # 2. Retriever
    retriever = vector_db.as_retriever(search_kwargs={"k": 4})

    # 3. LLM (Groq)
    try:
        llm = ChatGroq(
            model_name="llama-3.3-70b-versatile",
            api_key=os.getenv("GROQ_API_KEY"),
            temperature=0,
        )
    except Exception as e:
        return f"Error connecting to Groq: {e}. Check your API Key."

    # 4. RetrievalQA (works with pinned versions)
    qa_chain = RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff",
        retriever=retriever,
        return_source_documents=True,
    )

    prompt_text = (
        f"User Profile: {user_profile['age']} year old {user_profile['gender']}.\n"
        f"Question: {user_question}\n"
        f"Instruction: You are a knowledgeable assistant for {marja_selection}. "
        f"Answer STRICTLY using the provided context. "
        f"If the answer is not in the context, say 'I cannot find this ruling.'\n"
    )

    try:
        response = qa_chain.invoke({"query": prompt_text})
        answer = response["result"]

        source_docs = response["source_documents"]
        unique_sources = {
            doc.metadata.get("source_file", "Unknown")
            for doc in source_docs
        }

        return f"{answer}\n\n---\n*📚 Source: {', '.join(unique_sources)}*"

    except Exception as e:
        return f"Error: {str(e)}"
