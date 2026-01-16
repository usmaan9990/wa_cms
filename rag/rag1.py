# rag.py

import os
import yaml
from typing import List
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import SentenceTransformerEmbeddings
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
import os
import logging
from logging.handlers import RotatingFileHandler



# -----------------------------
# Global config
# -----------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SLM_FOLDER = os.path.join(BASE_DIR, "slm")
DB_DIR = os.path.join(BASE_DIR, "chroma_db")
COLLECTION = "slm_dummy_docs"
PROMPT_PATH = os.path.join(BASE_DIR, "prompt.txt")
CONFIG_PATH = os.path.join(BASE_DIR, "config.yaml")
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_DIR = os.path.join(os.path.dirname(BASE_DIR), "logs") 
os.makedirs(LOG_DIR, exist_ok=True)


# Global singleton instances (loaded once)
_embeddings = None
_chain = None

# LOG TRACJ ------------------------------------------TRACKING RAG LOG in ROOOt DIRECTORY---------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    handlers=[
        logging.StreamHandler(),  # console
        RotatingFileHandler(
            os.path.join(LOG_DIR, "rag.log"),
            maxBytes=5 * 1024 * 1024,  # 5MB
            backupCount=5
        )
    ]
)

logger = logging.getLogger("RAG_APP")


# -----------------------------
# 1️⃣ Load config & set API key
# -----------------------------

# def load_config():
#     with open(CONFIG_PATH, "r") as f:
#         config = yaml.safe_load(f)
#     os.environ["GROQ_API_KEY"] = config["groq"]["api_key"]
#     return config

def load_config():
    """Load config from environment variable or config.yaml"""
    # Try environment variable first (for EC2)
    api_key = os.environ.get("GROQ_API_KEY")
    if api_key:
        print("Using GROQ_API_KEY from environment")
        return {"groq": {"api_key": api_key}}
    
    # Fall back to config.yaml (for local dev)
    print("Using GROQ_API_KEY from config.yaml")
    with open(CONFIG_PATH, "r") as f:
        config = yaml.safe_load(f)
    os.environ["GROQ_API_KEY"] = config["groq"]["api_key"]
    return config


# -----------------------------
# 2️⃣ Get or create embeddings (singleton)
# -----------------------------
def get_embeddings():
    global _embeddings
    if _embeddings is None:
        print("Loading SentenceTransformer embeddings (once)...")
        _embeddings = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")
    return _embeddings

# -----------------------------
# 3️⃣ Build index (call only when docs change)
# -----------------------------
def build_index():
    print("Building index from PDFs in:", SLM_FOLDER)
    docs = []
    for filename in os.listdir(SLM_FOLDER):
        if filename.endswith(".pdf"):
            file_path = os.path.join(SLM_FOLDER, filename)
            loader = PyPDFLoader(file_path)
            docs.extend(loader.load())
    
    if not docs:
        print("No PDF documents found in slm folder.")
        return
    
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
    )
    doc_splits = text_splitter.split_documents(docs)
    
    embeddings = get_embeddings()
    vectorstore = Chroma.from_documents(
        documents=doc_splits,
        embedding=embeddings,
        collection_name=COLLECTION,
        persist_directory=DB_DIR,
    )
    vectorstore.persist()
    print("Chroma DB created/updated at:", DB_DIR)

# -----------------------------
# 4️⃣ Load vectorstore (used by API / app)
# -----------------------------
def load_vectorstore():
    embeddings = get_embeddings()
    vectorstore = Chroma(
        collection_name=COLLECTION,
        embedding_function=embeddings,
        persist_directory=DB_DIR,
    )
    return vectorstore

# -----------------------------
# 5️⃣ Create chain (singleton - loads once)
# -----------------------------
def get_chain():
    global _chain
    if _chain is None:
        print("Creating LLM chain (once)...")
        model = ChatGroq(
            model="llama-3.3-70b-versatile",
            temperature=0,
            max_tokens=1000,
        )
        
        # Read system prompt from prompt.txt (once)
        with open(PROMPT_PATH, "r", encoding="utf-8") as f:
            system_prompt = f.read()
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            (
                "human",
                "Customer question:\n{input}\n\nDocument context:\n{context}",
            ),
        ])
        _chain = prompt | model
    return _chain

# -----------------------------
# 6️⃣ Main RAG answer function
# -----------------------------
def rag_answer(customer_message: str, vectorstore) -> str:
    """
    Use existing Chroma DB + prompt to answer a customer message.
    Always goes through RAG.
    """
    # Retrieve context
    results = vectorstore.similarity_search(customer_message, k=5)
    context = "\n\n".join([r.page_content for r in results])
    
    # Use singleton chain
    chain = get_chain()
    response = chain.invoke({
        "input": customer_message,
        "context": context,
    })
    
    return response.content

# -----------------------------
# 7️⃣ CLI usage (for local testing)
# -----------------------------
if __name__ == "__main__":
    import argparse
    
    load_config()
    parser = argparse.ArgumentParser(description="RAG helper for EV complaints")
    parser.add_argument(
        "--build",
        action="store_true",
        help="Build/update the Chroma index from PDFs",
    )
    args = parser.parse_args()
    
    if args.build:
        build_index()
    else:
        # Simple terminal chat using RAG
        vs = load_vectorstore()
        print("RAG chat mode. Type 'exit' to quit.")
        while True:
            msg = input("Customer: ")
            if msg.lower() in ["exit", "quit", "q"]:
                break
            answer = rag_answer(msg, vs)
            print("Assistant:", answer)
