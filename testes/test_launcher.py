import unittest,sys,tempfile,subprocess
from pathlib import Path
from unittest.mock import patch,MagicMock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'launcher'))
from lifecycle import DockerLifecycle
class LauncherTest(unittest.TestCase):
 def test_start_checks_health_and_exit_uses_down_without_deleting_volumes(self):
  with tempfile.TemporaryDirectory() as tmp:
   manager=DockerLifecycle(Path(tmp));response=MagicMock();response.__enter__.return_value.read.return_value=b'{"ok":true}'
   with patch('lifecycle.subprocess.run') as run,patch('lifecycle.urllib.request.urlopen',return_value=response):
    manager.start();manager.stop();commands=[call.args[0] for call in run.call_args_list]
   self.assertEqual(commands[0][-3:],['up','-d','--no-build']);self.assertEqual(commands[-1][-3:],['down','--timeout','15']);self.assertNotIn('--volumes',commands[-1])
 def test_missing_image_builds_before_starting(self):
  with tempfile.TemporaryDirectory() as tmp:
   manager=DockerLifecycle(Path(tmp));response=MagicMock();response.__enter__.return_value.read.return_value=b'{"ok":true}'
   with patch.object(manager,'compose',side_effect=[subprocess.CalledProcessError(1,'docker'),None]) as compose,patch('lifecycle.urllib.request.urlopen',return_value=response):manager.start()
   self.assertEqual(compose.call_args_list[-1].args,('up','-d','--build'))
 def test_shutdown_failure_is_reported(self):
  with tempfile.TemporaryDirectory() as tmp:
   with patch('lifecycle.subprocess.run',side_effect=subprocess.CalledProcessError(1,'docker')):
    with self.assertRaises(subprocess.CalledProcessError):DockerLifecycle(Path(tmp)).stop()
if __name__=='__main__':unittest.main()
