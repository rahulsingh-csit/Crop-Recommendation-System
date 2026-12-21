"""Small local concurrency check on a temporary loopback server."""
from concurrent.futures import ThreadPoolExecutor
from threading import Thread
from time import perf_counter
from urllib.request import urlopen
from urllib.parse import urlencode
from waitress import create_server
import numpy as np
from app import app, _explain
import logging
logging.getLogger("waitress.queue").setLevel(logging.ERROR)
server=create_server(app,host="127.0.0.1",port=0,threads=4)
thread=Thread(target=server.run,daemon=True)
thread.start()
base=f"http://127.0.0.1:{server.effective_port}"
def fetch(i):
    payload=None if kind=='home' else urlencode(dict(Nitrogen=90,Phosporus=42,Potassium=43,Temperature=20.87,Humidity=82,Ph=6.5,Rainfall=202.93+(i/100 if kind=='unique' else 0))).encode()
    start=perf_counter()
    with urlopen(base+('/predict' if payload else '/'),payload,timeout=30) as r:
        data=r.read()
        assert r.status==200
        if payload: assert b'Rice illustration' in data
    return perf_counter()-start,len(data)
try:
    for kind,n in [('home',10),('unique',1),('unique',10),('repeat',10)]:
        _explain.cache_clear()
        fetch(-1)
        with ThreadPoolExecutor(max_workers=n) as pool:
            start=perf_counter()
            results=list(pool.map(fetch,range(40)))
            elapsed=perf_counter()-start
        times=[r[0] for r in results]
        print(kind,n,'clients, 40 OK, req/s',round(40/elapsed,1),'p95 ms',round(np.percentile(times,95)*1000),'bytes',results[0][1],flush=True)
finally:
    server.close()
