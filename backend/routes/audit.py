from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from database.database import get_db
from governance.audit_logger import AuditLogger
import json
from datetime import datetime

router = APIRouter()


@router.get("/audit/{dataset_id}")
def get_audit_logs(dataset_id: int, db: Session = Depends(get_db)):
    """Get audit logs for dataset"""
    auditor = AuditLogger(db)
    logs = auditor.get_audit_trail(dataset_id)
    
    return {
        "dataset_id": dataset_id,
        "audit_logs": logs,
        "total_events": len(logs)
    }


@router.get("/audit/compliance/{dataset_id}")
def get_compliance_status(dataset_id: int, db: Session = Depends(get_db)):
    """Get compliance verification status"""
    auditor = AuditLogger(db)
    compliance = auditor.verify_compliance(dataset_id)
    
    return {
        "dataset_id": dataset_id,
        "compliance": compliance
    }


@router.get("/audit/download/{dataset_id}")
def download_audit_summary(dataset_id: int, db: Session = Depends(get_db)):
    """Download audit summary as JSON"""
    auditor = AuditLogger(db)
    logs = auditor.get_audit_trail(dataset_id)
    compliance = auditor.verify_compliance(dataset_id)
    
    summary = {
        "dataset_id": dataset_id,
        "generated_at": datetime.utcnow().isoformat(),
        "compliance_status": compliance,
        "audit_trail": logs
    }
    
    json_content = json.dumps(summary, indent=2)
    
    return Response(
        content=json_content,
        media_type="application/json",
        headers={
            "Content-Disposition": f"attachment; filename=audit_summary_{dataset_id}.json"
        }
    )
