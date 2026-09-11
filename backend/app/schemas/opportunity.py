from pydantic import BaseModel, ConfigDict, Field


class RequiredSkill(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    importance: int = Field(ge=0, le=100)
    required_level: int = Field(ge=0, le=100)


class OpportunityBase(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    company: str = Field(min_length=1, max_length=200)
    type: str = Field(min_length=1, max_length=50)
    description: str = Field(min_length=1)
    required_skills: list[RequiredSkill] = Field(default_factory=list)


class OpportunityResponse(OpportunityBase):
    opportunity_id: int

    model_config = ConfigDict(from_attributes=True)