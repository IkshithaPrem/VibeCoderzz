from sqlalchemy import Column, Integer, String, Float, DateTime, JSON, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from database.database import Base


class Dataset(Base):
    """Dataset metadata - NO raw transaction data stored"""
    __tablename__ = "datasets"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    upload_timestamp = Column(DateTime, default=datetime.utcnow)
    row_count = Column(Integer)
    column_count = Column(Integer)
    file_size_bytes = Column(Integer)
    
    # Metadata only (no raw data)
    column_metadata = Column(JSON)  # {column_name: {type, null_count, unique_count, ...}}
    date_range = Column(JSON)  # {min_date, max_date}
    amount_distribution = Column(JSON)  # {min, max, mean, median, std}
    status_distribution = Column(JSON)  # {SUCCESS: count, FAILED: count, ...}
    merchant_distribution = Column(JSON)  # {merchant: count, ...}
    
    # Relationships
    dimension_scores = relationship("DimensionScore", back_populates="dataset", cascade="all, delete-orphan")
    composite_scores = relationship("CompositeScore", back_populates="dataset", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="dataset", cascade="all, delete-orphan")
    tokenization_maps = relationship("TokenizationMap", back_populates="dataset", cascade="all, delete-orphan")


class DimensionScore(Base):
    """Individual dimension scores (deterministic, rule-based)"""
    __tablename__ = "dimension_scores"
    
    id = Column(Integer, primary_key=True, index=True)
    dataset_id = Column(Integer, ForeignKey("datasets.id"), nullable=False)
    
    # 7 Visa-style quality dimensions
    coverage_readiness = Column(Float)  # 0-100
    rule_compliance = Column(Float)  # 0-100
    financial_correctness = Column(Float)  # 0-100
    system_alignment = Column(Float)  # 0-100
    processing_freshness = Column(Float)  # 0-100
    duplicate_control = Column(Float)  # 0-100
    relationship_integrity = Column(Float)  # 0-100
    
    # Issue details per dimension
    coverage_issues = Column(JSON)
    rule_issues = Column(JSON)
    financial_issues = Column(JSON)
    system_issues = Column(JSON)
    freshness_issues = Column(JSON)
    duplicate_issues = Column(JSON)
    integrity_issues = Column(JSON)
    
    calculated_at = Column(DateTime, default=datetime.utcnow)
    scoring_weights = Column(JSON)  # Weights used for this calculation
    
    # Relationship
    dataset = relationship("Dataset", back_populates="dimension_scores")


class CompositeScore(Base):
    """Composite DQS score (weighted average of dimensions)"""
    __tablename__ = "composite_scores"
    
    id = Column(Integer, primary_key=True, index=True)
    dataset_id = Column(Integer, ForeignKey("datasets.id"), nullable=False)
    
    composite_dqs = Column(Float)  # 0-100
    confidence_interval_lower = Column(Float)
    confidence_interval_upper = Column(Float)
    
    trend_direction = Column(String)  # UP, DOWN, STABLE
    trend_percentage = Column(Float)
    
    severity_high_count = Column(Integer)
    severity_medium_count = Column(Integer)
    severity_high_count = Column(Integer)
    severity_medium_count = Column(Integer)
    severity_low_count = Column(Integer)
    
    # Risk Details
    base_dqs = Column(Float)  # Raw weighted score before penalties
    total_penalty = Column(Float)  # Sum of all risk penalties
    regulatory_cap_applied = Column(Float, nullable=True)  # Value of cap if applied, else None
    penalty_breakdown = Column(JSON)  # {dimension: penalty_amount}
    
    calculated_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationship
    dataset = relationship("Dataset", back_populates="composite_scores")


class AuditLog(Base):
    """Immutable audit trail for compliance"""
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    dataset_id = Column(Integer, ForeignKey("datasets.id"), nullable=False)
    
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    event_type = Column(String, nullable=False)  # UPLOAD, SCORE, MASK, TOKENIZE, EXPLAIN
    event_description = Column(Text, nullable=False)
    
    # Compliance confirmations
    pii_masked = Column(Boolean, default=False)
    raw_data_stored = Column(Boolean, default=False)  # Should always be False
    tokenization_applied = Column(Boolean, default=False)
    
    user_action = Column(String)  # User-initiated action
    event_metadata = Column(JSON)  # Additional event metadata
    
    # Relationship
    dataset = relationship("Dataset", back_populates="audit_logs")


class TokenizationMap(Base):
    """Secure mapping for tokenized fields (separate from raw data)"""
    __tablename__ = "tokenization_maps"
    
    id = Column(Integer, primary_key=True, index=True)
    dataset_id = Column(Integer, ForeignKey("datasets.id"), nullable=False)
    
    field_name = Column(String, nullable=False)  # e.g., "txn_id", "user_id"
    token = Column(String, nullable=False, index=True)  # SHA-256 hash
    original_value_hint = Column(String)  # Last 4 digits only for reference
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationship
    dataset = relationship("Dataset", back_populates="tokenization_maps")
