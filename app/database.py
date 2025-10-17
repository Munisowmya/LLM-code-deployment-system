from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Boolean, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from app.config import settings

Base = declarative_base()


class Task(Base):
    __tablename__ = "tasks"
    
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    email = Column(String, index=True)
    task = Column(String, index=True)
    round_num = Column(Integer)
    nonce = Column(String, unique=True, index=True)
    brief = Column(Text)
    attachments = Column(Text)  # JSON string
    checks = Column(Text)  # JSON string
    evaluation_url = Column(String)
    endpoint = Column(String)
    status_code = Column(Integer)
    secret = Column(String)


class Repository(Base):
    __tablename__ = "repositories"
    
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    email = Column(String, index=True)
    task = Column(String, index=True)
    round_num = Column(Integer)
    nonce = Column(String, index=True)
    repo_url = Column(String)
    commit_sha = Column(String)
    pages_url = Column(String)


class Result(Base):
    __tablename__ = "results"
    
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    email = Column(String, index=True)
    task = Column(String, index=True)
    round_num = Column(Integer)
    repo_url = Column(String)
    commit_sha = Column(String)
    pages_url = Column(String)
    check_name = Column(String, index=True)
    score = Column(Float)
    reason = Column(Text)
    logs = Column(Text)


class StudentSecret(Base):
    __tablename__ = "student_secrets"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    secret = Column(String)
    endpoint = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)


# Database setup
engine = create_engine(settings.database_url)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def create_tables():
    """Create all tables"""
    Base.metadata.create_all(bind=engine)


def get_db():
    """Get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_database():
    """Initialize database with tables"""
    create_tables()
    print("Database initialized successfully")
