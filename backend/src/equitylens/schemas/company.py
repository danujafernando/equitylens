from pydantic import BaseModel, ConfigDict, Field


class CompanyCreate(BaseModel):
    market_id: int
    symbol: str = Field(min_length=1, max_length=30)
    name: str = Field(min_length=2, max_length=255)


class CompanyResponse(CompanyCreate):
    id: int
    is_active: bool

    model_config = ConfigDict(from_attributes=True)
