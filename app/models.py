from datetime import date
from sqlalchemy import Column, Date, Float, Integer

from app.db import Base


class DailyCost(Base):
    __tablename__ = "daily_costs"

    id = Column(Integer, primary_key=True, index=True)
    day = Column(Date, unique=True, nullable=False, index=True)
    cost = Column(Float, nullable=False)


class SavingsRecord(Base):
    __tablename__ = "savings_records"

    id = Column(Integer, primary_key=True, index=True)
    day = Column(Date, default=date.today, nullable=False, index=True)
    estimated_monthly_savings = Column(Float, nullable=False)
