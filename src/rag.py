import os
from groq import Groq
from src.prompt import SYSTEM_PROMPT
from dotenv import load_dotenv
load_dotenv()
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer
import numpy as np


embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

loader = TextLoader("data/loan_policy.txt")
documents = loader.load()

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50
)
chunks = text_splitter.split_documents(documents)

chunk_texts = [chunk.page_content for chunk in chunks]
chunk_embeddings = embedding_model.encode(chunk_texts)
#-------------------------------------------------------------------
# Client pehli zaroorat par banta hai, import par nahi: GROQ_API_KEY ke bina bhi
# app (aur CI ke tests) start ho sake; sirf chatbot call par key chahiye.
groq_client = None

def _get_groq_client() -> Groq:
    global groq_client
    if groq_client is None:
        groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))
    return groq_client

def ask_rag(question: str) -> str:
    query_embedding = embedding_model.encode([question])
    similarities = np.dot(chunk_embeddings, query_embedding.T).flatten()
    top_3 = np.argsort(similarities)[-3:][::-1]
    context = "\n".join([chunk_texts[i] for i in top_3])
    
    response = _get_groq_client().chat.completions.create(
        model="openai/gpt-oss-120b",
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            
            {"role": "user", "content": f"Context:\n{context}\n\nSawaal: {question}"}
]
    )
    return response.choices[0].message.content
