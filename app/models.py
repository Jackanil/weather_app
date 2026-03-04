from sqlalchemy import Column, Integer, String, Float, DateTime
from datetime import datetime
from app.db import Base


class WeatherQuery(Base):
    __tablename__ = "weather_queries"

    id = Column(Integer, primary_key=True, index=True)
    city = Column(String(128), index=True, nullable=False)
    temperature = Column(Float)
    description = Column(String(255))
    humidity = Column(Integer)
    wind_speed = Column(Float)
    timestamp = Column(DateTime, default=datetime.utcnow)
