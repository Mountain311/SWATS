from pydantic import BaseModel, Field
from typing import Optional
from src.models.survey import SurveyStatus

class SurveyCreate(BaseModel):
    student_id: str
    week: int
    year: int
    stress: Optional[int] = Field(None, ge=1, le=5)
    sleep: Optional[int] = Field(None, ge=0, le=24)

class SurveyResponse(BaseModel):
    survey_id: int
    student_id: str
    week: int
    year: int
    status: str
    stress: Optional[int]
    sleep: Optional[int]

    class Config:
        orm_mode = True
