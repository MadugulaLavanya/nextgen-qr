from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import json
from datetime import datetime, timedelta

from models import (
    AnalyzeRequest, ScanImageRequest, AnalysisResult, ScanResult,
    HistoryItem, StatsResponse, ScanHistory
)
from database import get_db
from analyzer import analyzer
from decoder import decoder

router = APIRouter(prefix="/api", tags=["analysis"])

@router.post("/analyze", response_model=AnalysisResult)
async def analyze_content(request: AnalyzeRequest, db: Session = Depends(get_db)):
    """
    Analyze decoded QR/barcode content
    
    Performs AI-powered analysis including:
    - Content type classification
    - Anomaly detection
    - Risk assessment
    - Recommendation generation
    """
    try:
        # Perform analysis
        result = analyzer.analyze(request.content, request.metadata)
        
        # Save to database
        scan_record = ScanHistory(
            content=request.content,
            content_type=result.content_type.value,
            category=result.category,
            risk_score=result.risk_score,
            risk_level=result.risk_level.value,
            anomalies=json.dumps([a.dict() for a in result.anomalies]),
            recommendation=result.recommendation,
            details=json.dumps(result.details),
            timestamp=datetime.utcnow()
        )
        db.add(scan_record)
        db.commit()
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

@router.post("/scan", response_model=ScanResult)
async def scan_image(request: AnalyzeRequest, db: Session = Depends(get_db)):
    """
    Analyze QR/barcode content (decoded by frontend)
    
    The frontend decodes the QR code using jsQR library and sends the decoded content.
    This endpoint performs the AI analysis on that content.
    """
    try:
        # Content is already decoded by frontend
        content = request.content
        barcode_type = request.metadata.get('barcode_type', 'QR_CODE') if request.metadata else 'QR_CODE'
        
        if not content:
            raise HTTPException(status_code=400, detail="No content provided")
        
        # Analyze content
        analysis = analyzer.analyze(content)
        
        # Save to database
        scan_record = ScanHistory(
            content=content,
            content_type=analysis.content_type.value,
            category=analysis.category,
            risk_score=analysis.risk_score,
            risk_level=analysis.risk_level.value,
            anomalies=json.dumps([a.dict() for a in analysis.anomalies]),
            recommendation=analysis.recommendation,
            details=json.dumps(analysis.details),
            barcode_type=barcode_type,
            timestamp=datetime.utcnow()
        )
        db.add(scan_record)
        db.commit()
        
        return ScanResult(
            decoded_content=content,
            barcode_type=barcode_type,
            analysis=analysis
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Scan failed: {str(e)}")

@router.get("/history", response_model=List[HistoryItem])
async def get_history(
    limit: int = 50,
    risk_level: str = None,
    db: Session = Depends(get_db)
):
    """
    Retrieve scan history
    
    Optional filters:
    - limit: Maximum number of records (default: 50)
    - risk_level: Filter by risk level (safe, low, medium, high, critical)
    """
    try:
        query = db.query(ScanHistory).order_by(ScanHistory.timestamp.desc())
        
        if risk_level:
            query = query.filter(ScanHistory.risk_level == risk_level)
        
        records = query.limit(limit).all()
        
        return [
            HistoryItem(
                id=r.id,
                content=r.content,
                content_type=r.content_type,
                risk_score=r.risk_score,
                risk_level=r.risk_level,
                timestamp=r.timestamp,
                recommendation=r.recommendation
            )
            for r in records
        ]
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch history: {str(e)}")

@router.get("/stats", response_model=StatsResponse)
async def get_stats(days: int = 30, db: Session = Depends(get_db)):
    """
    Get analytics and statistics
    
    Parameters:
    - days: Number of days to include in stats (default: 30)
    """
    try:
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        records = db.query(ScanHistory).filter(
            ScanHistory.timestamp >= cutoff_date
        ).all()
        
        total_scans = len(records)
        
        # Risk distribution
        risk_dist = {}
        for r in records:
            risk_dist[r.risk_level] = risk_dist.get(r.risk_level, 0) + 1
        
        # Content type distribution
        content_dist = {}
        for r in records:
            content_dist[r.content_type] = content_dist.get(r.content_type, 0) + 1
        
        # Average risk score
        avg_risk = sum(r.risk_score for r in records) / total_scans if total_scans > 0 else 0.0
        
        return StatsResponse(
            total_scans=total_scans,
            risk_distribution=risk_dist,
            content_type_distribution=content_dist,
            average_risk_score=round(avg_risk, 3)
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch stats: {str(e)}")

@router.delete("/history/{scan_id}")
async def delete_scan(scan_id: int, db: Session = Depends(get_db)):
    """Delete a scan from history"""
    try:
        record = db.query(ScanHistory).filter(ScanHistory.id == scan_id).first()
        if not record:
            raise HTTPException(status_code=404, detail="Scan not found")
        
        db.delete(record)
        db.commit()
        
        return {"message": "Scan deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete scan: {str(e)}")
