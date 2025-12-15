"""
Database models for TuniSpeak multi-tier application.
"""
from sqlalchemy import create_engine, Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Enum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime, timedelta
import bcrypt
import enum

Base = declarative_base()


class SubscriptionTier(enum.Enum):
    """Subscription tiers with different capabilities."""
    BRONZE = "bronze"
    SILVER = "silver"
    GOLD = "gold"
    PLATINUM = "platinum"


class User(Base):
    """User model with authentication."""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    subscription = relationship("Subscription", back_populates="user", uselist=False)
    usage_logs = relationship("UsageLog", back_populates="user")
    
    def verify_password(self, password: str) -> bool:
        """Verify password with bcrypt."""
        # Truncate to 72 bytes for bcrypt compatibility
        password_bytes = password.encode('utf-8')[:72]
        return bcrypt.checkpw(password_bytes, self.hashed_password.encode('utf-8'))
    
    @staticmethod
    def hash_password(password: str) -> str:
        """Hash password with bcrypt 72-byte limit."""
        # Truncate to 72 bytes to avoid bcrypt errors
        password_bytes = password.encode('utf-8')[:72]
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password_bytes, salt)
        return hashed.decode('utf-8')


class Subscription(Base):
    """Subscription model with tier and payment info."""
    __tablename__ = "subscriptions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    tier = Column(String, default=SubscriptionTier.BRONZE.value)
    stripe_customer_id = Column(String, unique=True)
    stripe_subscription_id = Column(String, unique=True)
    status = Column(String, default="active")  # active, cancelled, expired
    current_period_start = Column(DateTime)
    current_period_end = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="subscription")
    
    @property
    def is_active(self) -> bool:
        """Check if subscription is active."""
        return (
            self.status == "active" and
            self.current_period_end and
            self.current_period_end > datetime.utcnow()
        )
    
    @property
    def days_remaining(self) -> int:
        """Days remaining in subscription."""
        if self.current_period_end:
            delta = self.current_period_end - datetime.utcnow()
            return max(0, delta.days)
        return 0


class UsageLog(Base):
    """Usage log for tracking queries per user."""
    __tablename__ = "usage_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    query = Column(String)
    tier_used = Column(String)
    response_time = Column(Float)
    tokens_used = Column(Integer, default=0)
    cost = Column(Float, default=0.0)
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="usage_logs")


class TierPricing(Base):
    """Pricing model for subscription tiers."""
    __tablename__ = "tier_pricing"
    
    id = Column(Integer, primary_key=True, index=True)
    tier = Column(String, unique=True, nullable=False)
    name = Column(String, nullable=False)
    description = Column(String)
    price_monthly = Column(Float, nullable=False)
    price_yearly = Column(Float)
    queries_per_month = Column(Integer)  # -1 for unlimited
    features = Column(String)  # JSON string
    stripe_price_id_monthly = Column(String)
    stripe_price_id_yearly = Column(String)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    @property
    def features_list(self) -> list:
        """Parse features JSON."""
        import json
        return json.loads(self.features) if self.features else []


# Tier configurations
TIER_CONFIGS = {
    "bronze": {
        "name": "Bronze",
        "description": "TF-IDF + QA extractif - Première version end-to-end",
        "price_monthly": 9.99,
        "price_yearly": 99.99,
        "queries_per_month": 1000,
        "features": [
            "Recherche TF-IDF",
            "QA extractif simple",
            "Support multilingue basique",
            "1000 requêtes/mois",
            "Support email"
        ],
        "config": {
            "retrieval_method": "tfidf",
            "qa_method": "extractive",
            "max_tokens": 200,
            "enable_reranking": False,
            "enable_guardrails": False
        }
    },
    "silver": {
        "name": "Silver",
        "description": "Dense retrieval + re-ranking + garde-fous",
        "price_monthly": 29.99,
        "price_yearly": 299.99,
        "queries_per_month": 5000,
        "features": [
            "Recherche sémantique dense",
            "Re-ranking avec cross-encoder",
            "Prompting contrôlé",
            "Garde-fous intelligents",
            "5000 requêtes/mois",
            "Support prioritaire"
        ],
        "config": {
            "retrieval_method": "dense",
            "qa_method": "generative",
            "qa_model": "gpt-3.5-turbo",
            "max_tokens": 500,
            "enable_reranking": True,
            "enable_guardrails": True,
            "temperature": 0.3
        }
    },
    "gold": {
        "name": "Gold",
        "description": "Fine-tuning multilingue + domain adaptation",
        "price_monthly": 79.99,
        "price_yearly": 799.99,
        "queries_per_month": 20000,
        "features": [
            "Encodeur fine-tuné multilingue",
            "Domain adaptation ESPRIT",
            "GPT-4 pour génération",
            "Analytics avancées",
            "20000 requêtes/mois",
            "Support 24/7"
        ],
        "config": {
            "retrieval_method": "dense_finetuned",
            "qa_method": "generative",
            "qa_model": "gpt-4",
            "max_tokens": 800,
            "enable_reranking": True,
            "enable_guardrails": True,
            "enable_analytics": True,
            "temperature": 0.2
        }
    },
    "platinum": {
        "name": "Platinum",
        "description": "RAG + knowledge distillation + calibration",
        "price_monthly": 199.99,
        "price_yearly": 1999.99,
        "queries_per_month": -1,  # Unlimited
        "features": [
            "Knowledge distillation",
            "Calibration et incertitude",
            "Abstention intelligente",
            "Modèle optimisé dédié",
            "Requêtes illimitées",
            "Support dédié + SLA"
        ],
        "config": {
            "retrieval_method": "rag_distilled",
            "qa_method": "generative_calibrated",
            "qa_model": "gpt-4o",
            "max_tokens": 1000,
            "enable_reranking": True,
            "enable_guardrails": True,
            "enable_analytics": True,
            "enable_uncertainty": True,
            "enable_abstention": True,
            "temperature": 0.1
        }
    }
}


# Database initialization
def init_db(database_url: str = "sqlite:///./tunispeak.db"):
    """Initialize database with tables and default pricing."""
    engine = create_engine(database_url, connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    
    # Create session
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = SessionLocal()
    
    # Add default tier pricing if not exists
    try:
        for tier_key, tier_data in TIER_CONFIGS.items():
            existing = session.query(TierPricing).filter_by(tier=tier_key).first()
            if not existing:
                import json
                pricing = TierPricing(
                    tier=tier_key,
                    name=tier_data["name"],
                    description=tier_data["description"],
                    price_monthly=tier_data["price_monthly"],
                    price_yearly=tier_data["price_yearly"],
                    queries_per_month=tier_data["queries_per_month"],
                    features=json.dumps(tier_data["features"])
                )
                session.add(pricing)
        session.commit()
    except Exception as e:
        session.rollback()
        print(f"Error initializing pricing: {e}")
    finally:
        session.close()
    
    return engine


def get_session(database_url: str = "sqlite:///./tunispeak.db"):
    """Get database session."""
    engine = create_engine(database_url, connect_args={"check_same_thread": False})
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return SessionLocal()


# Create engine and session maker globally
DATABASE_URL = "sqlite:///./tunispeak.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    """Dependency for FastAPI to get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
