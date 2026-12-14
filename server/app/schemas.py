"""请求体模型（Pydantic v2）。

类型刻意放宽（数值/布尔用 Any）：入参合法性的判定与错误文案集中在 service 层，
与既有接口契约逐字一致；模型在这里的作用是让 OpenAPI 文档有清晰的结构说明。
"""

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class _Loose(BaseModel):
    model_config = ConfigDict(extra="ignore")


class RegisterIn(_Loose):
    role: str | None = Field(default=None, description="owner / sitter")
    nickname: str | None = Field(default=None, description="昵称，至少 2 字")
    phone: str | None = Field(default=None, description="11 位手机号")
    password: str | None = Field(default=None, description="至少 6 位")


class LoginIn(_Loose):
    phone: str | None = None
    password: str | None = None


class PetIn(_Loose):
    name: str | None = None
    species: str | None = Field(default=None, description="cat / dog / other")
    breed: str | None = None
    age: Any = None
    gender: str | None = Field(default=None, description="male / female / unknown")
    sterilized: Any = None
    health_notes: str | None = None
    feeding_taboo: str | None = None
    photo: str | None = None


class SitterProfileIn(_Loose):
    region: str | None = None
    bio: str | None = None
    price_base: Any = None
    price_per_km: Any = None
    experience_years: Any = None
    avatar: str | None = None


class OrderIn(_Loose):
    sitter_id: Any = None
    pet_id: Any = None
    service_date: str | None = Field(default=None, description="yyyy-MM-dd")
    time_slot: str | None = Field(default=None, description="morning / afternoon / evening")
    address: str | None = None
    door_method: str | None = None


class CheckinIn(_Loose):
    photos: Any = None
    tasks_checked: Any = None
    note: str | None = None
    location_text: str | None = None


class ReviewIn(_Loose):
    rating: Any = None
    content: str | None = None
