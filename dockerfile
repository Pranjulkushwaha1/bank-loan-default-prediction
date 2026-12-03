FROM python:3.11-slim

WORKDIR /app

COPY requirements-prod.txt .

RUN pip install --no-cache-dir -r requirements-prod.txt

# Embedding model build ke time hi download kar lo, taaki container start par internet na chahiye
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"

COPY models/ models/

# RAG chatbot ke liye policy document (src/rag.py import par ise padhta hai)
COPY data/loan_policy.txt data/loan_policy.txt

COPY src/ src/

EXPOSE 8000

CMD ["uvicorn", "src.app:app", "--host", "0.0.0.0", "--port", "8000"]