from typing import Dict, List, Tuple
import math


class CompositeCalculator:
    """Calculate composite DQS score from dimension scores"""
    
    def __init__(self, dimension_scores: Dict[str, float], weights: Dict[str, float]):
        """
        Args:
            dimension_scores: Dict of dimension names to scores (0-100)
            weights: Dict of dimension names to weights (must sum to 1.0)
        """
        self.dimension_scores = dimension_scores
        self.weights = weights
        
        # Validate weights
        weight_sum = sum(weights.values())
        if not math.isclose(weight_sum, 1.0, abs_tol=0.01):
            # Normalize weights if they don't sum to 1
            self.weights = {k: v/weight_sum for k, v in weights.items()}
    
    def calculate_composite(self) -> Tuple[float, Dict]:
        """
        Calculate composite DQS score with Risk-Weighted Penalties and Regulatory Caps
        
        Returns:
            Tuple of (final_dqs_score, details_dict)
        """
        # 1. Base DQS (Original Weighted Average)
        base_dqs = 0.0
        for dimension, score in self.dimension_scores.items():
            weight = self.weights.get(dimension, 0)
            base_dqs += score * weight
        
        # 2. Risk Penalties Calculation
        penalties = {}
        total_penalty = 0.0
        
        # Rule Check: Rule Compliance < 90 -> (90 - score) * 1.0
        rule_score = self.dimension_scores.get("rule_compliance", 100)
        if rule_score < 90:
            p = (90 - rule_score) * 1.0
            penalties["rule_compliance"] = p
            total_penalty += p
            
        # Rule Check: Processing Freshness < 85 -> (85 - score) * 0.8
        freshness_score = self.dimension_scores.get("processing_freshness", 100)
        if freshness_score < 85:
            p = (85 - freshness_score) * 0.8
            penalties["processing_freshness"] = p
            total_penalty += p
            
        # Rule Check: Coverage Readiness < 88 -> (88 - score) * 0.7
        coverage_score = self.dimension_scores.get("coverage_readiness", 100)
        if coverage_score < 88:
            p = (88 - coverage_score) * 0.7
            penalties["coverage_readiness"] = p
            total_penalty += p
            
        # Rule Check: Relationship Integrity < 85 -> (85 - score) * 0.9
        integrity_score = self.dimension_scores.get("relationship_integrity", 100)
        if integrity_score < 85:
            p = (85 - integrity_score) * 0.9
            penalties["relationship_integrity"] = p
            total_penalty += p
            
        adjusted_dqs = max(0, base_dqs - total_penalty)
        
        # 3. Regulatory Caps (MANDATORY)
        caps_applied = []
        
        # Cap 85 if Rule Compliance < 90
        if rule_score < 90:
            caps_applied.append(85)
            
        # Cap 80 if Coverage Readiness < 88
        if coverage_score < 88:
            caps_applied.append(80)
            
        # Cap 75 if Relationship Integrity < 85
        if integrity_score < 85:
            caps_applied.append(75)
            
        regulatory_cap = min(caps_applied) if caps_applied else None
        
        # 4. Final DQS Calculation
        final_dqs = adjusted_dqs
        if regulatory_cap is not None:
            final_dqs = min(adjusted_dqs, regulatory_cap)
            
        # Calculate confidence interval (simple standard error method)
        scores = list(self.dimension_scores.values())
        n = len(scores)
        
        if n > 1:
            mean_score = sum(scores) / n
            variance = sum((x - mean_score) ** 2 for x in scores) / (n - 1)
            std_error = math.sqrt(variance / n)
            margin = 1.96 * std_error  # 95% confidence interval
            
            ci_lower = max(0, final_dqs - margin)
            ci_upper = min(100, final_dqs + margin)
        else:
            ci_lower = final_dqs
            ci_upper = final_dqs
        
        # Determine trend (placeholder - would compare with historical data)
        trend_direction = "STABLE"
        trend_percentage = 0.0
        
        # Calculate severity counts based on individual dimension scores
        severity_high = sum(1 for score in scores if score < 70)
        severity_medium = sum(1 for score in scores if 70 <= score < 85)
        severity_low = sum(1 for score in scores if score >= 85)
        
        details = {
            "composite_dqs": round(final_dqs, 2),
            "base_dqs": round(base_dqs, 2),
            "total_penalty": round(total_penalty, 2),
            "regulatory_cap_applied": regulatory_cap,
            "penalty_breakdown": penalties,
            "confidence_interval_lower": round(ci_lower, 2),
            "confidence_interval_upper": round(ci_upper, 2),
            "trend_direction": trend_direction,
            "trend_percentage": trend_percentage,
            "severity_high_count": severity_high,
            "severity_medium_count": severity_medium,
            "severity_low_count": severity_low,
        }
        
        return round(final_dqs, 2), details
