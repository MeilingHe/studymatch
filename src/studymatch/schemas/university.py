from pydantic import BaseModel, ConfigDict

class UniversityResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    short_name: str