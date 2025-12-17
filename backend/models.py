from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum
from sqlalchemy import Column, Integer, String, Float, DateTime, Text, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

Base = declarative_base()

# Enums
class ContentType(str, Enum):
    URL = "url"
    UPI_PAYMENT = "upi_payment"
    PRODUCT_CODE = "product_code"
    VCARD = "vcard"
    WIFI = "wifi"
    EMAIL = "email"
    PHONE = "phone"
    SMS = "sms"
    PLAIN_TEXT = "plain_text"
    UNKNOWN = "unknown"

class RiskLevel(str, Enum):
    SAFE = "safe"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

# Request Models
class AnalyzeRequest(BaseModel):
    content: str = Field(..., description="Decoded barcode/QR content to analyze")
    metadata: Optional[Dict[str, Any]] = Field(default=None, description="Additional metadata")

class ScanImageRequest(BaseModel):
    image_data: str = Field(..., description="Base64 encoded image data")

# Response Models
class AnomalyDetail(BaseModel):
    type: str
    description: str
    severity: str

class AnalysisResult(BaseModel):
    content_type: ContentType
    category: str
    risk_score: float = Field(..., ge=0.0, le=1.0)
    risk_level: RiskLevel
    anomalies: List[AnomalyDetail]
    recommendation: str
    details: Dict[str, Any]
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class ScanResult(BaseModel):
    decoded_content: str
    barcode_type: str
    analysis: AnalysisResult

class HistoryItem(BaseModel):
    id: int
    content: str
    content_type: str
    risk_score: float
    risk_level: str
    timestamp: datetime
    recommendation: str

class StatsResponse(BaseModel):
    total_scans: int
    risk_distribution: Dict[str, int]
    content_type_distribution: Dict[str, int]
    average_risk_score: float

# Database Models
class ScanHistory(Base):
    __tablename__ = "scan_history"
    
    id = Column(Integer, primary_key=True, index=True)
    content = Column(Text, nullable=False)
    content_type = Column(String(50), nullable=False)
    category = Column(String(100))
    risk_score = Column(Float, nullable=False)
    risk_level = Column(String(20), nullable=False)
    anomalies = Column(Text)  # JSON string
    recommendation = Column(Text)
    details = Column(Text)  # JSON string
    timestamp = Column(DateTime, default=datetime.utcnow)
    barcode_type = Column(String(50))
