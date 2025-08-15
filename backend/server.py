from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr
from typing import List, Optional, Dict, Any
import os
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient
import bcrypt
import jwt
from datetime import datetime, timedelta
import uuid
from emergentintegrations.llm.chat import LlmChat, UserMessage
import asyncio

# Load environment variables
load_dotenv()

app = FastAPI(title="Digital Library API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# MongoDB setup
MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")
DATABASE_NAME = "digital_library"

client = AsyncIOMotorClient(MONGO_URL)
db = client[DATABASE_NAME]

# Collections
users_collection = db.users
books_collection = db.books
notes_collection = db.notes
messages_collection = db.messages
progress_collection = db.progress
quizzes_collection = db.quizzes

# Security
security = HTTPBearer()
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-here")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# AI Integration
EMERGENT_LLM_KEY = os.getenv("EMERGENT_LLM_KEY", "sk-emergent-6AfD2FdCcCbBe3f3aA")

# Pydantic models
class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
    faculty: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str
    user_id: str
    username: str

class BookCreate(BaseModel):
    title: str
    author: str
    faculty: str
    subject: str
    description: str
    content: Optional[str] = None
    isbn: Optional[str] = None

class Book(BaseModel):
    id: str
    title: str
    author: str
    faculty: str
    subject: str
    description: str
    content: Optional[str] = None
    isbn: Optional[str] = None
    created_by: str
    created_at: datetime

class NoteCreate(BaseModel):
    book_id: str
    title: str
    content: str
    topic: Optional[str] = None

class Note(BaseModel):
    id: str
    book_id: str
    title: str
    content: str
    topic: Optional[str] = None
    ai_summary: Optional[str] = None
    user_id: str
    created_at: datetime

class MessageCreate(BaseModel):
    recipient_id: str
    content: str

class Message(BaseModel):
    id: str
    sender_id: str
    recipient_id: str
    content: str
    created_at: datetime
    read: bool = False

class QuizRequest(BaseModel):
    book_id: str
    topic: str
    difficulty: str = "medium"
    num_questions: int = 5

# Utility functions
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        token = credentials.credentials
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid authentication credentials")
        return user_id
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid authentication credentials")

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))

# Initialize sample data
async def init_sample_data():
    # Check if books already exist
    if await books_collection.count_documents({}) > 0:
        return
    
    sample_books = [
        {
            "id": str(uuid.uuid4()),
            "title": "Introduction to Computer Science",
            "author": "John Smith",
            "faculty": "Computer Science",
            "subject": "CS Fundamentals",
            "description": "A comprehensive introduction to computer science concepts and programming",
            "content": "This book covers fundamental concepts of computer science including algorithms, data structures, programming paradigms, and computational thinking.",
            "created_by": "system",
            "created_at": datetime.utcnow()
        },
        {
            "id": str(uuid.uuid4()),
            "title": "Data Structures and Algorithms",
            "author": "Jane Doe",
            "faculty": "Computer Science",
            "subject": "Algorithms",
            "description": "Advanced data structures and algorithm design techniques",
            "content": "Explore complex data structures like trees, graphs, and hash tables. Learn algorithm design patterns and optimization techniques.",
            "created_by": "system",
            "created_at": datetime.utcnow()
        },
        {
            "id": str(uuid.uuid4()),
            "title": "Database Management Systems",
            "author": "Robert Johnson",
            "faculty": "Information Technology",
            "subject": "Database Systems",
            "description": "Comprehensive guide to database design and management",
            "content": "Learn about relational databases, SQL, normalization, indexing, and modern database technologies including NoSQL.",
            "created_by": "system",
            "created_at": datetime.utcnow()
        },
        {
            "id": str(uuid.uuid4()),
            "title": "Business Administration Principles",
            "author": "Sarah Wilson",
            "faculty": "BBA",
            "subject": "Management",
            "description": "Core principles of business administration and management",
            "content": "Covers fundamental business concepts including management theories, organizational behavior, and strategic planning.",
            "created_by": "system",
            "created_at": datetime.utcnow()
        },
        {
            "id": str(uuid.uuid4()),
            "title": "Marketing Management",
            "author": "David Brown",
            "faculty": "BBA",
            "subject": "Marketing",
            "description": "Strategic marketing concepts and consumer behavior",
            "content": "Comprehensive coverage of marketing strategies, consumer psychology, digital marketing, and brand management.",
            "created_by": "system",
            "created_at": datetime.utcnow()
        }
    ]
    
    await books_collection.insert_many(sample_books)

# API Routes
@app.on_event("startup")
async def startup_event():
    await init_sample_data()

@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.utcnow()}

@app.post("/api/auth/register", response_model=Token)
async def register(user_data: UserCreate):
    # Check if user exists
    existing_user = await users_collection.find_one({"email": user_data.email})
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create new user
    user_id = str(uuid.uuid4())
    hashed_password = hash_password(user_data.password)
    
    user_doc = {
        "id": user_id,
        "username": user_data.username,
        "email": user_data.email,
        "password": hashed_password,
        "faculty": user_data.faculty,
        "created_at": datetime.utcnow()
    }
    
    await users_collection.insert_one(user_doc)
    
    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user_id}, expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": user_id,
        "username": user_data.username
    }

@app.post("/api/auth/login", response_model=Token)
async def login(user_data: UserLogin):
    user = await users_collection.find_one({"email": user_data.email})
    if not user or not verify_password(user_data.password, user["password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user["id"]}, expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": user["id"],
        "username": user["username"]
    }

@app.get("/api/books", response_model=List[Book])
async def get_books(faculty: Optional[str] = None, search: Optional[str] = None):
    query = {}
    if faculty:
        query["faculty"] = {"$regex": faculty, "$options": "i"}
    if search:
        query["$or"] = [
            {"title": {"$regex": search, "$options": "i"}},
            {"author": {"$regex": search, "$options": "i"}},
            {"subject": {"$regex": search, "$options": "i"}}
        ]
    
    books = await books_collection.find(query).to_list(100)
    return books

@app.post("/api/books", response_model=Book)
async def create_book(book_data: BookCreate, current_user: str = Depends(get_current_user)):
    book_id = str(uuid.uuid4())
    
    book_doc = {
        "id": book_id,
        **book_data.dict(),
        "created_by": current_user,
        "created_at": datetime.utcnow()
    }
    
    await books_collection.insert_one(book_doc)
    return book_doc

@app.get("/api/books/{book_id}", response_model=Book)
async def get_book(book_id: str):
    book = await books_collection.find_one({"id": book_id})
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book

@app.post("/api/notes", response_model=Note)
async def create_note(note_data: NoteCreate, current_user: str = Depends(get_current_user)):
    # Get book info for AI context
    book = await books_collection.find_one({"id": note_data.book_id})
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    
    note_id = str(uuid.uuid4())
    
    # Generate AI summary
    try:
        chat = LlmChat(
            api_key=EMERGENT_LLM_KEY,
            session_id=f"note-{note_id}",
            system_message="You are an educational AI assistant. Help students understand and summarize academic content."
        ).with_model("openai", "gpt-4o-mini")
        
        user_message = UserMessage(
            text=f"Based on this note about '{book['title']}' in {book['subject']}: '{note_data.content}', provide a concise summary highlighting key points and concepts. Keep it under 200 words."
        )
        
        ai_summary = await chat.send_message(user_message)
    except Exception as e:
        ai_summary = "AI summary unavailable"
    
    note_doc = {
        "id": note_id,
        **note_data.dict(),
        "ai_summary": ai_summary,
        "user_id": current_user,
        "created_at": datetime.utcnow()
    }
    
    await notes_collection.insert_one(note_doc)
    return note_doc

@app.get("/api/notes", response_model=List[Note])
async def get_notes(current_user: str = Depends(get_current_user), book_id: Optional[str] = None):
    query = {"user_id": current_user}
    if book_id:
        query["book_id"] = book_id
    
    notes = await notes_collection.find(query).to_list(100)
    return notes

@app.post("/api/quiz/generate")
async def generate_quiz(quiz_request: QuizRequest, current_user: str = Depends(get_current_user)):
    # Get book content
    book = await books_collection.find_one({"id": quiz_request.book_id})
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    
    try:
        chat = LlmChat(
            api_key=EMERGENT_LLM_KEY,
            session_id=f"quiz-{current_user}",
            system_message="You are an educational AI that creates quizzes. Generate multiple choice questions with 4 options each."
        ).with_model("openai", "gpt-4o-mini")
        
        user_message = UserMessage(
            text=f"Create {quiz_request.num_questions} multiple choice questions about '{quiz_request.topic}' from the book '{book['title']}' in {book['subject']}. Difficulty: {quiz_request.difficulty}. Format: Question, A) option, B) option, C) option, D) option, Correct Answer: X. Book content: {book.get('content', book['description'])}"
        )
        
        quiz_content = await chat.send_message(user_message)
        
        quiz_id = str(uuid.uuid4())
        quiz_doc = {
            "id": quiz_id,
            "book_id": quiz_request.book_id,
            "topic": quiz_request.topic,
            "difficulty": quiz_request.difficulty,
            "content": quiz_content,
            "user_id": current_user,
            "created_at": datetime.utcnow()
        }
        
        await quizzes_collection.insert_one(quiz_doc)
        return {"quiz_id": quiz_id, "content": quiz_content}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate quiz: {str(e)}")

@app.post("/api/messages", response_model=Message)
async def send_message(message_data: MessageCreate, current_user: str = Depends(get_current_user)):
    message_id = str(uuid.uuid4())
    
    message_doc = {
        "id": message_id,
        "sender_id": current_user,
        **message_data.dict(),
        "created_at": datetime.utcnow(),
        "read": False
    }
    
    await messages_collection.insert_one(message_doc)
    return message_doc

@app.get("/api/messages", response_model=List[Message])
async def get_messages(current_user: str = Depends(get_current_user)):
    messages = await messages_collection.find({
        "$or": [
            {"sender_id": current_user},
            {"recipient_id": current_user}
        ]
    }).sort("created_at", -1).to_list(100)
    return messages

@app.get("/api/users")
async def get_users(current_user: str = Depends(get_current_user)):
    users = await users_collection.find(
        {"id": {"$ne": current_user}},
        {"password": 0}
    ).to_list(100)
    return users

@app.get("/api/progress/{user_id}")
async def get_progress(user_id: str, current_user: str = Depends(get_current_user)):
    # Generate AI-powered progress analysis
    notes_count = await notes_collection.count_documents({"user_id": user_id})
    quiz_count = await quizzes_collection.count_documents({"user_id": user_id})
    
    try:
        chat = LlmChat(
            api_key=EMERGENT_LLM_KEY,
            session_id=f"progress-{user_id}",
            system_message="You are an educational advisor. Analyze student progress and provide constructive feedback."
        ).with_model("openai", "gpt-4o-mini")
        
        user_message = UserMessage(
            text=f"A student has created {notes_count} notes and {quiz_count} quizzes. Provide analysis of their learning progress, suggest areas for improvement, and give encouraging feedback. Keep it under 300 words."
        )
        
        analysis = await chat.send_message(user_message)
        
        return {
            "user_id": user_id,
            "notes_count": notes_count,
            "quiz_count": quiz_count,
            "ai_analysis": analysis,
            "generated_at": datetime.utcnow()
        }
        
    except Exception as e:
        return {
            "user_id": user_id,
            "notes_count": notes_count,
            "quiz_count": quiz_count,
            "ai_analysis": "Progress analysis unavailable",
            "generated_at": datetime.utcnow()
        }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)