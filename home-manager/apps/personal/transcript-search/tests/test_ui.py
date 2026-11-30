"""Exercise the actual fzf UI inside a terminal, without launching a player."""
import fcntl
import os
from pathlib import Path
import pty
import re
import select
import shutil
import signal
import struct
import sys
import tempfile
import termios
import time
import unittest


@unittest.skipUnless(shutil.which('fzf') and shutil.which('rg'), 'requires fzf and rg')
class TerminalTests(unittest.TestCase):
    def test_search_workflow(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            transcripts = root / 'Text library'
            videos = root / 'Video library'
            for folder in ('a', 'b'):
                (transcripts / folder).mkdir(parents=True)
                (videos / folder).mkdir(parents=True)
                (transcripts / folder / 'lecture.txt').write_text(f'[00:00:01] memory {folder}\n')
                (videos / folder / 'lecture.mp4').touch()
            (transcripts / 'a' / 'Live Clinic 48.txt').write_text('[00:00:15] Opening remarks\n')
            (videos / 'a' / 'Live Clinic 48.mkv').touch()
            install = root / "Tester's search (portable)"
            install.mkdir()
            script = install / 'search'
            shutil.copyfile(Path(__file__).resolve().parents[1] / 'search', script)
            (install / '.env').write_text(f'TRANSCRIPT_ROOT="../{transcripts.name}"\nVIDEO_ROOT="../{videos.name}"\n')
            player = root / 'player'
            log = root / 'opened'
            player.write_text(f'#!{sys.executable}\nimport sys\nfrom pathlib import Path\nPath({str(log)!r}).write_text(repr(sys.argv))\n')
            player.chmod(0o755)
            pid, fd = pty.fork()
            if pid == 0:
                fcntl.ioctl(0, termios.TIOCSWINSZ, struct.pack('HHHH', 40, 200, 0, 0))
                os.chdir(root)
                os.environ.pop('TRANSCRIPT_ROOT', None)
                os.environ.pop('VIDEO_ROOT', None)
                os.environ.update(MPV_BIN=str(player), SHELL='/invalid',
                                  TERM='xterm-256color', FZF_DEFAULT_OPTS='', FZF_DEFAULT_OPTS_FILE='/dev/null')
                os.execv(sys.executable, [sys.executable, str(script)])

            def exchange(keys=b'', wait=0.5):
                os.write(fd, keys)
                output = b''
                deadline = time.monotonic() + wait
                while time.monotonic() < deadline:
                    if select.select([fd], [], [], 0.03)[0]:
                        try:
                            data = os.read(fd, 65536)
                        except OSError:
                            break
                        output += data
                        if b'\x1b[6n' in data:
                            os.write(fd, b'\x1b[1;1R')
                        if b'\x1b[?2004$p' in data:
                            os.write(fd, b'\x1b[?2004;2$y')
                return re.sub(rb'\x1b\[[0-?]*[ -/]*[@-~]', b'', output).decode(errors='replace')

            try:
                self.assertIn('Regex>', exchange(wait=1.5))
                self.assertIn('memory a', exchange(b'/memory/gi'))
                exchange(b'\r')
                self.assertTrue(log.exists(), 'RET should launch the player')
                self.assertIn('lecture.mp4', log.read_text())
                self.assertIn('Literal>', exchange(b'\x0c'))
                self.assertIn('No matches', exchange(b'\x15nothing'))
                self.assertIn('memory a', exchange(b'\x15memory'))
                exchange(b'\x01\x0b')  # C-a C-k: kill query to the end.
                self.assertIn('memory a', exchange(b'\x19'))  # C-y restores it.
                self.assertIn('Directories>', exchange(b'\x1bs', wait=2))
                exchange(b'b')
                self.assertIn('Scope: b', exchange(b'\r'))
                exchange(b'\r')
                self.assertIn(str(videos / 'b' / 'lecture.mp4'), log.read_text())
                self.assertIn('M-x', exchange(b'\x1bx', wait=1.5))
                exchange(b'all-directories')
                self.assertIn('Scope: all directories', exchange(b'\r'))
                self.assertIn('Directories>', exchange(b'\x1bs', wait=2))
                exchange(b'\x0e\t\t')  # Move past All directories and mark a and b.
                self.assertIn('Scope: a, b', exchange(b'\r'))
                self.assertIn('Directories>', exchange(b'\x1bs', wait=2))
                exchange(b'no such directory')
                self.assertIn('Scope: all directories', exchange(b'\x1ba'))
                concepts = exchange(b'\x12')
                self.assertIn('Concepts>', concepts)
                self.assertIn('No concept index', concepts)
                self.assertIn('memory a', exchange(b'\x14'))
                self.assertIn('Keys>', exchange(b'\x08', wait=1.5))
                exchange(b'k')
                exchange(b'\x1b')
                self.assertIn('M-x', exchange(b'\x1bx', wait=1.5))
                exchange(b'literal')
                self.assertIn('Literal>', exchange(b'\r'))
                self.assertIn('Titles>', exchange(b'\x1bt'))
                self.assertIn('Live Clinic 48', exchange(b'\x15live clinic 48'))
                exchange(b'\r')
                self.assertIn(str(videos / 'a' / 'Live Clinic 48.mkv'), log.read_text())
                self.assertIn('--start=0', log.read_text())
                self.assertIn('Directories>', exchange(b'\x1bs', wait=2))
                exchange(b'b')
                self.assertIn('Scope: b', exchange(b'\r'))
                self.assertNotIn('Live Clinic 48', exchange(b'\x15live clinic 48'))
            finally:
                exchange(b'\x07', wait=0.2)
                try:
                    os.kill(pid, signal.SIGTERM)
                except ProcessLookupError:
                    pass
                os.waitpid(pid, 0)
                os.close(fd)
