from sqlalchemy import create_engine, Column, Integer, String, Float, ForeignKey, DateTime, Boolean, Text
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
from pydantic import BaseModel, EmailStr
import datetime
from typing import Optional, List

SQLALCHEMY_DATABASE_URL = "sqlite:///./interview.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    is_verified = Column(Boolean, default=False)
    verification_token = Column(String, nullable=True)
    verification_expires_at = Column(DateTime, nullable=True)
    
    sessions = relationship("Session", back_populates="user")
    resumes = relationship("Resume", back_populates="user")
    aptitude_tests = relationship("AptitudeTest", back_populates="user")

class Resume(Base):
    __tablename__ = "resumes"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    filename = Column(String)
    parsed_text = Column(Text)
    uploaded_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    user = relationship("User", back_populates="resumes")

class Question(Base):
    __tablename__ = "questions"
    id = Column(Integer, primary_key=True, index=True)
    text = Column(String, index=True)
    category = Column(String, default="general") # "general", "resume", "aptitude"

class Session(Base):
    __tablename__ = "sessions"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    user = relationship("User", back_populates="sessions")
    responses = relationship("SessionResponse", back_populates="session")

class SessionResponse(Base):
    __tablename__ = "session_responses"
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("sessions.id"))
    question_id = Column(Integer, ForeignKey("questions.id"))
    answer_text = Column(String)
    score = Column(Integer)
    feedback = Column(String)
    detailed_feedback_json = Column(String, nullable=True) # Stores the expanded AI dict as JSON
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    correct_solution = Column(Text, nullable=True)
    improvement = Column(Text, nullable=True)
    
    session = relationship("Session", back_populates="responses")

class AptitudeTest(Base):
    __tablename__ = "aptitude_tests"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    score = Column(Integer, nullable=True)
    completed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    user = relationship("User", back_populates="aptitude_tests")
    responses = relationship("AptitudeResponse", back_populates="test")

class AptitudeResponse(Base):
    __tablename__ = "aptitude_responses"
    id = Column(Integer, primary_key=True, index=True)
    test_id = Column(Integer, ForeignKey("aptitude_tests.id"))
    question_text = Column(Text)
    user_answer = Column(Text)
    is_correct = Column(Boolean, default=False)
    explanation = Column(Text, nullable=True)
    
    test = relationship("AptitudeTest", back_populates="responses")


# Pydantic Schemas
class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    is_verified: bool
    class Config:
        orm_mode = True

class QuestionSchema(BaseModel):
    id: int
    text: str
    category: str
    class Config:
        orm_mode = True

class SessionSchema(BaseModel):
    id: int
    created_at: datetime.datetime
    class Config:
        orm_mode = True

class Token(BaseModel):
    access_token: str
    token_type: str

class AptitudeSubmission(BaseModel):
    test_id: int
    topic: str
    answers: dict # question_text: user_answer mapping

class AptitudeEvaluation(BaseModel):
    questionText: str
    userAnswer: str
    correctAnswer: str
    isCorrect: bool
    explanation: str
    
class AptitudeReportSchema(BaseModel):
    test_id: int
    score: int
    total_questions: int
    accuracy: float
    evaluations: List[AptitudeEvaluation]

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
