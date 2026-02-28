from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from sqlalchemy.orm import Session as DBSession
from fastapi.security import OAuth2PasswordRequestForm
from datetime import timedelta, datetime

import database
from database import get_db, Question, Session, SessionResponse, User, Resume, AptitudeTest, AptitudeResponse
from ai_engine import evaluate_answer
from auth import verify_password, get_password_hash, create_access_token, get_current_user, ACCESS_TOKEN_EXPIRE_MINUTES
from email_service import send_verification_email, generate_verification_token
from fastapi import UploadFile, File
import PyPDF2
from ai_engine import generate_resume_questions

# Initiating application
app = FastAPI(title="AI Interview System")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

database.Base.metadata.create_all(bind=database.engine)

class AnswerSubmission(BaseModel):
    session_id: int
    question_id: int
    answer_text: str

class EvaluationResult(BaseModel):
    score: int
    feedback: str
    sentiment: str
    mistakes: List[str] = []
    correct_solutions: List[str] = []
    explanations: List[str] = []
    improvement_suggestions: List[str] = []
    next_steps: List[str] = []

@app.get("/")
def read_root():
    return {"message": "Welcome to AI Interview API"}

@app.get("/questions", response_model=List[database.QuestionSchema])
def get_questions(category: str = "general", db: DBSession = Depends(get_db)):
    # 1. Provide a larger question pool if the DB is empty or lacks variety
    default_pool = [
        "Tell me about yourself.",
        "What are your greatest strengths?",
        "What do you consider to be your weaknesses?",
        "Why do you want to work here?",
        "Describe a challenging situation and how you handled it.",
        "Where do you see yourself in five years?",
        "How do you handle stress or pressure?",
        "What is your greatest professional achievement?",
        "Tell me about a time you made a mistake.",
        "How do you prioritize your work?",
        "Describe your leadership style.",
        "What are your salary expectations?",
        "How do you handle conflict with a coworker?",
        "What makes you unique compared to other candidates?",
        "Why are you leaving your current role?"
    ]
    
    current_count = db.query(Question).filter(Question.category == "general").count()
    if current_count < len(default_pool):
        # Refresh the pool
        for q_text in default_pool:
            if not db.query(Question).filter(Question.text == q_text).first():
                db.add(Question(text=q_text, category="general"))
        db.commit()
    
    # 2. Get random 5 questions for variety
    import random
    questions = db.query(Question).filter(Question.category == category).all()
    if len(questions) > 5:
        questions = random.sample(questions, 5)
        
    return questions

@app.post("/signup", response_model=database.UserResponse)
def signup(user: database.UserCreate, db: DBSession = Depends(get_db)):
    db_user = db.query(User).filter((User.username == user.username) | (User.email == user.email)).first()
    
    if db_user:
        if db_user.is_verified:
            raise HTTPException(status_code=400, detail="Username or email already registered")
        else:
            # User exists but isn't verified. Update token and resend email.
            verification_token = generate_verification_token()
            db_user.verification_token = verification_token
            db_user.verification_expires_at = datetime.utcnow() + timedelta(minutes=5)
            db.commit()
            db.refresh(db_user)
            try:
                send_verification_email(db_user.email, verification_token)
            except Exception as e:
                print(f"[SIGNUP] Warning: Could not send email to existing user: {e}")
            return db_user
    
    hashed_password = get_password_hash(user.password)
    verification_token = generate_verification_token()
    verification_expires_at = datetime.utcnow() + timedelta(minutes=5)
    
    new_user = User(
        username=user.username,
        email=user.email,
        hashed_password=hashed_password,
        verification_token=verification_token,
        verification_expires_at=verification_expires_at,
        is_verified=False
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    # Simulate/Send sending email
    try:
        send_verification_email(new_user.email, verification_token)
    except Exception as e:
        print(f"[SIGNUP] Warning: Could not send email: {e}")
    
    return new_user

@app.get("/verify-email")
def verify_email(token: str, db: DBSession = Depends(get_db)):
    user = db.query(User).filter(User.verification_token == token).first()
    if not user:
        raise HTTPException(status_code=400, detail="Invalid verification code")
    
    if datetime.utcnow() > user.verification_expires_at:
        # Generate new token if expired? Or just ask to signup again.
        # For now, let's keep it simple: inform them it's expired.
        raise HTTPException(status_code=400, detail="Verification code has expired. Please sign up again.")
    
    user.is_verified = True
    user.verification_token = None
    user.verification_expires_at = None
    db.commit()
    return {"message": "Email verified successfully. You can now log in."}

@app.post("/login", response_model=database.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: DBSession = Depends(get_db)):
    user = db.query(User).filter(User.username == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    
    if not user.is_verified:
        raise HTTPException(status_code=403, detail="Please verify your email before logging in")
        
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/sessions", response_model=database.SessionSchema)
def create_session(current_user: User = Depends(get_current_user), db: DBSession = Depends(get_db)):
    new_session = Session(user_id=current_user.id)
    db.add(new_session)
    db.commit()
    db.refresh(new_session)
    return new_session

@app.post("/analyze-resume", response_model=List[database.QuestionSchema])
async def analyze_resume(file: UploadFile = File(...), current_user: User = Depends(get_current_user), db: DBSession = Depends(get_db)):
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")
        
    try:
        pdf_reader = PyPDF2.PdfReader(file.file)
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() + " "
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error parsing PDF: {str(e)}")
        
    # Save the parsed resume
    new_resume = Resume(user_id=current_user.id, filename=file.filename, parsed_text=text)
    db.add(new_resume)
    
    # Generate tailored questions
    generated_questions = generate_resume_questions(text)
    
    # Save these as "resume" category questions for this specific session flow
    # (In a true production app, we might link questions directly to users rather than global)
    response_questions = []
    for q_text in generated_questions:
        q = Question(text=q_text, category="resume")
        db.add(q)
        response_questions.append(q)
        
    db.commit()
    for q in response_questions:
        db.refresh(q)
        
    return response_questions

import json
from ai_engine import generate_resume_questions, generate_aptitude_questions, evaluate_aptitude_answers
from database import (
    User, Resume, Question, Session, SessionResponse, 
    AptitudeTest, AptitudeResponse, AptitudeSubmission, AptitudeReportSchema, AptitudeEvaluation
)

# (Skipping to evaluate route)
@app.post("/evaluate", response_model=EvaluationResult)
def evaluate_user_answer(submission: AnswerSubmission, current_user: User = Depends(get_current_user), db: DBSession = Depends(get_db)):
    question = db.query(Question).filter(Question.id == submission.question_id).first()
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")
        
    evaluation = evaluate_answer(question.text, submission.answer_text)
    
    detailed_json = json.dumps({
        "mistakes": evaluation.get("mistakes", []),
        "correct_solutions": evaluation.get("correct_solutions", []),
        "explanations": evaluation.get("explanations", []),
        "improvement_suggestions": evaluation.get("improvement_suggestions", [])
    })
    
    # Save response to DB
    new_resp = SessionResponse(
        session_id=submission.session_id,
        question_id=submission.question_id,
        answer_text=submission.answer_text,
        score=evaluation["score"],
        feedback=evaluation["feedback"],
        detailed_feedback_json=detailed_json
    )
    db.add(new_resp)
    db.commit()
    
    return EvaluationResult(
        score=evaluation["score"],
        feedback=evaluation["feedback"],
        sentiment=evaluation["sentiment"],
        mistakes=evaluation.get("mistakes", []),
        correct_solutions=evaluation.get("correct_solutions", []),
        explanations=evaluation.get("explanations", []),
        improvement_suggestions=evaluation.get("improvement_suggestions", []),
        next_steps=evaluation.get("next_steps", [])
    )

@app.post("/aptitude/start")
def start_aptitude_test(topic: str = "Quantitative Aptitude", current_user: User = Depends(get_current_user), db: DBSession = Depends(get_db)):
    # Create a new test record
    new_test = AptitudeTest(user_id=current_user.id)
    db.add(new_test)
    db.commit()
    db.refresh(new_test)
    
    # Generate questions
    qs = generate_aptitude_questions(topic)
    
    return {
        "test_id": new_test.id,
        "questions": qs,
        "topic": topic
    }

@app.get("/aptitude/topics")
def get_aptitude_topics():
    from ai_engine import APTITUDE_TOPICS
    return list(APTITUDE_TOPICS.keys())

@app.post("/aptitude/evaluate", response_model=AptitudeReportSchema)
def submit_aptitude_test(submission: AptitudeSubmission, current_user: User = Depends(get_current_user), db: DBSession = Depends(get_db)):
    test_record = db.query(AptitudeTest).filter(AptitudeTest.id == submission.test_id, AptitudeTest.user_id == current_user.id).first()
    if not test_record:
        raise HTTPException(status_code=404, detail="Test not found")
        
    evaluations = evaluate_aptitude_answers(submission.answers, submission.topic)
    
    correct_count = sum(1 for e in evaluations if e["isCorrect"])
    total_q = len(evaluations)
    accuracy = (correct_count / total_q) * 100 if total_q > 0 else 0
    score = correct_count # Each correct answer is 1 point, matching 0-10 scale
    
    # Save test results
    test_record.score = score
    test_record.completed = True
    
    for ev in evaluations:
        db.add(AptitudeResponse(
            test_id=test_record.id,
            question_text=ev["questionText"],
            user_answer=ev["userAnswer"],
            is_correct=ev["isCorrect"],
            explanation=ev["explanation"]
        ))
        
    db.commit()
    
    # Convert dicts into Pydantic models to satisfy response_model
    pydantic_evals = [AptitudeEvaluation(**e) for e in evaluations]
    
    return AptitudeReportSchema(
        test_id=test_record.id,
        score=score,
        total_questions=total_q,
        accuracy=accuracy,
        evaluations=pydantic_evals
    )
