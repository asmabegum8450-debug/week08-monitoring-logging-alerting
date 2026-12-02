import json, time, uuid, traceback
from datetime import datetime, timezone
from flask import Flask, request, g, jsonify, Response
from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST
app = Flask(__name__)
requests = Counter('http_requests_total','Completed HTTP requests',['method','route','status'])
latency = Histogram('http_request_duration_seconds','Request duration',['method','route'],buckets=(.01,.05,.1,.25,.5,1,2,5))
active = Gauge('http_active_requests','Active API requests')
@app.before_request
def start():
    g.tracked = request.path != '/metrics'
    if g.tracked:
        g.start = time.monotonic(); g.rid = str(uuid.uuid4()); active.inc()
@app.after_request
def finish(response):
    if g.get('tracked'):
        route = request.url_rule.rule if request.url_rule else 'unmatched'
        method = request.method if request.method in ('GET','POST','PUT','PATCH','DELETE','HEAD','OPTIONS') else 'OTHER'
        duration = time.monotonic()-g.start
        requests.labels(method,route,str(response.status_code)).inc()
        latency.labels(method,route).observe(duration)
        record = dict(timestamp=datetime.now(timezone.utc).isoformat(),level='ERROR' if response.status_code>=500 else 'WARN' if response.status_code>=400 else 'INFO',method=method,path=request.path,route=route,status_code=response.status_code,correlationId=g.rid,duration_ms=round(duration*1000,2))
        if g.get('stack'): record['stack_trace']=g.stack
        print(json.dumps(record),flush=True)
        response.headers['X-Request-ID']=g.rid
    return response
@app.teardown_request
def cleanup(error):
    if g.get('tracked'): active.dec()
@app.errorhandler(Exception)
def error(exc):
    from werkzeug.exceptions import HTTPException
    if isinstance(exc,HTTPException): return exc
    g.stack=traceback.format_exc()
    return jsonify(error='Synthetic or unexpected server error'),500
@app.get('/')
def home(): return '<h1>Week 08 Observability</h1><a href="/api/fast">Fast</a> | <a href="/api/slow">Slow</a> | <a href="/api/error">Error</a> | <a href="/metrics">Metrics</a>'
@app.get('/api/fast')
def fast(): return jsonify(status='ok')
@app.get('/api/slow')
def slow(): time.sleep(.8); return jsonify(status='slow')
@app.get('/api/error')
def fail(): raise RuntimeError('Intentional synthetic incident')
@app.get('/metrics')
def metrics(): return Response(generate_latest(),content_type=CONTENT_TYPE_LATEST)
