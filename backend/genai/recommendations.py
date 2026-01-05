from groq import Groq
from typing import Dict, List, Any
from config import settings
import json


class RecommendationsGenerator:
    """Generate actionable recommendations using GenAI (Groq/Llama 3)"""
    
    def __init__(self):
        self.client = Groq(api_key=settings.GROQ_API_KEY)
    
    def generate_recommendations(
        self,
        dimension_scores: Dict[str, float],
        issues: Dict[str, List[Dict]],
        composite_dqs: float
    ) -> List[Dict[str, Any]]:
        """
        Generate prioritized, actionable recommendations
        
        Returns:
            List of recommendations with priority, title, description, steps
        """
        # Collect all issues across dimensions
        all_issues = []
        for dimension, issue_list in issues.items():
            for issue in issue_list:
                all_issues.append({
                    "dimension": dimension,
                    **issue
                })
        
        # Sort by severity
        priority_order = {"high": 0, "medium": 1, "low": 2}
        all_issues.sort(key=lambda x: priority_order.get(x.get("severity", "low"), 3))
        
        # Generate recommendations for top issues
        recommendations = []
        top_issues = all_issues[:5]  # Top 5 issues
        
        for idx, issue in enumerate(top_issues):
            rec = self._generate_recommendation(issue, idx + 1)
            recommendations.append(rec)
        
        # Add general recommendation if score is low
        if composite_dqs < 75:
            recommendations.append({
                "priority": "high",
                "title": "Comprehensive Data Quality Review Required",
                "description": "Overall data quality score is below acceptable threshold. Immediate action needed.",
                "steps": [
                    "Conduct full data quality audit",
                    "Establish data governance policies",
                    "Implement automated validation checks",
                    "Schedule regular quality monitoring"
                ]
            })
        
        return recommendations[:6]  # Return top 6 recommendations
    
    def _generate_recommendation(self, issue: Dict[str, Any], rank: int) -> Dict[str, Any]:
        """Generate a single recommendation for an issue"""
        prompt = f"""As a Visa data quality expert, provide an actionable recommendation for this issue:

Issue: {issue.get('issue')}
Column: {issue.get('column')}
Severity: {issue.get('severity')}
Value: {issue.get('value')}

Provide:
1. Title: Brief action-oriented title (max 8 words)
2. Description: One sentence explaining the impact (max 20 words)
3. Steps: 3-4 specific remediation steps

Format as JSON:
{{
  "title": "...",
  "description": "...",
  "steps": ["...", "...", "..."]
}}"""

        try:
            response = self.client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": "system", "content": "You are providing actionable data quality recommendations for Visa payments data. Return ONLY JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=250
            )
            
            content = response.choices[0].message.content.strip()
            # Try to parse JSON from response
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()
            
            rec_data = json.loads(content)
            
            return {
                "priority": issue.get("severity", "medium"),
                "title": rec_data.get("title", "Address data quality issue"),
                "description": rec_data.get("description", issue.get("issue", "")),
                "steps": rec_data.get("steps", [])
            }
        except Exception as e:
            # Fallback recommendation
            return {
                "priority": issue.get("severity", "medium"),
                "title": f"Resolve {issue.get('column')} Issue",
                "description": issue.get("issue", "Data quality issue detected"),
                "steps": [
                    f"Review {issue.get('column')} field data",
                    "Identify root cause",
                    "Implement validation rules",
                    "Monitor for recurrence"
                ]
            }
