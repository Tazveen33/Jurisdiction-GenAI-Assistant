import os
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
# CHANGED: Using local free embeddings
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

DATA_PATH = "data"
DB_PATH = "vector_db"

def ingest_all_marjas():
    if not os.path.exists(DATA_PATH):
        print(f"❌ Error: '{DATA_PATH}' folder not found.")
        return

    subfolders = [f.name for f in os.scandir(DATA_PATH) if f.is_dir()]
    print(f"📂 Found folders: {subfolders}")

    for marja_folder in subfolders:
        create_vector_db_for_marja(marja_folder)

def create_vector_db_for_marja(marja_folder_name):
    folder_path = os.path.join(DATA_PATH, marja_folder_name)
    documents = []
    
    print(f"\n🚀 PROCESSING: {marja_folder_name}...")
    
    files_found = 0
    for root, dirs, files in os.walk(folder_path):
        for filename in files:
            if filename.endswith(".pdf"):
                file_path = os.path.join(root, filename)
                print(f"   📄 Loading: {filename}")
                try:
                    loader = PyPDFLoader(file_path)
                    doc_pages = loader.load()
                    for doc in doc_pages:
                        doc.metadata['source_file'] = filename
                    documents.extend(doc_pages)
                    files_found += 1
                except Exception as e:
                    print(f"   ⚠️ Error loading {filename}: {e}")

    if files_found == 0:
        print(f"   ⚠️ No PDF files found in {marja_folder_name}. Skipping.")
        return

    # Split Text
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        separators=["\n\n", "\n", " ", ""]
    )
    chunks = text_splitter.split_documents(documents)
    print(f"   ✂️ Split into {len(chunks)} chunks.")

    # Generate Embeddings (Locally)
    print(f"   🧠 Generating embeddings (Locally - No API Cost)...")
    # CHANGED: This runs on your CPU
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    
    persist_dir = os.path.join(DB_PATH, marja_folder_name)
    
    vector_store = Chroma.from_documents(
        documents=chunks, 
        embedding=embeddings, 
        persist_directory=persist_dir
    )
    print(f"   ✅ Database SAVED for {marja_folder_name}")

if __name__ == "__main__":
    ingest_all_marjas()esa