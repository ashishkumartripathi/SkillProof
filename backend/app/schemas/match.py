from pydantic import BaseModel, ConfigDict, Field


class NextAction(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    target_skill: str = Field(min_length=1, max_length=100)
    expected_improvement: int = Field(ge=0, le=100)


class MatchResponse(BaseModel):
    match_id: int
    user_id: int
    opportunity_id: int
    match_score: int = Field(ge=0, le=100)
    strengths: list[str] = Field(default_factory=list)
    gaps: list[str] = Field(default_factory=list)
    reasons: list[str] = Field(default_factory=list)
    next_action: NextAction | None = None

    model_config = ConfigDict(from_attributes=True)