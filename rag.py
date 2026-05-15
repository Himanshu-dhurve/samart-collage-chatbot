import os

os.environ["TRANSFORMERS_NO_ADVISORY_WARNINGS"] = "1"

from dotenv import load_dotenv

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_groq import ChatGroq

from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate

# -------------------------
# LOAD ENV
# -------------------------

load_dotenv()

# -------------------------
# API KEY VALIDATION
# -------------------------

if not os.getenv("GROQ_API_KEY"):
    raise ValueError("GROQ_API_KEY missing")

# -------------------------
# LOAD DATA
# -------------------------

with open("data.txt", "r", encoding="utf-8") as f:
    text = f.read()

# -------------------------
# CHUNKING
# -------------------------

splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200
)

docs = splitter.create_documents([text])

# -------------------------
# EMBEDDINGS
# -------------------------

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

# -------------------------
# LOAD / CREATE FAISS
# -------------------------

FAISS_PATH = "faiss_index"

if os.path.exists(f"{FAISS_PATH}/index.faiss"):

    db = FAISS.load_local(
        FAISS_PATH,
        embeddings,
        allow_dangerous_deserialization=True
    )

else:

    db = FAISS.from_documents(docs, embeddings)

    db.save_local(FAISS_PATH)

# -------------------------
# RETRIEVER
# -------------------------

retriever = db.as_retriever(
    search_type="mmr",
    search_kwargs={
        "k": 6,
        "fetch_k": 15
    }
)

# -------------------------
# PROMPT TEMPLATE
# -------------------------

template = """
You are an intelligent and helpful college FAQ assistant.

Your task is to answer student questions ONLY using the provided context.

Rules:
- Do NOT make up information.
- If answer is not available in context say:
  "I could not find this information in university data."
- Keep answers concise and clear.
- Reply in the same language as the user.
- Use bullet points when helpful.
- Be polite and professional.

Context:
{context}

Question:
{question}

Answer:
"""

PROMPT = PromptTemplate(
    template=template,
    input_variables=[
        "context",
        "question"
    ]
)

# -------------------------
# LLM
# -------------------------

llm = ChatGroq(
    groq_api_key=os.getenv("GROQ_API_KEY"),
    model_name="llama-3.1-8b-instant"
)

# -------------------------
# RETRIEVAL QA CHAIN
# -------------------------

qa_chain = RetrievalQA.from_chain_type(
    llm=llm,
    chain_type="stuff",
    retriever=retriever,
    return_source_documents=False,
    chain_type_kwargs={
        "prompt": PROMPT
    }
)

# -------------------------
# MAIN FUNCTION
# -------------------------

def get_answer(question):

    if not question.strip():
        return "Please enter a valid question."

    try:

        response = qa_chain.invoke({
            "query": question
        })

        return response["result"]

    except Exception as e:

        return f"Error: {str(e)}"