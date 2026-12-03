from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field, EmailStr


class BookCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    author: str = Field(min_length=1, max_length=150)
    year: int = Field(ge=1000, le=2100)
    copies: int = Field(default=1, ge=1, le=1000)


class BookOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    author: str
    year: int
    available: int


class ReaderCreate(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    email: EmailStr


class ReaderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    email: str


class LoanCreate(BaseModel):
    book_id: int = Field(gt=0)
    reader_id: int = Field(gt=0)


class LoanOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    book_id: int
    reader_id: int
    borrowed_at: datetime
    returned_at: datetime | None
