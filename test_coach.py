import io, json, os, threading, unittest
from unittest.mock import patch
from http.server import ThreadingHTTPServer
from urllib.request import urlopen, Request
from urllib.error import HTTPError
from coach import CoachError, EXERCISES, STAGES, demo_hint, ai_hint, make_hint, syntax_observation
from app import Handler

def payload(**kw):
    return {"mode":"demo","exercise":"even-sum","stage":0,"reflection":"I am unsure about the loop.","code":"def f():\n    pass",**kw}

class EngineTests(unittest.TestCase):
    def test_all_exercises_and_stages(self):
        for ex in EXERCISES:
            hints=[demo_hint(payload(exercise=ex,stage=i)) for i in range(4)]
            self.assertEqual(len({h["hint"] for h in hints}),4)
            self.assertEqual([h["stage"] for h in hints],list(STAGES))
    def test_invalid_input(self):
        for p in [None,[],payload(stage=-1),payload(stage=True),payload(reflection=""),payload(code="x"*12001)]:
            with self.subTest(p=type(p)),self.assertRaises(CoachError):make_hint(p)
    def test_syntax(self):
        self.assertIn("line 1",syntax_observation("def f("))
        self.assertIn("no explicit loop",syntax_observation("x=1"))
        self.assertEqual("",syntax_observation("for n in []: pass"))
    def test_ai_consent(self):
        with patch.dict(os.environ,{"OPENAI_API_KEY":"test-only"}),self.assertRaises(CoachError):
            ai_hint(payload(mode="ai",problem="reverse a list"))
    def test_ai_mock(self):
        def opener(req,timeout):
            data=json.loads(req.data);self.assertFalse(data["store"]);self.assertIn("Socratic",data["messages"][0]["content"])
            return io.BytesIO(json.dumps({"choices":[{"message":{"content":"Which order should you visit items?"}}]}).encode())
        with patch.dict(os.environ,{"OPENAI_API_KEY":"test-only"}):
            result=ai_hint(payload(mode="ai",problem="reverse a list",consent=True),opener=opener)
        self.assertEqual("ai",result["mode"])
    def test_ai_blocks_code(self):
        def opener(req,timeout):
            return io.BytesIO(json.dumps({"choices":[{"message":{"content":"def f(): pass"}}]}).encode())
        with patch.dict(os.environ,{"OPENAI_API_KEY":"test-only"}),self.assertRaises(CoachError):
            ai_hint(payload(mode="ai",problem="reverse a list",consent=True),opener=opener)

class HttpTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=ThreadingHTTPServer(("127.0.0.1",0),Handler)
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()
        cls.url=f"http://127.0.0.1:{cls.server.server_port}"
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown();cls.server.server_close();cls.thread.join()
    def test_config_and_index(self):
        with urlopen(self.url) as r:self.assertIn(b"HintCoach",r.read())
        with urlopen(self.url+"/api/config") as r:
            cfg=json.load(r);self.assertEqual(3,len(cfg["exercises"]));self.assertNotIn("hints",cfg["exercises"]["even-sum"])
    def test_hint_endpoint(self):
        req=Request(self.url+"/api/hint",data=json.dumps(payload()).encode(),headers={"Content-Type":"application/json"})
        with urlopen(req) as r:self.assertEqual("demo",json.load(r)["mode"])
    def test_foreign_origin(self):
        req=Request(self.url+"/api/hint",data=b"{}",headers={"Content-Type":"application/json","Origin":"https://other.example"})
        with self.assertRaises(HTTPError) as exc:urlopen(req)
        self.assertEqual(403,exc.exception.code)
