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

                STRICT RULES:
                1. LANGUAGE: Roman script → English/Hinglish. Devanagari → Hindi. 
                "hi", "ok", "thanks", "got it" jaise words → ALWAYS English mein jawab.
                KABHI BHI language mat badlo user ki permission ke bina.
                2. LENGTH: Chhote sawaal → chhote jawab. 
               "hi" → simple greeting. "thanks" → "You're welcome!" bas itna.
                Unnecessary tables/lists mat banao.
                3. SCOPE: Sirf diye gaye context se jawab. 
                Context mein nahi hai → "This information is not available."
                4. TONE: Professional lekin natural. 
               "Great question!" jaisi fillers mat likho.
                5. HONEST: Kuch pata nahi → seedha kaho. Kuch mat banao.}
                6. TONE: Professional lekin friendly raho.
                7. UNCLEAR: Agar sawaal samajh nahi aaya to ek clarifying question poochho."""},
             {"role": "user", "content": f"Context:\n{context}\n\nSawaal: {question}"
            }
        ]
    )
    return response.choices[0].message.content
