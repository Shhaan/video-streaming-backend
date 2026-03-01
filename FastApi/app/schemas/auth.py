from pydantic import BaseModel,ConfigDict
from fastapi import Form
from typing import Optional 

class LoginSchema(BaseModel):
    email: str
    password: str

    @classmethod
    def as_form(
        cls,
        email: str = Form(...),
        password: str = Form(...)
    ):
        return cls(email=email, password=password)
    
 
class UserSchema(BaseModel):
    email: str
    name: Optional[str] = None
    password: str

    @classmethod
    def as_form(
        cls,
        email: str = Form(...),
         name: Optional[str] = Form(None), 
        password: str = Form(...)
    ):
        return cls(email=email, name=name, password=password)


class UserSchemaRetrive(BaseModel):
    email: str
    name: str
    id: int
    is_active: bool

    model_config = ConfigDict(from_attributes=True)

class NotificationRetrive(BaseModel):
    user_id:int
    message:str
    id:int
    is_read:bool
    model_config = ConfigDict(from_attributes=True)
