from pydantic import BaseModel,Field,ConfigDict,field_validator
from typing import Optional
class ServiceCreate(BaseModel):
    name:str=Field(min_length=2,max_length=120)
    base_url:str=Field(min_length=8,max_length=500)
    health_path:str="/health"
    expected_status:int=Field(default=200,ge=100,le=599)
    timeout_seconds:float=Field(default=3,gt=0,le=30)
    @field_validator("health_path")
    @classmethod
    def slash(cls,v): return v if v.startswith("/") else "/"+v
class ServiceOut(BaseModel):
    model_config=ConfigDict(from_attributes=True)
    id:int
    name:str
    base_url:str
    health_path:str
    expected_status:int
    timeout_seconds:float
    enabled:bool
    current_status:str
class CheckOut(BaseModel):
    model_config=ConfigDict(from_attributes=True)
    id:int
    service_id:int
    status:str
    http_status:Optional[int]
    response_time_ms:Optional[float]
    error_message:str
