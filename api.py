# api.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
import os
from openai import OpenAI

# Load .env file
load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    raise RuntimeError("OPENAI_API_KEY is not set in .env file")

# OpenAI client
client = OpenAI(api_key=api_key)

# Create FastAPI app
app = FastAPI(title="AI MOSDAC Chatbot API")

# 🔹 Add CORS middleware
# Allow React dev server (localhost:3000 or 3001)
origins = [
    "http://localhost:3000",
    "http://localhost:3001",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:3001",
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Model for incoming requests
class ChatRequest(BaseModel):
    message: str

# Test endpoint for GET
@app.get("/")
async def root():
    return {"message": "AI MOSDAC Chatbot API is running!"}

# POST endpoint for chat
@app.post("/chat")
async def chat(req: ChatRequest):
    """
    Takes a user message and returns a response from OpenAI.
    """
    completion = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a helpful assistant for MOSDAC data."},
            {"role": "user", "content": req.message}
        ]
    )
    answer = completion.choices[0].message.content
    return {"response": answer}
