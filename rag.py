import os
from dotenv import load_dotenv

from langchain_text_splitters import CharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_groq import ChatGroq

# Load API Key
load_dotenv()

# Read txt file
with open("data.txt", "r", encoding="utf-8") as f:
    text = f.read()

# Split text
splitter = CharacterTextSplitter(
    separator="\n",
    chunk_size=500,
    chunk_overlap=50
)

docs = splitter.split_text(text)

# Embeddings
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

# Vector DB
db = FAISS.from_texts(docs, embeddings)

# Groq Model
llm = ChatGroq(
    groq_api_key=os.getenv("GROQ_API_KEY"),
    model_name="llama-3.1-8b-instant"
)

# Chat function
def get_answer(question):

    results = db.similarity_search(question)

    context = "\n".join([doc.page_content for doc in results])

    prompt = f"""
    Answer the question using the given context only.

    Context:
    {context}

    Question:
    {question}
    """

    response = llm.invoke(prompt)

    return response.content