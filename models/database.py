from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./google_forms.db")

# Tạo engine với config phù hợp cho cả SQLite và PostgreSQL
if DATABASE_URL.startswith("sqlite"):
    engine = create_engine(
        DATABASE_URL,
        connect_args={"check_same_thread": False}  # Needed for SQLite
    )
else:
    engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Model cho Google Forms
class GoogleFormTool(Base):
    __tablename__ = "google_form_tools"
    
    id = Column(Integer, primary_key=True, index=True)
    form_url = Column(String, unique=True, index=True, nullable=False)
    form_id = Column(String, unique=True, index=True, nullable=False)
    form_title = Column(String, nullable=True)
    form_description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    
    # Metadata bổ sung
    total_questions = Column(Integer, default=0)
    form_metadata = Column(Text, nullable=True)  # JSON string để lưu thêm thông tin

# Tạo tables
def init_db():
    Base.metadata.create_all(bind=engine)

# Dependency để get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
