from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import os
import uuid
import json
import random
from dotenv import load_dotenv
from emergentintegrations.llm.chat import LlmChat, UserMessage
import sys
sys.path.append('/app/backend')
from data_generator import CFEDataGenerator

# Load environment variables
load_dotenv()

app = FastAPI(title="CPA CFE Mastery Platform", version="2.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# MongoDB setup
MONGO_URL = os.environ.get("MONGO_URL", "mongodb://localhost:27017")
DB_NAME = os.environ.get("DB_NAME", "test_database")
EMERGENT_LLM_KEY = os.environ.get("EMERGENT_LLM_KEY")

client = AsyncIOMotorClient(MONGO_URL)
db: AsyncIOMotorDatabase = client[DB_NAME]

# Collections
users_collection = db.users
progress_collection = db.progress
chat_history_collection = db.chat_history
cases_collection = db.cases
questions_collection = db.questions
study_materials_collection = db.study_materials
typing_sessions_collection = db.typing_sessions
quiz_sessions_collection = db.quiz_sessions
cfe_historical_cases_collection = db.cfe_historical_cases

# Pydantic models
class User(BaseModel):
    user_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    email: str
    program_stage: str = "entry_level"
    typing_wpm: float = 0.0
    created_at: datetime = Field(default_factory=datetime.utcnow)

class CompetencyProgress(BaseModel):
    user_id: str
    competency_area: str  # financial_reporting, strategy_governance, etc.
    competency_type: str  # technical or enabling
    proficiency_level: str = "A"  # A, B, C
    progress_percentage: float = 0.0
    strengths: List[str] = []
    weaknesses: List[str] = []
    last_updated: datetime = Field(default_factory=datetime.utcnow)

class StudySession(BaseModel):
    session_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    competency_area: str
    session_type: str  # case_study, practice_questions, ai_tutor
    duration_minutes: int = 0
    score: Optional[float] = None
    completed: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)

class CaseStudy(BaseModel):
    case_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    competency_areas: List[str]
    difficulty_level: str
    scenario: str
    requirements: List[str]
    time_limit_minutes: int = 240
    case_year: Optional[int] = None
    case_type: str = "practice"  # practice, historical_cfe
    created_at: datetime = Field(default_factory=datetime.utcnow)

class PracticeQuestion(BaseModel):
    question_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    competency_area: str
    proficiency_level: str
    question_text: str
    question_type: str = "multiple_choice"  # multiple_choice, short_answer, case_analysis
    options: Optional[List[str]] = None
    correct_answer: str
    explanation: str
    reference_section: str
    difficulty: str = "medium"  # easy, medium, hard
    retention_weight: float = 1.0  # for spaced repetition
    created_at: datetime = Field(default_factory=datetime.utcnow)

class QuizQuestion(BaseModel):
    question_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    competency_area: str
    question_text: str
    question_type: str = "retention"  # retention, comprehension, application
    options: List[str]
    correct_answer: str
    explanation: str
    difficulty: str = "medium"
    memory_technique: Optional[str] = None  # mnemonic, visual, repetition
    created_at: datetime = Field(default_factory=datetime.utcnow)

class TypingSession(BaseModel):
    session_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    session_type: str = "speed_test"  # speed_test, case_practice, accuracy_drill
    text_content: str
    wpm: float = 0.0
    accuracy: float = 0.0
    duration_seconds: int = 0
    errors: int = 0
    completed: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)

class QuizSession(BaseModel):
    session_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    competency_area: str
    questions_attempted: int = 0
    questions_correct: int = 0
    score_percentage: float = 0.0
    retention_score: float = 0.0  # measure of knowledge retention
    completed: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)

class ChatMessage(BaseModel):
    message_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    session_id: str
    message_type: str  # user, ai_tutor
    content: str
    context: Optional[Dict[str, Any]] = None  # Case study context, competency area, etc.
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class AITutorRequest(BaseModel):
    user_id: str
    message: str
    context: Optional[Dict[str, Any]] = None
    competency_area: Optional[str] = None

class StudyMaterial(BaseModel):
    material_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    competency_area: str
    material_type: str  # notes, flashcards, checklist, template
    title: str
    content: str
    tags: List[str] = []
    created_at: datetime = Field(default_factory=datetime.utcnow)

# Initialize comprehensive data
async def initialize_comprehensive_data():
    """Initialize comprehensive data including 100+ case studies and 1000+ quiz questions per competency"""
    
    print("🚀 Starting comprehensive data initialization...")
    data_generator = CFEDataGenerator()
    
    # Generate 100+ comprehensive case studies
    print("📚 Generating 100+ case studies...")
    case_studies = data_generator.generate_case_studies(count=120)
    
    # Insert case studies into appropriate collections
    historical_cases = [case for case in case_studies if case.get("case_type") == "historical_cfe"]
    practice_cases = [case for case in case_studies if case.get("case_type") == "practice"]
    
    # Insert historical CFE cases
    for case_data in historical_cases:
        existing_case = await cfe_historical_cases_collection.find_one({"title": case_data["title"]})
        if not existing_case:
            await cfe_historical_cases_collection.insert_one(case_data)
    
    # Insert practice cases
    for case_data in practice_cases:
        existing_case = await cases_collection.find_one({"title": case_data["title"]})
        if not existing_case:
            await cases_collection.insert_one(case_data)
    
    print(f"✅ Inserted {len(historical_cases)} historical CFE cases and {len(practice_cases)} practice cases")
    
    # Generate comprehensive quiz questions for all competency areas
    print("🧠 Generating 1000+ quiz questions per competency area...")
    all_quiz_questions = data_generator.generate_all_quiz_questions()
    
    total_questions = 0
    for competency_area, questions in all_quiz_questions.items():
        for question_data in questions:
            existing_question = await questions_collection.find_one({"question_text": question_data["question_text"]})
            if not existing_question:
                await questions_collection.insert_one(question_data)
                total_questions += 1
    
    print(f"✅ Inserted {total_questions} quiz questions across all competency areas")
    
    # Add some basic study materials for typing course
    typing_materials = [
        {
            "material_id": str(uuid.uuid4()),
            "competency_area": "communication",
            "material_type": "notes", 
            "title": "CFE Case Writing Fundamentals",
            "content": """
# CFE Case Writing Success Guide

## Typing Speed Requirements
- **Minimum Target**: 35 WPM with 95% accuracy
- **Recommended**: 45+ WPM for comfortable completion
- **Elite Level**: 55+ WPM for detailed analysis

## Case Writing Structure
### 1. Issue Identification (5-10 minutes)
- Read requirements carefully
- Identify key competency areas
- Note time allocation per requirement

### 2. Analysis Framework (15-20 minutes)
- Use structured approach (IFRIC for FR, 8-step for Audit)
- Create brief outline before writing
- Prioritize high-value requirements

### 3. Efficient Writing Techniques
- Use bullet points for complex analysis
- Employ standard phrases for common conclusions
- Practice transitional sentences between topics

## Time Management Tips
- **Planning**: 10-15% of total time
- **Writing**: 70-75% of total time  
- **Review**: 10-15% of total time

## Common Time Wasters to Avoid
- Excessive re-reading of case facts
- Over-analyzing low-value requirements
- Perfectionist editing during writing phase
- Inconsistent formatting and structure
            """,
            "tags": ["typing", "case_writing", "time_management", "cfe_prep"],
            "created_at": datetime.utcnow()
        },
        {
            "material_id": str(uuid.uuid4()),
            "competency_area": "financial_reporting",
            "material_type": "notes",
            "title": "IFRS 15 Revenue Recognition - Complete Guide",
            "content": """
# IFRS 15 Revenue Recognition - Comprehensive Guide

## Overview
IFRS 15 provides a single, comprehensive revenue recognition model for all contracts with customers.

## 5-Step Model:
1. **Identify the contract** - Legally enforceable agreement with commercial substance
2. **Identify performance obligations** - Distinct goods or services promised to customer
3. **Determine transaction price** - Amount entity expects to receive in exchange
4. **Allocate transaction price** - To each performance obligation based on standalone selling prices
5. **Recognize revenue** - When (or as) entity satisfies performance obligations

## Key Concepts:
- **Control Transfer**: Revenue recognized when customer obtains control of good/service
- **Over Time vs Point in Time**: Based on control transfer pattern and criteria
- **Variable Consideration**: Include only if highly probable no significant reversal
- **Contract Modifications**: Treated as separate contract or modification of existing contract
- **Contract Costs**: Capitalize incremental costs of obtaining contract if recoverable

## Common Applications:
- Software licensing with multiple deliverables
- Construction contracts with progress billing
- Service contracts with variable consideration
- Franchise agreements with ongoing obligations
- Sale of goods with right of return

## Disclosure Requirements:
- Revenue by major product/service line
- Contract balances and changes
- Performance obligations and timing
- Significant judgments and estimates
            """,
            "tags": ["ifrs15", "revenue", "financial_reporting", "comprehensive"],
            "created_at": datetime.utcnow()
        }
    ]
    
    # Insert study materials
    for material_data in typing_materials:
        existing_material = await study_materials_collection.find_one({"title": material_data["title"]})
        if not existing_material:
            await study_materials_collection.insert_one(material_data)
    
    print(f"✅ Inserted {len(typing_materials)} study materials")
    print("🎉 Comprehensive data initialization completed successfully!")
    print(f"📊 Summary:")
    print(f"   - Historical CFE Cases: {len(historical_cases)}")
    print(f"   - Practice Cases: {len(practice_cases)}")
    print(f"   - Quiz Questions: {total_questions}")
    print(f"   - Study Materials: {len(typing_materials)}")
    
    return {
        "historical_cases": len(historical_cases),
        "practice_cases": len(practice_cases), 
        "quiz_questions": total_questions,
        "study_materials": len(typing_materials)
    }
    
    # Sample case studies
    sample_cases = [
        {
            "title": "Aurora Manufacturing Financial Analysis",
            "competency_areas": ["financial_reporting", "management_accounting"],
            "difficulty_level": "intermediate",
            "scenario": """Aurora Manufacturing is a mid-sized company that produces custom machinery. The company is preparing for its year-end audit and needs to address several accounting issues including inventory valuation, revenue recognition for long-term contracts, and asset impairment. As the CPA, you need to analyze the financial statements and provide recommendations.""",
            "requirements": [
                "Analyze inventory valuation methods and recommend appropriate approach",
                "Assess revenue recognition for percentage-of-completion contracts", 
                "Evaluate potential asset impairment indicators",
                "Prepare journal entries for necessary adjustments",
                "Draft management letter recommendations"
            ],
            "time_limit_minutes": 180
        },
        {
            "title": "TechStart Governance and Ethics Challenge",
            "competency_areas": ["strategy_governance", "ethics", "communication"],
            "difficulty_level": "advanced",
            "scenario": """TechStart Inc. is a rapidly growing technology company facing governance challenges. The board of directors is concerned about executive compensation, related party transactions, and ethical issues around data privacy. You have been engaged as an advisor to address these concerns.""",
            "requirements": [
                "Evaluate current governance structure and identify weaknesses",
                "Analyze executive compensation packages for reasonableness",
                "Assess related party transaction disclosure requirements",
                "Develop ethics policy for data privacy compliance",
                "Present recommendations to the board"
            ],
            "time_limit_minutes": 240
        }
    ]
    
    # Insert sample cases if not exists
    for case_data in sample_cases:
        existing_case = await cases_collection.find_one({"title": case_data["title"]})
        if not existing_case:
            case = CaseStudy(**case_data)
            await cases_collection.insert_one(case.dict())
    
    # Sample practice questions
    sample_questions = [
        {
            "competency_area": "financial_reporting",
            "proficiency_level": "B",
            "question_text": "Which of the following is NOT a characteristic of assets under IFRS?",
            "options": [
                "Controlled by the entity",
                "Result from past events", 
                "Expected to provide future economic benefits",
                "Must have a determinable market value"
            ],
            "correct_answer": "Must have a determinable market value",
            "explanation": "Assets under IFRS must be controlled by the entity, result from past events, and provide future economic benefits. However, they do not need to have a determinable market value.",
            "reference_section": "IFRS Framework - Elements of Financial Statements"
        },
        {
            "competency_area": "audit_assurance",
            "proficiency_level": "C", 
            "question_text": "What is the primary purpose of analytical procedures in the planning phase of an audit?",
            "options": [
                "To detect material misstatements",
                "To understand the client and assess risk",
                "To gather sufficient appropriate evidence",
                "To evaluate going concern assumptions"
            ],
            "correct_answer": "To understand the client and assess risk",
            "explanation": "During planning, analytical procedures help auditors understand the client's business and identify areas of higher risk that require more attention.",
            "reference_section": "CAS 520 - Analytical Procedures"
        }
    ]
    
    # Insert sample questions if not exists
    for question_data in sample_questions:
        existing_question = await questions_collection.find_one({"question_text": question_data["question_text"]})
        if not existing_question:
            question = PracticeQuestion(**question_data)
            await questions_collection.insert_one(question.dict())
    
    # Sample study materials
    sample_materials = [
        {
            "competency_area": "financial_reporting",
            "material_type": "notes",
            "title": "Revenue Recognition - IFRS 15 Summary",
            "content": """
# IFRS 15 Revenue Recognition

## 5-Step Model:
1. **Identify the contract** - Legally enforceable agreement
2. **Identify performance obligations** - Distinct goods/services
3. **Determine transaction price** - Amount entity expects to receive
4. **Allocate transaction price** - To each performance obligation
5. **Recognize revenue** - When/as performance obligation satisfied

## Key Concepts:
- **Control Transfer**: Revenue recognized when customer obtains control
- **Over Time vs Point in Time**: Based on control transfer pattern
- **Variable Consideration**: Include if highly probable no reversal
            """,
            "tags": ["ifrs15", "revenue", "financial_reporting", "core1"]
        },
        {
            "competency_area": "ethics",
            "material_type": "checklist",
            "title": "Professional Ethics Decision Framework",
            "content": """
# Ethics Decision Checklist

## Before Making Any Decision:
- [ ] Identify all stakeholders affected
- [ ] Consider applicable laws and regulations
- [ ] Apply CPA Code of Professional Conduct
- [ ] Evaluate threats to fundamental principles
- [ ] Consider safeguards available

## Fundamental Principles:
- [ ] **Integrity** - Being straightforward and honest
- [ ] **Objectivity** - Not allowing conflicts to compromise judgment
- [ ] **Professional Competence** - Maintaining knowledge and skill
- [ ] **Confidentiality** - Protecting client information
- [ ] **Professional Behavior** - Complying with laws and avoiding discredit

## Documentation:
- [ ] Document decision-making process
- [ ] Keep records of consultations
- [ ] Maintain evidence of safeguards applied
            """,
            "tags": ["ethics", "decision_framework", "professional_conduct"]
        }
    ]
    
    # Insert sample materials if not exists
    for material_data in sample_materials:
        existing_material = await study_materials_collection.find_one({"title": material_data["title"]})
        if not existing_material:
            material = StudyMaterial(**material_data)
            await study_materials_collection.insert_one(material.dict())

@app.on_event("startup")
async def startup_event():
    await initialize_comprehensive_data()

# API Routes

@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.utcnow()}

# User Management
@app.post("/api/users", response_model=User)
async def create_user(user: User):
    user_dict = user.dict()
    await users_collection.insert_one(user_dict)
    return user

@app.get("/api/users/{user_id}", response_model=User)
async def get_user(user_id: str):
    user = await users_collection.find_one({"user_id": user_id}, {"_id": 0})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return User(**user)

# Progress Tracking
@app.get("/api/users/{user_id}/progress")
async def get_user_progress(user_id: str):
    progress = await progress_collection.find({"user_id": user_id}, {"_id": 0}).to_list(length=None)
    return progress

@app.post("/api/users/{user_id}/progress")
async def update_progress(user_id: str, progress: CompetencyProgress):
    progress.user_id = user_id
    progress_dict = progress.dict()
    
    # Upsert progress
    await progress_collection.replace_one(
        {"user_id": user_id, "competency_area": progress.competency_area},
        progress_dict,
        upsert=True
    )
    return {"status": "success", "message": "Progress updated"}

# Historical CFE Cases
@app.get("/api/cfe-cases")
async def get_cfe_cases(year: Optional[int] = None, competency_area: Optional[str] = None):
    filter_query = {"case_type": "historical_cfe"}
    if year:
        filter_query["case_year"] = year
    if competency_area:
        filter_query["competency_areas"] = {"$in": [competency_area]}
    
    cases = await cfe_historical_cases_collection.find(filter_query, {"_id": 0}).to_list(length=None)
    return cases

@app.get("/api/cfe-cases/{case_id}")
async def get_cfe_case(case_id: str):
    case = await cfe_historical_cases_collection.find_one({"case_id": case_id}, {"_id": 0})
    if not case:
        raise HTTPException(status_code=404, detail="CFE case not found")
    return case

# Practice Cases (existing)
@app.get("/api/cases")
async def get_cases(competency_area: Optional[str] = None, difficulty: Optional[str] = None):
    filter_query = {"case_type": "practice"}
    if competency_area:
        filter_query["competency_areas"] = {"$in": [competency_area]}
    if difficulty:
        filter_query["difficulty_level"] = difficulty
    
    cases = await cases_collection.find(filter_query, {"_id": 0}).to_list(length=None)
    return cases

@app.get("/api/cases/{case_id}")
async def get_case(case_id: str):
    case = await cases_collection.find_one({"case_id": case_id}, {"_id": 0})
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    return case

# Enhanced Quiz System
@app.get("/api/quiz-questions")
async def get_quiz_questions(competency_area: Optional[str] = None, difficulty: Optional[str] = None, limit: int = 10):
    filter_query = {"question_type": {"$in": ["retention", "comprehension", "application"]}}
    if competency_area:
        filter_query["competency_area"] = competency_area
    if difficulty:
        filter_query["difficulty"] = difficulty
    
    # Randomize questions for better retention testing
    pipeline = [
        {"$match": filter_query},
        {"$sample": {"size": limit}}
    ]
    
    questions = await questions_collection.aggregate(pipeline).to_list(length=None)
    
    # Remove _id field from results
    for question in questions:
        question.pop("_id", None)
    
    return questions

@app.post("/api/quiz-sessions")
async def create_quiz_session(session: QuizSession):
    session_dict = session.dict()
    await quiz_sessions_collection.insert_one(session_dict)
    return {"status": "success", "session_id": session.session_id}

@app.put("/api/quiz-sessions/{session_id}")
async def update_quiz_session(session_id: str, updates: dict):
    # Calculate retention score based on spaced repetition principles
    if "questions_correct" in updates and "questions_attempted" in updates:
        retention_score = calculate_retention_score(updates["questions_correct"], updates["questions_attempted"])
        updates["retention_score"] = retention_score
    
    await quiz_sessions_collection.update_one(
        {"session_id": session_id},
        {"$set": {**updates, "last_updated": datetime.utcnow()}}
    )
    return {"status": "success"}

@app.get("/api/users/{user_id}/quiz-analytics")
async def get_quiz_analytics(user_id: str):
    # Get quiz performance analytics
    pipeline = [
        {"$match": {"user_id": user_id}},
        {"$group": {
            "_id": "$competency_area",
            "total_sessions": {"$sum": 1},
            "avg_score": {"$avg": "$score_percentage"},
            "avg_retention": {"$avg": "$retention_score"},
            "total_questions": {"$sum": "$questions_attempted"},
            "total_correct": {"$sum": "$questions_correct"}
        }}
    ]
    
    analytics = await quiz_sessions_collection.aggregate(pipeline).to_list(length=None)
    return analytics

# Typing Course System
@app.get("/api/typing-course")
async def get_typing_lessons(difficulty: Optional[str] = None, session_type: Optional[str] = None):
    """Get typing course lessons and practice texts"""
    lessons = [
        {
            "lesson_id": "typing_101",
            "title": "CFE Typing Fundamentals",
            "difficulty": "beginner",
            "session_type": "speed_test",
            "description": "Build basic typing speed with CPA terminology",
            "target_wpm": 35,
            "exercises": [
                "The quick brown fox jumps over the lazy dog",
                "Accounting standards require professional judgment and careful analysis of complex transactions",
                "Financial reporting involves the preparation of accurate and complete financial statements"
            ]
        },
        {
            "lesson_id": "case_writing_201", 
            "title": "Case Writing Speed Development",
            "difficulty": "intermediate",
            "session_type": "case_practice",
            "description": "Practice typing common CFE case analysis phrases",
            "target_wpm": 45,
            "exercises": [
                "Based on my analysis of the financial statements and supporting documentation provided",
                "The company should consider implementing additional internal controls to mitigate identified risks",
                "This represents a significant audit risk that requires further investigation and testing procedures"
            ]
        },
        {
            "lesson_id": "advanced_301",
            "title": "Advanced Case Analysis Typing",
            "difficulty": "advanced", 
            "session_type": "case_practice",
            "description": "Master complex technical writing at CFE speed",
            "target_wpm": 55,
            "exercises": [
                "The revenue recognition analysis under IFRS 15 requires careful identification of performance obligations and appropriate allocation of transaction price based on standalone selling prices",
                "Internal control deficiencies in the procurement cycle represent material weaknesses that could result in significant misstatements in accounts payable and related expense accounts",
                "Impairment testing of goodwill involves comparing the carrying amount of the cash-generating unit to its recoverable amount, which is the higher of fair value less costs of disposal and value in use"
            ]
        }
    ]
    
    filtered_lessons = lessons
    if difficulty:
        filtered_lessons = [l for l in filtered_lessons if l["difficulty"] == difficulty]
    if session_type:
        filtered_lessons = [l for l in filtered_lessons if l["session_type"] == session_type]
    
    return filtered_lessons

@app.post("/api/typing-sessions")
async def create_typing_session(session: TypingSession):
    session_dict = session.dict()
    await typing_sessions_collection.insert_one(session_dict)
    return {"status": "success", "session_id": session.session_id}

@app.put("/api/typing-sessions/{session_id}")
async def update_typing_session(session_id: str, updates: dict):
    await typing_sessions_collection.update_one(
        {"session_id": session_id},
        {"$set": {**updates, "last_updated": datetime.utcnow()}}
    )
    
    # Update user's typing WPM if this is their best score
    if "wpm" in updates and "user_id" in updates:
        user = await users_collection.find_one({"user_id": updates["user_id"]})
        if user and updates["wpm"] > user.get("typing_wpm", 0):
            await users_collection.update_one(
                {"user_id": updates["user_id"]},
                {"$set": {"typing_wpm": updates["wpm"]}}
            )
    
    return {"status": "success"}

@app.get("/api/users/{user_id}/typing-analytics")
async def get_typing_analytics(user_id: str):
    # Get typing performance over time
    sessions = await typing_sessions_collection.find(
        {"user_id": user_id}, 
        {"_id": 0}
    ).sort("created_at", -1).limit(20).to_list(length=None)
    
    if not sessions:
        return {"sessions": [], "avg_wpm": 0, "best_wpm": 0, "accuracy": 0}
    
    avg_wpm = sum(s.get("wpm", 0) for s in sessions) / len(sessions)
    best_wpm = max(s.get("wpm", 0) for s in sessions)
    avg_accuracy = sum(s.get("accuracy", 0) for s in sessions) / len(sessions)
    
    return {
        "sessions": sessions,
        "avg_wpm": round(avg_wpm, 1),
        "best_wpm": round(best_wpm, 1),
        "avg_accuracy": round(avg_accuracy, 1),
        "total_sessions": len(sessions)
    }

# Study Materials
@app.get("/api/materials")
async def get_study_materials(competency_area: Optional[str] = None, material_type: Optional[str] = None):
    filter_query = {}
    if competency_area:
        filter_query["competency_area"] = competency_area
    if material_type:
        filter_query["material_type"] = material_type
    
    materials = await study_materials_collection.find(filter_query, {"_id": 0}).to_list(length=None)
    return materials

# AI Tutor Integration
@app.post("/api/ai-tutor/chat")
async def chat_with_ai_tutor(request: AITutorRequest):
    try:
        # Create session ID for the chat
        session_id = str(uuid.uuid4())
        
        # System message for CPA CFE tutor
        system_message = """You are an expert CPA CFE (Common Final Examination) tutor and mentor. Your role is to:

1. Provide detailed explanations of accounting concepts aligned with CPA Canada Competency Map
2. Guide students through case study analysis using CFE methodology
3. Offer constructive feedback on practice responses
4. Help with exam strategy and time management
5. Reference specific sections of CPA standards when relevant

Key competency areas you help with:
- Technical: Financial Reporting, Strategy & Governance, Management Accounting, Audit & Assurance, Finance, Taxation
- Enabling: Ethics, Leadership, Communication, Collaboration, Problem-solving

Always structure your responses clearly, provide practical examples, and encourage active learning. Use a supportive but professional tone."""

        # Add context from competency area if provided
        if request.competency_area:
            system_message += f"\n\nCurrent focus area: {request.competency_area.replace('_', ' ').title()}"
        
        if request.context:
            system_message += f"\n\nAdditional context: {json.dumps(request.context)}"

        # Initialize AI chat
        chat = LlmChat(
            api_key=EMERGENT_LLM_KEY,
            session_id=session_id,
            system_message=system_message
        ).with_model("openai", "gpt-4o")
        
        # Create user message
        user_message = UserMessage(text=request.message)
        
        # Get AI response
        ai_response = await chat.send_message(user_message)
        
        # Save chat history
        user_chat = ChatMessage(
            user_id=request.user_id,
            session_id=session_id,
            message_type="user",
            content=request.message,
            context=request.context
        )
        
        ai_chat = ChatMessage(
            user_id=request.user_id,
            session_id=session_id,
            message_type="ai_tutor",
            content=ai_response,
            context=request.context
        )
        
        await chat_history_collection.insert_many([user_chat.dict(), ai_chat.dict()])
        
        return {
            "session_id": session_id,
            "response": ai_response,
            "timestamp": datetime.utcnow()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI Tutor error: {str(e)}")

@app.get("/api/ai-tutor/history/{user_id}")
async def get_chat_history(user_id: str, session_id: Optional[str] = None):
    filter_query = {"user_id": user_id}
    if session_id:
        filter_query["session_id"] = session_id
    
    history = await chat_history_collection.find(filter_query, {"_id": 0}).sort("timestamp", 1).to_list(length=None)
    return history

# Study Sessions
@app.post("/api/sessions", response_model=StudySession)
async def create_study_session(session: StudySession):
    session_dict = session.dict()
    await db.study_sessions.insert_one(session_dict)
    return session

@app.put("/api/sessions/{session_id}")
async def update_study_session(session_id: str, updates: dict):
    await db.study_sessions.update_one(
        {"session_id": session_id},
        {"$set": {**updates, "last_updated": datetime.utcnow()}}
    )
    return {"status": "success"}

# Dashboard Analytics
@app.get("/api/users/{user_id}/analytics")
async def get_user_analytics(user_id: str):
    # Get progress across all competencies
    progress = await progress_collection.find({"user_id": user_id}, {"_id": 0}).to_list(length=None)
    
    # Get recent study sessions
    recent_sessions = await db.study_sessions.find(
        {"user_id": user_id},
        {"_id": 0}
    ).sort("created_at", -1).limit(10).to_list(length=None)
    
    # Calculate overall stats
    total_sessions = await db.study_sessions.count_documents({"user_id": user_id})
    avg_score = 0
    if total_sessions > 0:
        pipeline = [
            {"$match": {"user_id": user_id, "score": {"$ne": None}}},
            {"$group": {"_id": None, "avg_score": {"$avg": "$score"}}}
        ]
        result = await db.study_sessions.aggregate(pipeline).to_list(length=None)
        if result:
            avg_score = round(result[0]["avg_score"], 2)
    
    # Calculate strengths and weaknesses
    strengths = []
    weaknesses = []
    for p in progress:
        if p["progress_percentage"] >= 80:
            strengths.extend(p.get("strengths", []))
        elif p["progress_percentage"] < 50:
            weaknesses.extend(p.get("weaknesses", []))
    
    return {
        "progress_summary": progress,
        "recent_sessions": recent_sessions,
        "total_sessions": total_sessions,
        "average_score": avg_score,
        "strengths": list(set(strengths)),
        "weaknesses": list(set(weaknesses)),
        "exam_readiness": calculate_exam_readiness(progress)
    }

def calculate_retention_score(questions_correct, questions_attempted):
    """Calculate retention score based on spaced repetition principles"""
    if questions_attempted == 0:
        return 0.0
    
    accuracy = questions_correct / questions_attempted
    
    # Apply spaced repetition weighting
    # Higher accuracy gets exponential boost for retention
    if accuracy >= 0.9:
        retention_multiplier = 1.5
    elif accuracy >= 0.8:
        retention_multiplier = 1.2
    elif accuracy >= 0.7:
        retention_multiplier = 1.0
    else:
        retention_multiplier = 0.8
    
    base_score = accuracy * 100
    retention_score = min(100, base_score * retention_multiplier)
    
    return round(retention_score, 2)

def calculate_retention_score(correct: int, attempted: int) -> float:
    """Calculate retention score using spaced repetition principles"""
    if attempted == 0:
        return 0.0
    
    base_score = (correct / attempted) * 100
    
    # Apply retention bonus for consistent performance
    if base_score >= 90:
        retention_bonus = 10
    elif base_score >= 80:
        retention_bonus = 5
    else:
        retention_bonus = 0
    
    return min(100.0, base_score + retention_bonus)

def calculate_exam_readiness(progress_data):
    """Enhanced exam readiness calculation including typing and quiz performance"""
    if not progress_data:
        return {"level": "Beginning", "percentage": 0, "recommendations": ["Start with Core 1 fundamentals", "Complete typing course"]}
    
    avg_progress = sum(p["progress_percentage"] for p in progress_data) / len(progress_data)
    
    if avg_progress >= 85:
        level = "CFE Ready"
        recommendations = ["Take historical CFE cases", "Focus on typing speed (45+ WPM)", "Master time management", "Complete retention quizzes"]
    elif avg_progress >= 70:
        level = "Advanced"
        recommendations = ["Practice historical CFE cases", "Improve case writing speed", "Complete Capstone modules", "Focus on weak competencies"]
    elif avg_progress >= 50:
        level = "Intermediate"
        recommendations = ["Strengthen core competencies", "Practice typing course daily", "Complete retention quizzes", "Use AI tutor regularly"]
    else:
        level = "Beginning"
        recommendations = ["Complete Core 1 & 2", "Master typing fundamentals", "Build knowledge with quizzes", "Use study materials extensively"]
    
    return {
        "level": level,
        "percentage": round(avg_progress, 1),
        "recommendations": recommendations
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)