"""Drift guard: the Claude and Codex packages are maintained by hand, so the shared parts must stay in step."""

import sys

sys.dont_write_bytecode = True  # no __pycache__ inside the package directories the installers copy

import importlib.util
from pathlib import Path
import re
import unittest

REPO = Path(__file__).resolve().parents[1]
CLAUDE = REPO / 'claude' / 'kierownik'
CODEX = REPO / 'codex' / 'skills' / 'kierownik'
SHARED = ('ZESPOL_WZOR.md', 'ZESPOL_PROCEDURY.md', 'URUCHAMIANIE_CLI.md', 'scripts/kier.py')
PROTOCOL = ('TODO', 'W TOKU', 'DO SPRAWDZENIA', 'GOTOWE', 'ZABLOKOWANE', 'ZALICZONE', 'DO POPRAWY', 'BLOKUJĄCE',
            'OPCJONALNE', 'NIE SPRAWDZONO', 'przydział', 'ścieżka szybka', 'recenzja tą samą klasą',
            'Registry v12, schemat 2', 'KONFLIKT', 'COLLECT FINISHED ORDERS', 'Tryb etapu')
ORDER_FIELDS = ('ZADANIE', 'PO CO', 'PRZECZYTAJ', 'ŚRODOWISKO', 'ZAKRES', 'KRYTERIA', 'KONFLIKT', 'NIE',
                'RECENZJA', 'PYTANIE')
SHORTCUTS = ('status', 'dalej', 'pomysł:', 'zmiana:', 'zespół:', 'tryb:', 'stop')
# (lines, bytes) per host, equal to the state after stage E2: lines alone are dodged by making them longer.
SKILL_LIMITS = {'claude': (383, 33571), 'codex': (318, 27086)}
# The same rule, word for word, in both skills (whitespace normalised).
SAME_RULES = (
    'write nothing in the main directory until its `WYNIK:` line',  # T-004: KIER merge undoes on changed files
    'Before a planned handoff collect every running order or wait for it; start no new background order just before '
    'it.',  # T-007: orders must not get lost when the thread is handed off
    'Any other exit code: do what its `POWÓD:` and `DALEJ:` lines say.',  # T-012: kier.py says what to do next
    # T-013: the merge gate is the lead's own run; a numbers drop after it means the merge is not verified
    "only when the reviewer reported passed/failed/skipped equal to the executor's report and skipped tests don't "
    'concern the task criteria; no numbers, a contradiction or `LICZBY: nierozpoznane` → run it. Merge `LICZBY` with '
    "fewer passed or more skipped than the reviewer's → no GOTOWE: remove the cause, `KIER test` on main;",
    # T-015: the lead plans a simple stage; the architect (NAJMOCNIEJSZY) only where there are decisions or risk
    'a stage that meets the zwarty conditions with no task ŚREDNIE/WYSOKIE you plan yourself, then plan review',
)


def read(path: Path) -> str:
    return path.read_text(encoding='utf-8')


class SharedFilesTest(unittest.TestCase):
    def test_shared_files_are_byte_identical(self):
        for name in SHARED:
            self.assertEqual((CLAUDE / name).read_bytes(), (CODEX / name).read_bytes(), name)

    def test_protocol_words_appear_in_both_skills(self):
        for skill in (CLAUDE / 'SKILL.md', CODEX / 'SKILL.md'):
            text = read(skill)
            for word in PROTOCOL:
                self.assertIn(word, text, f'{word} w {skill.relative_to(REPO)}')

    def test_order_fields_appear_in_both_templates(self):
        for orders in (CLAUDE / 'ZLECENIA.md', CODEX / 'ZLECENIA.md'):
            text = read(orders)
            for field in ORDER_FIELDS:
                self.assertRegex(text, rf'(?m)^\s*\[?{field}:', f'{field} w {orders.relative_to(REPO)}')

    def test_owner_shortcuts_appear_in_both_skills(self):
        for skill in (CLAUDE / 'SKILL.md', CODEX / 'SKILL.md'):
            text = read(skill)
            for shortcut in SHORTCUTS:
                self.assertIn(f'`{shortcut}', text, f'{shortcut} w {skill.relative_to(REPO)}')

    def test_every_kier_subcommand_named_in_the_prompts_exists(self):
        spec = importlib.util.spec_from_file_location('kierownik_kier_spojnosc', CLAUDE / 'scripts' / 'kier.py')
        kier = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(kier)
        actions = next(a for a in kier.parser()._actions if a.dest == 'cmd')
        known = set(actions.choices)
        files = [CLAUDE / 'SKILL.md', CODEX / 'SKILL.md', CLAUDE / 'URUCHAMIANIE_CLI.md', CLAUDE / 'ZLECENIA.md',
                 CLAUDE / 'ZESPOL_PROCEDURY.md']
        for path in files:
            for name in re.findall(r'(?:KIER|kier\.py) ([a-z][a-z-]+)', read(path)):
                self.assertIn(name, known, f'kier.py {name} w {path.relative_to(REPO)}')

    @unittest.skipIf(sys.version_info < (3, 11), 'część Codex wymaga Pythona 3.11+ (tomllib)')
    def test_recreatable_patterns_match_in_both_scripts(self):
        modules = []
        for path in (CLAUDE / 'scripts' / 'kier.py', CODEX / 'scripts' / 'run_agent.py'):
            spec = importlib.util.spec_from_file_location(f'kierownik_{path.stem}_wzorce', path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            modules.append(module)
        self.assertEqual(modules[0].CACHE, modules[1].CACHE)

    def test_no_stale_versions_in_codex_metadata(self):
        for path in (CODEX / 'agents' / 'openai.yaml', REPO / 'codex' / 'install.py'):
            self.assertNotRegex(read(path), r'v1[01]\b', str(path.relative_to(REPO)))

    def test_shared_rules_are_worded_the_same_in_both_skills(self):
        for skill in (CLAUDE / 'SKILL.md', CODEX / 'SKILL.md'):
            text = ' '.join(read(skill).split())
            for rule in SAME_RULES:
                self.assertIn(rule, text, skill.relative_to(REPO))

    def test_installed_files_name_no_version_but_the_current_one(self):
        def headline(path: Path) -> str:
            lines = read(path).splitlines()
            if lines and lines[0] == '---':  # YAML frontmatter of skills and agents
                lines = lines[lines.index('---', 1) + 1:]
            return next((line for line in lines if line.strip() and not line.startswith('#!')), '')

        current = re.search(r'\bv\d+\b', headline(CLAUDE / 'SKILL.md')).group()
        files = [*CLAUDE.rglob('*'), *(REPO / 'claude' / 'agents').glob('*.md'), *CODEX.rglob('*')]
        stale = [f'{path.relative_to(REPO).as_posix()}: {headline(path)}' for path in sorted(files)
                 if path.is_file() and '__pycache__' not in path.parts and path.suffix != '.pyc'
                 and set(re.findall(r'\bv\d+\b', headline(path))) - {current}]
        self.assertEqual(stale, [], f'wersje inne niż {current}')

    def test_skill_stays_short(self):
        for host, skill in (('claude', CLAUDE / 'SKILL.md'), ('codex', CODEX / 'SKILL.md')):
            lines, size = SKILL_LIMITS[host]
            self.assertLessEqual(len(read(skill).splitlines()), lines, f'linie {skill.relative_to(REPO)}')
            self.assertLessEqual(len(skill.read_bytes()), size, f'bajty {skill.relative_to(REPO)}')

    def test_every_role_works_in_the_foreground(self):
        roles = list((REPO / 'claude' / 'agents').glob('kier-*.md')) + list((CODEX / 'roles').glob('kier-*.toml'))
        self.assertEqual(len(roles), 8)
        for role in roles:
            self.assertIn('never start background processes', ' '.join(read(role).split()).lower(), role.name)

    def test_lead_can_wait_for_its_subagents(self):
        self.assertIn('"CLAUDE_CODE_FORK_SUBAGENT": "0"', read(CLAUDE / 'SZABLONY.md'))
        for skill in (CLAUDE / 'SKILL.md', CODEX / 'SKILL.md'):
            text = ' '.join(read(skill).split())
            self.assertIn('under `status` only list', text, skill.relative_to(REPO))
            self.assertIn('under `stop` only record', text, skill.relative_to(REPO))

    def test_state_header_templates_hold_no_fields_that_go_stale(self):
        for templates in (CLAUDE / 'SZABLONY.md', CODEX / 'SZABLONY.md'):
            text = read(templates)
            self.assertNotIn('main @ <sha> |', text, templates.relative_to(REPO))
            self.assertIn('Ostatni zweryfikowany: <sha scalenia> (<co potwierdzono>)', text)
            self.assertIn('Aktualizacja: po etapie E<n>\n', text)

    def test_template_carries_no_pre_given_consent(self):
        self.assertNotIn('2026-10-18', read(CLAUDE / 'ZESPOL_WZOR.md'))
        self.assertIn('BRAK', read(CLAUDE / 'ZESPOL_WZOR.md'))


if __name__ == '__main__':
    unittest.main()
