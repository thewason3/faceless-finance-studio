from playwright.sync_api import sync_playwright
import os,base64,threading,http.server,shutil,numpy as np
from pathlib import Path
class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
os.chdir('../..')
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
p=Path('velocidad/carrera/cache');p.mkdir(exist_ok=True)
def save(k,v): (p/k).write_bytes(base64.b64decode(v.split(',')[-1]))
with sync_playwright() as api:
 b=api.chromium.launch(executable_path=shutil.which('chromium'))
 a=b.new_page();a.on('pageerror',lambda err:print(err,flush=True));a.goto('http://127.0.0.1:%d/velocidad/carrera/'%server.server_port);a.wait_for_function('!!window.sample',timeout=10000)
 v,i,atlas,N=a.evaluate('init()');print(N,flush=True)
 save('vert',v);save('idx',i);save('body.png',atlas)
 bones=[]
 for n in range(1514):
  mat,face,pt=a.evaluate('t=>sample(t)',n/30)
  save(str(n),mat);save(f'{n}.png',face);bones.append(pt)
  if n%300==0:print(n,pt[0],flush=True)
 np.save(p/'bones',bones)
