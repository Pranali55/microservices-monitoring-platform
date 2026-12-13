import time,httpx
def probe(service):
    url=service.base_url.rstrip("/") + service.health_path
    start=time.perf_counter()
    try:
        with httpx.Client(timeout=service.timeout_seconds,follow_redirects=True) as c: r=c.get(url)
        ms=round((time.perf_counter()-start)*1000,2)
        ok=r.status_code==service.expected_status
        return {"status":"healthy" if ok else "down","http_status":r.status_code,"response_time_ms":ms,"error_message":"" if ok else f"Expected {service.expected_status}, got {r.status_code}"}
    except httpx.TimeoutException:
        return {"status":"down","http_status":None,"response_time_ms":round((time.perf_counter()-start)*1000,2),"error_message":"Health check timed out"}
    except httpx.RequestError as e:
        return {"status":"down","http_status":None,"response_time_ms":round((time.perf_counter()-start)*1000,2),"error_message":str(e)[:250]}
