from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class BehaviorMetric(Base):
    """
    CREATE TABLE behavior_metrics (
        application_id INTEGER PRIMARY KEY REFERENCES applications(id) ON DELETE CASCADE,
        time_on_page_sec INTEGER NOT NULL DEFAULT 0,
        visit_count INTEGER NOT NULL DEFAULT 1,
        clicks JSONB NOT NULL DEFAULT '[]'::jsonb,
        hover_targets JSONB NOT NULL DEFAULT '[]'::jsonb,
        extra JSONB NOT NULL DEFAULT '{}'::jsonb,
        created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
    );
    """

    __tablename__ = "behavior_metrics"

    application_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("applications.id", ondelete="CASCADE"), primary_key=True
    )
    time_on_page_sec: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")
    visit_count: Mapped[int] = mapped_column(Integer, nullable=False, default=1, server_default="1")
    clicks: Mapped[list] = mapped_column(JSONB, nullable=False, default=list)
    hover_targets: Mapped[list] = mapped_column(JSONB, nullable=False, default=list)
    extra: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    application = relationship("Application", back_populates="metrics")
