"""로토무 AI 상담의 인터넷 배포용(Vercel). 근거 자료와 규칙은 server.py와 같고, 제미나이만 쓴다."""
import json, sys, time
from http.server import BaseHTTPRequestHandler
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import server
server.BACKEND = 'gemini'                      # 배포 서버에서는 Claude Code를 부르지 않는다
WINDOW, PER_IP, TOTAL = 60, 6, 20              # 무료 한도를 아끼려고 1분에 한 사람 6번, 서버 하나당 20번까지
seen = []


def allowed(ip):
    now = time.time()
    seen[:] = [x for x in seen if now - x[0] < WINDOW]
    if len(seen) >= TOTAL or sum(x[1] == ip for x in seen) >= PER_IP:
        return False
    seen.append((now, ip))
    return True


class handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def fail(self, code):
        self.send_response(code)
        self.send_header('Content-Length', '0')
        self.end_headers()

    def do_GET(self):
        self.fail(405)

    def do_POST(self):
        h = self.headers
        # 다른 사이트가 몰래 한도를 쓰지 못하게 우리 페이지에서 온 요청만 받는다
        host = h.get('x-forwarded-host') or h.get('Host')
        if h.get('Origin') != f'https://{host}' or h.get('Content-Type') != 'application/json':
            return self.fail(403)
        try:
            n = int(h.get('Content-Length') or 0)
            if not 0 < n <= 60000:
                raise ValueError
            q = server.clean(json.loads(self.rfile.read(n)))
        except (ValueError, KeyError, TypeError, AttributeError):
            return self.fail(400)
        if q.get('own') is True:               # 자기 키를 쓰는 방문자: 보낼 내용만 준다. 키는 받지 않는다
            b = server.own(q)
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Content-Length', str(len(b)))
            self.send_header('Cache-Control', 'no-store')
            self.end_headers()
            self.wfile.write(b)
            return
        if not allowed((h.get('x-real-ip') or '?')):
            return self.fail(429)
        self.send_response(200)
        self.send_header('Content-Type', 'application/x-ndjson; charset=utf-8')
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        g = server.answer(q)
        try:
            for x in g:
                self.wfile.write((json.dumps(x, ensure_ascii=False) + '\n').encode())
                self.wfile.flush()
        except OSError:
            pass                               # 사용자가 창을 닫음
        finally:
            g.close()
