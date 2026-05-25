from enum import Enum
from datetime import datetime
from pydantic import BaseModel, Field, field_validator


class EmploymentType(str, Enum):
    SALARIED = "salaried"
    SELF_EMPLOYED = "self_employed"
    CONTRACT = "contract"
    UNEMPLOYED = "unemployed"
    RETIRED = "retired"


class LoanApplication(BaseModel):
    applicant_id: str = Field(..., pattern=r"^APP-\d{6}$")
    age: int = Field(..., ge=18, le=90)
    annual_income: float = Field(..., gt=0, description="Annual income in USD")
    employment_type: EmploymentType
    credit_score: int = Field(..., ge=300, le=850)
    loan_amount: float = Field(..., gt=0)
    loan_tenure_months: int = Field(..., ge=6, le=360)
    existing_liabilities: float = Field(ge=0, default=0.0, description="Monthly debt obligations in USD")
    location: str = Field(..., min_length=2, max_length=100)
    application_timestamp: datetime = Field(default_factory=datetime.utcnow)

    @field_validator("loan_amount")
    @classmethod
    def loan_must_be_reasonable(cls, v: float) -> float:
        if v > 10_000_000:
            raise ValueError("Loan amount exceeds absolute ceiling of $10,000,000")
        return v
