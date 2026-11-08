from pydantic import BaseModel, ConfigDict, Field


class MarketCreate(BaseModel):
    code: str = Field(min_length=2, max_length=20)
    name: str = Field(min_length=2, max_length=150)
    country_code: str = Field(min_length=2, max_length=2)
    currency_code: str = Field(min_length=3, max_length=3)
    timezone: str = Field(min_length=1, max_length=50)


class MarketResponse(MarketCreate):
    id: int
    is_active: bool

    model_config = ConfigDict(from_attributes=True)
