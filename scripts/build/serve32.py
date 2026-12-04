import http.server, socketserver, threading, functools, os, json
R = os.path.dirname(os.path.abspath(__file__))
plan = json.load(open(R + '/plan.json', encoding='utf-8'))
class Q(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True; request_queue_size = 256
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
for i, p in enumerate(plan, 1):
    h = functools.partial(H, directory=os.path.join(R, 'sites', p['key'], 'build'))
    threading.Thread(target=Q(('127.0.0.1', 9800 + i), h).serve_forever, daemon=True).start()
print('serving', flush=True)
threading.Event().wait()
