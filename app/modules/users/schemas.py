from pydantic import BaseModel
from typing import List, Optional, Dict, Any






class LoginData(BaseModel):
    email: str
    password: str



class RegisterData(BaseModel):
        name: str
        email: str
        password: str
        cidade: str
        setor: str








class Token_payload(BaseModel):
    payload: Dict[str, Any]
