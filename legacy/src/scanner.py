"""AcSecurity legacy scanner."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

SOURCE = {'.py', '.js', '.java', '.html', '.c', '.cs', '.cpp', '.lua'}
SKIP = {'venv', '.venv', '.git', '__pycache__', 'backups'}
LITERAL = re.compile(
    r"""(?i)(?<![a-z0-9])(?:\w*[_-])?(?:secret|password|api[_-]?key|access_token)"""
    r"""['"]?\s*(?:=(?!=)|:)\s*(['"])([^'"\r\n]+)\1"""
)


class AcSecurity:
    VERSION = '1.2.5'

    def __init__(self, app_path, output_dir='.'):
        self.app_path = Path(app_path).resolve()
        self.output = Path(output_dir).absolute()
        self.backup_path = self.app_path.parent / 'backups'
        self.vulnerabilities = []
        self.errors = []
        self.python_files = False

    def validate(self):
        if not self.app_path.is_dir():
            raise NotADirectoryError(f'Expected a project directory: {self.app_path}')

    def scan(self):
        self.validate()
        self.vulnerabilities.clear()
        self.errors.clear()
        self.python_files = False
        self.check_for_common_vulnerabilities()
        self.check_for_dependency_vulnerabilities()
        if self.python_files:
            self.check_code_quality()
        self.write_issues_to_file()
        return bool(self.vulnerabilities)

    def check_for_common_vulnerabilities(self):
        def failed(error):
            self.errors.append(str(error))

        for root, dirs, files in os.walk(self.app_path, onerror=failed):
            dirs[:] = [d for d in dirs if d.lower() not in SKIP
                       and not (Path(root) / d).is_junction()]
            for name in files:
                path = Path(root) / name
                if path.suffix.lower() in SOURCE and not path.is_symlink() and path.is_file():
                    self.python_files |= path.suffix == '.py'
                    self.check_file(path)

    def check_file(self, file_path):
        try:
            with open(file_path, encoding='utf-8', errors='replace') as stream:
                for number, line in enumerate(stream, 1):
                    if line.lstrip().startswith(('#', '//', '--', '/*', '*', '<!--')):
                        continue
                    if LITERAL.search(line):
                        self.vulnerabilities.append(
                            f'Potential hardcoded secret found in: {file_path}:{number}')
        except OSError as error:
            self.errors.append(str(error))

    def _run(self, module, *args):
        try:
            return subprocess.run(
                [sys.executable, '-I', '-m', module, *args],
                capture_output=True, text=True, errors='replace', timeout=180,
                check=False)
        except (OSError, subprocess.TimeoutExpired) as error:
            self.errors.append(f'{module}: {error}')
            return None

    def check_for_dependency_vulnerabilities(self):
        result = self._run('pip_audit', '--format', 'json')
        if result is None:
            return
        try:
            if result.returncode not in (0, 1):
                raise ValueError('unexpected exit status')
            packages = json.loads(result.stdout)['dependencies']
            if not isinstance(packages, list):
                raise ValueError('invalid dependencies')
            findings = []
            for package in packages:
                if 'skip_reason' in package:
                    self.errors.append(f"Skipped dependency: {package['name']} ({package['skip_reason']})")
                    continue
                for vuln in package['vulns']:
                    findings.append(f"Dependency vulnerability: {package['name']} "
                                    f"{package['version']} ({vuln['id']})")
            self.vulnerabilities.extend(findings)
            if result.returncode == 1 and not findings:
                raise ValueError('audit failed without findings')
        except (ValueError, KeyError, TypeError) as error:
            self.errors.append(f'pip-audit: {result.stderr.strip() or error}')

    def check_code_quality(self):
        result = self._run('pylint', '--rcfile=' + str(Path(__file__).with_name('pylintrc')),
                           '--recursive=y', '--ignore=' + ','.join(sorted(SKIP)),
                           '--msg-template={path}:{line}: {msg_id} ({symbol})',
                           str(self.app_path))
        if result is None:
            return
        code = result.returncode
        if code < 0 or code & ~30 or (code and not result.stdout.strip()):
            self.errors.append(f'Pylint failed ({code}): {result.stderr.strip() or result.stdout.strip()}')
        if 0 < code < 32 and code & 30 and result.stdout.strip():
            self.vulnerabilities.append('Code quality issues:\n' + result.stdout.strip())

    def _save(self, name, content):
        if self.output.is_symlink() or self.output.is_junction():
            raise ValueError('Choose a trusted report directory, not a link.')
        self.output.mkdir(parents=True, exist_ok=True)
        target = self.output / name
        if target.is_symlink() or target.is_junction() or (target.exists() and not target.is_file()):
            raise ValueError(f'Unsafe report destination: {target}')
        if target.exists():
            archive = self.output / 'history'
            if archive.is_symlink() or archive.is_junction():
                raise ValueError('Report history must not be a link.')
            archive.mkdir(exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=archive, prefix=target.stem + '-',
                                             suffix=target.suffix, delete=False) as previous:
                with target.open('rb') as old:
                    shutil.copyfileobj(old, previous)
        with tempfile.NamedTemporaryFile(dir=self.output, mode='w', encoding='utf-8',
                                         delete=False) as temp:
            temp.write(content)
        os.replace(temp.name, target)

    def write_issues_to_file(self):
        lines = ['Scan incomplete'] if self.errors else ['Scan completed']
        lines.extend(self.vulnerabilities)
        lines.extend('Error: ' + error for error in self.errors)
        if not self.errors and not self.vulnerabilities:
            lines.append('No vulnerabilities found.')
        self._save('issues.txt', '\n'.join(lines) + '\n')

    def generate_report(self):
        issues = []
        for message in self.vulnerabilities:
            suggestion = 'Review the reported code quality issue.'
            if message.startswith('Potential'):
                suggestion = 'Remove hardcoded credentials and rotate exposed values.'
            elif message.startswith('Dependency'):
                suggestion = 'Review available package updates.'
            issues.append(dict(message=message, suggestion=suggestion))
        self._save('report.json', json.dumps(dict(version=self.VERSION, issues=issues,
                                                  errors=self.errors), indent=4))

    def backup_code(self):
        self.validate()
        if self.backup_path.is_symlink() or self.backup_path.is_junction():
            raise ValueError('Backup directory must not be a link.')
        base = self.backup_path.resolve()
        if base.is_relative_to(self.app_path):
            raise ValueError('Backup destination must be outside the project.')
        base.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
        dest = base / f'{self.app_path.name}-{stamp}'

        def ignore(root, names):
            return [n for n in names if (Path(root) / n).is_junction()
                    or (Path(root) / n).is_symlink()
                    or (n.lower() == 'backups' and (Path(root) / n).is_dir())]

        dest.mkdir(mode=0o700)
        shutil.copytree(self.app_path, dest, ignore=ignore, dirs_exist_ok=True)
        dest.chmod(0o700)
        return dest


def main():
    parser = argparse.ArgumentParser(description='Scan application source and the active Python environment.')
    parser.add_argument('--version', action='version', version=f'AcSecurity {AcSecurity.VERSION}')
    parser.add_argument('app_path', help='Project directory')
    parser.add_argument('--backup', action='store_true', help='Back up the directory before scanning')
    parser.add_argument('--report', action='store_true', help='Also write report.json')
    parser.add_argument('--output-dir', default='.', help='Report directory')
    args = parser.parse_args()
    try:
        scanner = AcSecurity(args.app_path, args.output_dir)
        if args.backup:
            print('Backup:', scanner.backup_code())
        scanner.scan()
        if args.report:
            scanner.generate_report()
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f'{len(scanner.vulnerabilities)} findings, {len(scanner.errors)} errors. '
          f"See {scanner.output / 'issues.txt'}")
    return 2 if scanner.errors else 0


if __name__ == '__main__':
    sys.exit(main())
