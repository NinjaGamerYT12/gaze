import unittest
import tempfile
import pathlib
import asyncio
from gaze.core.interceptor import WorkspaceTools

class TestWorkspaceToolsInterception(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.tools = WorkspaceTools(timeout_seconds=5)
        self.tools.workspace = pathlib.Path(self.temp_dir.name).resolve()
        self.loop = asyncio.get_event_loop()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_file_write_and_read_mechanisms(self):
        async def run_test():
            write_status = await self.tools.write_file("src/module.py", "print('gaze testing verification payload')")
            self.assertIn("Success", write_status)
            
            content = await self.tools.read_file("src/module.py")
            self.assertEqual(content, "print('gaze testing verification payload')")
            
        self.loop.run_until_complete(run_test())

    def test_sandbox_egress_security_boundaries(self):
        async def run_security_test():
            with self.assertRaises(PermissionError):
                await self.tools.read_file("../../../etc/passwd")
        self.loop.run_until_complete(run_security_test())

    def test_command_execution_timeout_trapping(self):
        async def run_timeout_test():
            code, stdout, stderr = await self.tools.run_command("python3 -c 'import time; time.sleep(10)'")
            self.assertEqual(code, -9)
            self.assertIn("timed out", stderr)
        self.loop.run_until_complete(run_timeout_test())

if __name__ == "__main__":
    unittest.main()
