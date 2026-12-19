from datetime import datetime

from sqlalchemy import DateTime, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Application(Base):
    """
    CREATE TABLE applications (
        id SERIAL PRIMARY KEY,
        created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
        first_name VARCHAR(100) NOT NULL,
        last_name VARCHAR(100) NOT NULL,
        middle_name VARCHAR(100),
        phone VARCHAR(40),
        email VARCHAR(200),
        company VARCHAR(200),
        business_info TEXT NOT NULL,
        niche VARCHAR(200) NOT NULL,
        company_size VARCHAR(80) NOT NULL,
        business_size VARCHAR(80) NOT NULL,
        role VARCHAR(40) NOT NULL,
        task_type VARCHAR(200) NOT NULL,
        task_volume VARCHAR(120) NOT NULL,
        need_volume VARCHAR(120) NOT NULL,
        deadline VARCHAR(120) NOT NULL,
        service_id INTEGER,
        product_interest VARCHAR(300) NOT NULL,
        budget VARCHAR(120) NOT NULL,
        contact_method VARCHAR(80) NOT NULL,
        convenient_time VARCHAR(120) NOT NULL,
        comment TEXT,
        client_ip VARCHAR(64)
    );
    """

    __tablename__ = "applications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    middle_name: Mapped[str | None] = mapped_column(String(100))
    phone: Mapped[str | None] = mapped_column(String(40))
    email: Mapped[str | None] = mapped_column(String(200))
    company: Mapped[str | None] = mapped_column(String(200))
    business_info: Mapped[str] = mapped_column(Text, nullable=False)
    niche: Mapped[str] = mapped_column(String(200), nullable=False)
    company_size: Mapped[str] = mapped_column(String(80), nullable=False)
    business_size: Mapped[str] = mapped_column(String(80), nullable=False)
    role: Mapped[str] = mapped_column(String(40), nullable=False)
    task_type: Mapped[str] = mapped_column(String(200), nullable=False)
    task_volume: Mapped[str] = mapped_column(String(120), nullable=False)
    need_volume: Mapped[str] = mapped_column(String(120), nullable=False)
    deadline: Mapped[str] = mapped_column(String(120), nullable=False)
    service_id: Mapped[int | None] = mapped_column(Integer)
    product_interest: Mapped[str] = mapped_column(String(300), nullable=False)
    budget: Mapped[str] = mapped_column(String(120), nullable=False)
    contact_method: Mapped[str] = mapped_column(String(80), nullable=False)
    convenient_time: Mapped[str] = mapped_column(String(120), nullable=False)
    comment: Mapped[str | None] = mapped_column(Text)
    client_ip: Mapped[str | None] = mapped_column(String(64))

    metrics = relationship(
        "BehaviorMetric",
        back_populates="application",
        uselist=False,
        cascade="all, delete-orphan",
    )
