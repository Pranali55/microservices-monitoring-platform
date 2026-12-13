def test_health_and_seeded_services(client):
    assert client.get('/health').json()['status']=='ok'
    assert len(client.get('/api/services').json())==2
def test_register_service_normalizes_health_path(client):
    r=client.post('/api/services',json={"name":"Payments API","base_url":"http://localhost:9001","health_path":"health"})
    assert r.status_code==201 and r.json()['health_path']=='/health'
def test_probe_records_state_and_incident(client,monkeypatch):
    import app.services as svc
    monkeypatch.setattr(svc.monitor,'probe',lambda s:{"status":"healthy","http_status":200,"response_time_ms":12.5,"error_message":""})
    sid=client.get('/api/services').json()[0]['id']
    assert client.post(f'/api/services/{sid}/check').json()['status']=='healthy'
    monkeypatch.setattr(svc.monitor,'probe',lambda s:{"status":"down","http_status":503,"response_time_ms":22.0,"error_message":"unavailable"})
    assert client.post(f'/api/services/{sid}/check').json()['status']=='down'
    assert len(client.get('/api/incidents').json())==1
def test_bulk_check(client,monkeypatch):
    import app.services as svc
    monkeypatch.setattr(svc.monitor,'probe',lambda s:{"status":"healthy","http_status":200,"response_time_ms":5.0,"error_message":""})
    r=client.post('/api/checks/run')
    assert r.status_code==200 and r.json()['checked']==2
def test_toggle_and_delete(client):
    sid=client.get('/api/services').json()[0]['id']
    assert client.patch(f'/api/services/{sid}/toggle').json()['enabled'] is False
    assert client.delete(f'/api/services/{sid}').status_code==200
    assert client.get(f'/api/services/{sid}').status_code==404
