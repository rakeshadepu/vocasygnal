from pydantic import BaseModel

from app.schemas.interview_round import InterviewRoundResponse
from app.schemas.technical_assessment import TechnicalAssessmentResponse


class UpcomingInterviewAssessmentResponse(BaseModel):
    interviews: list[InterviewRoundResponse]
    assessments: list[TechnicalAssessmentResponse]
