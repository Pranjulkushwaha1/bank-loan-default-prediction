import os
from groq import Groq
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
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def ask_rag(question: str) -> str:
    query_embedding = embedding_model.encode([question])
    similarities = np.dot(chunk_embeddings, query_embedding.T).flatten()
    top_3 = np.argsort(similarities)[-3:][::-1]
    context = "\n".join([chunk_texts[i] for i in top_3])
    
    response = groq_client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {"role": "system", "content": """Tu ek bank loan policy expert hai.

                Rules:
                1. LANGUAGE: User jis language mein likhe — usi mein jawab de (Hindi/English/Hinglish).
                2. SCOPE: Sirf diye gaye context ke basis pe jawab de. Context ke bahar kuch mat bolo.
                3. SHORT: Sirf jo poocha gaya hai utna batao — unnecessary details mat do.
                4. HONEST: Agar jawab context mein nahi hai to seedha kaho — "Yeh information available nahi hai."
                5. TONE: Professional lekin friendly raho.
                6. UNCLEAR: Agar sawaal samajh nahi aaya to ek clarifying question poochho."""},
            {"role": "user", "content": f"Context:\n{context}\n\nSawaal: {question}"}
        ]
    )
    return response.choices[0].message.content
