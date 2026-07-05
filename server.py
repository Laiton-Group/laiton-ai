import json, os, socket, threading, time, urllib.request, urllib.error

PORT = int(os.environ.get("PORT", 8000))
GH_TOKEN = os.environ.get("GH_TOKEN", "")
AI_URL = "https://models.inference.ai.azure.com/chat/completions"

HTML = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>LAITON AI</title><style>
*{margin:0;padding:0;box-sizing:border-box}
body{background:#0d0d14;font-family:system-ui,monospace;color:#c8d0e0;height:100vh;display:flex;flex-direction:column}
h1{font-size:11px;font-weight:400;letter-spacing:4px;color:rgba(255,255,255,.05);padding:12px 20px;border-bottom:1px solid rgba(255,255,255,.03)}
#ch{flex:1;overflow-y:auto;padding:8px 16px}
.w{text-align:center;padding:60px 20px 20px;color:rgba(255,255,255,.03)}
.w h2{font-size:20px;font-weight:300;letter-spacing:8px}
.w p{font-size:7px;letter-spacing:3px;margin-top:4px}
.w .h{display:flex;flex-wrap:wrap;gap:6px;justify-content:center;margin-top:20px}
.w .h span{padding:5px 12px;border:1px solid rgba(255,255,255,.04);font-size:7px;letter-spacing:2px;cursor:pointer;color:rgba(255,255,255,.04)}
.w .h span:hover{border-color:rgba(0,212,170,.1);color:rgba(0,212,170,.2)}
.m{padding:6px 0;display:flex;gap:10px;animation:f .3s}
@keyframes f{from{opacity:0;transform:translateY(4px)}to{opacity:1;transform:none}}
.m .n{font-size:6px;color:rgba(255,255,255,.03);letter-spacing:2px;text-transform:uppercase;margin-bottom:2px}
.m .t{font-size:10px;line-height:1.6;color:rgba(255,255,255,.5);font-weight:300;white-space:pre-wrap}
#in{padding:10px 16px 14px;border-top:1px solid rgba(255,255,255,.03);display:flex;gap:6px}
#in textarea{flex:1;background:rgba(255,255,255,.01);border:1px solid rgba(255,255,255,.04);color:#c8d0e0;font-family:inherit;font-size:9px;padding:8px 12px;resize:none;height:36px}
#in textarea:focus{outline:none;border-color:rgba(0,212,170,.1)}
#in button{width:36px;height:36px;background:rgba(0,212,170,.05);border:1px solid rgba(0,212,170,.08);color:#00d4aa;cursor:pointer;font-size:14px}
#in button:disabled{opacity:.1}
#st{position:fixed;top:14px;right:20px;font-size:6px;letter-spacing:2px;color:rgba(255,255,255,.03)}
#st .d{display:inline-block;width:4px;height:4px;border-radius:50%;margin-right:4px}
::-webkit-scrollbar{width:2px}
::-webkit-scrollbar-thumb{background:rgba(255,255,255,.01)}
</style></head><body>
<h1>LAITON AI <span id="st"><span class="d" id="sd"></span><span id="stx">connecting</span></span></h1>
<div id="ch"></div>
<div id="in"><textarea id="inp" rows="1" placeholder="Ask anything..."></textarea><button id="sbtn">→</button></div>
<script>
const A='/api/ai/generate';let r=false;
async function x(){try{let e=await fetch(A,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({prompt:'ping',max_tokens:1})}),d=await e.json();r=!d.error;document.getElementById('sd').style.background=r?'#00d4aa':'rgba(255,50,50,.3)';document.getElementById('stx').textContent=r?'live':'error';if(!r)setTimeout(x,2000)}catch(e){r=false;document.getElementById('sd').style.background='rgba(255,50,50,.3)';document.getElementById('stx').textContent='offline';setTimeout(x,3000)}}
function w(){document.getElementById('ch').innerHTML='<div class="w"><h2>LAITON AI</h2><p>gpt-4o-mini</p><div class="h"><span onclick="q(\'Tell me about LAITON\')">about</span><span onclick="q(\'Write a poem\')">poem</span><span onclick="q(\'Explain something\')">explain</span></div></div>'}
function q(t){document.getElementById('inp').value=t;s()}
async function s(){const n=document.getElementById('inp'),t=n.value.trim();if(!t)return;n.value='';document.getElementById('sbtn').disabled=true;const w=document.querySelector('.w');if(w)w.remove();M('user',t);const th=document.getElementById('ch'),d=document.createElement('div');d.className='m';d.id='t';d.innerHTML='<div class="c"><div class="n">AI</div><div class="t" style="color:rgba(255,255,255,.1)">thinking<span class="o"></span></div></div>';th.appendChild(d);th.scrollTop=th.scrollHeight;let o=0;const iv=setInterval(()=>{o=(o+1)%4;if(d.querySelector('.o'))d.querySelector('.o').textContent='.'.repeat(o)},400);try{let resp=r?await(await fetch(A,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({prompt:t,max_tokens:300,temperature:0.8})})).json().then(d=>d.generated_text||'...'):'offline';clearInterval(iv);d.remove();M('assistant',resp)}catch(e){clearInterval(iv);d.remove();M('assistant','Error')}document.getElementById('sbtn').disabled=false}
function M(r,t){const c=document.getElementById('ch'),d=document.createElement('div');d.className='m';let x=t.replace(/</g,'&lt;').replace(/>/g,'&gt;');x=x.replace(/\n/g,'<br>');d.innerHTML='<div class="c"><div class="n">'+(r==='user'?'YOU':'AI')+'</div><div class="t">'+x+'</div></div>';c.appendChild(d);c.scrollTop=c.scrollHeight}
w();x();document.getElementById('inp').addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();s()}});document.getElementById('sbtn').onclick=s;
</script></body></html>"""

srv = socket.socket()
srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
srv.bind(("0.0.0.0", PORT))
srv.listen(64)
print(f"LAITON AI server on :{PORT}", flush=True)

def handle(c, d):
    try:
        line = d.split(b"\r\n", 1)[0].decode()
        method, path, _ = line.split(" ", 2)
        body = b""
        if method in ("POST", "PUT"):
            h, _, b = d.partition(b"\r\n\r\n")
            body = b
        if method == "OPTIONS":
            c.sendall(b"HTTP/1.1 204\r\nAccess-Control-Allow-Origin: *\r\nAccess-Control-Allow-Methods: GET, POST, OPTIONS\r\nAccess-Control-Allow-Headers: Content-Type\r\nContent-Length: 0\r\n\r\n")
            return
        if path == "/" and method == "GET":
            d = HTML.encode()
            c.sendall(f"HTTP/1.1 200\r\nContent-Type: text/html; charset=utf-8\r\nContent-Length: {len(d)}\r\n\r\n".encode() + d)
        elif path == "/health" and method == "GET":
            c.sendall(b"HTTP/1.1 200\r\nContent-Length: 2\r\n\r\nok")
        elif path == "/api/ai/generate" and method == "POST":
            j = json.loads(body.decode())
            prompt = j.get("prompt", "").strip()
            if not prompt:
                r = json.dumps({"error": "empty"}).encode()
                c.sendall(f"HTTP/1.1 400\r\nContent-Type: application/json\r\nContent-Length: {len(r)}\r\n\r\n".encode() + r)
                return
            payload = json.dumps({
                "model": "gpt-4o-mini",
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": min(int(j.get("max_tokens", 150)), 500),
                "temperature": float(j.get("temperature", 0.7))
            }).encode()
            req = urllib.request.Request(AI_URL, data=payload, headers={
                "Authorization": f"Bearer {GH_TOKEN}",
                "Content-Type": "application/json"
            })
            resp = urllib.request.urlopen(req, timeout=30)
            data = json.loads(resp.read())
            text = data.get("choices", [{}])[0].get("message", {}).get("content", "")
            r = json.dumps({"generated_text": text}).encode()
            c.sendall(f"HTTP/1.1 200\r\nAccess-Control-Allow-Origin: *\r\nContent-Type: application/json\r\nContent-Length: {len(r)}\r\n\r\n".encode() + r)
        else:
            c.sendall(b"HTTP/1.1 404\r\nContent-Length: 0\r\n\r\n")
    except Exception as e:
        try:
            r = json.dumps({"error": str(e)}).encode()
            c.sendall(f"HTTP/1.1 500\r\nContent-Type: application/json\r\nContent-Length: {len(r)}\r\n\r\n".encode() + r)
        except: pass
    try: c.close()
    except: pass

while True:
    try:
        c, a = srv.accept()
        d = c.recv(8192)
        threading.Thread(target=handle, args=(c, d), daemon=True).start()
    except:
        pass
