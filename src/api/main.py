"""
FastAPI application for TuniSpeak Q&A system.
"""
from fastapi import FastAPI, HTTPException, UploadFile, File, Depends, Form, Request
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from pathlib import Path
import os

from ..config import settings
from ..retrieval import HybridRetriever
from ..qa import QASystem
from ..language import LanguageDetector, LanguageNormalizer
from ..ingestion import DocumentIngestion

# Import database and auth
try:
    from ..database import get_db, User, Subscription, TierPricing, TIER_CONFIGS
    from ..auth import create_access_token, verify_token, create_user, authenticate_user, get_current_user
    from ..payments.stripe_service import StripeService
    from sqlalchemy.orm import Session
    DB_AVAILABLE = True
except ImportError as e:
    print(f"Database modules not available: {e}")
    DB_AVAILABLE = False
    # Mock dependencies for when DB is not available
    class MockDB:
        def query(self, *args, **kwargs):
            return None
    
    def get_db():
        yield MockDB()
    
    Session = type('Session', (), {})
    User = None
    create_user = None
    authenticate_user = None
    create_access_token = lambda data: "mock_token"

from loguru import logger

# Configure logging
logger.add(
    settings.log_file,
    rotation="500 MB",
    retention="10 days",
    level=settings.log_level
)

# Initialize FastAPI app
app = FastAPI(
    title="TuniSpeak API",
    description="Trilingual Q&A Assistant for Student Services",
    version="0.1.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
static_path = Path(__file__).parent.parent / "ui" / "static"
if static_path.exists():
    app.mount("/static", StaticFiles(directory=str(static_path)), name="static")

# Initialize components
retriever = HybridRetriever(embedding_model=settings.embedding_model)
qa_system = QASystem(
    api_key=settings.openai_api_key if settings.openai_api_key else None,
    model=settings.openai_model
)
language_detector = LanguageDetector()
language_normalizer = LanguageNormalizer(language_detector)

# Initialize Stripe service
stripe_service = None
if DB_AVAILABLE:
    try:
        stripe_service = StripeService()
    except Exception as e:
        logger.warning(f"Stripe service not available: {e}")

# Global state
is_indexed = False


# Pydantic models
class QuestionRequest(BaseModel):
    """Request model for questions."""
    question: str
    language: Optional[str] = None  # Auto-detect if not provided
    top_k: int = 3
    tier: str = "bronze"  # User subscription tier for enhanced responses


class QuestionResponse(BaseModel):
    """Response model for answers."""
    question: str
    answer: str
    sources: List[Dict[str, Any]]
    confidence: float
    language: str
    processing_time_ms: Optional[float] = None


class IndexRequest(BaseModel):
    """Request model for indexing."""
    documents_path: Optional[str] = None


class IndexResponse(BaseModel):
    """Response model for indexing."""
    status: str
    num_documents: int
    num_chunks: int
    message: str


class HealthResponse(BaseModel):
    """Response model for health check."""
    status: str
    version: str
    indexed: bool
    supported_languages: List[str]


# API Endpoints
@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the new professional landing page."""
    landing_page = Path(__file__).parent.parent / "ui" / "landing.html"
    if landing_page.exists():
        return FileResponse(landing_page)
    # Fallback to old interface if landing page not found
    ui_file = Path(__file__).parent.parent / "ui" / "index.html"
    if ui_file.exists():
        return FileResponse(ui_file)
    return HTMLResponse("<h1>TuniSpeak API</h1><p>UI files not found</p>")


@app.get("/chat", response_class=HTMLResponse)
async def chat_interface():
    """Serve the authenticated chat interface."""
    chat_page = Path(__file__).parent.parent / "ui" / "chat.html"
    if chat_page.exists():
        return FileResponse(chat_page)
    # Fallback to old interface
    ui_path = Path(__file__).parent.parent / "ui" / "index.html"
    if ui_path.exists():
        return FileResponse(ui_path)
    return HTMLResponse(
        content="<h1>TuniSpeak API</h1><p>Visit <a href='/docs'>/docs</a> for API documentation.</p>"
    )


@app.get("/login", response_class=HTMLResponse)
async def login_page():
    """Serve the login page."""
    login_page = Path(__file__).parent.parent / "ui" / "login.html"
    if login_page.exists():
        return FileResponse(login_page)
    return HTMLResponse("<h1>Login page not found</h1>")


@app.get("/register", response_class=HTMLResponse)
async def register_page():
    """Serve the registration page."""
    register_page = Path(__file__).parent.parent / "ui" / "register.html"
    if register_page.exists():
        return FileResponse(register_page)
    return HTMLResponse("<h1>Registration page not found</h1>")


@app.get("/pricing", response_class=HTMLResponse)
async def pricing_page():
    """Serve pricing page - redirects to landing page pricing section."""
    landing_page = Path(__file__).parent.parent / "ui" / "landing.html"
    if landing_page.exists():
        return FileResponse(landing_page)
    return HTMLResponse("<h1>Pricing information on main page</h1>")


@app.get("/choose-plan", response_class=HTMLResponse)
async def choose_plan_page():
    """Serve the plan selection page after login/register."""
    plan_page = Path(__file__).parent.parent / "ui" / "choose-plan.html"
    if plan_page.exists():
        return FileResponse(plan_page)
    return HTMLResponse("<h1>Plan selection page not found</h1>")


@app.get("/success", response_class=HTMLResponse)
async def success_page():
    """Serve the payment success page."""
    success_page = Path(__file__).parent.parent / "ui" / "success.html"
    if success_page.exists():
        return FileResponse(success_page)
    return HTMLResponse("<h1>Success page not found</h1>")


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(
        status="healthy",
        version="0.1.0",
        indexed=is_indexed,
        supported_languages=settings.get_supported_languages()
    )


# Authentication API Routes
class RegisterRequest(BaseModel):
    """Request model for user registration."""
    username: str
    email: str
    full_name: str
    password: str
    tier: str = "bronze"


@app.post("/api/auth/register")
async def register_user(request: RegisterRequest, db = Depends(get_db)):
    """Register a new user with database integration."""
    try:
        logger.info(f"Registration request for user: {request.username}")
        
        # Validate password length (bcrypt has 72 byte limit)
        if len(request.password) > 50:
            raise HTTPException(
                status_code=400,
                detail="Le mot de passe ne peut pas dépasser 50 caractères"
            )
        
        # Check if user already exists
        existing_user = db.query(User).filter(
            (User.username == request.username) | (User.email == request.email)
        ).first()
        
        if existing_user:
            raise HTTPException(
                status_code=400,
                detail="Username or email already registered"
            )
        
        # Create user with subscription
        new_user = create_user(
            db=db,
            username=request.username,
            email=request.email,
            full_name=request.full_name,
            password=request.password,
            tier=request.tier
        )
        
        logger.success(f"User {request.username} registered successfully with {request.tier} tier")
        
        return {
            "status": "success",
            "message": "Account created successfully",
            "username": new_user.username,
            "tier": request.tier
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Registration error: {e}")
        raise HTTPException(status_code=500, detail=f"Registration failed: {str(e)}")


@app.post("/api/auth/login")
async def login_user(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db = Depends(get_db)
):
    """Login a user and return JWT token."""
    try:
        logger.info(f"Login request for user: {form_data.username}")
        
        # Authenticate user
        user = authenticate_user(db, form_data.username, form_data.password)
        
        if not user:
            raise HTTPException(
                status_code=401,
                detail="Incorrect username or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Create access token
        access_token = create_access_token(data={"sub": user.username})
        
        logger.success(f"User {user.username} logged in successfully")
        
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "username": user.username,
            "email": user.email,
            "tier": user.subscription.tier if user.subscription else "bronze"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login error: {e}")
        raise HTTPException(status_code=500, detail=f"Login failed: {str(e)}")


@app.post("/ask", response_model=QuestionResponse)
async def ask_question(request: QuestionRequest):
    """
    Answer a question using the Q&A system.
    
    Args:
        request: Question request with text and optional language
        
    Returns:
        Answer with sources and confidence
    """
    import time
    start_time = time.time()
    
    if not is_indexed:
        raise HTTPException(
            status_code=400,
            detail="System not indexed. Please index documents first using /index endpoint."
        )
    
    try:
        # Normalize query and detect language
        normalized = language_normalizer.normalize_query(request.question)
        detected_language = normalized["language"]
        
        # Use provided language or detected language
        language = request.language or detected_language
        
        logger.info(f"Processing question: {request.question[:50]}... (lang: {language})")
        
        # Retrieve relevant documents
        contexts = retriever.retrieve(
            query=normalized["normalized"],
            top_k=settings.top_k_retrieval,
            rerank_top_k=request.top_k
        )
        
        # Generate answer with tier-specific enhancements
        result = qa_system.generate_answer(
            question=request.question,
            contexts=contexts,
            language=language,
            tier=request.tier
        )
        
        processing_time = (time.time() - start_time) * 1000  # Convert to ms
        
        response = QuestionResponse(
            question=request.question,
            answer=result["answer"],
            sources=result["sources"],
            confidence=result["confidence"],
            language=result["language"],
            processing_time_ms=round(processing_time, 2)
        )
        
        logger.success(f"Answered question in {processing_time:.2f}ms")
        return response
        
    except Exception as e:
        logger.error(f"Error processing question: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/index", response_model=IndexResponse)
async def index_documents(request: IndexRequest):
    """
    Index documents for retrieval.
    
    Args:
        request: Index request with optional documents path
        
    Returns:
        Indexing status
    """
    global is_indexed
    
    try:
        documents_path = request.documents_path or settings.documents_path
        
        if not os.path.exists(documents_path):
            raise HTTPException(
                status_code=400,
                detail=f"Documents path not found: {documents_path}"
            )
        
        logger.info(f"Starting indexing from: {documents_path}")
        
        # Initialize document processor
        doc_processor = DocumentIngestion(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap
        )
        
        # Process documents
        documents = doc_processor.process_directory(documents_path)
        
        if not documents:
            raise HTTPException(
                status_code=400,
                detail=f"No documents found in: {documents_path}"
            )
        
        # Extract all chunks
        all_chunks = []
        for doc in documents:
            all_chunks.extend(doc.chunks)
        
        # Index chunks
        retriever.index_documents(all_chunks)
        
        # Save index
        index_path = settings.index_path
        os.makedirs(index_path, exist_ok=True)
        retriever.save_index(index_path)
        
        is_indexed = True
        
        logger.success(f"Indexed {len(documents)} documents, {len(all_chunks)} chunks")
        
        return IndexResponse(
            status="success",
            num_documents=len(documents),
            num_chunks=len(all_chunks),
            message=f"Successfully indexed {len(documents)} documents"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error indexing documents: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """
    Upload a document for indexing.
    
    Args:
        file: Uploaded file
        
    Returns:
        Upload status
    """
    try:
        # Ensure upload directory exists
        upload_dir = Path(settings.documents_path)
        upload_dir.mkdir(parents=True, exist_ok=True)
        
        # Save file
        file_path = upload_dir / file.filename
        
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        logger.info(f"Uploaded file: {file.filename}")
        
        return {
            "status": "success",
            "filename": file.filename,
            "path": str(file_path),
            "message": f"File {file.filename} uploaded successfully. Run /index to index it."
        }
        
    except Exception as e:
        logger.error(f"Error uploading file: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/documents")
async def list_documents():
    """List all indexed documents."""
    try:
        documents_path = settings.documents_path
        
        if not os.path.exists(documents_path):
            return {"documents": []}
        
        documents = []
        for root, _, files in os.walk(documents_path):
            for file in files:
                file_path = os.path.join(root, file)
                documents.append({
                    "filename": file,
                    "path": file_path,
                    "size": os.path.getsize(file_path)
                })
        
        return {"documents": documents, "count": len(documents)}
        
    except Exception as e:
        logger.error(f"Error listing documents: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# PAYMENT ENDPOINTS
# ============================================================================

class CheckoutRequest(BaseModel):
    """Request model for creating checkout session."""
    tier: str
    billing_period: str = "monthly"  # or "yearly"


@app.post("/api/create-checkout-session")
async def create_checkout_session(
    request: CheckoutRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create Stripe checkout session for subscription."""
    if not DB_AVAILABLE or not stripe_service:
        raise HTTPException(status_code=503, detail="Payment service not available")
    
    # Check if user has @esprit.tn or @esprim.tn email - FREE ACCESS
    if current_user.email.endswith("@esprit.tn") or current_user.email.endswith("@esprim.tn"):
        # Grant free access to all tiers for ESPRIT/ESPRIM students
        subscription = db.query(Subscription).filter_by(user_id=current_user.id).first()
        
        if not subscription:
            from datetime import datetime, timedelta
            subscription = Subscription(
                user_id=current_user.id,
                tier=request.tier,
                status='active',
                current_period_start=datetime.utcnow(),
                current_period_end=datetime.utcnow() + timedelta(days=365),  # 1 year free
                stripe_customer_id=None,
                stripe_subscription_id=None
            )
            db.add(subscription)
        else:
            subscription.tier = request.tier
            subscription.status = 'active'
            from datetime import datetime, timedelta
            subscription.current_period_start = datetime.utcnow()
            subscription.current_period_end = datetime.utcnow() + timedelta(days=365)
        
        db.commit()
        
        return {
            "success": True,
            "free_access": True,
            "message": "Accès gratuit accordé aux étudiants ESPRIT/ESPRIM",
            "tier": request.tier,
            "redirect_url": f"/chat?tier={request.tier}"
        }
    
    # For non-ESPRIT emails, create Stripe checkout
    try:
        session_data = stripe_service.create_checkout_session(
            user=current_user,
            tier=request.tier,
            billing_period=request.billing_period,
            success_url=f"{settings.frontend_url}/success?session_id={{CHECKOUT_SESSION_ID}}",
            cancel_url=f"{settings.frontend_url}/pricing"
        )
        
        if not session_data:
            raise HTTPException(status_code=400, detail="Could not create checkout session")
        
        return {
            "success": True,
            "free_access": False,
            "session_id": session_data["session_id"],
            "checkout_url": session_data["url"]
        }
        
    except Exception as e:
        logger.error(f"Error creating checkout: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/webhook/stripe")
async def stripe_webhook(request: Request):
    """Handle Stripe webhook events."""
    if not DB_AVAILABLE or not stripe_service:
        raise HTTPException(status_code=503, detail="Payment service not available")
    
    try:
        payload = await request.body()
        sig_header = request.headers.get("stripe-signature")
        
        if stripe_service.handle_webhook(payload, sig_header):
            return {"status": "success"}
        else:
            raise HTTPException(status_code=400, detail="Webhook processing failed")
            
    except Exception as e:
        logger.error(f"Webhook error: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/subscription/status")
async def get_subscription_status(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current user's subscription status."""
    if not DB_AVAILABLE:
        raise HTTPException(status_code=503, detail="Database not available")
    
    # Check if ESPRIT student
    is_esprit_student = current_user.email.endswith("@esprit.tn")
    
    subscription = db.query(Subscription).filter_by(user_id=current_user.id).first()
    
    if not subscription:
        return {
            "has_subscription": False,
            "tier": "bronze",
            "is_esprit_student": is_esprit_student,
            "free_access": is_esprit_student
        }
    
    return {
        "has_subscription": True,
        "tier": subscription.tier,
        "status": subscription.status,
        "current_period_end": subscription.current_period_end,
        "is_esprit_student": is_esprit_student,
        "free_access": is_esprit_student
    }


@app.on_event("startup")
async def startup_event():
    """Load index on startup if available."""
    global is_indexed
    
    try:
        index_path = settings.index_path
        
        if os.path.exists(index_path):
            logger.info("Loading existing index...")
            retriever.load_index(index_path)
            is_indexed = True
            logger.success("Index loaded successfully")
        else:
            logger.info("No existing index found. Please index documents.")
            
    except Exception as e:
        logger.warning(f"Could not load index: {e}")
        is_indexed = False


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "src.api.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.api_debug
    )
