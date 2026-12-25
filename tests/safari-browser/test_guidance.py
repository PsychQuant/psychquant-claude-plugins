import contextlib
import io
import json
from pathlib import Path
import re
import subprocess
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
PLUGIN = ROOT / 'plugins/safari-browser'


class CommandExampleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        prose = (PLUGIN / 'skills/safari-browser/references/command-results.md').read_text()
        code = re.search(r'```python\n(.*?)\n```', prose, re.S).group(1)
        cls.namespace = {}
        exec(compile(code, 'command-results.md', 'exec'), cls.namespace)

    def run_sequence(self, code, stderr):
        calls = []
        def fake(args, **kwargs):
            calls.append(args)
            return subprocess.CompletedProcess(args, code, '{"ok":true}\n', stderr)
        stream = io.StringIO()
        with patch('subprocess.run', side_effect=fake), contextlib.redirect_stderr(stream):
            try:
                for args in [('get', 'title'), ('click', '@e1')]:
                    self.namespace['checked'](*args)
            except BaseException as error:
                return calls, error, stream.getvalue()
        return calls, None, stream.getvalue()

    def test_nonzero_preserves_status_and_stops_next_action(self):
        calls, error, stderr = self.run_sequence(23, 'read failed\nmore detail\n')
        self.assertEqual(len(calls), 1)
        self.assertIsInstance(error, SystemExit)
        self.assertEqual(error.code, 23)
        self.assertEqual(stderr, 'read failed\nmore detail\n')

    def test_exit_zero_warning_after_notice_stops_next_action(self):
        calls, error, stderr = self.run_sequence(0, 'notice\n⚠ BLOCKING DIALOG in window id 42: test\n')
        self.assertEqual(len(calls), 1)
        self.assertIsInstance(error, RuntimeError)
        self.assertTrue(stderr.startswith('notice\n'))
        self.assertIn('BLOCKING DIALOG', stderr)

    def test_signal_status_is_preserved(self):
        calls, error, _ = self.run_sequence(-15, '')
        self.assertEqual(len(calls), 1)
        self.assertEqual(error.code, 143)

    def test_success_keeps_json_separate_from_diagnostics(self):
        namespace = self.namespace
        with patch('subprocess.run', return_value=subprocess.CompletedProcess([], 0, '[1]\n', 'note\nmore\n')):
            with contextlib.redirect_stderr(io.StringIO()) as stderr:
                output, first = namespace['checked']('history', '--json')
        self.assertEqual(json.loads(output), [1])
        self.assertEqual(first, 'note')
        self.assertEqual(stderr.getvalue(), 'note\nmore\n')


class PackagingTests(unittest.TestCase):
    def test_new_skill_matches_authoritative_playbook_contract(self):
        path = PLUGIN / 'skills/safari-google-fill/SKILL.md'
        source = path.read_text()
        front, body = source.split('---', 2)[1:]
        self.assertEqual(re.findall(r'^(\w[\w-]*):', front, re.M), ['name', 'description', 'allowed-tools'])
        self.assertIn('name: ' + path.parent.name, front)
        description = re.search(r'^description: (.*)$', front, re.M).group(1)
        self.assertLessEqual(len(description), 200)
        self.assertIn('Safari', description)
        self.assertIn('Google Forms', description)
        self.assertEqual(re.findall(r'^## (.*)$', body, re.M),
                         ['When to use', 'Preconditions', 'Steps', 'Error handling', 'Verification', 'Gotchas'])
        for section in re.split(r'^## .*$', body, flags=re.M)[1:]:
            self.assertTrue(section.strip())

    def test_plugin_and_marketplace_versions_and_descriptions_match(self):
        plugin = json.loads((PLUGIN / 'plugin.json').read_text())
        market = json.loads((ROOT / '.claude-plugin/marketplace.json').read_text())
        entry = next(p for p in market['plugins'] if p['name'] == 'safari-browser')
        self.assertEqual(plugin['version'], '2.14.1')
        self.assertEqual(entry['version'], plugin['version'])
        self.assertEqual(entry['description'], plugin['description'])
        self.assertTrue((ROOT / entry['source']).is_dir())

    # spectra-scenario: skill-bash-preapproval / A skill of safari-browser uses a subcommand / steps of the skills
    def test_each_subcommand_has_a_rule_or_is_asked_for(self):
        asks = {'js', 'exec', 'screenshot', 'save-image', 'save-pdf', 'pdf', 'pdf-cache get', 'self-update', 'setup',
                'daemon', 'mcp'}
        skills = {path.parent.name: path.read_text().split('---', 2)[1:] for path in PLUGIN.glob('skills/*/SKILL.md')}
        granted, used = {}, {}
        for skill, (front, body) in skills.items():
            rules = [line for line in re.findall(r'^  - (.*)$', front, re.M) if 'Bash' in line]
            for rule in rules:
                self.assertRegex(rule, rf'^Bash\(safari-browser (?:{SUBCOMMAND}) \*\)$', skill)
            granted[skill] = {rule[len('Bash(safari-browser '):-len(' *)')] for rule in rules}
            self.assertEqual(granted[skill] & (asks | {'pdf-cache'}), set(), skill)
            used[skill] = set(subcommands(body)) - asks
        for skill in skills:
            with self.subTest(skill=skill):
                if skill == 'safari-browser':                           # it may have rules for more than it shows
                    self.assertEqual({one for one in used[skill] if not {one, one.split()[0]} & granted[skill]}, set())
                else:                                                   # a playbook has a rule for each step, and no other
                    self.assertEqual(granted[skill], used[skill])

    def test_a_stray_backtick_does_not_hide_a_command(self):
        command = 'safari-browser exec x'
        for before in ('```bash\necho "`"\n```\n', '~~~\n`\n~~~\n', 'A \\` in the text.\n', 'One ` alone.\n\n'):
            for form in ('`%s`', 'Use ``%s`` here', '- run `%s`', '| `%s` | x |'):
                with self.subTest(before=before, form=form):
                    self.assertEqual(subcommands(before + form % command), ['exec'])
        for text in (f'- one ` alone\n- run `{command}`', f'1. one ` alone\n2. run `{command}`',      # each line a block
                     f'| ` | b |\n| `{command}` | x |', f'## One ` alone\nRun `{command}`.',
                     f'| a ` b | `{command}` |', f'one ` alone\n***\nrun `{command}`', f'one ` alone\n> run `{command}`',
                     f'> one ` alone\n>\n> run `{command}`', f'> - one ` alone\n> - run `{command}`',
                     '> run `safari-browser\nexec x`', '- ```bash\n  safari-browser exec x\n  ```', f'```x``` one, `{command}`',
                     f'a \\\\`{command}`', f'a \\``{command}`', '> run `safari-browser\nexec x and\n> more` text',
                     '> ```bash\n> safari-browser \\\n>   exec x\n> ```',
                     *(f'{before}\none ` alone\n> run `{command}`' for before in (         # only a paragraph goes on without `>`
                         '> ## Title', '> ```\n> x\n> ```', '> ~~~\n> x\n> ~~~', '> ***', '> | a |\n> |---|', '> ```\n> x',
                         '> - ## T', '> Title\n> ===', '>     code', '> <!-- x -->', '> a | b\n> --|--', '> [x]: y')),
                     '> ```x``` run `safari-browser\nexec x`\n> more', '> | x\nrun `safari-browser\n> exec x`',
                     '> ```x``` run\nthen `safari-browser\n> exec x` more'):
            with self.subTest(text=text):
                self.assertEqual(subcommands(text), ['exec'])
        self.assertEqual(subcommands('One line `safari-browser\nopen <url>` and prose about safari-browser exec.'), ['open'])

    def test_a_command_that_goes_on_after_a_backslash_is_found(self):
        self.assertEqual(subcommands('```bash\nsafari-browser \\\n    pdf-cache \\\n  get --url x\nsafari-browser open\n```\n'),
                         ['pdf-cache get', 'open'])
        self.assertEqual(subcommands('```bash\nsafari-browser\\\n\t exec x\n```\n'), ['exec'])
        self.assertEqual(subcommands('```bash\nwhich safari-browser\nopen x\n```\n'), [])

    def test_reference_links_resolve(self):
        skill = PLUGIN / 'skills/safari-browser/SKILL.md'
        for link in re.findall(r'\]\((references/[^)]+)\)', skill.read_text()):
            self.assertTrue((skill.parent / link).is_file(), link)


class PlaudUploadClaimsTests(unittest.TestCase):
    """safari-plaud-upload uploads a file and stops. Plaud does not transcribe on upload, so
    neither the description nor Verification may suggest that a transcript is on its way (#132)."""

    @classmethod
    def setUpClass(cls):
        cls.path = PLUGIN / 'skills/safari-plaud-upload/SKILL.md'
        cls.front, cls.body = cls.path.read_text().split('---', 2)[1:]
        cls.value = re.search(r'^description: (.*)$', cls.front, re.M).group(1)
        cls.description = cls.value.strip('"')
        parts = re.split(r'^## (.*)$', cls.body, flags=re.M)
        cls.sections = dict(zip(parts[1::2], parts[2::2]))

    def test_the_playbook_contract_still_holds(self):
        self.assertEqual(re.findall(r'^(\w[\w-]*):', self.front, re.M), ['name', 'description', 'allowed-tools'])
        self.assertIn('name: ' + self.path.parent.name, self.front)
        self.assertLessEqual(len(self.description), 200)
        self.assertIn('Safari', self.description)
        self.assertEqual(list(self.sections),
                         ['When to use', 'Preconditions', 'Steps', 'Error handling', 'Verification', 'Gotchas'])

    def test_yaml_can_read_the_description(self):
        # Without quotes, `: ` (as in "Upload only: it") is an error in YAML, and ` #` starts a comment.
        self.assertRegex(self.value, r'^(?:"[^"\\]*"|(?!["\'])(?:(?!: | #).)*)$')

    def test_description_does_not_promise_transcription(self):
        self.assertNotRegex(self.description, r'(?i)trigger\w* (Plaud )?transcri')
        self.assertNotRegex(self.description, r'(?i)\btranscribe\b')
        # The only mention of transcription is the denial.
        self.assertEqual(re.findall(r'(?i)[^.]*transcri[^.]*', self.description),
                         [' Upload only: it does not start transcription'])

    def test_no_step_presses_generate_and_the_body_says_so(self):
        steps = self.sections['Steps']
        self.assertIn('safari-browser upload', '\n'.join(code_blocks(steps)))
        # The whole section: the command is `click @eN`, and only the prose around it names the button.
        self.assertNotRegex(steps, r'(?i)generate|產生|生成')
        intro = self.body.split('## When to use')[0]
        self.assertIn('stops when the upload is complete', intro)
        self.assertIn('does not start transcription', intro)
        for label in ('準備生成 / Ready to generate', '產生 / Generate', '立即產生 / Generate now'):
            self.assertIn(label, intro)
        self.assertIn('While it waits, tell the user', intro)

    def test_a_request_to_start_transcription_is_routed_out(self):
        when = self.sections['When to use']
        refused = when.split('Do NOT trigger for:')[1]
        self.assertRegex(refused, r'Starting transcription[^\n]*not covered here')
        for line in when.split('Do NOT trigger for:')[0].splitlines():
            if 'transcription' in line:
                self.assertIn('upload only', line)

    def test_verification_names_the_state_a_fresh_upload_sits_in(self):
        verification = self.sections['Verification']
        self.assertIn('準備生成 / Ready to generate', verification)
        self.assertIn('nobody has asked for a transcript yet', verification)
        # The open-ended wording that let "Ready to generate" pass as finished is gone.
        self.assertNotIn('terminal state', verification)
        self.assertNotRegex(verification, r'such as "Ready"')
        self.assertRegex(verification, r'Report the result as "uploaded"')
        self.assertRegex(verification, r'Do not report "transcribing" or "transcribed" unless that is the status shown')
        self.assertIn('is not a finished transcript', verification)

    def test_gotchas_say_that_upload_does_not_transcribe(self):
        gotcha = re.search(r'^- \*\*Upload does not transcribe\*\*.*$', self.sections['Gotchas'], re.M).group()
        # Verification lets the agent report another status that the page shows, so this is not for every upload.
        self.assertIn('When the status is Ready to generate, say that Generate has not been pressed', gotcha)
        self.assertNotRegex(gotcha, r'(?i)always say')

    def test_the_contributor_example_shows_the_same_description(self):
        guide = (PLUGIN / 'skills/CONTRIBUTING-PLAYBOOKS.md').read_text()
        example = re.search(r'^name: safari-plaud-upload\ndescription: (.*)$', guide, re.M).group(1)
        self.assertEqual(example, self.value)


SUBCOMMAND = r'(?:dialog|pdf-cache) [a-z]+|[a-z][a-z-]*'
NEW_BLOCK = r'[ \t]*($|#{1,6}[ \t]|\||[-*+][ \t]|\d+[.)][ \t]|(?:[*_-][ \t]*){3,}$)'          # a line that starts one
# A backslash and what it escapes, the backticks around a code span and its text, or backticks without a partner.
CODE_SPAN = r'\\[^\n]|(`+)(?!`)(.+?)(?<!`)\1(?!`)|`+'


def subcommands(markdown):
    """Every `safari-browser <word>` in a code block or between backticks is a command. The rest is prose.
    A line without `>` behind a quotation goes on with its last paragraph, but not with a heading, a table, code and so
    on. Both ways are read, and a command that one of them shows counts: no list of such lines would be complete."""
    found = read_commands(markdown, True)
    return found + [command for command in read_commands(markdown, False) if command not in found]


def read_commands(markdown, joined):
    lines, depth = [], 0
    for line in markdown.splitlines():                          # the lines of a quotation without `>`
        mark = re.match(r'[ \t]*(?:>[ \t]?)*', line)[0] if line.lstrip().startswith('>') else ''
        goes_on = (joined and not mark and lines and lines[-1].strip()
                   and not re.match(NEW_BLOCK + r'|[ \t]*(```|~~~)', line))
        level = depth if goes_on else mark.count('>')           # a paragraph goes on without its `>`
        lines += [''] * (level > depth) + [line[len(mark):]]
        depth = level
    blocks, prose = split_code('\n'.join(lines))
    parts = ['']        # backticks pair up inside one paragraph, list item, cell of a table or heading
    for line in prose.splitlines():
        if re.match(NEW_BLOCK, line):
            parts.append('')
        parts[-1] += line + '\n'
        if re.match(r'[ \t]*\|', line):
            parts[-1:] = re.split(r'(?<!\\)\|', line)
        if re.match(r'[ \t]*(#{1,6}[ \t]|\|)', line):
            parts.append('')
    spans = [span for part in parts for _, span in re.findall(CODE_SPAN, part, re.S)]
    # in a code block a backslash joins the next line
    code = [block.replace('\\\n', '') for block in blocks] + [span.replace('\n', ' ') for span in spans]
    return re.findall(rf'safari-browser ({SUBCOMMAND})', re.sub(r'[ \t]+', ' ', '\n'.join(code)))


def code_blocks(markdown):
    return split_code(markdown)[0]


def split_code(markdown):
    """Fenced blocks of any info string, paired line by line. A fence may be indented
    (under a list item) and use backticks or tildes; it closes on a line holding only a
    run of the same character at least as long. An unclosed block runs to the end.
    Returns the blocks, and the rest of the text with an empty line for each of them."""
    blocks, prose, current, fence = [], [], None, None
    for line in markdown.splitlines():
        stripped = line.strip()
        if current is None:
            match = re.match(r'^(?:(?:[-*+]|\d+[.)])[ \t]+)*(`{3,}(?!.*`)|~{3,})', stripped)
            if match:
                current, fence = [], match.group(1)
            prose.append('' if match else line)
        elif stripped and set(stripped) == {fence[0]} and len(stripped) >= len(fence):
            blocks.append('\n'.join(current))
            current = None
        else:
            current.append(line)
    if current is not None:
        blocks.append('\n'.join(current))
    return blocks, '\n'.join(prose)


TYPED_TEXT = re.compile(
    r'keystroke\s+(?!"[^"\n]"\s+using\b)(?!(?:return|tab|space)\b(?!\s*&))', re.I)


def types_text(code):
    """True when the code sends text with `keystroke`: a string longer than one key, a
    variable, or a key constant joined to more text. A single key with modifiers (Cmd+V)
    and a bare return/tab/space are shortcuts, not typed text."""
    return bool(TYPED_TEXT.search(code))


class TypedTextDetectorTests(unittest.TestCase):
    def test_typing_a_path_is_flagged_in_any_fence(self):
        for opening in ('```bash', '```sh', '```osascript', '```applescript', '```', '~~~applescript'):
            doc = f'{opening}\nkeystroke "/Users/me/x.pdf"\n{opening[:3]}\n'
            self.assertTrue(any(types_text(b) for b in code_blocks(doc)), opening)

    def test_an_indented_or_unclosed_fence_is_still_read(self):
        indented = '1. step\n\n   ```applescript\n   keystroke "/Users/me/x.pdf"\n   ```\n'
        unclosed = 'text\n```applescript\nkeystroke "/Users/me/x.pdf"\n'
        for doc in (indented, unclosed):
            self.assertTrue(any(types_text(b) for b in code_blocks(doc)), doc)

    def test_typing_a_variable_or_a_joined_string_is_flagged(self):
        self.assertTrue(types_text('keystroke destPath'))
        self.assertTrue(types_text('keystroke return & destPath'))

    def test_paste_and_return_shortcuts_are_not_typed_text(self):
        self.assertFalse(types_text('keystroke "v" using command down\nkeystroke "g" using {command down, shift down}\nkeystroke return'))

    def test_an_unrelated_block_does_not_shift_the_pairing(self):
        doc = '```json\n{"a": 1}\n```\nprose that says instead of keystroke\n```bash\necho ok\n```\n'
        self.assertEqual(code_blocks(doc), ['{"a": 1}', 'echo ok'])


class SavingFilesGuidanceTests(unittest.TestCase):
    """safari-browser#315: an agent that could not find a command for saving the
    PDF a tab showed scripted Save As and typed the destination with `keystroke`; a
    non-ASCII input source rewrote the path and the file landed in an unrelated
    folder, silently."""

    SECTION = 'Saving What the Page Shows (pdf-cache, save-pdf, save-image)'
    DIALOG = 'Never Type a Path into a File Dialog'

    @classmethod
    def setUpClass(cls):
        source = (PLUGIN / 'skills/safari-browser/SKILL.md').read_text()
        cls.front, cls.body = source.split('---', 2)[1:]
        folded = re.search(r'^description: >-\n((?:  .*\n)+)', cls.front, re.M).group(1)
        cls.description = ' '.join(folded.split())

    def section(self, title):
        match = re.search(r'^(#{2,3}) ' + re.escape(title) + r'.*?$(.*?)(?=^#{2,3} |\Z)',
                          self.body, re.M | re.S)
        self.assertIsNotNone(match, f'missing section: {title}')
        return match.group(2)

    def assertMentions(self, text, *needles):
        for needle in needles:
            self.assertIn(needle.lower(), text.lower())

    def test_description_ties_the_save_triggers_to_a_safari_tab(self):
        self.assertMentions(self.description, 'pdf-cache', 'save-image', 'save the PDF this Safari tab shows',
                            '存 Safari 分頁上的 PDF')
        self.assertLessEqual(len(self.description), 1024)   # Agent Skills description limit

    def test_the_usage_rule_of_the_issue_is_stated(self):
        self.assertMentions(self.section(self.SECTION), 'before any dialog', 'behind a login', 'original bytes')

    def test_pdf_cache_and_its_three_selection_forms_are_documented(self):
        self.assertMentions(self.section(self.SECTION), 'pdf-cache list', 'pdf-cache get', '--url', '--key',
                            '--source webkit-pdfs --file', 'pdf-cache list --source webkit-pdfs',
                            'exactly one', 'Full Disk Access')

    def test_minimum_versions_and_the_help_text_are_named(self):
        self.assertMentions(self.section(self.SECTION), 'v2.7.0', 'v2.6.0', 'safari-browser pdf-cache get --help')

    def test_a_tab_flag_matches_only_a_tab_whose_url_is_the_pdf(self):
        self.assertMentions(self.section(self.SECTION), "own URL is the PDF", 'byte for byte', 'PDF.js')

    def test_no_match_hands_the_save_to_the_user_instead_of_picking(self):
        # Round 3: a row picked from the listing, or a WebKitPDFs file, is not tied to the
        # tab; a wrong PDF is copied and reported as success (it happened on 2026-11-02).
        self.assertMentions(self.section(self.SECTION), 'When nothing matches', 'no-store', 'byte ranges',
                            'hand the save to the user', 'do not pick', 'wrong PDF')

    def test_key_and_file_forms_are_for_what_the_user_identified(self):
        self.assertMentions(self.section(self.SECTION), 'the user identified', 'first-page title', '50 rows')

    def test_no_example_tells_the_agent_to_pick(self):
        # Round 4: the prose forbade picking while an example comment still said "pick it from the listing".
        for block in code_blocks(self.section(self.SECTION)):
            for line in block.splitlines():
                self.assertNotRegex(line.lower(), r'#.*\bpick\b', line)
        self.assertIn('<file the user identified>', self.section(self.SECTION))

    def test_save_pdf_comes_before_handing_the_save_over(self):
        text = self.section(self.SECTION)
        self.assertIn('use `save-pdf` with the same tab flag', text)
        self.assertIn('v2.8.0', text)
        self.assertIn('compare `pages`', text)
        self.assertIn('Content-Security-Policy', text)

    def test_several_matches_are_the_users_choice(self):
        text = self.section(self.SECTION)
        self.assertIn('the user says which one', text)
        self.assertNotIn('one of their keys', text)

    def test_cli_hints_do_not_override_the_no_picking_rule(self):
        self.assertMentions(self.section(self.SECTION), 'hint', 'does not change this')

    def test_duplicate_webkitpdfs_names_are_a_dead_end(self):
        self.assertMentions(self.section(self.SECTION), 'same name', 'safari-browser#337')

    def test_the_listing_is_a_viewing_record_and_untrusted_text(self):
        self.assertMentions(self.section(self.SECTION), 'viewing record', 'as data')

    def test_page_derived_values_are_single_quoted_in_examples(self):
        text = self.section(self.SECTION)
        self.assertMentions(text, 'single quotes', '$(')
        for block in code_blocks(text):
            self.assertIsNone(re.search(r'--(?:file|url)\s+"', block), block)

    def test_destination_names_from_a_page_stay_in_the_chosen_folder(self):
        self.assertMentions(self.section(self.SECTION), 'one path component', 'folder the user chose')

    def test_a_workflow_that_reserves_saving_for_the_user_wins(self):
        self.assertMentions(self.section(self.SECTION), 'workflow skill', 'the user saves the file')

    def test_save_image_request_referer_overwrite_and_failures_are_stated(self):
        self.assertMentions(self.section(self.SECTION), 'save-image', '--element', '--with-cookies', 'no request',
                            'inline SVG', 'full URL', 'safari-browser#336', 'overwrites', 'blob:',
                            'do not retry without', 'should not reach another site', 'extension',
                            'behind a login needs `--with-cookies`', 'does not check what came back',
                            'file --mime-type')

    def test_force_is_named_as_irreversible(self):
        self.assertMentions(self.section(self.SECTION), '--force', 'irreversibl')

    def test_pdf_export_is_told_apart_from_saving_the_original(self):
        self.assertMentions(self.section(self.SECTION), 'pdf --allow-hid', 'Export as PDF')
        self.assertMentions(self.section('Screenshot, PDF & Upload'), 'pdf-cache get', 'v2.6.0 and earlier')
        self.assertNotIn('locale-independent', self.body)   # main said this; #107 made it false

    def test_file_dialog_rule_keeps_the_discipline_of_the_issue(self):
        self.assertMentions(self.section(self.DIALOG), 'keystroke', 'input source', 'paste', 'clipboard',
                            'check that the file')

    def test_file_dialog_defaults_to_the_user_and_names_the_cli_guards(self):
        self.assertMentions(self.section(self.DIALOG), 'hand the save to the user', 'actively interfering',
                            'frontmost', 'Replace', 'run their own', 'escape the path')
        # upload and pdf interpolate the path after escaping it; the skill must not say otherwise.
        self.assertNotIn('never interpolate', self.section(self.DIALOG))

    def test_file_dialog_keeps_the_confirmed_clarity_items(self):
        # Clarity Surface row 3, confirmed by the maintainer: restore, and say it is best effort.
        self.assertMentions(self.section(self.DIALOG), 'restore', 'best effort', 'new or changed',
                            'received the file')

    def test_local_data_statements_include_pdf_cache(self):
        text = self.section('Local Safari Data')
        self.assertMentions(text, 'pdf-cache', "Safari's container", 'tab flag')
        self.assertNotIn('These four (and', text)
        self.assertIn('pdf-cache', re.search(r'^- \*\*Local-data commands require Full Disk Access\*\*.*$',
                                             self.body, re.M).group(0))

    def test_no_example_types_text_with_keystroke(self):
        for block in code_blocks(self.body):
            self.assertFalse(types_text(block), block)

    def test_window_id_is_documented_with_its_limits(self):
        text = self.section('Multi-Window Targeting')
        self.assertMentions(text, '--window-id', 'window_id', 'documents --json', '--tab-in-window',
                            'No Safari document matches', 'v2.9.0', '#353')
        self.assertMentions(text, 'without bringing Safari forward', 'activates Safari')
        # `--window N` keeps its positional meaning; the skill must say why the id exists.
        self.assertMentions(text, 'z-order')

    def test_pauses_come_from_the_cli(self):
        # spectra-scenario: safari-browser-pacing / An agent goes through many pages / the section about pauses
        # #134: a formula in Python waited exactly 2 seconds in every fifth pause and had no upper limit.
        text = self.section('Pacing')
        commands = [' '.join(line.split('#')[0].split()) for block in code_blocks(text) for line in block.splitlines()]
        self.assertEqual(commands, ['safari-browser wait --jitter cauchy',
                                    'safari-browser wait --jitter cauchy --min 5000 --max 60000 --median 10000'])
        self.assertMentions(text, 'v2.7.0', '2 to 60 seconds', '--scale', '`--timeout` does not apply',
                            '--allow-long-wait', 'Do not use `--seed`', 'stop and tell the user',
                            'older version refuses `--jitter`', 'use a fixed `safari-browser wait 5000`')
        self.assertIn('safari-browser wait --jitter cauchy', self.section('Wait'))
        for old in ('random.random', 'sleep $(', 'anti-bot', 'detect bots', 'human-like'):
            self.assertNotIn(old, self.body.lower())

    def test_limitations_name_both_outcomes_of_a_named_profile_tab(self):
        self.assertMentions(self.section('Limitations'), 'pdf-cache', 'default profile', 'safari-browser#243',
                            'copy of the same URL', 'reported as success', 'loaded into its cache',
                            'private window')


if __name__ == '__main__':
    unittest.main()
