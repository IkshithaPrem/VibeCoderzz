from groq import Groq
from typing import Dict, List, Any
from config import settings
import json


class ExplanationEngine:
    """
    GenAI-powered explanations using Groq (Llama 3)
    CRITICAL: Uses ONLY metadata and scores, NEVER raw transaction data
    """
    
    def __init__(self):
        self.client = Groq(api_key=settings.GROQ_API_KEY)
    
    def generate_explanation(
        self,
        dataset_metadata: Dict[str, Any],
        dimension_scores: Dict[str, float],
        composite_dqs: float,
        issues: Dict[str, List[Dict]]
    ) -> Dict[str, str]:
        """
        Generate plain-English explanations for data quality scores
        
        Args:
            dataset_metadata: Anonymized metadata only
            dimension_scores: Dimension scores (0-100)
            composite_dqs: Composite DQS score
            issues: Issues detected per dimension
        
        Returns:
            Dict with explanations for overall, dimensions, and recommendations
        """
        # Build context from metadata and scores ONLY
        context = self._build_context(dataset_metadata, dimension_scores, composite_dqs, issues)
        
        # Generate overall explanation
        overall_explanation = self._generate_overall_explanation(context)
        
        # Generate dimension-specific explanations
        dimension_explanations = self._generate_dimension_explanations(context)
        
        return {
            "overall": overall_explanation,
            "dimensions": dimension_explanations,
        }
    
    def _build_context(
        self,
        metadata: Dict[str, Any],
        scores: Dict[str, float],
        composite: float,
        issues: Dict[str, List[Dict]]
    ) -> Dict[str, Any]:
        """Build context from metadata and scores only"""
        return {
            "row_count": metadata.get("row_count"),
            "column_count": metadata.get("column_count"),
            "composite_dqs": composite,
            "dimension_scores": scores,
            "date_range": metadata.get("date_range", {}),
            "status_distribution": metadata.get("status_distribution", {}),
            "issues": issues,
        }
    
    def _generate_overall_explanation(self, context: Dict[str, Any]) -> str:
        """Generate overall data quality explanation"""
        prompt = f"""You are a Visa payments data quality expert. Analyze this payment dataset quality assessment and provide a concise executive summary.

Dataset Overview:
- Records: {context['row_count']:,}
- Composite DQS Score: {context['composite_dqs']:.1f}/100

Dimension Scores:
{json.dumps(context['dimension_scores'], indent=2)}

Status Distribution:
{json.dumps(context['status_distribution'], indent=2)}

Provide a 2-3 sentence executive summary explaining:
1. Overall data quality assessment
2. Key strengths
3. Primary concerns (if any)

Focus on business impact and regulatory implications. Be concise and authoritative."""

        try:
            response = self.client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": "system", "content": "You are a Visa data quality expert providing executive-level data quality assessments."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=200
            )
            
            return response.choices[0].message.content.strip()
        except Exception as e:
            return f"Data quality score: {context['composite_dqs']:.1f}/100. {len([i for issues in context['issues'].values() for i in issues])} issues detected across quality dimensions. Error: {str(e)}"
    
    def _generate_dimension_explanations(self, context: Dict[str, Any]) -> Dict[str, str]:
        """Generate explanations for each dimension"""
        explanations = {}
        
        for dimension, score in context['dimension_scores'].items():
            # Get issues for this dimension
            dimension_issues = context['issues'].get(f"{dimension.replace('_', ' ').title().replace(' ', '')}_issues", [])
            if not dimension_issues:
                dimension_issues = context['issues'].get(f"{dimension}_issues", [])
            
            prompt = f"""Explain this data quality dimension in 1-2 sentences:

Dimension: {dimension.replace('_', ' ').title()}
Score: {score:.1f}/100
Issues: {json.dumps(dimension_issues[:3], indent=2) if dimension_issues else 'None'}

Provide a brief, actionable explanation for business stakeholders."""

            try:
                response = self.client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=[
                        {"role": "system", "content": "You are explaining data quality dimensions to Visa business stakeholders."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.3,
                    max_tokens=100
                )
                
                explanations[dimension] = response.choices[0].message.content.strip()
            except Exception as e:
                explanations[dimension] = f"Score: {score:.1f}/100. {len(dimension_issues)} issues detected."
        
        return explanations
