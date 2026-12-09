from pydantic import BaseModel


class TokenDto(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int  # segundos
