import re
from typing import List, Dict, Set
import pandas as pd


class PIIDetector:
    """Detects PII/PCI fields in payment datasets"""
    
    # Regex patterns for sensitive data
    PATTERNS = {
        "card_number": r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b',
        "account_number": r'\b\d{10,18}\b',
        "upi_id": r'\b[a-zA-Z0-9._-]+@[a-zA-Z0-9]+\b',
        "email": r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
        "phone": r'\b(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b',
        "pan": r'\b[A-Z]{5}\d{4}[A-Z]{1}\b',
    }
    
    # Field name patterns
    FIELD_PATTERNS = {
        "txn_id": ["txn_id", "transaction_id", "trans_id", "payment_id"],
        "user_id": ["user_id", "customer_id", "uid", "cust_id"],
        "account": ["account", "acc_no", "account_no", "account_number"],
        "upi": ["upi", "upi_id", "vpa"],
        "card": ["card", "card_number", "pan", "card_no"],
        "email": ["email", "email_address", "e_mail"],
        "phone": ["phone", "mobile", "phone_number", "contact"],
        "name": ["name", "customer_name", "user_name", "fullname"],
    }
    
    def __init__(self):
        self.detected_fields: Dict[str, List[str]] = {
            "pii": [],
            "pci": [],
            "identifiers": []
        }
    
    def detect_sensitive_fields(self, df: pd.DataFrame) -> Dict[str, List[str]]:
        """
        Detect PII/PCI fields in DataFrame
        
        Returns:
            Dict with 'pii', 'pci', and 'identifiers' field lists
        """
        self.detected_fields = {
            "pii": [],
            "pci": [],
            "identifiers": []
        }
        
        for column in df.columns:
            column_lower = column.lower().strip()
            
            # Check field name patterns
            if self._is_identifier_field(column_lower):
                self.detected_fields["identifiers"].append(column)
            
            if self._is_pci_field(column_lower):
                self.detected_fields["pci"].append(column)
                continue
            
            if self._is_pii_field(column_lower):
                self.detected_fields["pii"].append(column)
                continue
            
            # Check data content (sample first 100 rows)
            sample = df[column].dropna().head(100).astype(str)
            if self._contains_pci_data(sample):
                self.detected_fields["pci"].append(column)
            elif self._contains_pii_data(sample):
                self.detected_fields["pii"].append(column)
        
        return self.detected_fields
    
    def _is_identifier_field(self, field_name: str) -> bool:
        """Check if field is an identifier (txn_id, user_id)"""
        for patterns in [self.FIELD_PATTERNS["txn_id"], self.FIELD_PATTERNS["user_id"]]:
            if any(pattern in field_name for pattern in patterns):
                return True
        return False
    
    def _is_pci_field(self, field_name: str) -> bool:
        """Check if field name indicates PCI data"""
        pci_keywords = ["card", "cvv", "pin", "account_no", "account no"]
        return any(keyword in field_name for keyword in pci_keywords)
    
    def _is_pii_field(self, field_name: str) -> bool:
        """Check if field name indicates PII"""
        pii_keywords = ["email", "phone", "mobile", "name", "address", "upi"]
        return any(keyword in field_name for keyword in pii_keywords)
    
    def _contains_pci_data(self, series: pd.Series) -> bool:
        """Check if series contains PCI data (card numbers, account numbers)"""
        sample_text = " ".join(series.astype(str).head(20).tolist())
        
        # Check for card numbers
        if re.search(self.PATTERNS["card_number"], sample_text):
            return True
        
        # Check for account numbers (10-18 digits)
        if re.search(self.PATTERNS["account_number"], sample_text):
            return True
        
        return False
    
    def _contains_pii_data(self, series: pd.Series) -> bool:
        """Check if series contains PII (emails, phones, UPI IDs)"""
        sample_text = " ".join(series.astype(str).head(20).tolist())
        
        # Check for UPI IDs
        if re.search(self.PATTERNS["upi_id"], sample_text):
            return True
        
        # Check for emails
        if re.search(self.PATTERNS["email"], sample_text):
            return True
        
        # Check for phone numbers
        if re.search(self.PATTERNS["phone"], sample_text):
            return True
        
        return False
    
    def get_all_sensitive_fields(self) -> Set[str]:
        """Get all detected sensitive fields"""
        all_fields = set()
        for field_list in self.detected_fields.values():
            all_fields.update(field_list)
        return all_fields
