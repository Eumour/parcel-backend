from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base

STATUS_PENDING = "待取"
STATUS_PICKED = "已取"
STATUS_OVERDUE = "滞留"
STATUS_RETURNED = "已退回"


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(20), default="staff", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, nullable=False)


class Package(Base):
    __tablename__ = "packages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tracking_no: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    pickup_code: Mapped[str] = mapped_column(String(32), unique=True, index=True, nullable=False)
    customer_phone: Mapped[str] = mapped_column(String(20), index=True, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default=STATUS_PENDING, index=True, nullable=False)
    inbound_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, nullable=False)
    outbound_time: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    remark: Mapped[str | None] = mapped_column(String(255), nullable=True)


class PickupRecord(Base):
    __tablename__ = "pickup_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    package_id: Mapped[int] = mapped_column(
        ForeignKey("packages.id"), unique=True, nullable=False, index=True
    )
    operator_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), nullable=False, index=True
    )
    picked_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, nullable=False)
    remark: Mapped[str | None] = mapped_column(String(255), nullable=True)