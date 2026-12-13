from datetime import datetime,timezone
from sqlalchemy import Column,Integer,String,Float,DateTime,ForeignKey,Text,Boolean
from sqlalchemy.orm import relationship
from .database import Base
def now(): return datetime.now(timezone.utc).replace(tzinfo=None)
class Service(Base):
    __tablename__="services"
    id=Column(Integer,primary_key=True)
    name=Column(String(120),nullable=False)
    base_url=Column(String(500),nullable=False)
    health_path=Column(String(250),default="/health",nullable=False)
    expected_status=Column(Integer,default=200)
    timeout_seconds=Column(Float,default=3)
    enabled=Column(Boolean,default=True)
    current_status=Column(String(20),default="unknown")
    created_at=Column(DateTime,default=now)
    checks=relationship("Check",cascade="all, delete-orphan",back_populates="service")
class Check(Base):
    __tablename__="checks"
    id=Column(Integer,primary_key=True)
    service_id=Column(Integer,ForeignKey("services.id"),index=True)
    status=Column(String(20),nullable=False)
    http_status=Column(Integer,nullable=True)
    response_time_ms=Column(Float,nullable=True)
    error_message=Column(Text,default="")
    checked_at=Column(DateTime,default=now)
    service=relationship("Service",back_populates="checks")
class Incident(Base):
    __tablename__="incidents"
    id=Column(Integer,primary_key=True)
    service_id=Column(Integer,ForeignKey("services.id"),index=True)
    previous_status=Column(String(20))
    current_status=Column(String(20))
    message=Column(String(300))
    created_at=Column(DateTime,default=now)
    service=relationship("Service")
