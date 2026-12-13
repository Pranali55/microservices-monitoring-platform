from sqlalchemy import desc,func
from fastapi import HTTPException
from . import models,monitor
def check(db,service):
    if not service.enabled: raise HTTPException(409,"Monitoring is disabled")
    old=service.current_status
    result=monitor.probe(service)
    row=models.Check(service_id=service.id,**result)
    db.add(row); service.current_status=result["status"]
    if old not in ("unknown",result["status"]):
        db.add(models.Incident(service_id=service.id,previous_status=old,current_status=result["status"],message=f"Service changed from {old} to {result['status']}"))
    db.commit(); db.refresh(row); return row
def dashboard(db):
    total=db.query(models.Service).count()
    healthy=db.query(models.Service).filter_by(current_status="healthy",enabled=True).count()
    down=db.query(models.Service).filter_by(current_status="down",enabled=True).count()
    n=db.query(models.Check).count()
    avg=db.query(func.avg(models.Check.response_time_ms)).scalar() or 0
    states=db.query(models.Check.status).all()
    uptime=round(sum(1 for (s,) in states if s=="healthy")/n*100,2) if n else 0
    return {"total_services":total,"healthy_services":healthy,"down_services":down,"unknown_services":total-healthy-down,"total_checks":n,"average_response_ms":round(avg,2),"observed_uptime_percent":uptime}
def seed(db):
    if db.query(models.Service).count(): return
    db.add_all([models.Service(name="Demo Catalog API",base_url="http://127.0.0.1:8000",health_path="/demo/catalog/health"),
                models.Service(name="Demo Orders API",base_url="http://127.0.0.1:8000",health_path="/demo/orders/health")])
    db.commit()
