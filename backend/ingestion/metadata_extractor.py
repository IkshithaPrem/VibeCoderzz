import pandas as pd
from typing import Dict, Any
from datetime import datetime
import numpy as np


class MetadataExtractor:
    """
    Extracts anonymized metadata from payment datasets
    CRITICAL: Raw data is immediately discarded after metadata extraction
    """
    
    def extract_metadata(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Extract metadata from DataFrame
        
        IMPORTANT: This method extracts ONLY metadata.
        The original DataFrame must be discarded immediately after this call.
        
        Returns:
            Dict containing anonymized metadata only
        """
        metadata = {
            "row_count": len(df),
            "column_count": len(df.columns),
            "column_metadata": self._extract_column_metadata(df),
            "date_range": self._extract_date_range(df),
            "amount_distribution": self._extract_amount_distribution(df),
            "status_distribution": self._extract_status_distribution(df),
            "merchant_distribution": self._extract_merchant_distribution(df),
        }
        
        return metadata
    
    def _extract_column_metadata(self, df: pd.DataFrame) -> Dict[str, Dict]:
        """Extract metadata for each column"""
        column_meta = {}
        
        for col in df.columns:
            col_data = df[col]
            
            # Infer data type
            dtype_str = str(col_data.dtype)
            
            # Basic statistics
            null_count = int(col_data.isnull().sum())
            null_percentage = round((null_count / len(df)) * 100, 2)
            unique_count = int(col_data.nunique())
            
            column_meta[col] = {
                "data_type": dtype_str,
                "null_count": null_count,
                "null_percentage": null_percentage,
                "unique_count": unique_count,
                "non_null_count": int(col_data.notna().sum()),
            }
            
            # Add value distribution for categorical columns
            if unique_count <= 50:  # Categorical threshold
                value_counts = col_data.value_counts().head(20).to_dict()
                # Convert to JSON-serializable format
                column_meta[col]["value_distribution"] = {
                    str(k): int(v) for k, v in value_counts.items()
                }
        
        return column_meta
    
    def _extract_date_range(self, df: pd.DataFrame) -> Dict[str, str]:
        """Extract date range from timestamp columns"""
        date_cols = []
        
        # Look for date/timestamp columns
        for col in df.columns:
            col_lower = col.lower()
            if any(keyword in col_lower for keyword in ["date", "time", "timestamp", "created", "updated"]):
                date_cols.append(col)
            # Also try to parse the column if it looks like dates
            elif col_lower in ["account no.", "account_no"]:  # Special case for this dataset
                try:
                    # Try parsing as datetime
                    parsed = pd.to_datetime(df[col], errors='coerce')
                    if parsed.notna().sum() > len(df) * 0.5:  # If >50% parseable
                        date_cols.append(col)
                except:
                    pass
        
        if not date_cols:
            return {}
        
        # Extract min/max dates
        all_dates = []
        for col in date_cols:
            try:
                parsed_dates = pd.to_datetime(df[col], errors='coerce').dropna()
                all_dates.extend(parsed_dates.tolist())
            except:
                pass
        
        if all_dates:
            min_date = min(all_dates)
            max_date = max(all_dates)
            return {
                "min_date": min_date.strftime("%Y-%m-%d"),
                "max_date": max_date.strftime("%Y-%m-%d"),
                "span_days": (max_date - min_date).days
            }
        
        return {}
    
    def _extract_amount_distribution(self, df: pd.DataFrame) -> Dict[str, float]:
        """Extract amount/value distribution statistics"""
        amount_cols = []
        
        # Look for amount/value columns
        for col in df.columns:
            col_lower = col.lower()
            if any(keyword in col_lower for keyword in ["amount", "value", "price", "total", "sum"]):
                amount_cols.append(col)
        
        if not amount_cols:
            return {}
        
        # Use first amount column found
        amount_col = amount_cols[0]
        amounts = pd.to_numeric(df[amount_col], errors='coerce').dropna()
        
        if len(amounts) == 0:
            return {}
        
        return {
            "min": float(amounts.min()),
            "max": float(amounts.max()),
            "mean": float(amounts.mean()),
            "median": float(amounts.median()),
            "std": float(amounts.std()),
            "q25": float(amounts.quantile(0.25)),
            "q75": float(amounts.quantile(0.75)),
        }
    
    def _extract_status_distribution(self, df: pd.DataFrame) -> Dict[str, int]:
        """Extract status value distribution"""
        status_cols = []
        
        # Look for status columns
        for col in df.columns:
            col_lower = col.lower()
            if "status" in col_lower:
                status_cols.append(col)
        
        if not status_cols:
            return {}
        
        # Use first status column found
        status_col = status_cols[0]
        status_counts = df[status_col].value_counts().to_dict()
        
        return {str(k): int(v) for k, v in status_counts.items()}
    
    def _extract_merchant_distribution(self, df: pd.DataFrame) -> Dict[str, int]:
        """Extract merchant distribution (top 20)"""
        merchant_cols = []
        
        # Look for merchant columns
        for col in df.columns:
            col_lower = col.lower()
            if any(keyword in col_lower for keyword in ["merchant", "vendor", "seller", "provider"]):
                merchant_cols.append(col)
        
        if not merchant_cols:
            return {}
        
        # Use first merchant column found
        merchant_col = merchant_cols[0]
        merchant_counts = df[merchant_col].value_counts().head(20).to_dict()
        
        return {str(k): int(v) for k, v in merchant_counts.items()}
