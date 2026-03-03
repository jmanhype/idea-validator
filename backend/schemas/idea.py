"""
Data models for idea validator.
"""
from pydantic import BaseModel, Field, field_validator
from typing import List, Optional
from datetime import datetime
from enum import Enum


class Severity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class AssumptionLevel(str, Enum):
    LEVEL_1 = "1"
    LEVEL_2 = "2"
    LEVEL_3 = "3"


class BusinessIdea(BaseModel):
    id: Optional[str] = Field(default=None, description="Unique identifier")
    title: str = Field(..., min_length=5, max_length=200, description="Idea title")
    problem: str = Field(..., min_length=20, max_length=1000, description="Problem statement")
    solution: str = Field(..., min_length=20, max_length=1000, description="Solution overview")
    target_market: str = Field(..., min_length=10, max_length=100, description="Target customer segment")
    assumptions: List[str] = Field(default_factory=list, description="Key business assumptions")
    revenue_model: str = Field(..., min_length=10, max_length=200, description="Revenue model")
    competitive_landscape: List[str] = Field(default_factory=list, description="Competitors")
    key_metrics: List[str] = Field(default_factory=list, description="Key success metrics")
    created_at: Optional[datetime] = Field(default_factory=datetime.utcnow, description="Creation timestamp")


class Assumption(BaseModel):
    id: Optional[str] = Field(default=None, description="Assumption ID")
    idea_id: str = Field(..., description="Parent idea ID")
    text: str = Field(..., min_length=10, max_length=500, description="Assumption text")
    level: AssumptionLevel = Field(..., description="Assumption level (1-3)")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score (0-1)")
    risk_score: float = Field(..., ge=0.0, le=10.0, description="Risk score (0-10)")
    evidence: List[str] = Field(default_factory=list, description="Supporting evidence")


class Competitor(BaseModel):
    id: Optional[str] = Field(default=None, description="Competitor ID")
    idea_id: str = Field(..., description="Parent idea ID")
    name: str = Field(..., min_length=2, max_length=100, description="Competitor name")
    url: Optional[str] = Field(None, description="Competitor website URL")
    strengths: List[str] = Field(default_factory=list, description="Strengths")
    weaknesses: List[str] = Field(default_factory=list, description="Weaknesses")
    market_share: Optional[str] = Field(None, description="Market share estimate")


class AnalysisResult(BaseModel):
    id: Optional[str] = Field(default=None, description="Result ID")
    idea_id: str = Field(..., description="Parent idea ID")
    module: str = Field(..., description="Analysis module name")
    result: any = Field(..., description="Analysis result data")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score (0-1)")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Analysis timestamp")


class Score(BaseModel):
    idea_id: str = Field(..., description="Parent idea ID")
    problem_solution_fit: float = Field(..., ge=0.0, le=10.0, description="Problem-solution fit score (0-10)")
    market_potential: float = Field(..., ge=0.0, le=10.0, description="Market potential score (0-10)")
    competition: float = Field(..., ge=0.0, le=10.0, description="Competition score (0-10)")
    technical_feasibility: float = Field(..., ge=0.0, le=10.0, description="Technical feasibility score (0-10)")
    financial_viability: float = Field(..., ge=0.0, le=10.0, description="Financial viability score (0-10)")
    overall_score: float = Field(..., ge=0.0, le=10.0, description="Overall score (0-10)")
    rationale: str = Field(..., max_length=1000, description="Scoring rationale")


class ValidationReport(BaseModel):
    idea_id: str = Field(..., description="Parent idea ID")
    assumptions: List[Assumption] = Field(default_factory=list, description="Analyzed assumptions")
    competitors: List[Competitor] = Field(default_factory=list, description="Identified competitors")
    analyses: List[AnalysisResult] = Field(default_factory=list, description="Module results")
    score: Score = Field(..., description="Overall validation score")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Report generation timestamp")
    status: str = Field(default="pending", description="Status: pending, completed, failed")
