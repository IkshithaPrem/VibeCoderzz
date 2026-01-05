import hashlib
import pandas as pd
from typing import Dict, List, Tuple
from datetime import datetime


class MaskingTokenizer:
    """Masks PII/PCI data and tokenizes identifiers"""
    
    def __init__(self):
        self.tokenization_map: List[Dict] = []
    
    def mask_and_tokenize(
        self, 
        df: pd.DataFrame, 
        pii_fields: List[str],
        pci_fields: List[str],
        identifier_fields: List[str]
    ) -> Tuple[pd.DataFrame, List[Dict]]:
        """
        Mask PII/PCI fields and tokenize identifiers
        
        Args:
            df: Original DataFrame
            pii_fields: List of PII field names
            pci_fields: List of PCI field names
            identifier_fields: List of identifier field names (txn_id, user_id)
        
        Returns:
            Tuple of (masked_df, tokenization_map)
            Note: Original df is NOT modified
        """
        # Create a copy for masking (original will be discarded)
        masked_df = df.copy()
        self.tokenization_map = []
        
        # Tokenize identifiers (txn_id, user_id)
        for field in identifier_fields:
            if field in masked_df.columns:
                masked_df[field], field_tokens = self._tokenize_field(
                    masked_df[field], field
                )
                self.tokenization_map.extend(field_tokens)
        
        # Mask PCI fields (complete masking)
        for field in pci_fields:
            if field in masked_df.columns:
                masked_df[field] = self._mask_completely(masked_df[field])
        
        # Mask PII fields (partial masking for traceability)
        for field in pii_fields:
            if field in masked_df.columns:
                masked_df[field] = self._mask_partially(masked_df[field])
        
        return masked_df, self.tokenization_map
    
    def _tokenize_field(
        self, 
        series: pd.Series, 
        field_name: str
    ) -> Tuple[pd.Series, List[Dict]]:
        """
        Tokenize field values using SHA-256 hashing
        
        Returns:
            Tuple of (tokenized_series, token_mappings)
        """
        tokens = []
        tokenized_values = []
        
        for value in series:
            if pd.isna(value):
                tokenized_values.append(None)
                continue
            
            # Generate SHA-256 token
            token = hashlib.sha256(str(value).encode()).hexdigest()[:16]
            tokenized_values.append(token)
            
            # Store mapping (with hint - last 4 chars for reference only)
            hint = str(value)[-4:] if len(str(value)) >= 4 else "***"
            tokens.append({
                "field_name": field_name,
                "token": token,
                "original_value_hint": hint
            })
        
        return pd.Series(tokenized_values, index=series.index), tokens
    
    def _mask_completely(self, series: pd.Series) -> pd.Series:
        """Completely mask PCI data (e.g., card numbers, account numbers)"""
        def mask_value(val):
            if pd.isna(val):
                return None
            val_str = str(val)
            # Keep only last 4 characters for reference
            if len(val_str) > 4:
                return "*" * (len(val_str) - 4) + val_str[-4:]
            return "*" * len(val_str)
        
        return series.apply(mask_value)
    
    def _mask_partially(self, series: pd.Series) -> pd.Series:
        """Partially mask PII data (e.g., UPI IDs, emails)"""
        def mask_value(val):
            if pd.isna(val):
                return None
            val_str = str(val)
            
            # For UPI IDs (user123@okhdfc)
            if "@" in val_str:
                parts = val_str.split("@")
                if len(parts[0]) > 4:
                    masked_user = parts[0][:2] + "*" * (len(parts[0]) - 4) + parts[0][-2:]
                else:
                    masked_user = "*" * len(parts[0])
                return f"{masked_user}@{parts[1]}"
            
            # Generic partial masking
            if len(val_str) > 6:
                return val_str[:2] + "*" * (len(val_str) - 4) + val_str[-2:]
            return "*" * len(val_str)
        
        return series.apply(mask_value)
    
    def get_tokenization_map(self) -> List[Dict]:
        """Get the tokenization mapping for database storage"""
        return self.tokenization_map
