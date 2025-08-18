from pydantic import BaseModel


class ResponseSchema(BaseModel):
    code: int = 200
    message: str = "OK"
    data: dict = {}
