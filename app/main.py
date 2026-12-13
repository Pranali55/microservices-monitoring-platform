from contextlib import asynccontextmanager
from fastapi import FastAPI,Depends,HTTPException,Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from sqlalchemy import desc
from .database import Base,engine,get_db
from . import models,schemas,services
Base.metadata.create_all(bind=engine)
@asynccontextmanager
async def lifespan(app):
    db=next(get_db())
    try: services.seed(db)
    finally: db.close()
    yield
app=FastAPI(title="Microservices Monitoring Platform",version="1.0.0",description="HTTP health checks, latency, service status and incident tracking.",lifespan=lifespan)
app.mount("/static",StaticFiles(directory="app/static"),name="static")
templates=Jinja2Templates(directory="app/templates")
@app.get("/",response_class=HTMLResponse)
def home(request:Request): return templates.TemplateResponse("index.html",{"request":request})
@app.get("/health")
def health(): return {"status":"ok","service":"monitoring-platform"}
@app.get("/demo/catalog/health")
def catalog(): return {"status":"healthy","service":"catalog-api"}
@app.get("/demo/orders/health")
def orders(): return {"status":"healthy","service":"orders-api"}
@app.get("/api/dashboard")
def stats(db:Session=Depends(get_db)): return services.dashboard(db)
@app.get("/api/services",response_model=list[schemas.ServiceOut])
def list_services(db:Session=Depends(get_db)): return db.query(models.Service).order_by(models.Service.name).all()
@app.post("/api/services",response_model=schemas.ServiceOut,status_code=201)
def add_service(data:schemas.ServiceCreate,db:Session=Depends(get_db)):
    x=models.Service(**data.model_dump());db.add(x);db.commit();db.refresh(x);return x
@app.get("/api/services/{sid}")
def detail(sid:int,db:Session=Depends(get_db)):
    s=db.get(models.Service,sid)
    if not s: raise HTTPException(404,"Service not found")
    c=db.query(models.Check).filter_by(service_id=sid).order_by(desc(models.Check.checked_at)).limit(30).all()
    return {"service":schemas.ServiceOut.model_validate(s),"checks":[schemas.CheckOut.model_validate(x) for x in c]}
@app.get("/api/services/{sid}/checks",response_model=list[schemas.CheckOut])
def history(sid:int,db:Session=Depends(get_db)):
    if not db.get(models.Service,sid): raise HTTPException(404,"Service not found")
    return db.query(models.Check).filter_by(service_id=sid).order_by(desc(models.Check.checked_at)).limit(100).all()
@app.post("/api/services/{sid}/check",response_model=schemas.CheckOut)
def run_one(sid:int,db:Session=Depends(get_db)):
    s=db.get(models.Service,sid)
    if not s: raise HTTPException(404,"Service not found")
    return services.check(db,s)
@app.post("/api/checks/run")
def run_all(db:Session=Depends(get_db)):
    result=[]
    for s in db.query(models.Service).filter_by(enabled=True).all():
        c=services.check(db,s);result.append({"service_id":s.id,"service_name":s.name,"status":c.status,"http_status":c.http_status,"response_time_ms":c.response_time_ms})
    return {"checked":len(result),"results":result}
@app.get("/api/incidents")
def incidents(db:Session=Depends(get_db)):
    rows=db.query(models.Incident).order_by(desc(models.Incident.created_at)).limit(100).all()
    return [{"id":x.id,"service_id":x.service_id,"service_name":x.service.name,"previous_status":x.previous_status,"current_status":x.current_status,"message":x.message,"created_at":x.created_at.isoformat()} for x in rows]
@app.patch("/api/services/{sid}/toggle")
def toggle(sid:int,db:Session=Depends(get_db)):
    s=db.get(models.Service,sid)
    if not s: raise HTTPException(404,"Service not found")
    s.enabled=not s.enabled;db.commit();return {"id":s.id,"enabled":s.enabled}
@app.delete("/api/services/{sid}")
def delete(sid:int,db:Session=Depends(get_db)):
    s=db.get(models.Service,sid)
    if not s: raise HTTPException(404,"Service not found")
    db.delete(s);db.commit();return {"message":"Service removed"}
