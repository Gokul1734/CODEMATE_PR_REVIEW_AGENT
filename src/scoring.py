"""Scoring engine for PR quality evaluation."""
from typing import Dict, Any


class ScoringEngine:
    """Engine for calculating PR quality scores."""
    
    def __init__(self, config: Dict[str, Any]):
        """Initialize the scoring engine.
        
        Args:
            config: Scoring configuration dictionary
        """
        self.weights = config or {
            'complexity': 0.25,
            'maintainability': 0.25,
            'security': 0.30,
            'style': 0.10,
            'performance': 0.10
        }
        
        # Ensure weights sum to 1.0
        total_weight = sum(self.weights.values())
        if total_weight != 1.0:
            for key in self.weights:
                self.weights[key] = self.weights[key] / total_weight
    
    def calculate_overall_score(self, scores: Dict[str, float]) -> float:
        """Calculate overall quality score from individual scores.
        
        Args:
            scores: Dictionary of individual scores by category
            
        Returns:
            Overall score from 0.0 to 10.0
        """
        overall_score = 0.0
        
        for category, weight in self.weights.items():
            if category in scores:
                overall_score += scores[category] * weight
        
        return round(overall_score, 2)
    
    def get_score_breakdown(self, scores: Dict[str, float]) -> Dict[str, Any]:
        """Get detailed score breakdown with weights.
        
        Args:
            scores: Dictionary of individual scores by category
            
        Returns:
            Dictionary with score breakdown information
        """
        breakdown = {}
        
        for category, weight in self.weights.items():
            score = scores.get(category, 0.0)
            weighted_score = score * weight
            
            breakdown[category] = {
                'score': score,
                'weight': weight,
                'weighted_score': weighted_score,
                'percentage': weight * 100
            }
        
        breakdown['overall'] = {
            'score': self.calculate_overall_score(scores),
            'total_weight': sum(self.weights.values())
        }
        
        return breakdown
    
    def get_grade(self, overall_score: float) -> str:
        """Convert numerical score to letter grade.
        
        Args:
            overall_score: Overall score from 0.0 to 10.0
            
        Returns:
            Letter grade (A+, A, B+, etc.)
        """
        if overall_score >= 9.5:
            return 'A+'
        elif overall_score >= 9.0:
            return 'A'
        elif overall_score >= 8.5:
            return 'A-'
        elif overall_score >= 8.0:
            return 'B+'
        elif overall_score >= 7.5:
            return 'B'
        elif overall_score >= 7.0:
            return 'B-'
        elif overall_score >= 6.5:
            return 'C+'
        elif overall_score >= 6.0:
            return 'C'
        elif overall_score >= 5.5:
            return 'C-'
        elif overall_score >= 5.0:
            return 'D+'
        elif overall_score >= 4.5:
            return 'D'
        elif overall_score >= 4.0:
            return 'D-'
        else:
            return 'F'
    
    def get_quality_level(self, overall_score: float) -> str:
        """Get quality level description.
        
        Args:
            overall_score: Overall score from 0.0 to 10.0
            
        Returns:
            Quality level description
        """
        if overall_score >= 9.0:
            return 'Excellent'
        elif overall_score >= 8.0:
            return 'Good'
        elif overall_score >= 7.0:
            return 'Acceptable'
        elif overall_score >= 6.0:
            return 'Needs Improvement'
        elif overall_score >= 4.0:
            return 'Poor'
        else:
            return 'Critical Issues'
    
    def should_approve(self, overall_score: float, critical_issues: int = 0, high_issues: int = 0) -> bool:
        """Determine if PR should be approved based on score and issues.
        
        Args:
            overall_score: Overall quality score
            critical_issues: Number of critical issues
            high_issues: Number of high severity issues
            
        Returns:
            True if PR should be approved, False otherwise
        """
        # Never approve if there are critical issues
        if critical_issues > 0:
            return False
        
        # Be strict with high severity issues
        if high_issues > 3:
            return False
        
        # Score-based approval
        if overall_score >= 8.0:
            return True
        elif overall_score >= 7.0 and high_issues == 0:
            return True
        elif overall_score >= 6.0 and high_issues <= 1:
            return True
        
        return False
    
    def get_approval_recommendation(self, overall_score: float, critical_issues: int = 0, 
                                   high_issues: int = 0, medium_issues: int = 0) -> Dict[str, Any]:
        """Get detailed approval recommendation.
        
        Args:
            overall_score: Overall quality score
            critical_issues: Number of critical issues
            high_issues: Number of high severity issues
            medium_issues: Number of medium severity issues
            
        Returns:
            Dictionary with recommendation details
        """
        should_approve = self.should_approve(overall_score, critical_issues, high_issues)
        
        if critical_issues > 0:
            status = 'REJECT'
            reason = f'Contains {critical_issues} critical issue(s) that must be fixed'
            action = 'Fix critical issues before resubmitting'
        elif high_issues > 3:
            status = 'REJECT'
            reason = f'Too many high severity issues ({high_issues})'
            action = 'Address high severity issues and resubmit'
        elif should_approve:
            if overall_score >= 9.0:
                status = 'APPROVE'
                reason = 'Excellent code quality'
                action = 'Ready to merge'
            elif overall_score >= 8.0:
                status = 'APPROVE'
                reason = 'Good code quality'
                action = 'Ready to merge with minor suggestions'
            else:
                status = 'APPROVE_WITH_SUGGESTIONS'
                reason = 'Acceptable quality with room for improvement'
                action = 'Consider addressing suggestions in follow-up'
        else:
            status = 'REQUEST_CHANGES'
            reason = f'Quality score ({overall_score}) below threshold'
            action = 'Address issues and improve code quality'
        
        return {
            'status': status,
            'should_approve': should_approve,
            'reason': reason,
            'action': action,
            'score': overall_score,
            'grade': self.get_grade(overall_score),
            'quality_level': self.get_quality_level(overall_score)
        }
