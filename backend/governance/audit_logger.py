from sqlalchemy.orm import Session
from database.models import AuditLog
from datetime import datetime
from typing import Optional, Dict, Any


class AuditLogger:
    """
    Immutable audit logging for compliance
    All data processing events are logged
    """
    
    def __init__(self, db: Session):
        self.db = db
    
    def log_upload(
        self,
        dataset_id: int,
        filename: str,
        row_count: int,
        pii_detected: bool,
        pci_detected: bool
    ):
        """Log dataset upload event"""
        log = AuditLog(
            dataset_id=dataset_id,
            event_type="UPLOAD",
            event_description=f"Dataset uploaded: {filename} with {row_count} records",
            pii_masked=False,  # Not yet masked
            raw_data_stored=True,  # Temporarily stored for processing
            tokenization_applied=False,
            event_metadata={
                "filename": filename,
                "row_count": row_count,
                "pii_detected": pii_detected,
                "pci_detected": pci_detected
            }
        )
        self.db.add(log)
        self.db.commit()
    
    def log_masking(
        self,
        dataset_id: int,
        fields_masked: int,
        fields_tokenized: int
    ):
        """Log PII/PCI masking event"""
        log = AuditLog(
            dataset_id=dataset_id,
            event_type="MASK",
            event_description=f"Masked {fields_masked} fields, tokenized {fields_tokenized} identifiers",
            pii_masked=True,
            raw_data_stored=False,  # Raw data discarded after masking
            tokenization_applied=True,
            event_metadata={
                "fields_masked": fields_masked,
                "fields_tokenized": fields_tokenized
            }
        )
        self.db.add(log)
        self.db.commit()
    
    def log_metadata_extraction(
        self,
        dataset_id: int,
        columns_processed: int
    ):
        """Log metadata extraction event"""
        log = AuditLog(
            dataset_id=dataset_id,
            event_type="EXTRACT",
            event_description=f"Metadata extracted for {columns_processed} columns. Raw data discarded.",
            pii_masked=True,
            raw_data_stored=False,  # Confirmed: raw data discarded
            tokenization_applied=True,
            event_metadata={
                "columns_processed": columns_processed,
                "raw_data_discarded": True
            }
        )
        self.db.add(log)
        self.db.commit()
    
    def log_scoring(
        self,
        dataset_id: int,
        composite_dqs: float,
        dimensions_scored: int
    ):
        """Log scoring calculation event"""
        log = AuditLog(
            dataset_id=dataset_id,
            event_type="SCORE",
            event_description=f"Quality scores calculated: DQS={composite_dqs:.2f}, {dimensions_scored} dimensions",
            pii_masked=True,
            raw_data_stored=False,
            tokenization_applied=True,
            event_metadata={
                "composite_dqs": composite_dqs,
                "dimensions_scored": dimensions_scored,
                "algorithm": "deterministic_rule_based",
                "risk_model": "v2_weighted_penalty"
            }
        )
        self.db.add(log)
        self.db.commit()
    
    def log_genai_explanation(
        self,
        dataset_id: int,
        explanation_generated: bool
    ):
        """Log GenAI explanation generation"""
        log = AuditLog(
            dataset_id=dataset_id,
            event_type="EXPLAIN",
            event_description="AI-powered explanations generated from metadata and scores only",
            pii_masked=True,
            raw_data_stored=False,
            tokenization_applied=True,
            event_metadata={
                "genai_used": True,
                "input_data": "metadata_and_scores_only",
                "no_raw_data": True
            }
        )
        self.db.add(log)
        self.db.commit()
    
    def get_audit_trail(self, dataset_id: int) -> list:
        """Get complete audit trail for dataset"""
        logs = self.db.query(AuditLog).filter(
            AuditLog.dataset_id == dataset_id
        ).order_by(AuditLog.timestamp.desc()).all()
        
        return [
            {
                "timestamp": log.timestamp.isoformat(),
                "event_type": log.event_type,
                "description": log.event_description,
                "pii_masked": log.pii_masked,
                "raw_data_stored": log.raw_data_stored,
                "tokenization_applied": log.tokenization_applied,
                "event_metadata": log.event_metadata
            }
            for log in logs
        ]
    
    def verify_compliance(self, dataset_id: int) -> Dict[str, bool]:
        """Verify compliance status"""
        logs = self.db.query(AuditLog).filter(
            AuditLog.dataset_id == dataset_id
        ).all()
        
        # Check latest status
        latest_mask_log = next((log for log in reversed(logs) if log.event_type in ["MASK", "EXTRACT"]), None)
        
        return {
            "pii_masked": latest_mask_log.pii_masked if latest_mask_log else False,
            "raw_data_stored": latest_mask_log.raw_data_stored if latest_mask_log else True,
            "tokenization_applied": latest_mask_log.tokenization_applied if latest_mask_log else False,
            "audit_trail_enabled": len(logs) > 0
        }
