#!/usr/bin/env python3
"""Regression fixtures for santanna issues #1–#11; all writes are temporary."""
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1] if Path(__file__).parent.name == 'scripts' else Path(__file__).parent / 'santanna'


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


score = load('quality_score', ROOT / 'scripts/quality_score.py')
reminder = load('log_reminder', ROOT / '.claude/hooks/log-reminder.py')
guard = load('git_guardrails', ROOT / '.claude/hooks/git-guardrails.py')


class GateRegressions(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / '.git').mkdir()

    def write(self, name, content='', encoding='utf-8'):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding=encoding)
        return path

    def bib(self, name='refs.bib', encoding='utf-8'):
        return self.write(name, '@article{known, title={한국어}}\n@article{한글키, title={자료}}\n', encoding)

    def test_01_suffix_dispatch_and_unsupported_control(self):
        for suffix in ('.r', '.R', '.tex', '.TEX', '.qmd', '.QMD'):
            with self.subTest(suffix=suffix):
                path = self.write('file' + suffix, 'x <- 1\n' if suffix.lower() == '.r' else 'Plain text\n')
                result = subprocess.run([sys.executable, str(ROOT / 'scripts/quality_score.py'), str(path), '--json'], capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(len(json.loads(result.stdout)), 1)
        path = self.write('unsupported.py', 'x = 1\n')
        result = subprocess.run([sys.executable, str(ROOT / 'scripts/quality_score.py'), str(path)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn('Unsupported file type', result.stderr)

    def test_02_nearest_main_document_and_pdf(self):
        self.write('paper/main.tex')
        self.write('paper/main.pdf')
        os.utime(self.root / 'paper/main.tex', (100, 100))
        os.utime(self.root / 'paper/main.pdf', (200, 200))
        self.write('paper/alpha/main.tex')
        flags = reminder.uncompiled(str(self.root))
        self.assertEqual(flags, ['paper/alpha/main.tex has no compiled paper/alpha/main.pdf'])
        self.write('paper/alpha/main.pdf')
        os.utime(self.root / 'paper/alpha/main.tex', (100, 100))
        os.utime(self.root / 'paper/alpha/main.pdf', (300, 300))
        section = self.write('paper/alpha/sections/results.tex')
        os.utime(section, (400, 400))
        self.assertEqual(reminder.uncompiled(str(self.root)), ['paper/alpha/sections/results.tex newer than paper/alpha/main.pdf'])
        os.utime(section, (200, 200))
        self.assertEqual(reminder.uncompiled(str(self.root)), [])
        (self.root / 'paper/main.tex').unlink()
        (self.root / 'paper/alpha/main.pdf').unlink()
        self.assertEqual(reminder.uncompiled(str(self.root)), ['paper/alpha/main.tex has no compiled paper/alpha/main.pdf'])

    def test_03_all_multicite_groups_and_notes(self):
        bib = self.bib()
        for command in ('cites', 'parencites', 'textcites', 'autocites', 'footcites', 'smartcites', 'supercites', 'Cites', 'Textcites'):
            with self.subTest(command=command):
                text = '\\' + command + '(see)(overall)[pre][1]{known}[2]{missing-a,missing-b}{known}'
                self.assertEqual(set(score.IssueDetector.check_broken_citations(text, bib)), {'missing-a', 'missing-b'})
        self.assertEqual(score.IssueDetector.check_broken_citations(r'\citep[see][2]{known}\nocite{*}\mycitebox{missing}', bib), [])
        self.assertEqual(set(score.IssueDetector.check_broken_citations(r'\citep{missing}', bib)), {'missing'})

    def test_04_literal_regions_and_real_missing_control(self):
        path = self.write('paper/main.tex')
        for env in ('verbatim', 'verbatim*', 'Verbatim', 'lstlisting', 'minted'):
            with self.subTest(env=env):
                text = '\\begin{' + env + '}\n\\bibliography{example-only}\n\\cite{literal}\n\\end{' + env + '}\n'
                self.assertEqual(score.IssueDetector.find_tex_bibliographies(path, text), [])
                self.assertEqual(score.IssueDetector.check_broken_citations(text, []), [])
        for command in (r'\verb|\bibliography{example-only} \cite{literal}|', r'\verb*+% \cite{literal}+'):
            self.assertEqual(score.IssueDetector.find_tex_bibliographies(path, command), [])
            self.assertEqual(score.IssueDetector.check_broken_citations(command, []), [])
        text = r'\verb|%| \cite{real-missing} % \cite{comment}'
        self.assertEqual(set(score.IssueDetector.check_broken_citations(text, [])), {'real-missing'})
        self.assertEqual(score.IssueDetector.find_tex_bibliographies(path, r'\bibliography{missing}'), [path.parent / 'missing.bib'])
        # A commented opening delimiter must not mask the next real citation.
        self.assertEqual(set(score.IssueDetector.check_broken_citations('% \\begin{verbatim}\n\\cite{real}', [])), {'real'})

    def test_05_korean_bibliography_decoding_preserves_keys(self):
        for encoding in ('utf-8', 'utf-8-sig', 'cp949', 'euc-kr'):
            with self.subTest(encoding=encoding):
                bib = self.bib(encoding=encoding)
                self.assertEqual(set(score.IssueDetector.check_broken_citations(r'\cite{known,한글키,missing}', bib)), {'missing'})
        self.bib().write_bytes(b'\xff')
        path = self.write('main.tex', r'\documentclass{article}\bibliography{refs}\cite{known}')
        result = subprocess.run([sys.executable, str(ROOT / 'scripts/quality_score.py'), str(path)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn('Cannot decode bibliography', result.stderr)
        self.assertNotIn('Traceback', result.stderr)

    def test_06_spaced_bibliography_declarations(self):
        path = self.write('paper/main.tex')
        bib = self.bib('paper/refs.bib')
        for command in (r'\bibliography {refs}', '\\bibliography\n{refs}', r'\addbibresource [location=local] {refs.bib}'):
            self.assertEqual(score.IssueDetector.find_tex_bibliographies(path, command), [bib])

    def test_07_uppercase_bib_extension(self):
        path = self.write('paper/main.tex')
        bib = self.bib('paper/up.BIB')
        self.assertEqual(score.IssueDetector.find_tex_bibliographies(path, r'\addbibresource{up.BIB}'), [bib])

    def test_08_renamed_edited_manuscript_reaches_hook(self):
        # Isolate selection/dispatch from the independently tested backtest suite.
        fixture = self.root / 'hook-fixture'
        fixture.mkdir()
        for args in (['init', '-q'], ['config', 'user.name', 'Fixture'], ['config', 'user.email', 'fixture@example.invalid']):
            subprocess.run(['git', '-C', str(fixture), *args], check=True, capture_output=True)
        (fixture / 'scripts').mkdir()
        (fixture / 'scripts/backtest.sh').write_text('#!/usr/bin/env bash\nexit 0\n')
        (fixture / 'scripts/backtest.sh').chmod(0o755)
        shutil.copyfile(ROOT / 'scripts/quality_score.py', fixture / 'scripts/quality_score.py')
        manuscript = '\\documentclass{article}\n' + 'Ordinary text in a manuscript.\n' * 150 + '\\begin{document}\n\\end{document}\n'
        (fixture / 'old.tex').write_text(manuscript)
        subprocess.run(['git', '-C', str(fixture), 'add', 'old.tex', 'scripts'], check=True)
        subprocess.run(['git', '-C', str(fixture), 'commit', '-q', '-m', 'control'], check=True)
        subprocess.run(['git', '-C', str(fixture), 'mv', 'old.tex', 'renamed.tex'], check=True)
        (fixture / 'renamed.tex').write_text(manuscript.replace('\\end{document}', '\\cite{missing-a,missing-b}\n\\end{document}'))
        subprocess.run(['git', '-C', str(fixture), 'add', 'renamed.tex'], check=True)
        status = subprocess.check_output(['git', '-C', str(fixture), 'diff', '--cached', '--name-status'], text=True)
        self.assertTrue(status.startswith('R'), status)
        env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_') and k not in ('SKIP_QUALITY_GATE', 'BACKTEST_SKIP_HOOK_BATTERY')}
        result = subprocess.run(['bash', str(ROOT / '.githooks/pre-commit')], cwd=fixture, env=env, capture_output=True, text=True)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn('renamed.tex', result.stdout + result.stderr)
        self.assertIn('missing-a', result.stdout)
        self.assertIn('missing-b', result.stdout)

    def test_09_drive_roots_and_escape_controls(self):
        for path in ('D:/', 'D:\\', 'D:/data', 'D:\\data', '/Users/person/data', '/home/person/data'):
            with self.subTest(path=path):
                self.assertIsNotNone(guard.HARDCODED_PATH.search('setwd("' + path + '")'))
        for text in (r'N:\n', r'N:\t', r'N:\r', r'$f:\mathbb', '12:30:00', 's3://bucket', 'https://example.org'):
            self.assertIsNone(guard.HARDCODED_PATH.search(text), text)

    def test_10_only_shared_template_bibliography_falls_back(self):
        path = self.write('Slides/L1.tex', '\\documentclass{beamer}\n')
        bib = self.bib('Bibliography_base.bib')
        self.assertEqual(score.IssueDetector.find_tex_bibliographies(path, r'\documentclass{beamer}\bibliography{Bibliography_base}'), [bib])
        self.bib('refs.bib')
        missing = score.IssueDetector.find_tex_bibliographies(path, r'\documentclass{article}\bibliography{refs}')
        self.assertEqual(missing, [path.parent / 'refs.bib'])
        self.assertFalse(missing[0].exists())

    def test_11_format_placeholder_is_not_drive(self):
        self.assertIsNone(guard.HARDCODED_PATH.search('sprintf("%s:/%s", host, path)'))
        self.assertIsNotNone(guard.HARDCODED_PATH.search('setwd("A:/B")'))
        for text, should_warn in [('setwd("D:/")', True), ('cd D:\\', True), ('sprintf("%s:/%s", host, path)', False)]:
            for strict in ('0', '1'):
                with self.subTest(text=text, strict=strict):
                    event = {'tool_name': 'Write', 'tool_input': {'file_path': 'scripts/R/load.R', 'content': text}}
                    env = dict(os.environ, CLAUDE_STRICT_PATHS=strict)
                    result = subprocess.run([sys.executable, str(ROOT / '.claude/hooks/git-guardrails.py')], input=json.dumps(event), env=env, capture_output=True, text=True)
                    self.assertEqual(result.returncode, 0)
                    if should_warn:
                        output = json.loads(result.stdout)
                        if strict == '1':
                            self.assertEqual(output['hookSpecificOutput']['permissionDecision'], 'deny')
                        else:
                            self.assertIn('Hardcoded machine path', output['systemMessage'])
                    else:
                        self.assertEqual(result.stdout, '')


if __name__ == '__main__':
    unittest.main(verbosity=2)
