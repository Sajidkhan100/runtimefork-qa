import json, threading, unittest
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from http.server import ThreadingHTTPServer
from runtimefork.server import Handler
class HttpTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
        cls.t=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.t.start()
        cls.base=f'http://127.0.0.1:{cls.server.server_port}'
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown(); cls.server.server_close();cls.t.join()
    def get(self,path): return urlopen(self.base+path,timeout=5)
    def post(self,payload): return urlopen(Request(self.base+'/api/answer',data=json.dumps(payload).encode(),headers={'Content-Type':'application/json'}),timeout=5)
    def test_health(self):
        with self.get('/health') as r: self.assertEqual(json.load(r)['status'],'ok')
    def test_ui(self):
        with self.get('/') as r: self.assertIn(b'RuntimeFork QA',r.read())
    def test_answer(self):
        with self.post({'query':'itertools.batched','version':'3.12'}) as r: self.assertTrue(json.load(r)['indexed'])
    def test_clarification(self):
        with self.post({'query':'itertools.batched'}) as r: self.assertEqual(json.load(r)['status'],'clarify_version')
    def test_invalid(self):
        with self.assertRaises(HTTPError) as caught: self.post({'query':'math.isqrt','version':'99'})
        self.assertEqual(caught.exception.code,400)
    def test_not_found(self):
        with self.assertRaises(HTTPError) as caught: self.get('/missing')
        self.assertEqual(caught.exception.code,404)
if __name__=='__main__': unittest.main()
