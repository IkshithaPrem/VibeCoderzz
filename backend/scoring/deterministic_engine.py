from typing import Dict, List, Any, Tuple
import pandas as pd
from datetime import datetime, timedelta
import math


class DeterministicScoringEngine:
    """
    Pure rule-based scoring engine (NO AI/ML)
    All scores are deterministic and auditable
    """
    
    def __init__(self, metadata: Dict[str, Any], dimension_mappings: Dict[str, List[str]]):
        """
        Args:
            metadata: Dataset metadata
            dimension_mappings: Column mappings from DimensionIdentifier
        """
        self.metadata = metadata
        self.dimension_mappings = dimension_mappings
        self.scores: Dict[str, float] = {}
        self.issues: Dict[str, List[Dict]] = {}
    
    def calculate_all_scores(self) -> Tuple[Dict[str, float], Dict[str, List[Dict]]]:
        """
        Calculate scores for all 7 dimensions
        
        Returns:
            Tuple of (scores_dict, issues_dict)
        """
        self.scores = {}
        self.issues = {}
        
        # Calculate each dimension score
        self.scores["coverage_readiness"], self.issues["coverage_issues"] = \
            self._score_coverage_readiness()
        
        self.scores["rule_compliance"], self.issues["rule_issues"] = \
            self._score_rule_compliance()
        
        self.scores["financial_correctness"], self.issues["financial_issues"] = \
            self._score_financial_correctness()
        
        self.scores["system_alignment"], self.issues["system_issues"] = \
            self._score_system_alignment()
        
        self.scores["processing_freshness"], self.issues["freshness_issues"] = \
            self._score_processing_freshness()
        
        self.scores["duplicate_control"], self.issues["duplicate_issues"] = \
            self._score_duplicate_control()
        
        self.scores["relationship_integrity"], self.issues["integrity_issues"] = \
            self._score_relationship_integrity()
        
        return self.scores, self.issues
    
    def _score_coverage_readiness(self) -> Tuple[float, List[Dict]]:
        """
        Score: Completeness and null value analysis
        Formula: 100 - (avg_null_percentage)
        """
        column_meta = self.metadata.get("column_metadata", {})
        relevant_cols = self.dimension_mappings.get("coverage_readiness", [])
        
        if not relevant_cols:
            return 100.0, []
        
        issues = []
        null_percentages = []
        
        for col in relevant_cols:
            if col in column_meta:
                null_pct = column_meta[col].get("null_percentage", 0)
                null_percentages.append(null_pct)
                
                if null_pct > 10:  # More than 10% missing
                    issues.append({
                        "column": col,
                        "issue": "High null percentage",
                        "value": null_pct,
                        "severity": "high" if null_pct > 25 else "medium"
                    })
        
        avg_null_pct = sum(null_percentages) / len(null_percentages) if null_percentages else 0
        score = max(0, 100 - avg_null_pct)
        
        return round(score, 2), issues
    
    def _score_rule_compliance(self) -> Tuple[float, List[Dict]]:
        """
        Score: Format validation and business rule adherence
        Formula: 100 - (penalty for invalid formats)
        """
        column_meta = self.metadata.get("column_metadata", {})
        relevant_cols = self.dimension_mappings.get("rule_compliance", [])
        
        if not relevant_cols:
            return 100.0, []
        
        issues = []
        penalty = 0
        
        for col in relevant_cols:
            if col not in column_meta:
                continue
            
            col_info = column_meta[col]
            col_lower = col.lower()
            
            # Check status field compliance
            if "status" in col_lower:
                value_dist = col_info.get("value_distribution", {})
                # Expected statuses: SUCCESS, FAILED, PENDING
                valid_statuses = {"SUCCESS", "FAILED", "PENDING"}
                actual_statuses = set(value_dist.keys())
                invalid = actual_statuses - valid_statuses
                
                if invalid:
                    penalty += 10
                    issues.append({
                        "column": col,
                        "issue": "Invalid status values found",
                        "value": list(invalid),
                        "severity": "medium"
                    })
            
            # Check for high cardinality issues
            unique_count = col_info.get("unique_count", 0)
            row_count = self.metadata.get("row_count", 1)
            cardinality_ratio = unique_count / row_count if row_count > 0 else 0
            
            if cardinality_ratio > 0.95 and "id" not in col_lower:
                penalty += 5
                issues.append({
                    "column": col,
                    "issue": "Unusually high cardinality",
                    "value": cardinality_ratio,
                    "severity": "low"
                })
        
        score = max(0, 100 - penalty)
        return round(score, 2), issues
    
    def _score_financial_correctness(self) -> Tuple[float, List[Dict]]:
        """
        Score: Amount validity and consistency
        Formula: Based on outliers and negative values
        """
        amount_dist = self.metadata.get("amount_distribution", {})
        
        if not amount_dist:
            return 100.0, []
        
        issues = []
        penalty = 0
        
        # Check for negative amounts
        min_amount = amount_dist.get("min", 0)
        if min_amount < 0:
            penalty += 15
            issues.append({
                "column": "amount",
                "issue": "Negative amounts found",
                "value": min_amount,
                "severity": "high"
            })
        
        # Check for extreme outliers using IQR method
        q25 = amount_dist.get("q25", 0)
        q75 = amount_dist.get("q75", 0)
        iqr = q75 - q25
        upper_bound = q75 + (1.5 * iqr)
        max_amount = amount_dist.get("max", 0)
        
        if max_amount > upper_bound * 3:  # Extreme outlier
            penalty += 10
            issues.append({
                "column": "amount",
                "issue": "Extreme outliers detected",
                "value": max_amount,
                "severity": "medium"
            })
        
        # Check for zero amounts
        mean_amount = amount_dist.get("mean", 0)
        if mean_amount < 10:  # Suspiciously low average
            penalty += 5
            issues.append({
                "column": "amount",
                "issue": "Unusually low average amount",
                "value": mean_amount,
                "severity": "low"
            })
        
        score = max(0, 100 - penalty)
        return round(score, 2), issues
    
    def _score_system_alignment(self) -> Tuple[float, List[Dict]]:
        """
        Score: Status values, merchant codes alignment
        Formula: Based on expected value distributions
        """
        status_dist = self.metadata.get("status_distribution", {})
        merchant_dist = self.metadata.get("merchant_distribution", {})
        
        issues = []
        penalty = 0
        
        # Check status distribution balance
        if status_dist:
            total = sum(status_dist.values())
            failed_count = status_dist.get("FAILED", 0)
            failed_pct = (failed_count / total * 100) if total > 0 else 0
            
            if failed_pct > 30:  # More than 30% failures
                penalty += 15
                issues.append({
                    "column": "status",
                    "issue": "High failure rate",
                    "value": failed_pct,
                    "severity": "high"
                })
            elif failed_pct > 20:
                penalty += 10
                issues.append({
                    "column": "status",
                    "issue": "Elevated failure rate",
                    "value": failed_pct,
                    "severity": "medium"
                })
        
        # Check merchant concentration
        if merchant_dist:
            total_txns = sum(merchant_dist.values())
            top_merchant_count = max(merchant_dist.values()) if merchant_dist else 0
            concentration = (top_merchant_count / total_txns * 100) if total_txns > 0 else 0
            
            if concentration > 50:  # One merchant > 50%
                penalty += 5
                issues.append({
                    "column": "merchant",
                    "issue": "High merchant concentration",
                    "value": concentration,
                    "severity": "low"
                })
        
        score = max(0, 100 - penalty)
        return round(score, 2), issues
    
    def _score_processing_freshness(self) -> Tuple[float, List[Dict]]:
        """
        Score: Timestamp recency and date validity
        Formula: Based on date range and recency
        """
        date_range = self.metadata.get("date_range", {})
        
        if not date_range:
            return 90.0, []  # Assume good if no dates
        
        issues = []
        penalty = 0
        
        # Check date range span
        span_days = date_range.get("span_days", 0)
        if span_days > 365:  # Data spans more than a year
            penalty += 5
            issues.append({
                "column": "date",
                "issue": "Data spans long time period",
                "value": span_days,
                "severity": "low"
            })
        
        # Check recency
        try:
            max_date_str = date_range.get("max_date", "")
            if max_date_str:
                max_date = datetime.strptime(max_date_str, "%Y-%m-%d")
                days_old = (datetime.now() - max_date).days
                
                if days_old > 90:  # Data older than 3 months
                    penalty += 15
                    issues.append({
                        "column": "date",
                        "issue": "Data not recent",
                        "value": days_old,
                        "severity": "high"
                    })
                elif days_old > 30:  # Data older than 1 month
                    penalty += 5
                    issues.append({
                        "column": "date",
                        "issue": "Data somewhat outdated",
                        "value": days_old,
                        "severity": "medium"
                    })
        except:
            pass
        
        score = max(0, 100 - penalty)
        return round(score, 2), issues
    
    def _score_duplicate_control(self) -> Tuple[float, List[Dict]]:
        """
        Score: Duplicate transaction detection
        Formula: Based on unique ID counts
        """
        column_meta = self.metadata.get("column_metadata", {})
        row_count = self.metadata.get("row_count", 1)
        
        issues = []
        penalty = 0
        
        # Check transaction ID uniqueness
        for col_name, col_info in column_meta.items():
            col_lower = col_name.lower()
            
            if "txn" in col_lower or ("transaction" in col_lower and "id" in col_lower):
                unique_count = col_info.get("unique_count", 0)
                duplicate_rate = (1 - (unique_count / row_count)) * 100 if row_count > 0 else 0
                
                if duplicate_rate > 5:  # More than 5% duplicates
                    penalty += 20
                    issues.append({
                        "column": col_name,
                        "issue": "Duplicate transaction IDs",
                        "value": duplicate_rate,
                        "severity": "high"
                    })
                elif duplicate_rate > 1:
                    penalty += 10
                    issues.append({
                        "column": col_name,
                        "issue": "Some duplicate IDs detected",
                        "value": duplicate_rate,
                        "severity": "medium"
                    })
        
        score = max(0, 100 - penalty)
        return round(score, 2), issues
    
    def _score_relationship_integrity(self) -> Tuple[float, List[Dict]]:
        """
        Score: Referential integrity checks
        Formula: Based on orphaned records and relationship consistency
        """
        column_meta = self.metadata.get("column_metadata", {})
        
        issues = []
        penalty = 0
        
        # Check for orphaned user records
        user_col = None
        for col_name in column_meta.keys():
            if "user" in col_name.lower() and "id" in col_name.lower():
                user_col = col_name
                break
        
        if user_col:
            user_info = column_meta[user_col]
            null_pct = user_info.get("null_percentage", 0)
            
            if null_pct > 5:  # More than 5% missing user IDs
                penalty += 15
                issues.append({
                    "column": user_col,
                    "issue": "Missing user references",
                    "value": null_pct,
                    "severity": "high"
                })
        
        # Check account number consistency
        for col_name, col_info in column_meta.items():
            if "account" in col_name.lower():
                null_pct = col_info.get("null_percentage", 0)
                if null_pct > 10:
                    penalty += 10
                    issues.append({
                        "column": col_name,
                        "issue": "Missing account references",
                        "value": null_pct,
                        "severity": "medium"
                    })
        
        score = max(0, 100 - penalty)
        return round(score, 2), issues
