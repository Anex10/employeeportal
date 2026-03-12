from pydantic import BaseModel, EmailStr, Field,ConfigDict
from typing import Optional
from decimal import Decimal



class EmployeeCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    email: EmailStr
    department: str = Field(..., min_length=1, max_length=255)
    salary: Decimal = Field(..., gt=0)


class EmployeeUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    email: Optional[EmailStr] = None
    department: Optional[str] = Field(None, min_length=1, max_length=255)
    salary: Optional[Decimal] = Field(None, gt=0)


class EmployeeOut(BaseModel):
    id: int
    name: str
    email: EmailStr
    department: str
    salary: Decimal

    model_config = ConfigDict(from_attributes=True)  
    