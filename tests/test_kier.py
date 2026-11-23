"""Tests of scripts/kier.py — the lead's git and test mechanics — on temporary repositories with a bare remote."""

import sys

sys.dont_write_bytecode = True  # keep __pycache__ out of the package directory that the installers copy

from contextlib import redirect_stdout
import importlib.util
import io
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock

REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('kierownik_kier', REPO / 'claude/kierownik/scripts/kier.py')
kier = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = kier  # dataclasses (Python 3.9) look the module up by name
spec.loader.exec_module(kier)

TEST = f'"{sys.executable}" check.py'
AGENTS = (f'# Fixture\n\n## Polecenia\n- Instalacja: `brak`\n- Testy: `{TEST}` | jeden test: `brak`\n'
          f'- Lint / format / typy: `"{sys.executable}" -c "print(42)"`\n')


class Fixture(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='kier-')
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name).resolve()
        self.remote = root / 'remote.git'
        subprocess.run(['git', 'init', '-q', '--bare', '-b', 'main', str(self.remote)], check=True)
        self.repo = root / 'repo'
        self.repo.mkdir()
        self.git('init', '-q', '-b', 'main')
        self.git('config', 'user.name', 'Fixture')
        self.git('config', 'user.email', 'fixture@example.invalid')
        (self.repo / 'f.txt').write_text('a\nb\nc\n')
        (self.repo / 'check.py').write_text('import sys\nsys.exit(1 if "BAD" in open("f.txt").read() else 0)\n')
        (self.repo / 'AGENTS.md').write_text(AGENTS)
        (self.repo / '.gitignore').write_text('local.py\nprivate/\nprivate\nzażółć.py\ndist/\n', encoding='utf-8')
        self.git('add', '.')
        self.git('commit', '-qm', 'init')
        self.git('remote', 'add', 'origin', str(self.remote))
        self.git('push', '-q', '-u', 'origin', 'main')
        self.git('remote', 'set-head', 'origin', 'main')

    def git(self, *args, cwd=None):
        return subprocess.run(['git', '-C', str(cwd or self.repo), *args], check=True, capture_output=True,
                              text=True, encoding='utf-8').stdout.strip()

    def kier(self, *args):
        with redirect_stdout(io.StringIO()) as output:
            code = kier.main(['--repo', str(self.repo), *args])
        return code, output.getvalue()

    def task(self, task, name, old, new):
        code, output = self.kier('worktree', task, name)
        self.assertEqual(code, 0, output)
        path = self.repo / '.kierownik/wt' / task
        text = (path / 'f.txt').read_text().replace(old, new)
        (path / 'f.txt').write_text(text)
        self.git('commit', '-qam', f'feat({task}): {name}', cwd=path)
        return path

class KierTest(Fixture):
    def test_env_adds_excludes_and_removes_orphan_helper_branch(self):
        self.git('branch', 'worktree-gone')
        code, output = self.kier('env')
        self.assertEqual(code, 0, output)
        exclude = (self.repo / '.git/info/exclude').read_text()
        self.assertIn('.kierownik/', exclude)
        self.assertIn('.claude/worktrees/', exclude)
        self.assertIn('SIEROTA: worktree-gone — usunięta', output)
        self.assertNotIn('worktree-gone', self.git('branch'))

    def test_green_merge_pushes_and_cleans_up(self):
        self.task('T-001', 'alfa', 'a\n', 'A\n')
        code, output = self.kier('merge', 'T-001', '--push')
        self.assertEqual(code, 0, output)
        self.assertIn('WYNIK: OK', output)
        self.assertEqual(self.git('rev-parse', 'main'), self.git('rev-parse', 'origin/main'))
        self.assertNotIn('task/T-001', self.git('branch'))
        self.assertFalse((self.repo / '.kierownik/wt/T-001').exists())
        self.assertEqual(self.git('status', '--porcelain'), '')

    def test_conflict_aborts_and_leaves_main_unchanged(self):
        self.task('T-001', 'alfa', 'a\n', 'A1\n')
        self.task('T-002', 'beta', 'a\n', 'A2\n')
        self.assertEqual(self.kier('merge', 'T-001')[0], 0)
        before = self.git('rev-parse', 'HEAD')
        code, output = self.kier('merge', 'T-002')
        self.assertEqual(code, 4, output)
        self.assertIn('KONFLIKT: f.txt', output)
        self.assertEqual(self.git('rev-parse', 'HEAD'), before)
        self.assertEqual(self.git('status', '--porcelain'), '')
        code, output = self.kier('sync', 'T-002')
        self.assertEqual(code, 4, output)
        self.assertEqual(self.git('status', '--porcelain', cwd=self.repo / '.kierownik/wt/T-002'), '')

    def test_red_tests_undo_the_merge_and_keep_the_branch(self):
        self.task('T-003', 'zle', 'c\n', 'BAD\n')
        before = self.git('rev-parse', 'HEAD')
        code, output = self.kier('merge', 'T-003', '--push')
        self.assertEqual(code, 1, output)
        self.assertIn('WYNIK: CZERWONE', output)
        self.assertEqual(self.git('rev-parse', 'HEAD'), before)
        self.assertIn('task/T-003-zle', self.git('branch'))
        self.assertEqual(self.git('rev-parse', 'origin/main'), before)

    def test_merge_after_legacy_revert_brings_the_change_back(self):
        path = self.task('T-004', 'stare', 'a\n', 'A\n')
        self.git('merge', '--no-ff', '-qm', 'merge(T-004)', 'task/T-004-stare')
        self.git('revert', '--no-edit', '-m', '1', 'HEAD')
        (path / 'f.txt').write_text((path / 'f.txt').read_text().replace('b\n', 'B\n'))
        self.git('commit', '-qam', 'fix(T-004)', cwd=path)
        code, output = self.kier('merge', 'T-004')
        self.assertEqual(code, 0, output)
        self.assertIn('COFNIĘTO REWERT', output)
        self.assertEqual((self.repo / 'f.txt').read_text(), 'A\nB\nc\n')

    def test_dirty_main_is_refused(self):
        self.task('T-005', 'x', 'a\n', 'A\n')
        (self.repo / 'f.txt').write_text('local\n')
        code, output = self.kier('merge', 'T-005')
        self.assertEqual(code, 3, output)
        self.assertIn('WYNIK: ODMOWA', output)

    def test_fix_round_refuses_unsaved_work_and_frees_a_clean_claude_worktree(self):
        self.git('branch', 'task/T-006-y')
        claude = self.repo / '.claude/worktrees/agent-1'
        self.git('worktree', 'add', '-q', '-b', 'worktree-agent-1', str(claude))
        self.git('switch', '-q', 'task/T-006-y', cwd=claude)
        (claude / 'nowy.py').write_text('praca\n')
        code, output = self.kier('fix-round', 'T-006')
        self.assertEqual(code, 3, output)
        self.assertTrue(claude.exists())
        (claude / 'nowy.py').unlink()
        code, output = self.kier('fix-round', 'T-006')
        self.assertEqual(code, 0, output)
        self.assertFalse(claude.exists())
        self.assertNotIn('worktree-agent-1', self.git('branch'))
        self.assertIn('GAŁĄŹ: task/T-006-y (istnieje', output)

    def test_ro_check_allows_new_caches_but_not_tracked_changes(self):
        self.task('T-007', 'r', 'a\n', 'A\n')
        code, output = self.kier('worktree', '--rec', 'T-007')
        self.assertEqual(code, 0, output)
        rec = self.repo / '.kierownik/wt/T-007-rec'
        sha = self.git('rev-parse', 'task/T-007-r')
        (rec / '.pytest_cache').mkdir()
        (rec / '.pytest_cache/lastfailed').write_text('{}')
        code, output = self.kier('ro-check', str(rec), '--sha', sha)
        self.assertEqual(code, 0, output)
        self.assertIn('UWAGA: nowe pliki odtwarzalne (dozwolone): .pytest_cache', output)
        (rec / 'f.txt').write_text('zmiana\n')
        code, output = self.kier('ro-check', str(rec), '--sha', sha)
        self.assertEqual(code, 3, output)

    def test_test_command_keeps_exit_code_and_writes_log(self):
        (self.repo / 'AGENTS.md').write_text(AGENTS.replace(TEST, f'"{sys.executable}" -c "import sys; sys.exit(7)"'))
        self.git('commit', '-qam', 'docs: test kończy się kodem 7')
        code, output = self.kier('test', '--name', 'probe')
        self.assertEqual(code, 7)
        self.assertIn('exit: 7', output)
        self.assertTrue((self.repo / '.kierownik/log/probe.log').is_file())


class ReviewFindingsTest(Fixture):
    """Regressions for the scenarios of the v13 Codex review."""

    def add_file(self, task, name, relative, content):
        code, output = self.kier('worktree', task, name)
        self.assertEqual(code, 0, output)
        path = self.repo / '.kierownik/wt' / task
        (path / relative).parent.mkdir(parents=True, exist_ok=True)
        (path / relative).write_text(content)
        self.git('add', '-f', relative, cwd=path)
        self.git('commit', '-qm', f'feat({task}): {name}', cwd=path)
        return path

    def test_merge_refuses_to_overwrite_an_ignored_local_file(self):
        (self.repo / 'local.py').write_text('właściciela\n')
        self.add_file('T-008', 'local', 'local.py', 'z gałęzi\n')
        before = self.git('rev-parse', 'HEAD')
        code, output = self.kier('merge', 'T-008')
        self.assertEqual(code, 3, output)
        self.assertIn('local.py', output)
        self.assertEqual((self.repo / 'local.py').read_text(), 'właściciela\n')
        self.assertEqual(self.git('rev-parse', 'HEAD'), before)

    def test_cleanup_keeps_ignored_work_but_not_caches(self):
        path = self.task('T-009', 'p', 'a\n', 'A\n')
        (path / 'private').mkdir()
        (path / 'private/work.py').write_text('praca\n')
        (path / '__pycache__').mkdir()
        (path / '__pycache__/x.pyc').write_bytes(b'\0')
        code, output = self.kier('merge', 'T-009')
        self.assertEqual(code, 6, output)
        self.assertIn('private', output)
        self.assertTrue((path / 'private/work.py').is_file())
        (path / 'private/work.py').unlink()
        (path / 'private').rmdir()
        code, output = self.kier('cleanup', 'T-009')
        self.assertEqual(code, 0, output)
        self.assertFalse(path.exists())

    def test_test_takes_no_arbitrary_command(self):
        (self.repo / 'f.txt').write_text('niezacommitowane\n')
        with self.assertRaises(SystemExit):
            self.kier('test', '--name', 'proof', '--', 'git reset --hard HEAD')
        self.assertEqual((self.repo / 'f.txt').read_text(), 'niezacommitowane\n')
        code, output = self.kier('test', '--name', 'z-agents')
        self.assertEqual(code, 0, output)
        self.assertIn('check.py', output)

    def test_merge_refuses_when_an_ignored_file_stands_where_the_branch_adds_a_directory(self):
        (self.repo / 'private').write_text('plik właściciela\n')
        self.add_file('T-020', 'katalog', 'private/new_source.py', 'z gałęzi\n')
        code, output = self.kier('merge', 'T-020', '--no-cleanup')
        self.assertEqual(code, 3, output)
        self.assertEqual((self.repo / 'private').read_text(), 'plik właściciela\n')

    def test_merge_refuses_to_overwrite_an_ignored_file_with_a_polish_name(self):
        (self.repo / 'zażółć.py').write_text('właściciela\n', encoding='utf-8')
        self.add_file('T-022', 'pl', 'zażółć.py', 'z gałęzi\n')
        code, output = self.kier('merge', 'T-022', '--no-cleanup')
        self.assertEqual(code, 3, output)
        self.assertEqual((self.repo / 'zażółć.py').read_text(encoding='utf-8'), 'właściciela\n')

    def test_cleanup_keeps_untracked_work_in_a_build_directory(self):
        path = self.task('T-021', 'b', 'a\n', 'A\n')
        self.assertEqual(self.kier('merge', 'T-021', '--no-cleanup')[0], 0)
        (path / 'build').mkdir()
        (path / 'build/new_source.py').write_text('praca\n')
        code, output = self.kier('cleanup', 'T-021')
        self.assertEqual(code, 3, output)
        self.assertTrue((path / 'build/new_source.py').is_file())

    def test_cleanup_removes_ignored_output_and_untracked_caches(self):
        path = self.task('T-023', 'c', 'a\n', 'A\n')
        (path / 'dist').mkdir()
        (path / 'dist/app.whl').write_text('x')
        (path / 'pkg/__pycache__').mkdir(parents=True)
        (path / 'pkg/__pycache__/m.pyc').write_bytes(b'\0')
        code, output = self.kier('merge', 'T-023')
        self.assertEqual(code, 0, output)
        self.assertFalse(path.exists())

    @unittest.skipIf(os.name == 'nt' or (hasattr(os, 'geteuid') and os.geteuid() == 0),
                     'uprawnienia katalogu POSIX (root je omija)')
    def test_unremovable_cache_file_is_left_with_its_cause_after_a_good_merge(self):
        path = self.task('T-025', 'ro', 'a\n', 'A\n')
        cache = path / 'pkg/__pycache__'
        cache.mkdir(parents=True)
        (cache / 'm.pyc').write_bytes(b'\0')
        cache.chmod(0o555)
        self.addCleanup(cache.chmod, 0o755)
        code, output = self.kier('merge', 'T-025')
        self.assertEqual(code, 6, output)
        self.assertIn('MERGE: ', output)
        self.assertRegex(output, r'ZOSTAWIONO: .*pkg/__pycache__/m\.pyc \(Permission denied\)')
        self.assertNotIn('Traceback', output)
        self.assertIn('merge(T-025)', self.git('log', '-1', '--format=%s', 'main'))

    def test_cleanup_names_a_worktree_lock_and_how_to_lift_it(self):
        path = self.task('T-027', 'lock', 'a\n', 'A\n')
        self.assertEqual(self.kier('merge', 'T-027', '--no-cleanup')[0], 0)
        self.git('worktree', 'lock', str(path))
        code, output = self.kier('cleanup', 'T-027')
        self.assertEqual(code, 3, output)
        reason = next(line for line in output.splitlines() if line.startswith('POWÓD:'))
        self.assertIn('zablokowany', reason)
        self.assertIn(f'git worktree unlock {path}', reason)
        self.assertNotIn('pliki poza commitami', output)
        self.assertTrue(path.is_dir())
        self.git('worktree', 'unlock', str(path))
        code, output = self.kier('cleanup', 'T-027')
        self.assertEqual(code, 0, output)
        self.assertFalse(path.exists())

    @unittest.skipIf(os.name == 'nt' or (hasattr(os, 'geteuid') and os.geteuid() == 0),
                     'uprawnienia katalogu POSIX (root je omija)')
    def test_cleanup_quotes_the_first_line_of_another_git_refusal(self):
        path = self.task('T-028', 'git', 'a\n', 'A\n')
        self.assertEqual(self.kier('merge', 'T-028', '--no-cleanup')[0], 0)
        (path / 'dist').mkdir()
        (path / 'dist/app.whl').write_text('x')
        (path / 'dist').chmod(0o555)
        self.addCleanup((path / 'dist').chmod, 0o755)
        code, output = self.kier('cleanup', 'T-028')
        self.assertEqual(code, 3, output)
        reason = next(line for line in output.splitlines() if line.startswith('POWÓD:'))
        self.assertRegex(reason, r'git odmówił usunięcia: \S+.*; --force')
        self.assertNotIn('pliki poza commitami', output)

    def test_env_points_at_leftovers_of_merged_tasks_only(self):
        self.git('branch', 'task/T-029-nowa')
        self.task('T-030', 'otwarta', 'a\n', 'A\n')
        code, before = self.kier('env', '--no-fetch')
        self.assertEqual(code, 0, before)
        self.assertIn('ZADANIE: task/T-029-nowa (scalona)\n', before)
        self.assertIn('ZADANIE: task/T-030-otwarta (niescalona)\n', before)
        self.assertNotIn('cleanup', before)
        self.assertEqual(self.kier('merge', 'T-030', '--no-cleanup')[0], 0)
        code, output = self.kier('env', '--no-fetch')
        self.assertEqual(code, 0, output)
        self.assertIn('ZADANIE: task/T-030-otwarta (scalona) — pozostałość po scaleniu: kier.py cleanup T-030', output)
        self.assertEqual(output.count('kier.py cleanup'), 1, output)

    def test_env_warns_only_about_state_files_over_the_limit(self):
        code, output = self.kier('env', '--no-fetch')
        self.assertEqual(code, 0, output)
        self.assertNotIn('PLIK', output)
        docs = self.repo / 'docs'
        docs.mkdir()
        (docs / 'PROJEKT.md').write_text('linia\n' * 150, encoding='utf-8')
        done = '## Zrobione (10 ostatnich)\n' + '- [x] T-001 | opis\n' * 10
        (docs / 'TODO.md').write_text('# TODO\n' + done + '## Pomysły\n- [x] nie z „Zrobione”\n', encoding='utf-8')
        code, output = self.kier('env', '--no-fetch')
        self.assertEqual(code, 0, output)
        self.assertNotIn('PLIK', output)
        (docs / 'TODO.md').write_text('# TODO\n' + done + '- [x] T-011 | opis\n' + 'x\n' * 187, encoding='utf-8')
        code, output = self.kier('env', '--no-fetch')
        self.assertEqual(code, 0, output)
        self.assertRegex(output, r'PLIK: docs/TODO\.md — 200 linii \(limit 150\): \S')
        self.assertRegex(output, r'PLIK: docs/TODO\.md — „Zrobione” ma 11 wpisów .*docs/DONE\.md')
        self.assertEqual(output.count('PLIK:'), 2, output)

    @unittest.skipIf(os.name == 'nt' or (hasattr(os, 'geteuid') and os.geteuid() == 0),
                     'uprawnienia pliku POSIX (root je omija)')
    def test_env_skips_an_unreadable_state_file(self):
        (self.repo / 'docs').mkdir()
        todo = self.repo / 'docs/TODO.md'
        todo.write_text('linia\n' * 200, encoding='utf-8')
        todo.chmod(0)
        self.addCleanup(todo.chmod, 0o644)
        code, output = self.kier('env', '--no-fetch')
        self.assertEqual(code, 0, output)
        self.assertNotIn('PLIK', output)

    def test_unexpected_exception_is_an_error_not_red_tests(self):
        with mock.patch.object(kier, 'cmd_env', side_effect=RuntimeError('awaria')):
            code, output = self.kier('env')
        self.assertEqual(code, 2, output)
        self.assertIn('WYNIK: BŁĄD', output)
        self.assertNotIn('Traceback', output)
        self.assertIn('RuntimeError: awaria', (self.repo / '.kierownik/log/kier.log').read_text(encoding='utf-8'))
        self.task('T-026', 'x', 'a\n', 'A\n')
        with mock.patch.object(kier, 'cleanup', side_effect=RuntimeError('awaria')):
            code, output = self.kier('merge', 'T-026')
        self.assertEqual(code, 6, output)
        self.assertIn('scalone i zielone, bez push', output)

    def test_ro_check_rejects_a_source_file_in_a_build_directory(self):
        self.task('T-024', 'r', 'a\n', 'A\n')
        self.kier('worktree', '--rec', 'T-024')
        rec = self.repo / '.kierownik/wt/T-024-rec'
        (rec / 'build').mkdir()
        (rec / 'build/new_source.py').write_text('print(1)\n')
        code, output = self.kier('ro-check', str(rec), '--sha', self.git('rev-parse', 'task/T-024-r'))
        self.assertEqual(code, 3, output)

    def test_env_does_not_fast_forward_over_an_ignored_local_file(self):
        other = self.repo.parent / 'other'
        subprocess.run(['git', 'clone', '-q', str(self.remote), str(other)], check=True)
        self.git('config', 'user.name', 'Fixture', cwd=other)
        self.git('config', 'user.email', 'fixture@example.invalid', cwd=other)
        (other / 'local.py').write_text('z remote\n')
        self.git('add', '-f', 'local.py', cwd=other)
        self.git('commit', '-qm', 'zdalnie śledzony local.py', cwd=other)
        self.git('push', '-q', 'origin', 'main', cwd=other)
        (self.repo / 'local.py').write_text('właściciela\n')
        before = self.git('rev-parse', 'HEAD')
        code, output = self.kier('env')
        self.assertEqual(code, 3, output)
        self.assertIn('local.py', output)
        self.assertEqual((self.repo / 'local.py').read_text(), 'właściciela\n')
        self.assertEqual(self.git('rev-parse', 'HEAD'), before)
        (self.repo / 'local.py').unlink()
        code, output = self.kier('env')
        self.assertEqual(code, 0, output)
        self.assertIn('FAST-FORWARD', output)

    def test_refreshing_the_review_directory_keeps_an_ignored_local_file(self):
        path = self.task('T-031', 'r', 'a\n', 'A\n')
        self.assertEqual(self.kier('worktree', '--rec', 'T-031')[0], 0)
        rec = self.repo / '.kierownik/wt/T-031-rec'
        (rec / 'local.py').write_text('właściciela\n')
        (path / 'local.py').write_text('z zadania\n')
        self.git('add', '-f', 'local.py', cwd=path)
        self.git('commit', '-qm', 'feat(T-031): local.py', cwd=path)
        code, output = self.kier('worktree', '--rec', 'T-031')
        self.assertEqual(code, 3, output)
        self.assertEqual((rec / 'local.py').read_text(), 'właściciela\n')
        (rec / 'local.py').unlink()
        code, output = self.kier('worktree', '--rec', 'T-031')
        self.assertEqual(code, 0, output)
        self.assertEqual((rec / 'local.py').read_text(), 'z zadania\n')

    def test_restoring_a_revert_keeps_an_ignored_file_standing_in_a_parent_path(self):
        path = self.add_file('T-040', 'r', 'private/new_source.py', 'z gałęzi\n')
        self.assertEqual(self.kier('merge', 'T-040', '--no-cleanup')[0], 0)
        self.git('revert', '--no-edit', '-m', '1', 'HEAD')
        (self.repo / 'private').write_text('plik właściciela\n')
        (path / 'f.txt').write_text('poprawka\n')
        self.git('commit', '-qam', 'fix(T-040)', cwd=path)
        code, output = self.kier('merge', 'T-040', '--no-cleanup')
        self.assertEqual(code, 3, output)
        self.assertNotIn('COFNIĘTO REWERT', output)
        self.assertEqual((self.repo / 'private').read_text(), 'plik właściciela\n')

    def test_undo_after_tests_never_overwrites_what_the_tests_left(self):
        script = ('import os, shutil, sys\n'
                  'owner = open("private/owner.txt").read()\n'
                  'shutil.rmtree("private")\n'
                  'open("private", "w").write(owner)\n'
                  'sys.exit(1)\n')
        (self.repo / 't41.py').write_text(script)
        (self.repo / 'AGENTS.md').write_text(AGENTS.replace(TEST, f'"{sys.executable}" t41.py'))
        self.git('add', 't41.py', 'AGENTS.md')
        self.git('commit', '-qm', 'test: t41')
        self.add_file('T-041', 't', 'private/tracked.py', 'śledzony\n')
        (self.repo / 'private').mkdir()
        (self.repo / 'private/owner.txt').write_text('praca właściciela\n')
        stashes = self.git('stash', 'list')
        code, output = self.kier('merge', 'T-041', '--no-cleanup')
        self.assertEqual(code, 2, output)
        self.assertEqual((self.repo / 'private').read_text(), 'praca właściciela\n')
        self.assertEqual(self.git('stash', 'list'), stashes)

    def test_undo_after_tests_checks_the_source_of_a_rename(self):
        script = ('import shutil, subprocess, sys\n'
                  'subprocess.run(["git", "mv", "private/tracked.py", "moved.py"], check=True)\n'
                  'owner = open("private/owner.txt").read()\n'
                  'shutil.rmtree("private")\n'
                  'open("private", "w").write(owner)\n'
                  'sys.exit(1)\n')
        (self.repo / 't42.py').write_text(script)
        (self.repo / 'AGENTS.md').write_text(AGENTS.replace(TEST, f'"{sys.executable}" t42.py'))
        self.git('add', 't42.py', 'AGENTS.md')
        self.git('commit', '-qm', 'test: t42')
        self.add_file('T-042', 't', 'private/tracked.py', 'śledzony\n')
        (self.repo / 'private').mkdir()
        (self.repo / 'private/owner.txt').write_text('praca właściciela\n')
        stashes = self.git('stash', 'list')
        code, output = self.kier('merge', 'T-042', '--no-cleanup')
        self.assertEqual(code, 2, output)
        self.assertEqual((self.repo / 'private').read_text(), 'praca właściciela\n')
        self.assertEqual(self.git('stash', 'list'), stashes)

    def test_tests_changing_a_file_in_a_subdirectory_are_stashed_not_blocked(self):
        (self.repo / 'src').mkdir()
        (self.repo / 'src/m.py').write_text('x = 1\n')
        (self.repo / 't43.py').write_text('import sys\nopen("src/m.py", "w").write("x = 2\\n")\nsys.exit(1)\n')
        (self.repo / 'AGENTS.md').write_text(AGENTS.replace(TEST, f'"{sys.executable}" t43.py'))
        self.git('add', '.')
        self.git('commit', '-qm', 'test: t43')
        self.task('T-043', 's', 'a\n', 'A\n')
        code, output = self.kier('merge', 'T-043', '--no-cleanup')
        self.assertEqual(code, 1, output)
        self.assertIn('kier: zmiany testów T-043', self.git('stash', 'list'))
        self.assertEqual((self.repo / 'src/m.py').read_text(), 'x = 1\n')

    def hook(self, body):
        hook = self.repo / '.git/hooks/post-index-change'
        hook.write_text(f'#!{sys.executable}\nimport os, subprocess\n{body}')
        hook.chmod(0o755)

    def test_plain_directory_in_place_of_a_review_worktree_is_refused(self):
        self.task('T-070', 'r', 'a\n', 'A\n')
        plain = self.repo / '.kierownik/wt/T-070-rec'
        plain.mkdir(parents=True)
        (plain / 'notatki.txt').write_text('moje\n')
        code, output = self.kier('worktree', '--rec', 'T-070')
        self.assertEqual(code, 3, output)
        self.assertEqual(self.git('branch', '--show-current'), 'main')
        self.assertEqual((plain / 'notatki.txt').read_text(), 'moje\n')
        code, output = self.kier('ro-check', str(plain), '--sha', self.git('rev-parse', 'HEAD'))
        self.assertEqual(code, 3, output)

    @unittest.skipIf(os.name == 'nt', 'hooki z shebangiem Pythona zależą od powłoki Git for Windows')
    def test_merge_conflict_is_left_open_when_abort_would_overwrite_a_changed_file(self):
        self.task('T-071', 'a', 'a\n', 'A1\n')
        path = self.add_file('T-072', 'b', 'local.py', 'z gałęzi\n')
        (path / 'f.txt').write_text('A2\nb\nc\n')
        self.git('commit', '-qam', 'feat(T-072): f', cwd=path)
        self.assertEqual(self.kier('merge', 'T-071')[0], 0)
        self.hook('if os.path.exists("local.py") and open("local.py").read() != "właściciel\\n":\n'
                  '    open("local.py", "w").write("właściciel\\n")\n')
        code, output = self.kier('merge', 'T-072', '--no-cleanup')
        self.assertEqual(code, 4, output)
        self.assertFalse((self.repo / '.git/MERGE_HEAD').exists())
        self.assertFalse((self.repo / 'local.py').exists())

    @unittest.skipIf(os.name == 'nt', 'hooki z shebangiem Pythona zależą od powłoki Git for Windows')
    def test_undo_rechecks_after_the_stash(self):
        (self.repo / 'old.txt').write_text('śledzony\n')
        with (self.repo / '.gitignore').open('a') as ignore:
            ignore.write('old.txt\n')
        (self.repo / 't73.py').write_text('import sys\nopen("f.txt", "a").write("x\\n")\nsys.exit(1)\n')
        (self.repo / 'AGENTS.md').write_text(AGENTS.replace(TEST, f'"{sys.executable}" t73.py'))
        self.git('add', '-f', '.')
        self.git('commit', '-qm', 'test: t73')
        path = self.task('T-073', 'd', 'a\n', 'A\n')
        self.git('rm', '-q', 'old.txt', cwd=path)
        self.git('commit', '-qm', 'feat(T-073): bez old.txt', cwd=path)
        self.hook('stashes = subprocess.run(["git", "stash", "list"], capture_output=True, text=True).stdout\n'
                  'if stashes and not os.path.exists("old.txt"):\n'
                  '    open("old.txt", "w").write("właściciel\\n")\n')
        code, output = self.kier('merge', 'T-073', '--no-cleanup')
        self.assertEqual(code, 2, output)
        self.assertEqual((self.repo / 'old.txt').read_text(), 'właściciel\n')

    def test_registered_worktree_without_git_is_never_used_as_the_main_checkout(self):
        self.git('branch', 'feature')
        (self.repo / 'local.py').write_text('z main\n')
        self.git('add', '-f', 'local.py')
        self.git('commit', '-qm', 'local.py śledzony na main')
        path = self.task('T-082', 'x', 'a\n', 'A\n')
        (path / '.git').unlink()
        self.git('switch', '-q', 'feature')
        (self.repo / 'local.py').write_text('właściciela\n')
        before = self.git('rev-parse', 'HEAD')
        for command in (('sync', 'T-082'), ('cleanup', 'T-082')):
            code, output = self.kier(*command)
            self.assertEqual(code, 3, (command, output))
        self.assertEqual(self.git('rev-parse', 'HEAD'), before)
        self.assertEqual(self.git('branch', '--show-current'), 'feature')
        self.assertEqual((self.repo / 'local.py').read_text(), 'właściciela\n')

    @unittest.skipIf(os.name == 'nt', 'dowiązanie katalogu wymaga uprawnień na Windows (junction: mklink /J)')
    def test_link_to_the_main_checkout_is_not_a_review_directory(self):
        self.task('T-084', 'r', 'a\n', 'A\n')
        link = self.repo / '.kierownik/wt/T-084-rec'
        link.symlink_to(self.repo, target_is_directory=True)
        code, output = self.kier('worktree', '--rec', 'T-084')
        self.assertEqual(code, 3, output)
        self.assertEqual(self.git('branch', '--show-current'), 'main')

    @unittest.skipIf(os.name == 'nt', 'hooki z shebangiem Pythona zależą od powłoki Git for Windows')
    def test_conflict_is_detected_before_anything_is_written(self):
        self.task('T-085', 'a', 'a\n', 'A1\n')
        self.task('T-086', 'b', 'a\n', 'A2\n')
        self.assertEqual(self.kier('merge', 'T-085')[0], 0)
        self.hook('if os.path.exists(".git/MERGE_HEAD"):\n    open(".git/hook-ran", "w").write("1")\n')
        code, output = self.kier('merge', 'T-086', '--no-cleanup')
        self.assertEqual(code, 4, output)
        self.assertIn('KONFLIKT: f.txt', output)
        self.assertFalse((self.repo / '.git/hook-ran').exists())
        self.assertFalse((self.repo / '.git/MERGE_HEAD').exists())
        code, output = self.kier('sync', 'T-086')
        self.assertEqual(code, 4, output)
        self.assertFalse((self.repo / '.git/hook-ran').exists())

    @unittest.skipIf(os.name == 'nt', 'hooki z shebangiem Pythona zależą od powłoki Git for Windows')
    def test_moving_a_worktree_git_file_mid_run_never_redirects_to_the_main_checkout(self):
        self.git('branch', 'feature')
        path = self.task('T-090', 'x', 'a\n', 'A\n')
        (self.repo / 'local.py').write_text('z main\n')
        self.git('add', '-f', 'local.py')
        self.git('commit', '-qm', 'local.py śledzony na main')
        self.git('switch', '-q', 'feature')
        (self.repo / 'local.py').write_text('właściciela\n')
        before = self.git('rev-parse', 'HEAD')
        self.hook(f'if os.getcwd() == {str(path)!r} and os.path.isfile(".git"):\n'
                  '    os.rename(".git", ".git.off")\n')
        self.kier('sync', 'T-090')
        self.assertEqual(self.git('branch', '--show-current'), 'feature')
        self.assertEqual(self.git('rev-parse', 'HEAD'), before)
        self.assertEqual((self.repo / 'local.py').read_text(), 'właściciela\n')

    def test_lint_line_of_the_agents_template_is_found(self):
        code, output = self.kier('test', '--name', 'lint', '--klucz', 'Lint')
        self.assertEqual(code, 0, output)
        self.assertIn('print(42)', output)

    def test_merge_without_test_line_in_agents_is_refused(self):
        (self.repo / 'AGENTS.md').write_text('# bez poleceń\n')
        self.git('commit', '-qam', 'docs: bez testów')
        self.task('T-010', 'x', 'a\n', 'A\n')
        before = self.git('rev-parse', 'HEAD')
        code, output = self.kier('merge', 'T-010')
        self.assertEqual(code, 3, output)
        self.assertEqual(self.git('rev-parse', 'HEAD'), before)

    def test_test_command_comes_from_main_not_from_the_task_branch(self):
        path = self.task('T-011', 'zle', 'c\n', 'BAD\n')
        (path / 'AGENTS.md').write_text(AGENTS.replace(TEST, 'exit 0'))
        self.git('commit', '-qam', 'feat(T-011): podmiana testów', cwd=path)
        code, output = self.kier('merge', 'T-011')
        self.assertEqual(code, 1, output)

    def test_unrelated_task_does_not_restore_someone_elses_revert(self):
        self.task('T-001', 'alfa', 'a\n', 'A\n')
        self.assertEqual(self.kier('merge', 'T-001')[0], 0)
        self.git('revert', '--no-edit', '-m', '1', 'HEAD')
        self.add_file('T-002', 'beta', 'g.txt', 'osobny plik\n')
        code, output = self.kier('merge', 'T-002')
        self.assertEqual(code, 0, output)
        self.assertNotIn('COFNIĘTO REWERT', output)
        self.assertEqual((self.repo / 'f.txt').read_text(), 'a\nb\nc\n')

    def test_tests_that_change_tracked_files_are_not_trusted(self):
        (self.repo / 'check.py').write_text('import sys\nopen("f.txt", "w").write("naprawione\\n")\nsys.exit(0)\n')
        self.git('commit', '-qam', 'test: modyfikuje f.txt')
        self.git('push', '-q', 'origin', 'main')
        self.task('T-012', 'zle', 'c\n', 'BAD\n')
        before = self.git('rev-parse', 'HEAD')
        code, output = self.kier('merge', 'T-012', '--push')
        self.assertEqual(code, 1, output)
        self.assertIn('STASH', output)
        self.assertIn('ZMIENIONE: f.txt', output)
        self.assertIn('testy albo równoległa edycja', output)
        self.assertEqual(self.git('rev-parse', 'HEAD'), before)
        self.assertEqual(self.git('rev-parse', 'origin/main'), before)
        self.assertEqual(self.git('status', '--porcelain'), '')
        self.assertIn('kier: zmiany testów T-012', self.git('stash', 'list'))

    def test_ro_check_rejects_a_new_source_file(self):
        self.task('T-013', 'r', 'a\n', 'A\n')
        self.kier('worktree', '--rec', 'T-013')
        rec = self.repo / '.kierownik/wt/T-013-rec'
        (rec / 'new_source.py').write_text('print(1)\n')
        code, output = self.kier('ro-check', str(rec), '--sha', self.git('rev-parse', 'task/T-013-r'))
        self.assertEqual(code, 3, output)
        self.assertIn('new_source.py', output)

    def test_unknown_main_branch_is_refused_unless_given(self):
        self.git('remote', 'remove', 'origin')
        self.git('branch', '-m', 'main', 'trunk')
        self.git('switch', '-q', '-c', 'feature')
        code, output = self.kier('env', '--no-fetch')
        self.assertEqual(code, 3, output)
        self.git('config', 'init.defaultBranch', 'nieistniejaca')
        code, output = self.kier('--main', 'trunk', 'env', '--no-fetch')
        self.assertEqual(code, 0, output)
        self.assertIn('MAIN: trunk', output)

    def test_exclude_without_final_newline_keeps_existing_rule(self):
        exclude = self.repo / '.git/info/exclude'
        exclude.write_text('private.txt')
        self.assertEqual(self.kier('env', '--no-fetch')[0], 0)
        self.assertIn('private.txt\n.kierownik/\n', exclude.read_text())

    def test_task_names_cannot_escape_the_worktree_directory(self):
        with self.assertRaises(SystemExit):
            self.kier('worktree', '../../poza', 'x')


class NextStepTest(Fixture):
    """T-012: after a non-zero exit of `merge`/`cleanup` the script itself says what the lead does next."""

    add_file = ReviewFindingsTest.add_file

    def line(self, output, key):
        return next(line for line in output.splitlines() if line.startswith(f'{key}: '))

    def test_red_tests_name_the_fix_round_and_the_log(self):
        self.task('T-050', 'zle', 'c\n', 'BAD\n')
        code, output = self.kier('merge', 'T-050', '--push')
        self.assertEqual(code, 1, output)
        self.assertIn('WYNIK: CZERWONE', output)
        after = self.line(output, 'DALEJ')
        self.assertIn('W TOKU', after)
        self.assertIn('`kier.py fix-round T-050`', after)
        self.assertIn('.kierownik/log/T-050-main.log', after)

    def test_failed_push_says_never_force_then_cleanup(self):
        self.task('T-051', 'push', 'a\n', 'A\n')
        self.git('remote', 'set-url', '--push', 'origin', str(self.repo.parent / 'brak.git'))
        code, output = self.kier('merge', 'T-051', '--push')
        self.assertEqual(code, 5, output)
        self.assertIn('WYNIK: BŁĄD', output)
        after = self.line(output, 'DALEJ')
        self.assertIn('nigdy --force', after)
        self.assertIn('`kier.py cleanup T-051`', after)

    def test_incomplete_cleanup_says_compare_secure_then_cleanup(self):
        path = self.task('T-052', 'p', 'a\n', 'A\n')
        (path / 'private').mkdir()
        (path / 'private/work.py').write_text('praca\n')
        code, output = self.kier('merge', 'T-052')
        self.assertEqual(code, 6, output)
        lines = output.splitlines()
        self.assertEqual(lines[-1], 'WYNIK: SPRZĄTANIE NIEPEŁNE')
        after = self.line(output, 'DALEJ')
        self.assertLess(lines.index(self.line(output, 'ZOSTAWIONO')), lines.index(after))
        for part in ('ZOSTAWIONO', 'raportem wykonawcy', 'zabezpiecz albo usuń', '`kier.py cleanup T-052`'):
            self.assertIn(part, after)
        code, output = self.kier('cleanup', 'T-052')
        self.assertEqual(code, 3, output)
        self.assertIn('`kier.py cleanup T-052`', self.line(output, 'DALEJ'))

    def test_failed_undo_says_secure_stash_and_reset(self):
        (self.repo / 't53.py').write_text('import shutil, sys\nowner = open("private/owner.txt").read()\n'
                                          'shutil.rmtree("private")\nopen("private", "w").write(owner)\nsys.exit(1)\n')
        (self.repo / 'AGENTS.md').write_text(AGENTS.replace(TEST, f'"{sys.executable}" t53.py'))
        self.git('add', 't53.py', 'AGENTS.md')
        self.git('commit', '-qm', 'test: t53')
        before = self.git('rev-parse', '--short=9', 'HEAD')
        self.add_file('T-053', 't', 'private/tracked.py', 'śledzony\n')
        (self.repo / 'private').mkdir()
        (self.repo / 'private/owner.txt').write_text('praca właściciela\n')
        code, output = self.kier('merge', 'T-053', '--no-cleanup')
        self.assertEqual(code, 2, output)
        self.assertIn('WYNIK: BŁĄD', output)
        after = self.line(output, 'DALEJ')
        for part in ('zabezpiecz pliki', '`git stash`', f'`git reset --keep {before}`', 'kier.py fix-round T-053'):
            self.assertIn(part, after)

    def test_failed_stash_in_undo_says_merge_stays_secure_and_reset(self):
        script = 'open("f.txt", "a").write("testy\\n")\nopen(".git/index.lock", "w").close()\n'
        (self.repo / 't55.py').write_text(script)
        (self.repo / 'AGENTS.md').write_text(AGENTS.replace(TEST, f'"{sys.executable}" t55.py'))
        self.git('add', 't55.py', 'AGENTS.md')
        self.git('commit', '-qm', 'test: t55')
        before = self.git('rev-parse', '--short=9', 'HEAD')
        self.task('T-055', 'x', 'a\n', 'A\n')
        code, output = self.kier('merge', 'T-055', '--no-cleanup')
        self.assertEqual(code, 2, output)
        self.assertIn('WYNIK: BŁĄD', output)
        self.assertIn('(ze scaleniem, bez push)', self.line(output, 'POWÓD'))
        after = self.line(output, 'DALEJ')
        for part in ('bez push', 'zabezpiecz pliki', f'`git reset --keep {before}`', 'kier.py fix-round T-055'):
            self.assertIn(part, after)

    def test_ro_check_refusal_says_the_role_directory_changed(self):
        self.task('T-056', 'r', 'a\n', 'A\n')
        code, output = self.kier('worktree', '--rec', 'T-056')
        self.assertEqual(code, 0, output)
        rec = self.repo / '.kierownik/wt/T-056-rec'
        (rec / 'f.txt').write_text('zmiana\n')
        code, output = self.kier('ro-check', str(rec), '--sha', self.git('rev-parse', 'task/T-056-r'))
        self.assertEqual(code, 3, output)
        after = self.line(output, 'DALEJ')
        self.assertNotIn('repozytorium bez zmian', after)
        self.assertIn('T-056-rec', after)
        self.assertIn('kier.py worktree --ro', after)

    def test_refusal_says_nothing_changed(self):
        self.task('T-054', 'x', 'a\n', 'A\n')
        (self.repo / 'f.txt').write_text('local\n')
        code, output = self.kier('merge', 'T-054')
        self.assertEqual(code, 3, output)
        self.assertIn('WYNIK: ODMOWA', output)
        self.assertIn('repozytorium bez zmian', self.line(output, 'DALEJ'))


class NoTestsRunTest(Fixture):
    """T-013: a merge whose tests ran nothing (zero tests, or all skipped) is undone before push and cleanup."""

    def merge_with(self, task, script):
        (self.repo / 'probe.py').write_text(script)
        (self.repo / 'AGENTS.md').write_text(AGENTS.replace(TEST, f'"{sys.executable}" probe.py'))
        self.git('add', 'probe.py', 'AGENTS.md')
        self.git('commit', '-qm', f'test: {task}')
        self.git('push', '-q', 'origin', 'main')
        path = self.task(task, 'x', 'a\n', 'A\n')
        before = self.git('rev-parse', 'HEAD')
        code, output = self.kier('merge', task, '--push')
        return code, output, before, path

    def assert_undone(self, code, output, before, path):
        self.assertEqual(code, 1, output)
        self.assertIn('POWÓD: zero wykonanych testów — wynik niczego nie dowodzi\n', output)
        self.assertIn('DALEJ: ', output)
        self.assertIn('WYNIK: CZERWONE', output)
        self.assertNotIn('PUSH:', output)
        self.assertNotIn('USUNIĘTO', output)
        self.assertEqual(self.git('rev-parse', 'HEAD'), before)
        self.assertEqual(self.git('rev-parse', 'origin/main'), before)
        self.assertTrue(path.is_dir())

    def test_zero_tests_undo_the_merge(self):
        self.assert_undone(*self.merge_with('T-060', 'print("Ran 0 tests in 0.000s")\nprint()\nprint("OK")\n'))

    def test_only_skipped_tests_undo_the_merge(self):
        script = ('import unittest\n\nclass T(unittest.TestCase):\n'
                  '    @unittest.skip("brak")\n    def test_a(self):\n        pass\n\n'
                  '    @unittest.skip("brak")\n    def test_b(self):\n        pass\n\n'
                  'unittest.main()\n')
        code, output, before, path = self.merge_with('T-061', script)
        self.assertIn('LICZBY: passed=0 failed=0 skipped=2', output)
        self.assert_undone(code, output, before, path)

    def test_compound_command_with_executed_tests_then_only_skipped_is_kept(self):
        passing = 'import unittest\n\nclass T(unittest.TestCase):\n    def test_a(self):\n        pass\n\n' \
                  '    def test_b(self):\n        pass\n\nunittest.main()\n'
        skipped = 'import unittest\n\nclass T(unittest.TestCase):\n    @unittest.skip("brak")\n' \
                  '    def test_a(self):\n        pass\n\nunittest.main()\n'
        (self.repo / 'ok.py').write_text(passing)
        (self.repo / 'skip.py').write_text(skipped)
        both = f'"{sys.executable}" ok.py && "{sys.executable}" skip.py'
        (self.repo / 'AGENTS.md').write_text(AGENTS.replace(TEST, both))
        self.git('add', 'ok.py', 'skip.py', 'AGENTS.md')
        self.git('commit', '-qm', 'test: T-063')
        self.task('T-063', 'x', 'a\n', 'A\n')
        code, output = self.kier('merge', 'T-063', '--no-cleanup')
        self.assertEqual(code, 0, output)
        self.assertIn('LICZBY: passed=0 failed=0 skipped=1', output)
        self.assertIn('UWAGA: zero testów — wynik niczego nie dowodzi', output)
        self.assertNotIn('COFNIĘTO', output)

    def test_executed_tests_are_seen_in_any_summary_of_the_log(self):
        skipped = 'Ran 1 test in 0.001s\n\nOK (skipped=1)\n'
        self.assertFalse(kier.ran_any(skipped))
        self.assertFalse(kier.ran_any('Ran 0 tests in 0.000s\n\nOK\n'))
        for executed in ('ok  \texample.com/pkg\t0.01s\n', 'FAIL\texample.com/pkg\t0.01s\n',
                         '===== 1 failed in 0.1s =====\n', '===== 3 passed in 0.1s =====\n'):
            self.assertTrue(kier.ran_any(executed + skipped), executed)
            self.assertTrue(kier.ran_any(skipped + executed), executed)

    def test_unrecognised_counts_and_the_test_subcommand_keep_their_behaviour(self):
        self.task('T-062', 'x', 'a\n', 'A\n')
        code, output = self.kier('merge', 'T-062')
        self.assertEqual(code, 0, output)
        self.assertIn('LICZBY: nierozpoznane', output)
        zero = f'"{sys.executable}" -c "print(\'Ran 0 tests in 0s\')"'
        (self.repo / 'AGENTS.md').write_text(AGENTS.replace(TEST, zero))
        self.git('commit', '-qam', 'test: zero')
        code, output = self.kier('test', '--name', 'zero')
        self.assertEqual(code, 0, output)
        self.assertIn('UWAGA: zero testów — wynik niczego nie dowodzi', output)
        self.assertNotIn('WYNIK', output)


class CountTests(unittest.TestCase):
    def test_known_runner_summaries(self):
        cases = {
            '===== 3 passed, 1 failed, 2 skipped in 0.12s =====': 'passed=3 failed=1 skipped=2',
            'Ran 5 tests in 0.1s\n\nFAILED (failures=1, skipped=1)': 'passed=3 failed=1 skipped=1',
            'Ran 4 tests in 0.1s\n\nOK': 'passed=4 failed=0 skipped=0',
            'Tests:       1 failed, 2 skipped, 9 passed, 12 total': 'passed=9 failed=1 skipped=2',
            'test result: ok. 7 passed; 0 failed; 1 ignored; 0 measured': 'passed=7 failed=0 skipped=1',
            'nothing here': 'nierozpoznane',
        }
        for text, expected in cases.items():
            self.assertEqual(kier.count_tests(text), expected, text)


if __name__ == '__main__':
    unittest.main()
