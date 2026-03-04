from pydantic import BaseModel, HttpUrl, Field

class CreateLinkRequest(BaseModel):
    long_url: HttpUrl

class CreateLinkResponse(BaseModel):
    code: str = Field(..., examples=["b9"])
    short_url: str
    long_url: str
