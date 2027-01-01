"""Offline CLI contract tests; no LibTV account or requests are needed."""
import contextlib
import io
import json
from pathlib import Path
import runpy
import sys
from types import ModuleType
import unittest
from unittest.mock import Mock, patch

SCRIPT = Path(__file__).resolve().parents[1] / "skills/libtv-skill/scripts/change_project.py"


class ChangeProjectTests(unittest.TestCase):
    def invoke(self, args, payload=None):
        common = ModuleType("_common")
        common.change_project = Mock(return_value={"projectUuid": "fixture"} if payload is None else payload)
        common.build_project_url = Mock(return_value="https://example.invalid/project/fixture")
        stdout = io.StringIO()
        stderr = io.StringIO()
        code = 0
        with patch.dict(sys.modules, {"_common": common}), patch.object(sys, "argv", [str(SCRIPT)] + args):
            with patch.object(sys, "path", list(sys.path)):
                with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                    try:
                        runpy.run_path(str(SCRIPT), run_name="__main__")
                    except SystemExit as exc:
                        code = exc.code
        return code, stdout.getvalue(), stderr.getvalue(), common

    def test_help_does_not_switch_project(self):
        for flag in ("--help", "-h"):
            with self.subTest(flag=flag):
                code, stdout, stderr, common = self.invoke([flag])
                self.assertEqual(code, 0)
                self.assertIn("usage:", stdout)
                self.assertEqual(stderr, "")
                common.change_project.assert_not_called()
                common.build_project_url.assert_not_called()

    def test_invalid_arguments_do_not_switch_project(self):
        for args in (["--unknown"], ["--project-id", "fixture"], ["fixture"]):
            with self.subTest(args=args):
                code, stdout, stderr, common = self.invoke(args)
                self.assertEqual(code, 2)
                self.assertEqual(stdout, "")
                self.assertIn("unrecognized arguments", stderr)
                common.change_project.assert_not_called()
                common.build_project_url.assert_not_called()

    def test_empty_arguments_preserve_the_existing_action(self):
        code, stdout, stderr, common = self.invoke([])
        self.assertEqual(code, 0)
        self.assertEqual(stderr, "")
        self.assertEqual(json.loads(stdout), {
            "projectUuid": "fixture",
            "projectUrl": "https://example.invalid/project/fixture",
        })
        common.change_project.assert_called_once_with()
        common.build_project_url.assert_called_once_with("fixture")

    def test_missing_project_id_preserves_existing_failure(self):
        code, stdout, stderr, common = self.invoke([], {})
        self.assertEqual(code, 1)
        self.assertEqual(stdout, "")
        self.assertIn("projectUuid", stderr)
        common.change_project.assert_called_once_with()
        common.build_project_url.assert_not_called()


if __name__ == "__main__":
    unittest.main()
