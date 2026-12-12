import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from src.scanner import AcSecurity, main


def result(code=0, output='{"dependencies":[]}'):
    return subprocess.CompletedProcess([], code, output, '')


class Tests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.project = self.base / 'app'
        self.project.mkdir()
        self.file = self.project / 'a.py'
        self.file.write_text('print(1)')
        self.s = AcSecurity(self.project, self.base / 'out')
        self.run_tool = self.enterContext(patch.object(self.s, '_run', return_value=result()))

    def test_clean(self):
        self.assertFalse(self.s.scan())
        self.s.generate_report()
        data = json.loads((self.s.output / 'report.json').read_text())
        self.assertEqual((data['issues'], data['errors']), ([], []))

    def test_audit(self):
        self.run_tool.side_effect = [result(1, json.dumps({'dependencies': [
            dict(name='example', version='1', vulns=[dict(id='TEST-1')])]})), result()]
        self.assertTrue(self.s.scan())
        self.assertIn('TEST-1', self.s.vulnerabilities[0])
        self.assertFalse(self.s.errors)

    def test_errors(self):
        self.run_tool.side_effect = [result(1, ''), result(32, '')]
        self.assertFalse(self.s.scan())
        self.assertEqual(len(self.s.errors), 2)
        self.assertNotIn('No vulnerabilities', (self.s.output / 'issues.txt').read_text())

    def test_repeat_and_archive(self):
        self.file.write_text('API_KEY = "dummy-value"')
        self.assertTrue(self.s.scan())
        self.assertNotIn('dummy-value', str(self.s.vulnerabilities))
        self.file.write_text('# password = "example"\npassword = get_value()')
        self.assertFalse(self.s.scan())
        self.assertEqual(len(list((self.s.output / 'history').glob('*.txt'))), 1)

    def test_quality(self):
        self.run_tool.side_effect = [result(), result(4, 'warning')]
        self.assertTrue(self.s.scan())
        self.assertIn('warning', self.s.vulnerabilities[0])
        self.assertFalse(self.s.errors)

    def test_backup(self):
        for folder in ['nested', 'backups']:
            (self.project / folder).mkdir()
            (self.project / folder / 'a.py').write_text('nested')
        dest = self.s.backup_code()
        self.assertEqual((dest / 'nested/a.py').read_text(), 'nested')
        self.assertFalse((dest / 'backups').exists())
        self.assertFalse(dest.is_relative_to(self.project))

    def test_invalid(self):
        with self.assertRaises(NotADirectoryError):
            AcSecurity(self.file).scan()
        with patch('sys.argv', ['acsecurity']), patch('sys.stderr'), self.assertRaises(SystemExit) as exc:
            main()
        self.assertEqual(exc.exception.code, 2)

    def test_unreadable(self):
        with patch('builtins.open', side_effect=PermissionError('denied')):
            self.s.check_file(self.file)
        self.assertEqual(self.s.errors, ['denied'])

    def test_skipped_dependency(self):
        self.run_tool.side_effect = [result(0, json.dumps({'dependencies': [
            dict(name='local', skip_reason='unpublished')]})), result()]
        self.assertFalse(self.s.scan())
        self.assertIn('unpublished', self.s.errors[0])

    def test_report_rejects_directory(self):
        (self.s.output / "issues.txt").mkdir(parents=True)
        with self.assertRaises(ValueError):
            self.s.write_issues_to_file()

    def test_history_rejects_link(self):
        self.s.write_issues_to_file()
        with patch.object(Path, "is_symlink", lambda p: p.name == "history"):
            with self.assertRaises(ValueError):
                self.s.write_issues_to_file()

    def test_backup_rejects_link(self):
        with patch.object(Path, "is_symlink", lambda p: p.name == "backups"):
            with self.assertRaises(ValueError):
                self.s.backup_code()
