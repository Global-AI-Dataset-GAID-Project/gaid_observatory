"""Local preview server for the GAID Observatory (port 8080). Serves site/ and returns
site/404.html with status 404 for missing paths. Run: python3 -P code/serve.py
Text files (HTML, CSS, JS, JSON, SVG) are sent gzip-compressed, as a production host would send them, and
every file carries Last-Modified with Cache-Control: no-cache, so the browser keeps a copy but checks it
each time: an unchanged file comes back as 304 Not Modified, and an edited file is always fetched again."""
import http.server, os, functools, gzip, email.utils
ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'site')
ZIP_TYPES = ('.html', '.css', '.js', '.mjs', '.json', '.svg', '.txt', '.xml', '.csv')
_cache = {}
class H(http.server.SimpleHTTPRequestHandler):
    def send_error(self, code, message=None, explain=None):
        if code == 404:
            body = open(os.path.join(ROOT, '404.html'), 'rb').read()
            self.send_response(404); self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', str(len(body))); self.end_headers(); self.wfile.write(body); return
        super().send_error(code, message, explain)
    def end_headers(self):
        # files asked for with a build version (?v=...) never change under that address, so the browser keeps them;
        # everything else is checked on each visit
        self.send_header('Cache-Control', 'public, max-age=31536000, immutable' if 'v=' in self.path.partition('?')[2] else 'no-cache')
        super().end_headers()
    def send_head(self):
        path = self.translate_path(self.path)
        if os.path.isdir(path):
            idx = os.path.join(path, 'index.html')
            if os.path.isfile(idx) and self.path.split('?')[0].endswith('/'): path = idx
        if (os.path.isfile(path) and path.endswith(ZIP_TYPES)
                and 'gzip' in self.headers.get('Accept-Encoding', '')):
            st = os.stat(path); lm = email.utils.formatdate(st.st_mtime, usegmt=True)
            if self.headers.get('If-Modified-Since') == lm:
                self.send_response(304); self.send_header('Last-Modified', lm); self.end_headers(); return None
            key = (path, st.st_mtime_ns)
            if key not in _cache:
                _cache[key] = gzip.compress(open(path, 'rb').read(), 6)
            body = _cache[key]
            self.send_response(200); self.send_header('Content-Type', self.guess_type(path))
            self.send_header('Content-Encoding', 'gzip'); self.send_header('Vary', 'Accept-Encoding')
            self.send_header('Content-Length', str(len(body))); self.send_header('Last-Modified', lm); self.end_headers()
            import io; return io.BytesIO(body)
        return super().send_head()
    def log_message(self, *a): pass
http.server.ThreadingHTTPServer(('0.0.0.0', 8080), functools.partial(H, directory=ROOT)).serve_forever()
