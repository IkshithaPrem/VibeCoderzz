from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database.database import get_db
from database.models import Dataset, DimensionScore, CompositeScore
from genai.explanation_engine import ExplanationEngine
from genai.recommendations import RecommendationsGenerator

router = APIRouter()


@router.get("/explain/{dataset_id}")
def get_explanations(dataset_id: int, db: Session = Depends(get_db)):
    """Get GenAI explanations for dataset quality"""
    # Get dataset metadata
    dataset = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    
    # Get dimension scores
    dim_scores = db.query(DimensionScore).filter(
        DimensionScore.dataset_id == dataset_id
    ).order_by(DimensionScore.calculated_at.desc()).first()
    
    # Get composite score
    composite = db.query(CompositeScore).filter(
        CompositeScore.dataset_id == dataset_id
    ).order_by(CompositeScore.calculated_at.desc()).first()
    
    if not dim_scores or not composite:
        raise HTTPException(status_code=404, detail="Scores not calculated yet")
    
    # Build metadata dict
    metadata = {
        "row_count": dataset.row_count,
        "column_count": dataset.column_count,
        "column_metadata": dataset.column_metadata,
        "date_range": dataset.date_range,
        "amount_distribution": dataset.amount_distribution,
        "status_distribution": dataset.status_distribution,
        "merchant_distribution": dataset.merchant_distribution
    }
    
    # Build scores dict
    scores = {
        "coverage_readiness": dim_scores.coverage_readiness,
        "rule_compliance": dim_scores.rule_compliance,
        "financial_correctness": dim_scores.financial_correctness,
        "system_alignment": dim_scores.system_alignment,
        "processing_freshness": dim_scores.processing_freshness,
        "duplicate_control": dim_scores.duplicate_control,
        "relationship_integrity": dim_scores.relationship_integrity
    }
    
    # Build issues dict
    issues = {
        "coverage_issues": dim_scores.coverage_issues or [],
        "rule_issues": dim_scores.rule_issues or [],
        "financial_issues": dim_scores.financial_issues or [],
        "system_issues": dim_scores.system_issues or [],
        "freshness_issues": dim_scores.freshness_issues or [],
        "duplicate_issues": dim_scores.duplicate_issues or [],
        "integrity_issues": dim_scores.integrity_issues or []
    }
    
    # Generate explanations
    try:
        explanation_engine = ExplanationEngine()
        explanations = explanation_engine.generate_explanation(
            metadata, scores, composite.composite_dqs, issues
        )
        
        return {
            "dataset_id": dataset_id,
            "explanations": explanations
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate explanations: {str(e)}")


@router.get("/recommendations/{dataset_id}")
def get_recommendations(dataset_id: int, db: Session = Depends(get_db)):
    """Get actionable recommendations for improving data quality"""
    # Get dimension scores
    dim_scores = db.query(DimensionScore).filter(
        DimensionScore.dataset_id == dataset_id
    ).order_by(DimensionScore.calculated_at.desc()).first()
    
    # Get composite score
    composite = db.query(CompositeScore).filter(
        CompositeScore.dataset_id == dataset_id
    ).order_by(CompositeScore.calculated_at.desc()).first()
    
    if not dim_scores or not composite:
        raise HTTPException(status_code=404, detail="Scores not calculated yet")
    
    # Build scores dict
    scores = {
        "coverage_readiness": dim_scores.coverage_readiness,
        "rule_compliance": dim_scores.rule_compliance,
        "financial_correctness": dim_scores.financial_correctness,
        "system_alignment": dim_scores.system_alignment,
        "processing_freshness": dim_scores.processing_freshness,
        "duplicate_control": dim_scores.duplicate_control,
        "relationship_integrity": dim_scores.relationship_integrity
    }
    
    # Build issues dict
    issues = {
        "coverage_issues": dim_scores.coverage_issues or [],
        "rule_issues": dim_scores.rule_issues or [],
        "financial_issues": dim_scores.financial_issues or [],
        "system_issues": dim_scores.system_issues or [],
        "freshness_issues": dim_scores.freshness_issues or [],
        "duplicate_issues": dim_scores.duplicate_issues or [],
        "integrity_issues": dim_scores.integrity_issues or []
    }
    
    # Generate recommendations
    try:
        rec_generator = RecommendationsGenerator()
        recommendations = rec_generator.generate_recommendations(
            scores, issues, composite.composite_dqs
        )
        
        return {
            "dataset_id": dataset_id,
            "recommendations": recommendations
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate recommendations: {str(e)}")
