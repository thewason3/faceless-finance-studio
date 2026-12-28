from playwright.sync_api import sync_playwright
import sys,base64,json,time,shutil,os,threading,http.server
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1])
class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 page=b.new_page();page.on('pageerror',lambda x:print(x,file=sys.stderr));page.goto('http://127.0.0.1:%d/?w=%s'%(server.server_port,sys.argv[1]));page.wait_for_function('!!window.draw',timeout=90000)
 movie=sys.argv[2]=='movie'
 ts=[str(j/30) for j in range(int(sys.argv[3]),int(sys.argv[4]))] if movie else sys.argv[2:]
 start=time.time()
 for i,v in enumerate(ts):
  data=base64.b64decode(page.evaluate('t=>draw(t)',float(v)).split(',')[1])
  if movie:sys.stdout.buffer.write(data)
  else:open('/tmp/v3b'+v+'.jpg','wb').write(data)
  if i%48==0 or i==len(ts)-1:print(i,time.time()-start,file=sys.stderr)
 b.close()
