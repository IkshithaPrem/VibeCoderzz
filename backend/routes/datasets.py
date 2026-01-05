from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database.database import get_db
from database.models import Dataset, DimensionScore, CompositeScore
from typing import List

router = APIRouter()


@router.get("/datasets")
def list_datasets(db: Session = Depends(get_db)):
    """Get list of all uploaded datasets"""
    datasets = db.query(Dataset).order_by(Dataset.upload_timestamp.desc()).all()
    
    return [
        {
            "id": ds.id,
            "name": ds.name,
            "upload_timestamp": ds.upload_timestamp.isoformat(),
            "row_count": ds.row_count,
            "column_count": ds.column_count
        }
        for ds in datasets
    ]


@router.get("/datasets/{dataset_id}")
def get_dataset(dataset_id: int, db: Session = Depends(get_db)):
    """Get dataset metadata"""
    dataset = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    
    return {
        "id": dataset.id,
        "name": dataset.name,
        "upload_timestamp": dataset.upload_timestamp.isoformat(),
        "row_count": dataset.row_count,
        "column_count": dataset.column_count,
        "column_metadata": dataset.column_metadata,
        "date_range": dataset.date_range,
        "amount_distribution": dataset.amount_distribution,
        "status_distribution": dataset.status_distribution,
        "merchant_distribution": dataset.merchant_distribution
    }


@router.get("/scores/{dataset_id}")
def get_dimension_scores(dataset_id: int, db: Session = Depends(get_db)):
    """Get dimension scores for dataset"""
    scores = db.query(DimensionScore).filter(
        DimensionScore.dataset_id == dataset_id
    ).order_by(DimensionScore.calculated_at.desc()).first()
    
    if not scores:
        raise HTTPException(status_code=404, detail="Scores not found")
    
    return {
        "dataset_id": dataset_id,
        "scores": {
            "coverage_readiness": scores.coverage_readiness,
            "rule_compliance": scores.rule_compliance,
            "financial_correctness": scores.financial_correctness,
            "system_alignment": scores.system_alignment,
            "processing_freshness": scores.processing_freshness,
            "duplicate_control": scores.duplicate_control,
            "relationship_integrity": scores.relationship_integrity
        },
        "issues": {
            "coverage_issues": scores.coverage_issues,
            "rule_issues": scores.rule_issues,
            "financial_issues": scores.financial_issues,
            "system_issues": scores.system_issues,
            "freshness_issues": scores.freshness_issues,
            "duplicate_issues": scores.duplicate_issues,
            "integrity_issues": scores.integrity_issues
        },
        "calculated_at": scores.calculated_at.isoformat()
    }


@router.get("/composite/{dataset_id}")
def get_composite_score(dataset_id: int, db: Session = Depends(get_db)):
    """Get composite DQS score"""
    composite = db.query(CompositeScore).filter(
        CompositeScore.dataset_id == dataset_id
    ).order_by(CompositeScore.calculated_at.desc()).first()
    
    if not composite:
        raise HTTPException(status_code=404, detail="Composite score not found")
    
    return {
        "dataset_id": dataset_id,
        "composite_dqs": composite.composite_dqs,
        "confidence_interval_lower": composite.confidence_interval_lower,
        "confidence_interval_upper": composite.confidence_interval_upper,
        "trend_direction": composite.trend_direction,
        "trend_percentage": composite.trend_percentage,
        "severity_counts": {
            "high": composite.severity_high_count,
            "medium": composite.severity_medium_count,
            "low": composite.severity_low_count
        },
        "calculated_at": composite.calculated_at.isoformat()
    }
