from pydantic import BaseModel

class RiskWeightsDTO(BaseModel):
    stress_weight: float = 0.3
    misses_weight: float = 0.4
    grade_weight: float = 0.3
    
    # Thresholds
    critical_stress_threshold: int = 5
    disengagement_misses_threshold: int = 4
    silent_struggle_grade_threshold: float = 70.0
    silent_struggle_stress_threshold: int = 4
