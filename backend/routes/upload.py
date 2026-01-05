from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
from database.database import get_db
from database.models import Dataset, DimensionScore, CompositeScore, TokenizationMap
from ingestion.secure_ingestion import SecureIngestion
from ingestion.pii_detection import PIIDetector
from ingestion.masking_tokenization import MaskingTokenizer
from ingestion.metadata_extractor import MetadataExtractor
from scoring.dimension_identifier import DimensionIdentifier
from scoring.deterministic_engine import DeterministicScoringEngine
from scoring.composite_calculator import CompositeCalculator
from genai.explanation_engine import ExplanationEngine
from genai.recommendations import RecommendationsGenerator
from governance.audit_logger import AuditLogger
from config import settings
from pathlib import Path
import json

router = APIRouter()


@router.post("/upload")
async def upload_dataset(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Upload and process payment dataset
    Executes complete 12-step pipeline
    """
    auditor = AuditLogger(db)
    
    try:
        # Step 1-2: Secure Ingestion
        ingestion = SecureIngestion()
        temp_path = await ingestion.validate_and_save(file)
        df = ingestion.load_dataframe(temp_path)
        
        # Step 3: PII/PCI Detection
        pii_detector = PIIDetector()
        sensitive_fields = pii_detector.detect_sensitive_fields(df)
        
        # Step 4: Masking & Tokenization
        masker = MaskingTokenizer()
        masked_df, tokenization_map = masker.mask_and_tokenize(
            df,
            pii_fields=sensitive_fields["pii"],
            pci_fields=sensitive_fields["pci"],
            identifier_fields=sensitive_fields["identifiers"]
        )
        
        # Step 5: Metadata Extraction
        metadata_extractor = MetadataExtractor()
        metadata = metadata_extractor.extract_metadata(df)
        
        # CRITICAL: Discard raw DataFrame immediately
        del df
        del masked_df
        
        # Create dataset record (metadata only)
        dataset = Dataset(
            name=file.filename,
            row_count=metadata["row_count"],
            column_count=metadata["column_count"],
            file_size_bytes=temp_path.stat().st_size,
            column_metadata=metadata["column_metadata"],
            date_range=metadata["date_range"],
            amount_distribution=metadata["amount_distribution"],
            status_distribution=metadata["status_distribution"],
            merchant_distribution=metadata["merchant_distribution"]
        )
        db.add(dataset)
        db.commit()
        db.refresh(dataset)
        
        # Save tokenization mappings
        for token_data in tokenization_map:
            token_map = TokenizationMap(
                dataset_id=dataset.id,
                **token_data
            )
            db.add(token_map)
        db.commit()
        
        # Audit logging
        auditor.log_upload(
            dataset.id,
            file.filename,
            metadata["row_count"],
            len(sensitive_fields["pii"]) > 0,
            len(sensitive_fields["pci"]) > 0
        )
        
        auditor.log_masking(
            dataset.id,
            len(sensitive_fields["pii"]) + len(sensitive_fields["pci"]),
            len(sensitive_fields["identifiers"])
        )
        
        auditor.log_metadata_extraction(
            dataset.id,
            metadata["column_count"]
        )
        
        # Step 6-8: Scoring
        dimension_id = DimensionIdentifier(metadata)
        dimension_mappings = dimension_id.identify_dimensions()
        
        scoring_engine = DeterministicScoringEngine(metadata, dimension_mappings)
        scores, issues = scoring_engine.calculate_all_scores()
        
        # Save dimension scores
        dimension_score = DimensionScore(
            dataset_id=dataset.id,
            coverage_readiness=scores["coverage_readiness"],
            rule_compliance=scores["rule_compliance"],
            financial_correctness=scores["financial_correctness"],
            system_alignment=scores["system_alignment"],
            processing_freshness=scores["processing_freshness"],
            duplicate_control=scores["duplicate_control"],
            relationship_integrity=scores["relationship_integrity"],
            coverage_issues=issues["coverage_issues"],
            rule_issues=issues["rule_issues"],
            financial_issues=issues["financial_issues"],
            system_issues=issues["system_issues"],
            freshness_issues=issues["freshness_issues"],
            duplicate_issues=issues["duplicate_issues"],
            integrity_issues=issues["integrity_issues"],
            scoring_weights=settings.scoring_weights_dict
        )
        db.add(dimension_score)
        db.commit()
        
        # Calculate composite score
        calculator = CompositeCalculator(scores, settings.scoring_weights_dict)
        composite_dqs, composite_details = calculator.calculate_composite()
        
        # Save composite score
        composite_score = CompositeScore(
            dataset_id=dataset.id,
            **composite_details
        )
        db.add(composite_score)
        db.commit()
        
        auditor.log_scoring(dataset.id, composite_dqs, len(scores))
        
        # Step 10-11: GenAI Explanations & Recommendations
        try:
            explanation_engine = ExplanationEngine()
            explanations = explanation_engine.generate_explanation(
                metadata, scores, composite_dqs, issues
            )
            
            rec_generator = RecommendationsGenerator()
            recommendations = rec_generator.generate_recommendations(
                scores, issues, composite_dqs
            )
            
            auditor.log_genai_explanation(dataset.id, True)
        except Exception as e:
            print(f"GenAI generation failed: {e}")
            explanations = {"overall": f"Explanations unavailable: {str(e)}", "dimensions": {}}
            recommendations = []
        
        # Cleanup temp file
        ingestion.cleanup_temp_file(temp_path)
        
        # Return result
        return {
            "dataset_id": dataset.id,
            "name": dataset.name,
            "row_count": dataset.row_count,
            "composite_dqs": composite_dqs,
            "dimension_scores": scores,
            "issues": issues,
            "composite_details": composite_details,  # Return full details for UI
            "explanations": explanations,
            "recommendations": recommendations,
            "compliance": auditor.verify_compliance(dataset.id)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        # Cleanup on error
        if 'temp_path' in locals():
            ingestion.cleanup_temp_file(temp_path)
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")
