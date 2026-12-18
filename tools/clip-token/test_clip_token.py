"""Exercise the CLI without accessing a real clipboard."""
import os
from pathlib import Path
import runpy
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).with_name("clip-token").resolve()


class ClipboardTest(unittest.TestCase):
    def setUp(self):
        previous_mask = os.umask(0o077)
        os.umask(previous_mask)
        self.addCleanup(os.umask, previous_mask)
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve()
        self.directory = self.home / ".local/state/clip-token"

    def invoke(self, data, platform="linux", status=0):
        commands = {
            "linux": ["wl-paste", "--no-newline", "--type", "text"],
            "darwin": ["/usr/bin/pbpaste", "-Prefer", "txt"],
        }
        source = self.home / "sample"
        source.write_bytes(data)
        popen = subprocess.Popen

        def fake_clipboard(command, **kwargs):
            self.assertEqual(command, commands[platform])
            return popen(["/bin/sh", "-c", 'cat "$1"; exit "$2"', "sh",
                          str(source), str(status)], **kwargs)

        with patch.dict(os.environ, HOME=str(self.home)), patch.object(sys, "argv", [str(SCRIPT)]), \
                patch.object(sys, "platform", platform), patch.object(subprocess, "Popen", fake_clipboard), \
                patch.object(os, "write", side_effect=lambda fd, buf: len(buf)) as output:
            try:
                runpy.run_path(str(SCRIPT), run_name="__main__")
            except SystemExit:
                output.assert_not_called()
                raise
            output.assert_called_once()
            fd, line = output.call_args.args
            self.assertEqual(fd, 1)
            path = Path(os.fsdecode(line.rstrip(b"\n")))
            self.assertEqual(line, os.fsencode(path) + b"\n")
            self.assertEqual(path.parent, self.directory)
            return path

    def test_platforms_and_private_files(self):
        for platform in ("linux", "darwin"):
            first = self.invoke(b"sample-1\r\n", platform)
            second = self.invoke(b"sample-2", platform)
            self.assertNotEqual(first, second)
            self.assertEqual(first.read_bytes(), b"sample-1")
            self.assertEqual(second.read_bytes(), b"sample-2")
            self.assertEqual(stat.S_IMODE(first.stat().st_mode), 0o600)
            self.assertEqual(stat.S_IMODE(self.directory.stat().st_mode), 0o700)

    def test_output_failure_preserves_file(self):
        reader = self.home / "wl-paste"
        reader.write_text("#!/bin/sh\nprintf sample-only")
        reader.chmod(0o700)
        with open(os.devnull, "rb") as read_only:
            result = subprocess.run(
                [sys.executable, "-c",
                 "import runpy, sys; sys.platform = 'linux'; sys.argv = sys.argv[1:]; runpy.run_path(sys.argv[0], run_name='__main__')",
                 str(SCRIPT)],
                env={**os.environ, "HOME": str(self.home), "PATH": str(self.home)},
                stdout=read_only, stderr=subprocess.PIPE,
            )
        self.assertEqual(result.returncode, 1)
        saved, = self.directory.glob("token-*")
        self.assertEqual(saved.read_bytes(), b"sample-only")
        self.assertIn(os.fsencode(saved), result.stderr)
        self.assertNotIn(b"sample-only", result.stderr)

    def test_limit(self):
        data = b"x" * 16384
        self.assertEqual(self.invoke(data + b"\r\n").read_bytes(), data)

    def test_invalid_input(self):
        for data in (b"", b" ", b"a b", b"a\nb", b"a\n\n", b"\xff", b"x" * 16385, b"x" * 20000):
            with self.subTest(size=len(data)), self.assertRaises(SystemExit):
                self.invoke(data)
            self.assertFalse(self.directory.exists())

    def test_failed_reader(self):
        with self.assertRaises(SystemExit):
            self.invoke(b"partial", status=1)
        self.assertFalse(self.directory.exists())

    def test_unsafe_directory(self):
        self.directory.mkdir(parents=True)
        self.directory.chmod(0o755)
        with self.assertRaises(SystemExit):
            self.invoke(b"sample")
        self.assertEqual(list(self.directory.iterdir()), [])

    def test_symlink(self):
        self.directory.parent.mkdir(parents=True)
        self.directory.symlink_to(self.home)
        with self.assertRaises(SystemExit):
            self.invoke(b"sample")
        self.assertEqual(list(self.home.glob("token-*")), [])
