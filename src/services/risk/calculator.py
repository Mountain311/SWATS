from typing import Dict, Any, List
from src.domain.risk import RiskWeightsDTO

class RiskCalculator:
    def __init__(self, weights: RiskWeightsDTO):
        self.weights = weights

    def calculate_risk(self, stress: int, misses: int, grade: float) -> Dict[str, Any]:
        drivers: List[str] = []
        
        # 1. Identify Drivers
        if stress >= self.weights.critical_stress_threshold:
            drivers.append("CRITICAL_STRESS")
            
        if misses >= self.weights.disengagement_misses_threshold:
            drivers.append("DISENGAGEMENT")
            
        if grade >= self.weights.silent_struggle_grade_threshold and stress >= self.weights.silent_struggle_stress_threshold:
            drivers.append("SILENT_STRUGGLE")
            
        # 2. Calculate Base Score (0-100)
        # Normalize inputs:
        # Stress: 1-5 -> 20-100 (higher is worse)
        norm_stress = (stress / 5.0) * 100
        
        # Misses: 0-10 -> 0-100 (cap at 10 for calc)
        norm_misses = min(misses * 10, 100)
        
        # Grade: 0-100 -> 100-0 (higher is better, so risk is inverse)
        norm_grade = max(100 - grade, 0)
        
        base_score = (
            (norm_stress * self.weights.stress_weight) +
            (norm_misses * self.weights.misses_weight) +
            (norm_grade * self.weights.grade_weight)
        )
        
        # 3. Apply Driver Penalties/Overrides
        final_score = base_score
        
        if "CRITICAL_STRESS" in drivers:
            final_score = max(final_score, 80.0)
            
        if "DISENGAGEMENT" in drivers:
            final_score = max(final_score, 70.0)
            
        if "SILENT_STRUGGLE" in drivers:
            # Silent struggle implies high risk despite good grades
            # Ensure it's at least moderate-high risk
            final_score = max(final_score, 65.0)
            
        return {
            "score": round(final_score, 2),
            "drivers": drivers
        }
