from pathlib import Path
from tempfile import TemporaryDirectory
from concurrent.futures import ThreadPoolExecutor
import unittest
from peer_wait import route

class Inbox(unittest.TestCase):
    def test_flow(self):
        with TemporaryDirectory() as tmp:
            def run(action,value=None,binding="A"):
                return route(Path(tmp).resolve(),action,binding,"m1",value,5)
            run("request","question")
            with self.assertRaises(ValueError):run("claim",binding="B")
            with ThreadPoolExecutor(3) as pool:
                waiting=pool.submit(run,"wait")
                both=[pool.submit(run,"claim") for _ in range(2)]
                self.assertEqual(sum(t.exception() is None for t in both),1)
                run("reply","result")
                self.assertIn("result",waiting.result())
            run("ack")
            self.assertEqual(run("status"),"ack")
            with self.assertRaises(FileExistsError):run("request","again")

if __name__=="__main__":unittest.main()
