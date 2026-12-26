"""Define the Devices model."""

from datetime import date

from sqlalchemy import Date, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.db import Base


class Device(Base):
    """Define the Devices model."""

    __tablename__ = "devices"
    __table_args__ = (
        UniqueConstraint("customer_id", "id", name="uq_devices_customer_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    customer_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("customers.id"), index=True
    )
    serial_number: Mapped[str] = mapped_column(
        String(100), unique=True, index=True
    )
    model: Mapped[str] = mapped_column(String(100))
    purchase_date: Mapped[date] = mapped_column(Date)
    warranty_months: Mapped[int] = mapped_column(Integer)

    # Relationships
    customer = relationship("Customer", back_populates="devices")
    device_tickets = relationship(
        "Ticket",
        back_populates="device",
        overlaps="customer,customer_tickets",
    )

    def __repr__(self) -> str:
        """Define the model representation."""
        return f'Device({self.id}, "{self.serial_number}")'
