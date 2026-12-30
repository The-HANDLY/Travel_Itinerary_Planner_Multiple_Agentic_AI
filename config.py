import os
from dotenv import load_dotenv
load_dotenv()

def get_model():
    if not os.getenv("GROQ_API_KEY"):
        raise RuntimeError("Missing GROQ_API_KEY. Copy .env.example to .env and add your key.")
    from langchain_groq import ChatGroq
    return ChatGroq(model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"), temperature=0.2, timeout=45, max_retries=1)
