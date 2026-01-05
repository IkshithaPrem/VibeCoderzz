from typing import Dict, List, Any
import pandas as pd
from datetime import datetime, timedelta


class DimensionIdentifier:
    """
    Identifies which quality dimensions apply to dataset columns
    Maps payment data fields to 7 Visa-style quality dimensions
    """
    
    DIMENSIONS = [
        "coverage_readiness",
        "rule_compliance",
        "financial_correctness",
        "system_alignment",
        "processing_freshness",
        "duplicate_control",
        "relationship_integrity"
    ]
    
    def __init__(self, metadata: Dict[str, Any]):
        """
        Args:
            metadata: Extracted metadata from MetadataExtractor
        """
        self.metadata = metadata
        self.dimension_mappings: Dict[str, List[str]] = {
            dim: [] for dim in self.DIMENSIONS
        }
    
    def identify_dimensions(self) -> Dict[str, List[str]]:
        """
        Map columns to quality dimensions
        
        Returns:
            Dict mapping dimension names to relevant column lists
        """
        column_meta = self.metadata.get("column_metadata", {})
        
        for col_name, col_info in column_meta.items():
            col_lower = col_name.lower()
            
            # Coverage Readiness: All columns (completeness)
            self.dimension_mappings["coverage_readiness"].append(col_name)
            
            # Rule Compliance: Format validation fields
            if any(keyword in col_lower for keyword in ["id", "status", "upi", "email", "phone"]):
                self.dimension_mappings["rule_compliance"].append(col_name)
            
            # Financial Correctness: Amount/value fields
            if any(keyword in col_lower for keyword in ["amount", "value", "price", "total"]):
                self.dimension_mappings["financial_correctness"].append(col_name)
            
            # System Alignment: Status, merchant, category fields
            if any(keyword in col_lower for keyword in ["status", "merchant", "category", "type"]):
                self.dimension_mappings["system_alignment"].append(col_name)
            
            # Processing Freshness: Date/time fields
            if any(keyword in col_lower for keyword in ["date", "time", "timestamp", "created", "updated", "account no"]):
                self.dimension_mappings["processing_freshness"].append(col_name)
            
            # Duplicate Control: Identifier fields
            if any(keyword in col_lower for keyword in ["id", "txn", "transaction", "reference"]):
                self.dimension_mappings["duplicate_control"].append(col_name)
            
            # Relationship Integrity: All relational fields
            if any(keyword in col_lower for keyword in ["id", "user", "customer", "merchant", "account"]):
                self.dimension_mappings["relationship_integrity"].append(col_name)
        
        return self.dimension_mappings
    
    def get_dimension_columns(self, dimension: str) -> List[str]:
        """Get columns relevant to a specific dimension"""
        return self.dimension_mappings.get(dimension, [])
