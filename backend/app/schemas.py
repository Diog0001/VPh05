import re
from datetime import datetime

from pydantic import BaseModel, Field, field_validator

ROLES = frozenset({"Сотрудник", "Руководитель"})
CONTACT_METHODS = frozenset({"Телефон", "Эл. почта", "Telegram", "WhatsApp"})


def clip(value: object, limit: int) -> str:
    return str(value or "").replace("\x00", "").strip()[:limit]


class AdminSettingIn(BaseModel):
    services: str
    budget_range: str

    @field_validator("services", "budget_range", mode="before")
    @classmethod
    def required_text(cls, value: object, info) -> str:
        limits = {"services": 300, "budget_range": 120}
        text = clip(value, limits[info.field_name])
        if info.field_name == "services" and len(text) < 2:
            raise ValueError("Укажите название услуги")
        if info.field_name == "budget_range" and len(text) < 2:
            raise ValueError("Укажите диапазон бюджета")
        return text


class AdminSettingOut(AdminSettingIn):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class BehaviorMetricIn(BaseModel):
    time_on_page_sec: int = 0
    visit_count: int = 1
    clicks: list[str] = Field(default_factory=list)
    hover_targets: list[str] = Field(default_factory=list)
    extra: dict = Field(default_factory=dict)

    @field_validator("time_on_page_sec", "visit_count", mode="before")
    @classmethod
    def whole_number(cls, value: object, info) -> int:
        try:
            number = int(value)
        except (TypeError, ValueError):
            number = 0 if info.field_name == "time_on_page_sec" else 1
        if info.field_name == "time_on_page_sec":
            return min(86400, max(0, number))
        return min(10000, max(1, number))

    @field_validator("clicks", "hover_targets", mode="before")
    @classmethod
    def string_list(cls, value: object) -> list[str]:
        if not isinstance(value, list):
            return []
        items: list[str] = []
        for item in value[:80]:
            text = clip(item, 120)
            if text:
                items.append(text)
        return items

    @field_validator("extra", mode="before")
    @classmethod
    def extra_dict(cls, value: object) -> dict:
        if not isinstance(value, dict):
            return {}
        cleaned: dict = {}
        for key, item in list(value.items())[:30]:
            cleaned[clip(key, 40)] = clip(item, 300) if not isinstance(item, (int, float, bool)) else item
        return cleaned


class BehaviorMetricOut(BehaviorMetricIn):
    application_id: int
    created_at: datetime

    model_config = {"from_attributes": True}


class ApplicationIn(BaseModel):
    first_name: str
    last_name: str
    middle_name: str | None = None
    phone: str | None = None
    email: str | None = None
    company: str | None = None
    business_info: str
    niche: str
    company_size: str
    business_size: str
    role: str
    task_type: str
    task_volume: str
    need_volume: str
    deadline: str
    service_id: int | None = None
    product_interest: str
    budget: str
    contact_method: str
    convenient_time: str
    comment: str | None = None
    metrics: BehaviorMetricIn = Field(default_factory=BehaviorMetricIn)

    @field_validator(
        "first_name",
        "last_name",
        "business_info",
        "niche",
        "company_size",
        "business_size",
        "task_type",
        "task_volume",
        "need_volume",
        "deadline",
        "product_interest",
        "budget",
        "convenient_time",
        mode="before",
    )
    @classmethod
    def required_text(cls, value: object, info) -> str:
        limits = {
            "first_name": 100,
            "last_name": 100,
            "business_info": 2000,
            "niche": 200,
            "company_size": 80,
            "business_size": 80,
            "task_type": 200,
            "task_volume": 120,
            "need_volume": 120,
            "deadline": 120,
            "product_interest": 300,
            "budget": 120,
            "convenient_time": 120,
        }
        text = clip(value, limits[info.field_name])
        minimum = 2 if info.field_name != "business_info" else 10
        if len(text) < minimum:
            labels = {
                "first_name": "Укажите имя",
                "last_name": "Укажите фамилию",
                "business_info": "Опишите задачу хотя бы в нескольких словах",
                "niche": "Укажите нишу бизнеса",
                "company_size": "Укажите размер компании",
                "business_size": "Укажите размер бизнеса",
                "task_type": "Укажите тип задачи",
                "task_volume": "Укажите объём задачи",
                "need_volume": "Укажите объём потребности",
                "deadline": "Укажите срок",
                "product_interest": "Выберите услугу",
                "budget": "Укажите бюджет",
                "convenient_time": "Укажите удобное время связи",
            }
            raise ValueError(labels[info.field_name])
        return text

    @field_validator("middle_name", "phone", "email", "company", "comment", mode="before")
    @classmethod
    def optional_text(cls, value: object, info) -> str | None:
        if value is None:
            return None
        limits = {
            "middle_name": 100,
            "phone": 40,
            "email": 200,
            "company": 200,
            "comment": 4000,
        }
        text = clip(value, limits[info.field_name])
        return text or None

    @field_validator("phone")
    @classmethod
    def phone_digits(cls, value: str | None) -> str | None:
        if value is None:
            return None
        digits = re.sub(r"\D", "", value)
        if len(digits) < 10 or len(digits) > 15:
            raise ValueError("Укажите телефон полностью")
        return value

    @field_validator("email")
    @classmethod
    def email_shape(cls, value: str | None) -> str | None:
        if value is None:
            return None
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value):
            raise ValueError("Укажите почту в формате name@example.com")
        return value.lower()

    @field_validator("role")
    @classmethod
    def role_choice(cls, value: str) -> str:
        text = clip(value, 40)
        if text not in ROLES:
            raise ValueError("Выберите роль: сотрудник или руководитель")
        return text

    @field_validator("contact_method")
    @classmethod
    def contact_choice(cls, value: str) -> str:
        text = clip(value, 80)
        if text not in CONTACT_METHODS:
            raise ValueError("Выберите способ связи")
        return text

    def require_contact(self) -> None:
        if not self.phone and not self.email:
            raise ValueError("Укажите телефон или электронную почту")


class ApplicationOut(BaseModel):
    id: int
    created_at: datetime
    first_name: str
    last_name: str
    middle_name: str | None
    phone: str | None
    email: str | None
    company: str | None
    business_info: str
    niche: str
    company_size: str
    business_size: str
    role: str
    task_type: str
    task_volume: str
    need_volume: str
    deadline: str
    service_id: int | None
    product_interest: str
    budget: str
    contact_method: str
    convenient_time: str
    comment: str | None
    client_ip: str | None
    metrics: BehaviorMetricOut | None = None

    model_config = {"from_attributes": True}
