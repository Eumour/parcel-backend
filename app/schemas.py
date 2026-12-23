from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=6, max_length=128)


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    role: str


class PackageCreate(BaseModel):
    tracking_no: str = Field(min_length=3, max_length=64)
    pickup_code: str = Field(min_length=3, max_length=32)
    customer_phone: str = Field(min_length=6, max_length=20)
    remark: str | None = None


class PackageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    tracking_no: str
    pickup_code: str
    customer_phone: str
    status: str
    inbound_time: datetime
    outbound_time: datetime | None
    remark: str | None


class PackageList(BaseModel):
    total: int
    items: list[PackageOut]
