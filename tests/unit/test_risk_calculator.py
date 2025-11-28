import pytest
from src.services.risk.calculator import RiskCalculator
from src.domain.risk import RiskWeightsDTO

def test_critical_stress_driver():
    # Stress 5.0 -> Driver CRITICAL_STRESS
    calc = RiskCalculator(RiskWeightsDTO())
    result = calc.calculate_risk(stress=5, misses=0, grade=80.0)
    
    assert "CRITICAL_STRESS" in result["drivers"]
    assert result["score"] >= 80 # High risk for critical stress

def test_disengagement_driver():
    # Misses 4 -> Driver DISENGAGEMENT
    calc = RiskCalculator(RiskWeightsDTO())
    result = calc.calculate_risk(stress=2, misses=4, grade=60.0)
    
    assert "DISENGAGEMENT" in result["drivers"]
    assert result["score"] >= 70 # High risk for disengagement

def test_silent_struggle():
    # High Grade + High Stress -> Score > 60
    calc = RiskCalculator(RiskWeightsDTO())
    result = calc.calculate_risk(stress=4, misses=0, grade=85.0)
    
    assert "SILENT_STRUGGLE" in result["drivers"]
    assert result["score"] > 60

def test_normal_student():
    calc = RiskCalculator(RiskWeightsDTO())
    result = calc.calculate_risk(stress=2, misses=1, grade=75.0)
    
    assert len(result["drivers"]) == 0
    assert result["score"] < 50
