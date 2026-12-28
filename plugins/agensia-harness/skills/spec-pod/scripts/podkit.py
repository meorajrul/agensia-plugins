#!/usr/bin/env python3
"""podkit - project toolkit for the Harness Lifecycle (governed agent design on any platform).

One file, Python 3.10+, standard library plus PyYAML (a pure-Python copy ships in _vendor/ and is
used when PyYAML is not installed). Run it isolated:

    python3 -I scripts/podkit.py <command> [options]

Commands (paths are relative to the current working directory):

    init <dir> --key <slug> --title <t> --lite
        Create a Lite project (one page and 20 tests) for a small, low-risk assistant.
    init <dir> --key <slug> --title <t> --client <c> [--pod --vertical --tier --owner-role]
         [--platform generic|agensia|claude-agent-sdk|openai-agents|chatgpt]
        Create the project folder tree for the platform profile (default generic). Never overwrites; refuses if pod-project.yaml exists.
    status <dir> [--write]
        Print phase, platform, gates, ID counts, check summary and the next step. --write refreshes
        the GENERATED status block in the root README.md.
    index <dir>
        Parse the 0-research registers into handoff/research-index.yaml and refresh the
        benchmark matrix block.
    check <dir> --scope research|spec|pod|all|lite [--strict] [--json] [--only PT]
        Run the validators. Exit 0 = no errors, 1 = errors (or warnings with --strict),
        2 = could not assess. A clean check is not approval.
    generate <dir>
        Rewrite the GENERATED blocks (traceability, user matrix, PRD and FDS tables and
        Mermaid diagrams) from 1-requirements/requirements.yaml.
    approve <dir> --gate L1|L2 --role <owner role>
        Lite only: record the owner's yes together with a fingerprint of what the owner saw.
    starter <dir> [--pod <slug>] [--dry-run]
        Create the missing type files of each Pod with their fixed headings. Never overwrites.
    baseline <dir> --version X.Y.Z [--finalise]
        Snapshot 1-requirements into _versions/vX.Y.Z with a sha256 receipt.
    diff <dir> --from <version> [--to current]
        ID-level semantic diff of requirements.yaml with an impact list.
    handover <dir> [--out handover/handover.html] [--title T] [--include ids]
        Build the single-file HTML handover pack from the vendored template.

Exit codes for every command: 0 done, 1 refused or findings, 2 could not run.
Everything is written as UTF-8 with LF newlines. The file is grouped by command; the
shared helpers come first.

Sections: helpers - register parsing - init - status - index - research checks -
spec checks - pod checks - check command - generate - starter - baseline - diff - handover - CLI.
"""
from __future__ import annotations

import argparse
import base64
import copy
import datetime as dt
import difflib
import hashlib
import html
import json
import mimetypes
import os
import re
import secrets
import shutil
import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import unquote

try:
    import yaml
except ImportError:
    # Hosts without PyYAML (ChatGPT and claude.ai sandboxes): use the pure-Python copy shipped
    # next to this file in _vendor/ (PyYAML, MIT licence; see _vendor/PyYAML-LICENSE).
    sys.path.insert(0, str(Path(__file__).resolve().parent / '_vendor'))
    try:
        import yaml
    except ImportError:  # friendly message instead of a traceback
        sys.stderr.write('podkit needs PyYAML. Install it with: pip install pyyaml\n')
        raise SystemExit(2)

LAYOUT = 'agensia-harness-lifecycle/1'
PHASE_DIRS = ['0-research', '1-requirements', '2-pod', '3-verify', '4-operate', '5-evolve']
RESEARCH, REQS, POD, VERIFY, OPERATE, EVOLVE = PHASE_DIRS
REQ_FILE = 'requirements.yaml'
WF_FILE = 'workflows.yaml'
PLATFORMS = ['generic', 'agensia', 'claude-agent-sdk', 'openai-agents', 'chatgpt']
GENERIC_FAMILY = {'generic', 'claude-agent-sdk', 'openai-agents', 'chatgpt'}
GATE_ORDER = ['D0', 'D1', 'D2', 'D3', 'R0', 'R1', 'R2', 'R3'] + ['G%d' % i for i in range(9)]


class PodkitError(Exception):
    """A user-facing failure. `code` is the process exit code (1 refused, 2 could not run)."""

    def __init__(self, message, code=2):
        super().__init__(message)
        self.code = code


# --------------------------------------------------------------------------- helpers
PROJECT = {'root': None}  # set by project_root(); read() and write() keep project files inside it


def guard(path):
    """Refuse a project path that a link takes outside the project folder."""
    path, root = Path(path), PROJECT['root']
    if root is not None:
        try:
            Path(os.path.abspath(path)).relative_to(os.path.abspath(root))
        except ValueError:
            return path  # not a project path, for example the bundled template
        real = root.resolve()
        if path.resolve() != real and real not in path.resolve().parents:
            raise PodkitError('%s is linked to a place outside the project; replace the link with the real file or folder' % rel(path, root), 2)
    return path


def read(path):
    try:
        with open(guard(path), encoding='utf-8-sig') as fh:
            return fh.read()
    except UnicodeDecodeError:
        raise PodkitError('%s is not UTF-8 text; save it as UTF-8 and try again' % Path(path).name, 2)


def write(path, text):
    path = guard(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + '.podkit-tmp')
    try:
        with open(tmp, 'w', encoding='utf-8', newline='\n') as fh:
            fh.write(text)
        os.replace(tmp, path)  # a failed write never leaves a half-written file
    finally:
        if tmp.exists():
            tmp.unlink()


MAX_YAML_NODES = 500000


class UniqueKeyLoader(yaml.SafeLoader):
    """SafeLoader that refuses a key written twice; plain YAML keeps the last one and drops the first in silence."""

    def construct_mapping(self, node, deep=False):
        seen = set()
        for key_node, _ in node.value if isinstance(node, yaml.MappingNode) else []:
            if key_node.tag == 'tag:yaml.org,2002:merge' or not isinstance(key_node, yaml.ScalarNode):
                continue
            if key_node.value in seen:
                raise yaml.constructor.ConstructorError(None, None, 'the key "%s" is written twice' % key_node.value, key_node.start_mark)
            seen.add(key_node.value)
        return super().construct_mapping(node, deep)


def yaml_reason(exc):
    """One line that says what is wrong and where."""
    mark = getattr(exc, 'problem_mark', None)
    text = getattr(exc, 'problem', None) or str(exc).splitlines()[0]
    return '%s%s' % (text, ' (line %d)' % (mark.line + 1) if mark else '')


def parse_yaml(text):
    """safe_load, but references that expand without limit (or refer to themselves) are an error, not a crash."""
    data = yaml.load(text, Loader=UniqueKeyLoader)  # a SafeLoader: plain data only
    sizes, busy = {}, set()

    def size(v):
        if not isinstance(v, (dict, list)):
            return 1
        if id(v) in busy:
            raise yaml.YAMLError('a YAML alias refers to itself')
        if id(v) not in sizes:
            busy.add(id(v))
            sizes[id(v)] = 1 + sum(size(x) for x in (v.values() if isinstance(v, dict) else v))
            busy.discard(id(v))
            if sizes[id(v)] > MAX_YAML_NODES:
                raise yaml.YAMLError('the YAML aliases expand to too much data')
        return sizes[id(v)]
    try:
        size(data)
    except RecursionError:
        raise yaml.YAMLError('the YAML is nested too deeply')
    return data


def rel(path, root):
    try:
        return Path(path).relative_to(root).as_posix()
    except ValueError:
        return Path(path).name


def natkey(s):
    return [int(p) if p.isdigit() else p for p in re.split(r'(\d+)', str(s))]


def now_iso():
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace('+00:00', 'Z')


def today():
    return dt.date.today().isoformat()


def load_yaml(path, what=None):
    path = Path(path)
    if not path.is_file():
        raise PodkitError('%s not found' % (what or path.name), 2)
    try:
        data = parse_yaml(read(path))
    except yaml.YAMLError as exc:
        raise PodkitError('%s is not valid YAML: %s' % (what or path.name, yaml_reason(exc)), 2)
    return data


def project_platform(root, man=None):
    """Platform profile of a project. A missing `project.platform` is read as agensia when the
    project already has 2-pod/pod-spec.md or 2-pod/upload/, otherwise generic (older projects)."""
    root = Path(root)
    man = man if man is not None else load_manifest(root)
    value = man['project'].get('platform')
    if empty(value):
        return 'agensia' if ((root / POD / 'pod-spec.md').is_file() or (root / POD / 'upload').is_dir()) else 'generic'
    value = str(value).strip().lower()
    if value not in PLATFORMS:
        raise PodkitError('project.platform "%s" is not one of: %s' % (value, ', '.join(PLATFORMS)), 2)
    return value


def safe_platform(root):
    try:
        return project_platform(root)
    except PodkitError:
        return 'generic'


def project_root(arg):
    root = Path(arg)
    if not root.is_dir():
        raise PodkitError('project folder not found: %s' % arg, 2)
    PROJECT['root'] = root
    return root


def load_manifest(root):
    data = load_yaml(root / 'pod-project.yaml', 'pod-project.yaml')
    if not isinstance(data, dict) or not isinstance(data.get('project'), dict):
        raise PodkitError('pod-project.yaml has no project mapping', 2)
    for k in ('gates', 'baselines', 'lifecycle'):
        if data.get(k) is not None and not isinstance(data[k], dict):
            raise PodkitError('pod-project.yaml: "%s" must be a mapping of `name: value` lines' % k, 2)
    return data


def as_list(v):
    if v is None or v == '':
        return []
    return list(v) if isinstance(v, (list, tuple)) else [v]


def empty(v):
    return v is None or (isinstance(v, (str, list, dict)) and len(v) == 0) or str(v).strip().lower() in ('null', 'none', '~')


def truthy(v):
    return str(v).strip().lower() in ('yes', 'true', 'y', '1')


def words(s):
    return len(re.findall(r'\S+', str(s or '')))


def short(s, n=60):
    s = re.sub(r'\s+', ' ', str(s if s is not None else '')).strip()
    return s if len(s) <= n else s[: n - 1].rstrip() + '...'


def pct(a, b):
    return 'n/a' if not b else '%d%%' % round(100.0 * a / b)


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def gate_state(value):
    parts = str(value if value is not None else 'open').strip().split()
    return parts[0].lower() if parts else 'open'


# -- masking: fenced code and HTML comments are never data -------------------------------
FENCE_RE = re.compile(r'^\s{0,3}(```|~~~)')


def mask(text):
    """Blank out fenced code blocks and HTML comments, keeping line numbers stable."""
    out, fence = [], None
    for line in text.split('\n'):
        m = FENCE_RE.match(line)
        if fence:
            out.append('')
            if m and m.group(1) == fence:
                fence = None
        elif m:
            fence = m.group(1)
            out.append('')
        else:
            out.append(line)
    joined = '\n'.join(out)
    return re.sub(r'<!--.*?-->', lambda m: re.sub(r'[^\n]', '', m.group(0)), joined, flags=re.S)


def strip_frontmatter(text):
    m = re.match(r'\A---\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|\Z)', text, re.S)
    return (text[m.end():], m.group(1)) if m else (text, '')


def block_pattern(name):
    return re.compile(r'(<!-- BEGIN GENERATED:%s -->)(.*?)(<!-- END GENERATED:%s -->)' % (re.escape(name), re.escape(name)), re.S)


def get_block(text, name):
    m = block_pattern(name).search(text)
    return None if not m else m.group(2).strip()


def replace_block(text, name, content):
    """Replace only the text between a marker pair. Returns (new_text, marker_pair_found)."""
    pat = block_pattern(name)
    if not pat.search(text):
        return text, False
    new = pat.sub(lambda m: m.group(1) + '\n' + content.strip('\n') + '\n' + m.group(3), text, count=1)
    return new, True


def wrap_block(name, content):
    return '<!-- BEGIN GENERATED:%s -->\n%s\n<!-- END GENERATED:%s -->' % (name, content.strip('\n'), name)


def md_table(headers, rows):
    def cell(v):
        s = '-' if v is None or v == '' else str(v)
        return s.replace('|', '\\|').replace('\n', ' ')
    out = ['| ' + ' | '.join(headers) + ' |', '|' + '|'.join('---' for _ in headers) + '|']
    out += ['| ' + ' | '.join(cell(c) for c in r) + ' |' for r in rows]
    return '\n'.join(out)


def mm(s, n=48):
    """Make text safe inside a double-quoted Mermaid label."""
    s = short(s, n).replace('"', "'").replace('#', '').replace('`', "'")
    return s


def mid(prefix, ident):
    return prefix + re.sub(r'\W', '_', str(ident))


# --------------------------------------------------------------------------- register parsing
RES_ID = {
    'SRC': r'SRC-(?:UR|MTG|DOC|WEB|INT)-\d{3}', 'P': r'P-\d{2}', 'STK': r'STK-\d{2}', 'RQ': r'RQ-\d{2}',
    'EV': r'EV-\d{3}', 'CLM': r'CLM-\d{3}', 'TEN': r'TEN-\d{3}', 'OQ': r'OQ-\d{3}', 'BMK': r'BMK-\d{3}',
    'PAT': r'PAT-\d{3}', 'FM': r'FM-\d{3}', 'NEED': r'NEED-\d{3}', 'CON': r'CON-\d{3}', 'KPI': r'KPI-\d{3}',
    'RSK': r'RSK-\d{3}', 'ASM': r'ASM-\d{3}', 'DEC': r'DEC-\d{3}', 'DIR': r'DIR-[ABC]',
}
KIND = {
    'SRC': 'source', 'EV': 'evidence', 'CLM': 'claim', 'TEN': 'tension', 'OQ': 'open_question',
    'RQ': 'research_question', 'BMK': 'benchmark', 'PAT': 'pattern', 'FM': 'failure_mode', 'NEED': 'need',
    'CON': 'constraint', 'KPI': 'kpi', 'RSK': 'risk', 'ASM': 'assumption', 'DEC': 'decision',
    'DIR': 'direction', 'P': 'person', 'STK': 'stakeholder',
}
HEAD_RE = re.compile(r'^##\s+([A-Za-z]+(?:-[A-Za-z0-9]+)+)\s*:\s*(.*?)\s*$')
BULLET_RE = re.compile(r'^\s*[-*]\s+([A-Za-z_][\w-]*)\s*:\s*(.*?)\s*$')
SKIP_RESEARCH_DIRS = {'inputs', '_build', 'handoff', '_concepts'}


def id_type(ident):
    up = str(ident).upper()
    return 'SRC' if up.startswith('SRC-') else up.split('-')[0]


def _unquote(s):
    s = s.strip()
    if len(s) >= 2 and s[0] == s[-1] and s[0] in '"\'':
        return s[1:-1]
    return s


def parse_value(raw):
    raw = re.sub(r'\s+#(?:\s.*)?$', '', raw).strip()
    if raw.startswith('[') and raw.endswith(']'):
        inner = raw[1:-1].strip()
        return [_unquote(p) for p in inner.split(',') if p.strip()] if inner else []
    return _unquote(raw)


def parse_blocks(text, file):
    """Parse `## <ID>: title` + `- key: value` blocks (fences and comments ignored)."""
    blocks, cur = [], None
    for n, line in enumerate(mask(text).split('\n'), 1):
        m = HEAD_RE.match(line)
        if m:
            raw = m.group(1)
            if id_type(raw) in RES_ID:
                cur = {'id': raw, 'type': id_type(raw), 'title': m.group(2), 'fields': {}, 'file': file, 'line': n}
                blocks.append(cur)
            else:
                cur = None
            continue
        if re.match(r'#{1,6}\s', line):
            cur = None
            continue
        if cur is not None:
            b = BULLET_RE.match(line)
            if b:
                cur['fields'][b.group(1).lower()] = parse_value(b.group(2))
    return blocks


class Research:
    """All register blocks found under 0-research (raw inputs, builds and handoff excluded)."""

    def __init__(self, root):
        self.root = Path(root)
        self.base = self.root / RESEARCH
        self.present = self.base.is_dir()
        self.blocks, self.misread = [], []
        if self.present:
            for path in sorted(self.base.rglob('*.md')):
                parts = path.relative_to(self.base).parts
                if parts[0] in SKIP_RESEARCH_DIRS or path.name == 'README.md':
                    continue
                text = read(path)
                found = parse_blocks(text, rel(path, self.root))
                for n, line in enumerate(mask(text).split('\n'), 1):
                    m = re.match(r'\s{0,3}(#{1,6})\s*([A-Za-z]+(?:-[A-Za-z0-9]+)*-\d{2,})\b(.*)', line)
                    if m and id_type(m.group(2)) in RES_ID and not HEAD_RE.match(line):
                        self.misread.append((m.group(2), rel(path, self.root), n))
                if not found and parts[0] == 'benchmark' and len(parts) > 1 and parts[1] == 'items':
                    fm = strip_frontmatter(text)[1]
                    try:
                        meta = parse_yaml(fm) if fm else None
                    except yaml.YAMLError:
                        meta = None
                    if isinstance(meta, dict) and meta.get('id'):
                        found = [{'id': str(meta['id']), 'type': id_type(meta['id']), 'title': str(meta.get('title', '')),
                                  'fields': {k.lower(): v for k, v in meta.items() if k != 'id'},
                                  'file': rel(path, self.root), 'line': 1}]
                self.blocks += found
        self.by_id = {}
        self.dups = defaultdict(list)
        for b in self.blocks:
            if b['id'] in self.by_id:
                self.dups[b['id']].append(b)
            else:
                self.by_id[b['id']] = b

    def of(self, *types):
        return [b for b in self.blocks if b['type'] in types]

    def counts(self):
        c = defaultdict(int)
        for b in self.blocks:
            c[b['type']] += 1
        return dict(sorted(c.items()))

    def f(self, b, key, default=''):
        v = b['fields'].get(key, default)
        return v


def research_log_entries(root):
    """Parse `date | type | summary | gate` lines from research-log.md."""
    path = Path(root) / RESEARCH / 'research-log.md'
    out = []
    if path.is_file():
        for line in mask(read(path)).split('\n'):
            parts = [p.strip() for p in line.strip().strip('|').split('|')]
            if len(parts) >= 3 and re.match(r'\d{4}-\d{2}-\d{2}', parts[0]):
                out.append({'date': parts[0], 'type': parts[1], 'summary': parts[2], 'gate': parts[3] if len(parts) > 3 else ''})
    return out


# --------------------------------------------------------------------------- requirements model
def load_requirements(root):
    path = Path(root) / REQS / REQ_FILE
    data = load_yaml(path, '%s/%s' % (REQS, REQ_FILE))
    if not isinstance(data, dict):
        raise PodkitError('%s/%s must be a YAML mapping' % (REQS, REQ_FILE), 2)
    return data


def dl(data, key):
    """List of dict items under `key` (non-dict items are ignored; S001 reports them)."""
    v = data.get(key)
    return [x for x in v if isinstance(x, dict)] if isinstance(v, list) else []


def by_id(items):
    return {str(x.get('id')): x for x in items if x.get('id')}


def role_label(data, rid):
    r = by_id(dl(data, 'roles')).get(str(rid))
    return '%s %s' % (rid, r.get('name', '')) if r else str(rid)


def reqs_active(data):
    return sorted([r for r in dl(data, 'requirements') if r.get('status') != 'withdrawn'], key=lambda r: natkey(r.get('id', '')))


def all_acs(data):
    out = []
    for r in dl(data, 'requirements'):
        for ac in r.get('acceptance') or []:
            if isinstance(ac, dict):
                out.append((r, ac))
    return out


def link_target(v):
    """`PS-004: yes` -> ('PS-004', 'yes')."""
    s = str(v)
    if ':' in s:
        a, b = s.split(':', 1)
        return a.strip(), b.strip()
    return s.strip(), ''


def tc_links(data):
    """AC id -> set of TC ids, from tests[].ac and acceptance[].tests."""
    links = defaultdict(set)
    for t in dl(data, 'tests'):
        for a in as_list(t.get('ac')):
            links[str(a)].add(str(t.get('id')))
    for _, ac in all_acs(data):
        for t in as_list(ac.get('tests')):
            links[str(ac.get('id'))].add(str(t))
    return links


def research_status_map(root):
    """id -> (status, commitment, tag) for research items, from registers or the index file."""
    res = Research(root)
    out = {}
    for b in res.blocks:
        out[b['id']] = (str(b['fields'].get('status', '')), str(b['fields'].get('commitment', '')), str(b['fields'].get('tag', '')))
    if not out:
        idx = Path(root) / RESEARCH / 'handoff' / 'research-index.yaml'
        if idx.is_file():
            try:
                d = parse_yaml(read(idx)) or {}
                for it in d.get('items', []):
                    out[str(it.get('id'))] = (str(it.get('status', '')), str(it.get('commitment', '')), str(it.get('tag', '')))
            except yaml.YAMLError:
                pass
    return out


# --------------------------------------------------------------------------- init
PHASE_README = {
    RESEARCH: ('Phase 0 - Discover (research-pod)',
               'Evidence-first research: what is true about the client, the process and the options, before anyone writes requirements.',
               'inputs/ holds raw material and is never edited. Registers (sources, evidence, claims, tensions, stakeholders, open questions) hold one block per item. synthesis/ turns claims into needs, constraints, KPIs, risks and failure modes. playback/ records what the client confirmed.',
               'Skill: research-pod. Gates D0 Intake, D1 Research plan locked, D2 Evidence and directions, D3 Playback confirmed. Run `podkit index` after edits and `podkit check --scope research` before D2.'),
    REQS: ('Phase 1 - Specify (spec-pod)',
           'Requirements as code: requirements.yaml is the canonical source; the human documents are rendered from it and from narrative.',
           'requirements.yaml, prd.md, user-matrix.md, fds.md, output-specs.md, stories/, acceptance-plan.md, traceability.md, baseline/, diagrams/. GENERATED blocks are rewritten by `podkit generate`; text outside the markers is yours.',
           'Skill: spec-pod. Gates R0 to R3. Run `podkit generate`, then `podkit check --scope spec` (add `--strict` before R3), then `podkit baseline`.'),
    VERIFY: ('Phase 3 - Verify',
             'Owner goals, golden sets and run records that show the Pod meets its acceptance criteria.',
             'goldens/ (blind content stays with the owner), runs/ (one record per run), verification-log.md (append-only AC and TC results with evidence).',
             'Skill: make-pod, gate G7.'),
    OPERATE: ('Phase 4 - Operate',
              'What the live Pod needs to be run and observed: contract, handoff, playbook and trace ledger.',
              'pod-contract.md (baseline B2), deployment-handoff.md, operating-playbook.md, trace-ledger.md.',
              'Skill: make-pod, gate G8 and the handoff.'),
    EVOLVE: ('Phase 5 - Evolve',
             'Change control and the steering loop after launch.',
             'cr-log.md, change-requests/CR-###.md, steering-log.md, hl-history.md.',
             'Change control from spec-pod and make-pod. An issue seen twice becomes a steering-log entry.'),
}

REG_NOTE = ('Block grammar (read by `podkit index`): one block per item. A level-2 heading `## <ID>: <short title>` '
            'followed by `- key: value` bullets. Lists use `[A, B]`. Unknown keys are kept. Code fences and HTML comments are never read as data.')


def reg_header(title, purpose, required, example):
    return ('# %s\n\n%s\n\n%s\n\nRequired keys: %s.\n\n<!--\nExample (inside a comment, so it is not read as data):\n\n%s\n-->\n'
            % (title, purpose, REG_NOTE, required, example))


REGISTERS = {
    '%s/sources/source-register.md' % RESEARCH: reg_header(
        'Source register', 'Every source (SRC-*) is defined here once. Evidence and claims point back to it.',
        'title, type, source_role, date, accessed, location, access_level (full|notes_only|summary_only|excerpt|inaccessible), confidentiality',
        '## SRC-DOC-001: Invoice handling policy\n- title: Invoice handling policy v3\n- type: document\n- source_role: client_document\n- date: 2026-01-05\n- accessed: 2026-01-06\n- location: inputs/client-docs/invoice-policy.pdf\n- access_level: full\n- confidentiality: client_confidential'),
    '%s/evidence/evidence-register.md' % RESEARCH: reg_header(
        'Evidence register', 'Short verbatim excerpts (25 words at most) with a locator.',
        'source, locator, quote, speaker (P-## or n/a), rq',
        '## EV-001: Exceptions take three days\n- source: SRC-MTG-001\n- locator: transcript 00:14:20\n- quote: Exceptions usually take us about three days to clear.\n- speaker: P-01\n- rq: [RQ-01]'),
    '%s/evidence/claims.md' % RESEARCH: reg_header(
        'Claims', 'One atomic finding per block, tied to evidence.',
        'statement, kind, evidence, tag (OWN|DOC|SME|OBS|WEB|INF|ASM|SIM), status, commitment (mentioned|wish|need|requirement|mandated), confidence, verification, high_impact, rq',
        '## CLM-001: Invoice exceptions take about three days\n- statement: AP clerks report exceptions typically take about three days to clear.\n- kind: current_process\n- evidence: [EV-001]\n- tag: SME\n- status: unconfirmed\n- commitment: mentioned\n- confidence: medium\n- verification: verified\n- high_impact: yes\n- rq: [RQ-01]'),
    '%s/evidence/tensions.md' % RESEARCH: reg_header(
        'Tensions', 'Claims that disagree or only partly overlap.',
        'claims, assessment (conflict|condition_dependent|consistent|not_comparable), resolution (resolved|flagged_for_playback|not_applicable)',
        '## TEN-001: Clearing time differs by team\n- claims: [CLM-001, CLM-002]\n- assessment: condition_dependent\n- resolution: flagged_for_playback'),
    '%s/evidence/stakeholders.md' % RESEARCH: reg_header(
        'People and stakeholder groups', 'People (P-##, by role and organisation) and groups (STK-##).',
        'role, org',
        '## P-01: Head of Accounts Payable\n- role: Head of Accounts Payable\n- org: client'),
    '%s/evidence/open-questions.md' % RESEARCH: reg_header(
        'Open questions', 'What we still do not know. A blocking question stops gate D2.',
        'question, owner, blocking, status (open|closed), rq',
        '## OQ-001: Who owns supplier master data?\n- question: Which team can change supplier bank details?\n- owner: Consultant (role)\n- blocking: false\n- status: open\n- rq: [RQ-02]'),
    '%s/synthesis/prd-inputs.md' % RESEARCH: reg_header(
        'PRD inputs', 'Needs, constraints, KPIs, risks, assumptions and decisions that Step 2 will use.',
        'statement, claims (at least one CLM unless the tag is ASM), tag, status. KPI also needs baseline, target, unit, timeframe',
        '## NEED-001: Clear invoice exceptions faster\n- statement: Exceptions are cleared inside one working day.\n- claims: [CLM-001]\n- tag: SME\n- status: unconfirmed\n- commitment: need'),
    '%s/synthesis/failure-modes.md' % RESEARCH: reg_header(
        'Failure modes', 'How the process or an agent could fail. Each one needs a guide and a sensor in the Pod harness.',
        'description, layer (E|T|C|L|O|V|G), claims, severity',
        '## FM-001: Wrong purchase order matched\n- description: The agent matches an invoice to the wrong purchase order.\n- layer: V\n- claims: [CLM-001]\n- severity: high'),
    '%s/ideation/directions.md' % RESEARCH: reg_header(
        'Candidate directions', 'Two or three candidate directions (DIR-A, DIR-B, DIR-C). Rejected ones move to _concepts/ with a kill reason.',
        'pitch, needs, assumptions, kill_evidence, pilot, provenance (ai-suggested|consultant-chosen|client-chosen)',
        '## DIR-A: Triage first\n- pitch: Classify and route exceptions before any automation.\n- needs: [NEED-001]\n- assumptions: [ASM-001]\n- kill_evidence: Fewer than 20 percent of exceptions are routable.\n- pilot: Four weeks on one supplier group.\n- provenance: consultant-chosen'),
    '%s/research-brief.md' % RESEARCH: reg_header(
        'Research brief', 'Research questions (RQ-##), scope, plan, benchmark outline and budget (gate D1).',
        'question, coverage',
        '## RQ-01: How are invoice exceptions handled today?\n- question: How are invoice exceptions detected, routed and cleared today?\n- coverage: current process'),
}

PLAIN_FILES = {
    '%s/research-log.md' % RESEARCH: '# Research log\n\nAppend-only. One line per entry: `date | type | summary | gate`. Use type `not_done` for work that was planned and not done.\n\n| date | type | summary | gate |\n|---|---|---|---|\n',
    '%s/evidence/glossary.md' % RESEARCH: '# Glossary\n\nClient terms and what they mean here.\n\n| Term | Meaning | Source |\n|---|---|---|\n',
    '%s/benchmark/outline.yaml' % RESEARCH: '# Benchmark outline: items to compare and the fields to fill (gate D1).\nitems: []\n',
    '%s/benchmark/fields.yaml' % RESEARCH: '# Benchmark fields. A required field that is missing needs `uncertain: <reason>` on the item.\nfields: []\n',
    '%s/benchmark/selection-rationale.md' % RESEARCH: '# Benchmark selection rationale\n\nWhy these items were chosen and what was left out.\n',
    '%s/benchmark/benchmark-matrix.md' % RESEARCH: '# Benchmark matrix\n\n' + wrap_block('matrix', '_Run `podkit index` to fill this table._') + '\n',
    '%s/synthesis/problem-map.md' % RESEARCH: '# Problem map\n\nPains and causes, each tied to claims (CLM-###).\n',
    '%s/synthesis/harnessability.md' % RESEARCH: '# Harnessability audit\n\nHow well the process can be guided and checked by an agent.\n',
    '%s/synthesis/findings.md' % RESEARCH: '# Findings\n\nThe short list of findings the client should see.\n',
    '%s/playback/discovery-brief.md' % RESEARCH: '# Discovery brief\n\nWritten at D2 from the registers. Uses the shared document skeleton.\n',
    '%s/playback/validation-log.md' % RESEARCH: '# Validation log\n\nClient reply recorded per item, with evidence, at D3.\n',
    '%s/%s' % (REQS, 'CHANGELOG.md'): '# Changelog\n\nOne entry per baselined version.\n',
    '%s/verification-log.md' % VERIFY: '# Verification log\n\nAppend-only. One row per acceptance criterion or test result, with evidence.\n\n| date | AC / TC | result | evidence |\n|---|---|---|---|\n',
    '%s/cr-log.md' % EVOLVE: '# Change request log\n\n| CR | date | summary | impact | decision | baseline |\n|---|---|---|---|---|---|\n',
    '%s/steering-log.md' % EVOLVE: '# Steering log\n\nAn issue seen twice becomes an entry (STR-###) and is promoted: note, rule text, validator or gate, golden case.\n\n| STR | date | issue | promoted to |\n|---|---|---|---|\n',
    '%s/hl-history.md' % EVOLVE: '# Harness level history\n\n| date | scope | from | to | approver role | evidence |\n|---|---|---|---|---|---|\n',
}

LEAF_DIRS = {
    '%s/inputs/user-research' % RESEARCH: 'Your own interviews, surveys and observation notes. Raw, never edited.',
    '%s/inputs/meetings' % RESEARCH: 'One folder per meeting: YYYYMMDD-slug/ with meeting.yaml, transcript.md and notes.md. Raw, never edited.',
    '%s/inputs/client-docs' % RESEARCH: 'Client documents exactly as received. Never edited.',
    '%s/inputs/web-captures' % RESEARCH: 'A snapshot of each cited web page: SRC-WEB-###-slug.md.',
    '%s/benchmark/items' % RESEARCH: 'One file per benchmark item: BMK-###-slug.md.',
    '%s/ideation/_concepts' % RESEARCH: 'Rejected directions, each with its kill reason.',
    '%s/handoff' % RESEARCH: 'research-index.yaml is written here by `podkit index`. Never edit it by hand.',
    '%s/_build' % RESEARCH: 'Check reports written by `podkit check`.',
    '%s/stories' % REQS: 'One card per story: st-001.md, st-002.md, ...',
    '%s/baseline' % REQS: 'baseline-record.md and references to signature evidence.',
    '%s/diagrams' % REQS: 'Diagram sources and renders. For humans only: never uploaded to the platform.',
    '%s/_versions' % REQS: 'Snapshots written by `podkit baseline`: vX.Y.Z/ with receipt.sha256.',
    '%s/_build' % REQS: 'Check and diff reports.',
    '%s/_build' % POD: 'Build evidence for the Pod pack: scripts, renders, check reports.',
    '%s/goldens' % VERIFY: 'Golden sets: goldens-<outcome>.md. Blind content stays with the owner.',
    '%s/runs' % VERIFY: 'One record per evaluation run: YYYYMMDD-run.md.',
    '%s/change-requests' % EVOLVE: 'One file per change request: CR-###.md.',
    'handover': 'The rendered human pack: handover.html, plus Word or PDF exports on request.',
}


POD_README = {
    'agensia': ('Phase 2 - Build the Pod (make-pod)',
                'The Pod design pack for the Agensia platform: spec, ETCLOVG harness, ontology packs, Workflow registry and the flat upload set.',
                'pod-spec.md, harness.md, process.md, pod-charter.md, sipoc-raci.md, data-connector.md, role-binding.md, ontology/, knowledge/ (optional authoring view), workflows/workflows.yaml, upload/ (flat files only, exactly as uploaded), platform-fields.json, adapters/.',
                'Skill: make-pod (Agensia profile). Gates G0 to G8. Run `podkit check --scope pod`. Note: upload/ holds a hidden .gitkeep so the empty folder survives version control; it is not part of the upload set.'),
    'generic': ('Phase 2 - Build the Pod (make-pod)',
                'The design pack for the governed agent you design (the Pod): agent spec, instructions, capabilities, tools and permissions, environments, ETCLOVG harness, knowledge packs and the Workflow registry.',
                'agent-spec.md, instructions.md, capabilities/, tools-and-permissions.yaml, environments.yaml, harness.md, knowledge/, workflows/workflows.yaml, adapters/ (platform configuration generated from the neutral files). Templates are in the make-pod skill assets.',
                'Skill: make-pod. Gates G0 to G8. Run `podkit check --scope pod`. Platform profile: %s.'),
}


def pod_readme(platform):
    if platform == 'agensia':
        return POD_README['agensia']
    t, p, c, sk = POD_README['generic']
    return t, p, c, sk % platform


def readme_text(folder, platform='generic'):
    title, purpose, contents, skill = pod_readme(platform) if folder == POD else PHASE_README[folder]
    return '# %s\n\n**Purpose.** %s\n\n**What goes here.** %s\n\n**Skill and gates.** %s\n' % (title, purpose, contents, skill)


POD_DIRS = {
    'all': {
        '%s/knowledge' % POD: 'Knowledge packs (authoring view): one folder or file per pack, with owner, version and provenance for every source.',
        '%s/adapters' % POD: 'Platform configuration generated from the neutral files in 2-pod/, one subfolder per platform profile. Regenerate it; do not hand-edit generated files.',
    },
    'generic': {
        '%s/capabilities' % POD: 'One capability card per capability: trigger ("Use when..."), bounded procedure, output and limits.',
    },
    'agensia': {
        '%s/ontology' % POD: 'Ontology packs (authoring view): ontology-<outcome>.md. In the Agensia profile this is the knowledge-pack folder; knowledge/ may stay empty.',
    },
}

TOOLS_SKELETON = (
    '# Tools and permissions (make-pod). One entry per tool the agent can reach.\n'
    '# effect: read | write | irreversible. hl: harness level HL0-HL4 the tool is allowed at.\n'
    '# approval: the approval gate (HC-###) that releases a write or irreversible call, or null.\n'
    '# environment: an id from environments.yaml.\n'
    'schema: agensia-tools/1\n'
    'tools: []\n'
    '# - {name: lookup_invoice, effect: read, hl: HL1, approval: null, environment: sandbox}\n'
    '# - {name: post_correction, effect: write, hl: HL3, approval: HC-001, environment: sandbox}\n')
ENVIRONMENTS_SKELETON = (
    '# Environments (make-pod). A target is production, or unknown, until verification evidence says otherwise.\n'
    '# kind: production | non-production. verified: true only when the evidence field says how it was checked.\n'
    'schema: agensia-environments/1\n'
    'environments: []\n'
    '# - {id: sandbox, kind: non-production, verified: true, evidence: "Credentials only reach the vendor test tenant (checked 2026-01-10)."}\n')
ADAPTER_NOTE = ('Generated configuration for the %s profile, built from the neutral files in 2-pod/. '
                'Regenerate it when those files change; do not hand-edit generated files.')


def q(v):
    return json.dumps(v if v is not None else '', ensure_ascii=False)


def manifest_text(a):
    platform = getattr(a, 'platform', 'generic')
    gates = '\n'.join('  %s: open' % g for g in GATE_ORDER)
    return (
        'schema: agensia-pod-project/1\nproject:\n  key: %s\n  title: %s\n  client: %s\n  pod: %s\n  vertical: %s\n  tier: %s\n'
        '  platform: %s            # generic | agensia | claude-agent-sdk | openai-agents | chatgpt\n  owner_role: %s\n  builder_is_owner: false\n  created: %s\n  layout: %s\nlifecycle:\n  phase: 0-research          # the phase you are in now: 0-research | 1-requirements | 2-pod | 3-verify | 4-operate | 5-evolve\n'
        'gates:                       # open | approved YYYY-MM-DD <approver role> | waived YYYY-MM-DD <reason>\n%s\n'
        'baselines:\n  B1: null                   # requirements, e.g. v1.0.0\n  B2: null                   # design, e.g. pod-contract v1.0\n'
        'paths: {research: 0-research, requirements: 1-requirements, pod: 2-pod, verify: 3-verify, operate: 4-operate, evolve: 5-evolve, handover: handover}\n'
        % (q(a.key), q(a.title), q(a.client), q(a.pod or a.key), q(a.vertical or ''), a.tier, platform, q(a.owner_role), today(), LAYOUT, gates))


def requirements_skeleton(a):
    prefix = re.sub(r'[^A-Z0-9]+', '-', ('%s-%s' % (a.client, a.pod or a.key)).upper()).strip('-')
    return (
        'schema: agensia-requirements/1\npack:\n  key: %s\n  doc_prefix: %s\n  title: %s\n  version: 0.1.0-draft   # semver; -draft until baselined\n'
        '  status: draft            # draft | agreed | baselined | superseded\n  tier: %s\n  owner_role: null         # a ROLE-### id once roles exist\n'
        '  research_index: ../0-research/handoff/research-index.yaml\n  baseline: null\n'
        'roles: []\nneeds: []        # only needs NOT already in the research index\nkpis: []\nscope:\n  in: []\n  out: []\n  unchanged: []\n'
        'epics: []\nstories: []\noutputs: []\nprocess: []\nrequirements: []\nraci: []\npermissions: []\ndecisions: []\ntests: []\n'
        'risks: []\nassumptions: []\ndecisions_log: []\nopen_questions: []\nwaivers: []\nsignoff: []\n'
        % (q(a.key), q(prefix), q('%s - requirements pack' % (a.pod or a.title)), a.tier))


WORKFLOWS_SKELETON = ('# Workflow registry (make-pod). One reusable Workflow per repeatable named output.\n'
                      'schema: agensia-workflows/1\nworkflows: []\n')


def status_block_text(root):
    """Content of the GENERATED:status block (also used by `status --write`)."""
    man = load_manifest(root)
    proj = man['project']
    gates = man.get('gates') or {}
    platform = project_platform(root, man)
    rows = [(g, str(gates.get(g, 'open'))) for g in GATE_ORDER]
    lines = ['**Phase:** %s' % (man.get('lifecycle') or {}).get('phase', '-'),
             '**Project:** %s (%s) - client: %s - tier: %s - platform: %s' % (proj.get('title', ''), proj.get('key', ''), proj.get('client', ''), proj.get('tier', ''), platform),
             '', md_table(['Gate', 'Name', 'State'], [(g, gate_name(g, platform), st) for g, st in rows]), '']
    counts = id_counts(root)
    lines.append(md_table(['ID type', 'Count'], sorted(counts.items(), key=lambda kv: natkey(kv[0]))) if counts else '_No registered items yet._')
    lines += ['', '_Refreshed by `podkit status --write`. Do not edit this block._']
    return '\n'.join(lines)


def root_readme(a):
    platform = getattr(a, 'platform', 'generic')
    return ('# %s\n\nClient: %s. Pod (the governed agent you design): %s. Platform profile: %s. Tier: %s.\n\nReading order: `0-research/` then `1-requirements/` then `2-pod/` then `3-verify/`, `4-operate/`, `5-evolve/`. '
            'The human pack is rendered into `handover/`. Run commands as `python3 -I <skill-dir>/scripts/podkit.py <command> <project-root>`, for example `status <project-root>`, for the live board.\n\n'
            '## Status board\n\n%s\n' % (a.title, a.client, a.pod or a.key, platform, a.tier, wrap_block('status', '_Run `podkit status --write` to fill this block._')))


def tree_lines(paths):
    tree = {}
    for p in sorted(paths):
        node = tree
        for part in p.split('/'):
            node = node.setdefault(part, {})
    out = []

    def walk(node, prefix):
        names = sorted(node, key=lambda n: (not node[n], n))
        for i, name in enumerate(names):
            last = i == len(names) - 1
            out.append('%s%s%s%s' % (prefix, '`-- ' if last else '|-- ', name, '/' if node[name] else ''))
            walk(node[name], prefix + ('    ' if last else '|   '))
    walk(tree, '')
    return out


def cmd_init(args):
    root = Path(args.dir)
    if (root / 'pod-project.yaml').exists():
        raise PodkitError('refusing to initialise: %s/pod-project.yaml already exists' % args.dir, 1)
    if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', args.key or ''):
        raise PodkitError('--key must be lower-kebab-case (letters, digits, hyphens)', 2)
    platform = getattr(args, 'platform', 'generic') or 'generic'
    if platform not in PLATFORMS:
        raise PodkitError('--platform must be one of: %s' % ', '.join(PLATFORMS), 2)
    args.platform = platform
    if args.lite:
        root.mkdir(parents=True, exist_ok=True)
        PROJECT['root'] = root
        files = lite_files(args)
        taken = [n for n in files if (root / n).exists()]
        if taken:
            raise PodkitError('refusing to overwrite: %s' % ', '.join(taken), 1)
        for name, text in files.items():
            write(root / name, text)
        print('Created a Lite project in %s: %s' % (args.dir, ', '.join(files)))
        print('Confirm the six conditions with the owner first. One "no" means the full path.')
        return 0
    if not args.client:
        raise PodkitError('--client is required', 2)
    files = {'pod-project.yaml': manifest_text(args), 'README.md': root_readme(args)}
    for folder in PHASE_DIRS:
        files['%s/README.md' % folder] = readme_text(folder, platform)
    files.update(REGISTERS)
    files.update(PLAIN_FILES)
    files['%s/%s' % (REQS, REQ_FILE)] = requirements_skeleton(args)
    files['%s/workflows/%s' % (POD, WF_FILE)] = WORKFLOWS_SKELETON
    for d, note in LEAF_DIRS.items():
        files['%s/README.md' % d] = '# %s\n\n%s\n' % (d.split('/')[-1], note)
    pod_dirs = dict(POD_DIRS['all'])
    if platform == 'agensia':
        pod_dirs.update(POD_DIRS['agensia'])
        files['%s/upload/.gitkeep' % POD] = ''  # upload/ must stay a flat set of uploaded files: no README here
    else:
        pod_dirs.update(POD_DIRS['generic'])
        files['%s/tools-and-permissions.yaml' % POD] = TOOLS_SKELETON
        files['%s/environments.yaml' % POD] = ENVIRONMENTS_SKELETON
    for d, note in pod_dirs.items():
        files['%s/README.md' % d] = '# %s\n\n%s\n' % (d.split('/')[-1], note)
    if platform != 'generic':
        files['%s/adapters/%s/README.md' % (POD, platform)] = '# %s\n\n%s\n' % (platform, ADAPTER_NOTE % platform)
    created, skipped = [], []
    root.mkdir(parents=True, exist_ok=True)
    PROJECT['root'] = root
    for relp in sorted(files):
        target = root / relp
        if target.exists():
            skipped.append(relp)
            continue
        write(target, files[relp])
        created.append(relp)
    # the status block needs the manifest on disk
    readme = root / 'README.md'
    if 'README.md' in created:
        text, _ = replace_block(read(readme), 'status', status_block_text(root))
        write(readme, text)
    print('Created %d files in %s' % (len(created), args.dir))
    print('\n'.join(tree_lines(created)))
    for s in skipped:
        print('skipped (exists): %s' % s)
    return 0


# --------------------------------------------------------------------------- status
def req_counts(data):
    c = {}
    for key, label in (('roles', 'ROLE'), ('needs', 'NEED'), ('kpis', 'KPI'), ('epics', 'EP'), ('stories', 'ST'), ('outputs', 'OUT'),
                       ('process', 'PS'), ('decisions', 'DT'), ('tests', 'TC'), ('risks', 'RSK'), ('assumptions', 'ASM'),
                       ('decisions_log', 'DEC'), ('open_questions', 'OQ')):
        n = len(dl(data, key))
        if n:
            c[label] = n
    for r in dl(data, 'requirements'):
        p = id_type(r.get('id', '?'))
        c[p] = c.get(p, 0) + 1
    n_ac = len(all_acs(data))
    if n_ac:
        c['AC'] = n_ac
    return c


def id_counts(root):
    counts = dict(Research(root).counts())
    req = Path(root) / REQS / REQ_FILE
    if req.is_file():
        try:
            data = parse_yaml(read(req)) or {}
            if isinstance(data, dict):
                for k, v in req_counts(data).items():
                    counts[k] = counts.get(k, 0) + v
        except yaml.YAMLError:
            pass
    return counts


GATE_NAMES = {
    'D0': 'Intake', 'D1': 'Research plan locked', 'D2': 'Evidence and directions', 'D3': 'Playback confirmed',
    'R0': 'Pack plan', 'R1': 'Outcome and scope', 'R2': 'Design review', 'R3': 'Baseline B1',
    'G0': 'Intake', 'G1': 'Identity', 'G2': 'Capabilities and outcomes', 'G3': 'Authority', 'G4': 'Escalation',
    'G5': 'Persona, audience, format', 'G6': 'Knowledge and workflows', 'G7': 'Golden set', 'G8': 'Emit and readiness',
}
AGENSIA_GATE_NAMES = {'G2': 'Skills \u2192 Talents and Outcomes', 'G6': 'Ontology packs', 'G8': 'Emit and submission readiness'}


def gate_name(g, platform='generic'):
    return (AGENSIA_GATE_NAMES.get(g) if platform == 'agensia' else None) or GATE_NAMES[g]

NEXT_STEP = {
    'D0': 'research-pod: finish intake (inputs registered, coverage grid, ranked open questions).',
    'D1': 'research-pod: lock the research plan (RQ-##, scope, source plan, benchmark outline).',
    'D2': 'research-pod: register sources, verify evidence, write synthesis and 2-3 directions; run `podkit check --scope research --strict`.',
    'D3': 'research-pod: run the playback, record the client reply per item, run `podkit index`.',
    'R0': 'spec-pod: agree the pack plan from the research index.',
    'R1': 'spec-pod: fix the outcome and scope; fill requirements.yaml (roles, needs, process) and the PRD; run `podkit generate`.',
    'R2': 'spec-pod: hold the design review; run `podkit check --scope spec`.',
    'R3': 'spec-pod: run `podkit check --scope spec --strict`, collect signoff, run `podkit baseline`.',
    'G0': 'make-pod: start the Pod pack from the baselined requirements (intake).',
    'G1': 'make-pod: settle the Pod identity.', 'G2': 'make-pod: turn skills into capabilities and Outcomes.',
    'G3': 'make-pod: decide authority and harness levels.', 'G4': 'make-pod: define escalation.',
    'G5': 'make-pod: set persona, audience and format.', 'G6': 'make-pod: write the knowledge packs and finish the design pack; run `podkit check --scope pod`.',
    'G7': 'make-pod: build and run the golden set.', 'G8': 'make-pod: emit the adapter configuration and confirm handoff readiness.',
}
AGENSIA_NEXT_STEP = {
    'G2': 'make-pod: turn skills into Talents and Outcomes.',
    'G6': 'make-pod: write the ontology packs and assemble the upload set; run `podkit check --scope pod`.',
    'G8': 'make-pod: emit the platform fields and confirm submission readiness.',
}


def next_step(g, platform='generic'):
    return (AGENSIA_NEXT_STEP.get(g) if platform == 'agensia' else None) or NEXT_STEP[g]



def check_summaries(root):
    out = []
    for phase in PHASE_DIRS:
        build = Path(root) / phase / '_build'
        if build.is_dir():
            for p in sorted(build.glob('check-*.json')):
                try:
                    d = json.loads(read(p))
                    s = d.get('summary', {})
                    out.append('%s: %s errors, %s warnings, %s info (scope %s%s)' % (rel(p, root), s.get('errors', 0), s.get('warnings', 0),
                               s.get('info', 0), d.get('scope', '?'), ', strict' if d.get('strict') else ''))
                except (ValueError, OSError):
                    out.append('%s: unreadable report' % rel(p, root))
    return out


def cmd_status(args):
    root = project_root(args.dir)
    man = load_manifest(root)
    if is_lite(man):
        return lite_status(root, man)
    proj, gates = man['project'], man.get('gates') or {}
    print('Project: %s - %s' % (proj.get('key'), proj.get('title')))
    print('Phase: %s' % (man.get('lifecycle') or {}).get('phase', '-'))
    platform = project_platform(root, man)
    print('Platform: %s' % platform)
    print('\nGates')
    for g in GATE_ORDER:
        if g in gates:
            print('  %-3s %-32s %s' % (g, gate_name(g, platform), gates[g]))
    counts = id_counts(root)
    print('\nCounts per ID type')
    print('  ' + (', '.join('%s %d' % kv for kv in sorted(counts.items(), key=lambda kv: natkey(kv[0]))) or '(none)'))
    summ = check_summaries(root)
    print('\nCheck reports')
    for s in summ or ['(none yet - run `podkit check`)']:
        print('  ' + s)
    nxt = next((g for g in GATE_ORDER if gate_state(gates.get(g, 'open')) == 'open'), None)
    phase = str((man.get('lifecycle') or {}).get('phase') or '')
    chain = 'G' if phase[:1] in ('2', '3', '4', '5') else 'R' if phase.startswith('1') else ''
    if nxt and nxt[0] in 'DR' and chain and nxt[0] != chain:  # the phase says where the work is; earlier steps are recommended, never a gate
        nxt = next((g for g in GATE_ORDER if g.startswith(chain) and gate_state(gates.get(g, 'open')) == 'open'), nxt)
    elif nxt == 'D0' and counts.get('ROLE'):  # requirements exist, so the work started at spec-pod
        print('\nResearch gates D0-D3 are open. If you skipped research-pod, waive them with a reason in pod-project.yaml.')
        nxt = next((g for g in GATE_ORDER if g.startswith('R') and gate_state(gates.get(g, 'open')) == 'open'), nxt)
    print('\nNext step: %s' % ('Gate %s %s: %s' % (nxt, gate_name(nxt, platform), next_step(nxt, platform)) if nxt else 'all gates are closed'))
    if args.write:
        readme = root / 'README.md'
        if not readme.is_file():
            raise PodkitError('README.md not found; cannot write the status block', 2)
        text, found = replace_block(read(readme), 'status', status_block_text(root))
        if not found:
            raise PodkitError('README.md has no GENERATED:status marker pair; add one and run again', 1)
        write(readme, text)
        print('Refreshed the status block in README.md')
    return 0


# --------------------------------------------------------------------------- index
def research_status(root, res, gates):
    if gate_state(gates.get('D3', 'open')) == 'approved':
        return 'ready-for-prd'
    d2 = gate_state(gates.get('D2', 'open')) == 'approved'
    playback = list((root / RESEARCH / 'playback').glob('*-playback.md')) if (root / RESEARCH / 'playback').is_dir() else []
    if d2 and playback:
        return 'playback-pending'
    if res.of('NEED', 'CON', 'KPI', 'FM'):
        return 'synthesis-draft'
    clms = res.of('CLM')
    if clms and all(truthy(b['fields'].get('high_impact')) is False or b['fields'].get('verification') == 'verified' for b in clms):
        return 'evidence-verified'
    if res.of('SRC'):
        return 'sources-registered'
    if gate_state(gates.get('D1', 'open')) == 'approved':
        return 'brief-locked'
    return 'brief-draft'


def block_refs(b):
    refs = []
    for k in ('evidence', 'source', 'claims', 'needs', 'rq', 'assumptions', 'speaker'):
        refs += [str(x) for x in as_list(b['fields'].get(k)) if not empty(x) and str(x).lower() != 'n/a']
    return refs


def cmd_index(args):
    root = project_root(args.dir)
    man = load_manifest(root)
    res = Research(root)
    if not res.present:
        raise PodkitError('%s/ not found' % RESEARCH, 2)
    gates = man.get('gates') or {}
    items = []
    for b in sorted(res.blocks, key=lambda b: (natkey(b['type']), natkey(b['id']))):
        f = b['fields']
        items.append({
            'id': b['id'], 'kind': KIND.get(b['type'], b['type'].lower()), 'title': b['title'],
            'statement': str(f.get('statement') or f.get('question') or f.get('description') or f.get('pitch') or f.get('quote') or ''),
            'status': str(f.get('status', '')), 'tag': str(f.get('tag', '')), 'commitment': str(f.get('commitment', '')),
            'confidence': str(f.get('confidence', '')), 'verification': str(f.get('verification', '')),
            'path': '%s#%s' % (b['file'].split('/', 1)[1] if '/' in b['file'] else b['file'], b['id'].lower()),
            'refs': block_refs(b), 'superseded_by': (str(f['superseded_by']) if not empty(f.get('superseded_by')) else None),
        })
    claims = res.of('CLM')
    coverage = []
    for rq in sorted(res.of('RQ'), key=lambda b: natkey(b['id'])):
        cl = sorted((c['id'] for c in claims if rq['id'] in as_list(c['fields'].get('rq'))), key=natkey)
        op = sorted([c['id'] for c in claims if rq['id'] in as_list(c['fields'].get('rq')) and str(c['fields'].get('status')) in ('unconfirmed', 'outstanding')]
                    + [o['id'] for o in res.of('OQ') if rq['id'] in as_list(o['fields'].get('rq')) and str(o['fields'].get('status', 'open')) == 'open'], key=natkey)
        coverage.append({'rq': rq['id'], 'claims': cl, 'open': op})
    not_done = ['%s: %s' % (e['date'], e['summary']) for e in research_log_entries(root) if e['type'] == 'not_done']
    not_done += ['%s: %s' % (o['id'], o['fields'].get('question') or o['title']) for o in res.of('OQ') if str(o['fields'].get('status', 'open')) == 'open']
    doc = {
        'schema': 'agensia-research-index/1', 'generated': now_iso(), 'project': man['project'].get('key'),
        'research_status': research_status(root, res, gates),
        'gates': {g: str(gates.get(g, 'open')) for g in ('D0', 'D1', 'D2', 'D3')},
        'counts': res.counts(), 'items': items, 'coverage': coverage, 'not_done': not_done,
    }
    out = root / RESEARCH / 'handoff' / 'research-index.yaml'
    header = '# GENERATED by `podkit index`. Never edit by hand.\n'
    write(out, header + yaml.safe_dump(doc, sort_keys=False, allow_unicode=True, width=100))
    matrix = benchmark_matrix(root, res)
    mpath = root / RESEARCH / 'benchmark' / 'benchmark-matrix.md'
    text = read(mpath) if mpath.is_file() else '# Benchmark matrix\n\n' + wrap_block('matrix', '') + '\n'
    text, found = replace_block(text, 'matrix', matrix)
    if found:
        write(mpath, text)
    print('Wrote %s (%d items, status %s)' % (rel(out, root), len(items), doc['research_status']))
    print('Refreshed %s' % rel(mpath, root))
    return 0


def benchmark_fields(root):
    """Return ([(key, required)], error) from benchmark/fields.yaml."""
    path = root / RESEARCH / 'benchmark' / 'fields.yaml'
    if not path.is_file():
        return [], None
    try:
        data = parse_yaml(read(path))
    except yaml.YAMLError as exc:
        return [], str(exc).splitlines()[0]
    raw = data.get('fields') if isinstance(data, dict) else data
    out = []
    if isinstance(raw, dict):
        for k, v in raw.items():
            out.append((str(k), isinstance(v, dict) and truthy(v.get('required'))))
    for it in raw if isinstance(raw, list) else []:
        if isinstance(it, dict):
            key = it.get('key') or it.get('name') or it.get('id')
            if key:
                out.append((str(key), truthy(it.get('required'))))
        elif it:
            out.append((str(it), False))
    return out, None


def benchmark_matrix(root, res):
    fields, _ = benchmark_fields(root)
    items = sorted(res.of('BMK'), key=lambda b: natkey(b['id']))
    if not items:
        return '_No benchmark items yet._'
    keys = [k for k, _ in fields] or sorted({k for b in items for k in b['fields'] if k != 'uncertain'})
    rows = []
    for b in items:
        row = ['%s %s' % (b['id'], b['title'])]
        for k in keys:
            v = b['fields'].get(k)
            row.append(', '.join(map(str, v)) if isinstance(v, list) else ('?' if empty(v) else str(v)))
        rows.append(row)
    return md_table(['Item'] + keys, rows)


# --------------------------------------------------------------------------- research checks
TAGS = {'OWN', 'DOC', 'SME', 'OBS', 'WEB', 'INF', 'ASM', 'SIM'}
WEAK_TAGS = {'INF', 'ASM', 'WEB', 'SIM'}
STATUSES = {'unconfirmed', 'confirmed', 'contradicted', 'outstanding', 'superseded'}
COMMIT = ['mentioned', 'wish', 'need', 'requirement', 'mandated']
CONF = {'high', 'medium', 'low'}
VERIF = {'pending', 'verified', 'partial', 'contradicted', 'inaccessible'}
ACCESS = {'full', 'notes_only', 'summary_only', 'excerpt', 'inaccessible'}
SOURCE_ROLES = {'client_stakeholder_statement', 'client_document', 'client_data', 'consultant_observation', 'vendor_marketing',
                'vendor_case_study', 'independent_case_study', 'analyst_report', 'news_or_press', 'regulator_or_standard',
                'academic', 'community_forum', 'agensia_internal'}
ASSESS = {'conflict', 'condition_dependent', 'consistent', 'not_comparable'}
RESOLUTION = {'resolved', 'flagged_for_playback', 'not_applicable'}
_PRD = ['statement', 'claims', 'tag', 'status']
REQUIRED = {
    'SRC': ['title', 'type', 'source_role', 'date', 'accessed', 'location', 'access_level', 'confidentiality'],
    'EV': ['source', 'locator', 'quote', 'speaker', 'rq'],
    'CLM': ['statement', 'kind', 'evidence', 'tag', 'status', 'commitment', 'confidence', 'verification', 'high_impact', 'rq'],
    'TEN': ['claims', 'assessment', 'resolution'],
    'NEED': _PRD, 'CON': _PRD, 'RSK': _PRD, 'ASM': _PRD, 'DEC': _PRD,
    'KPI': _PRD + ['baseline', 'target', 'unit', 'timeframe'],
    'FM': ['description', 'layer', 'claims', 'severity'],
    'DIR': ['pitch', 'needs', 'assumptions', 'kill_evidence', 'pilot', 'provenance'],
}
ENUMS = {'tag': TAGS, 'status': STATUSES, 'commitment': set(COMMIT), 'confidence': CONF, 'verification': VERIF,
         'access_level': ACCESS, 'source_role': SOURCE_ROLES, 'assessment': ASSESS, 'resolution': RESOLUTION,
         'layer': set('ETCLOVG'), 'provenance': {'ai-suggested', 'consultant-chosen', 'client-chosen'}}
ENUM_STATUS_TYPES = {'CLM', 'NEED', 'CON', 'KPI', 'RSK', 'ASM', 'DEC'}
REF_RULES = [
    ('CLM', 'evidence', ('EV',)), ('EV', 'source', ('SRC',)), ('EV', 'speaker', ('P', 'STK')), ('EV', 'rq', ('RQ',)),
    ('CLM', 'rq', ('RQ',)), ('DIR', 'needs', ('NEED',)), ('TEN', 'claims', ('CLM',)), ('FM', 'claims', ('CLM',)),
    ('OQ', 'rq', ('RQ',)),
] + [(t, 'claims', ('CLM',)) for t in ('NEED', 'CON', 'KPI', 'RSK', 'DEC', 'ASM')]


class Findings:
    def __init__(self):
        self.items = []

    def add(self, code, severity, id_, file, message, fix):
        self.items.append({'code': code, 'severity': severity, 'id': id_ or '', 'file': file, 'message': message, 'fix': fix})


def check_research(root, strict):
    res = Research(root)
    if not res.present:
        raise PodkitError('%s/ not found: nothing to assess' % RESEARCH, 2)
    F = Findings()
    add = F.add
    sev_strict = 'error' if strict else 'warning'
    for ident, file, n in res.misread:
        add('R001', 'error', ident, file, 'The heading at line %d starts with %s but is not in the form `## %s: title`, so the item is not read.' % (n, ident, ident), 'Write it as `## %s: title`.' % ident)
    # R001 format and uniqueness
    for b in res.blocks:
        if not re.fullmatch(RES_ID[b['type']], b['id']):
            add('R001', 'error', b['id'], b['file'], 'ID %s does not match the format for %s.' % (b['id'], b['type']),
                'Rename it to the project ID scheme (for example %s) and update every reference.' % RES_ID[b['type']].replace('\\d', '0').replace('(?:UR|MTG|DOC|WEB|INT)', 'DOC'))
    for ident, extra in sorted(res.dups.items()):
        add('R001', 'error', ident, extra[0]['file'], 'ID %s is defined more than once (also in %s).' % (ident, res.by_id[ident]['file']),
            'IDs are never reused. Keep one block and give the other a new ID, or mark the old one superseded.')

    def resolve(b, key, targets):
        for v in as_list(b['fields'].get(key)):
            v = str(v)
            if empty(v) or v.lower() == 'n/a':
                continue
            t = res.by_id.get(v)
            if t is None:
                add('R002', 'error', b['id'], b['file'], '%s.%s points to %s, which is not defined.' % (b['id'], key, v),
                    'Define %s in its register or correct the reference.' % v)
            elif t['type'] not in targets:
                add('R002', 'error', b['id'], b['file'], '%s.%s points to %s, which is a %s, not %s.' % (b['id'], key, v, t['type'], '/'.join(targets)),
                    'Point to an ID of type %s.' % '/'.join(targets))
    for b in res.blocks:
        for typ, key, targets in REF_RULES:
            if b['type'] == typ:
                resolve(b, key, targets)
        sb = b['fields'].get('superseded_by')
        if not empty(sb) and str(sb) not in res.by_id:
            add('R002', 'error', b['id'], b['file'], '%s is superseded_by %s, which is not defined.' % (b['id'], sb), 'Define the replacing item or correct the ID.')
    # R003 required keys and enum values
    for b in res.blocks:
        f = b['fields']
        for key in REQUIRED.get(b['type'], []):
            if key == 'claims' and b['type'] in ('NEED', 'CON', 'KPI', 'RSK', 'ASM', 'DEC') and (str(f.get('tag')) == 'ASM' or b['type'] == 'ASM'):
                continue
            if key not in f or empty(f[key]) and key not in ('high_impact',):
                add('R003', 'error', b['id'], b['file'], '%s is missing required key "%s".' % (b['id'], key),
                    'Add `- %s: <value>` to the block (see the register header for the grammar).' % key)
        for key, allowed in ENUMS.items():
            if key in ('status', 'tag', 'commitment', 'confidence', 'verification') and b['type'] not in ENUM_STATUS_TYPES:
                continue
            if key in f and not empty(f[key]) and str(f[key]) not in allowed:
                add('R003', 'error', b['id'], b['file'], '%s has %s "%s"; allowed: %s.' % (b['id'], key, f[key], ', '.join(sorted(allowed))),
                    'Use one of the allowed values.')
    # R004 quote length
    for b in res.of('EV'):
        n = words(b['fields'].get('quote'))
        if n > 25:
            add('R004', 'error', b['id'], b['file'], 'Quote is %d words; the limit is 25.' % n,
                'Cut the excerpt to the shortest span that carries the point (25 words at most) and keep the locator so the rest can be found.')
    # R005 high-impact claims must be verified
    for b in res.of('CLM'):
        if truthy(b['fields'].get('high_impact')) and str(b['fields'].get('verification')) != 'verified':
            add('R005', sev_strict, b['id'], b['file'], 'High-impact claim has verification "%s", not verified.' % b['fields'].get('verification'),
                'Check the claim against the raw source, set verification: verified and add verified_by. Gate D2 needs this for every high-impact claim.')
    # R006 / R007 source quality
    def claim_sources(c):
        out = []
        for e in as_list(c['fields'].get('evidence')):
            ev = res.by_id.get(str(e))
            if ev and str(ev['fields'].get('source')) in res.by_id:
                out.append(res.by_id[str(ev['fields'].get('source'))])
        return out
    for c in res.of('CLM'):
        srcs = claim_sources(c)
        kind = str(c['fields'].get('kind'))
        for s in srcs:
            if str(s['fields'].get('access_level')) in ('notes_only', 'summary_only') and kind in ('metric', 'volume'):
                add('R006', 'warning', c['id'], c['file'], 'Metric or volume claim rests on %s, which is %s.' % (s['id'], s['fields'].get('access_level')),
                    'Get the raw figure (document, export or recording) and re-point the evidence, or lower the confidence and flag it for playback.')
                break
        if srcs and kind in ('metric', 'volume', 'goal') and all(str(s['fields'].get('source_role', '')).startswith('vendor_') for s in srcs):
            add('R007', 'warning', c['id'], c['file'], 'Outcome or metric claim is supported only by vendor material.',
                'Describe it as vendor-claimed, or add an independent source (client data, independent case study, analyst report).')
    # R008 needs resting on contradicted/superseded claims
    for b in res.of('NEED', 'CON', 'KPI'):
        cl = [res.by_id[c] for c in as_list(b['fields'].get('claims')) if c in res.by_id and res.by_id[c]['type'] == 'CLM']
        if cl and all(str(c['fields'].get('status')) in ('contradicted', 'superseded') for c in cl):
            add('R008', 'error', b['id'], b['file'], '%s cites only contradicted or superseded claims.' % b['id'],
                'Re-ground it in a current claim, or mark the item superseded or withdrawn.')
    # R009 raw inputs without a SRC entry
    inputs = root / RESEARCH / 'inputs'
    raw = []
    if inputs.is_dir():
        for sub in sorted(inputs.iterdir()):
            if not sub.is_dir():
                continue
            if sub.name == 'meetings':
                raw += [d for d in sorted(sub.iterdir()) if d.is_dir() or (d.is_file() and d.name != 'README.md')]
            else:
                raw += [p for p in sorted(sub.rglob('*')) if p.is_file() and p.name not in ('README.md', '.gitkeep')]
    if not raw:
        add('R009', 'info', '', RESEARCH + '/inputs', 'Not assessed: no raw inputs found.', 'Place raw material under inputs/ and register each as a SRC-* item.')
    else:
        locs = {str(x['fields'].get('location', '')).strip().replace('\\', '/').removeprefix('./').rstrip('/') for x in res.of('SRC')}
        locs |= {l[len(RESEARCH) + 1:] for l in locs if l.startswith(RESEARCH + '/')}
        for p in raw:
            relp = p.relative_to(root / RESEARCH).as_posix()
            m = re.match(r'(SRC-[A-Z]+-\d{3})', p.name)
            ok = relp in locs or any(l.startswith(relp + '/') for l in locs) or (m and m.group(1) in res.by_id)
            if not ok:
                add('R009', 'warning', '', rel(p, root), 'Raw input has no SRC entry.', 'Register it in sources/source-register.md; its location must be exactly "%s".' % relp)
    # R010 skew
    refs = [(str(e), c) for c in res.of('CLM') for e in as_list(c['fields'].get('evidence')) if str(e) in res.by_id]
    for dim, label in (('source', 'source'), ('speaker', 'person')):
        vals = []
        for e, _ in refs:
            v = res.by_id[e]['fields'].get(dim)
            if not empty(v) and str(v).lower() != 'n/a':
                vals.append(str(v))
        if len(vals) >= 5:
            top = max(set(vals), key=vals.count)
            if vals.count(top) / len(vals) >= 0.7:
                add('R010', 'warning', top, RESEARCH + '/evidence', '%d of %d claim evidence links come from one %s (%s).' % (vals.count(top), len(vals), label, top),
                    'Look for a second, independent %s before treating these claims as high confidence.' % label)
    # R011 benchmark completeness
    fields, ferr = benchmark_fields(root)
    items = res.of('BMK')
    if ferr:
        add('R011', 'error', '', RESEARCH + '/benchmark/fields.yaml', 'fields.yaml is not valid YAML: %s' % ferr, 'Fix the YAML syntax.')
    elif items and not fields:
        add('R011', 'info', '', RESEARCH + '/benchmark/fields.yaml', 'Not assessed: benchmark items exist but fields.yaml defines no fields.', 'List the fields and mark the required ones.')
    for b in items:
        if not empty(b['fields'].get('uncertain')):
            continue
        for key, req in fields:
            if req and empty(b['fields'].get(key)):
                add('R011', 'error', b['id'], b['file'], 'Benchmark item is missing required field "%s".' % key,
                    'Fill the field from a cited source, or add `- uncertain: <reason>` so the gap is visible.')
    # R012 / R013 (strict gates)
    dirs = [b for b in res.of('DIR') if str(b['fields'].get('status')) != 'superseded']
    if strict and not 2 <= len(dirs) <= 3:
        add('R012', 'error', '', RESEARCH + '/ideation/directions.md', 'There are %d candidate directions; gate D2 needs 2 or 3.' % len(dirs),
            'Write two or three directions (DIR-A, DIR-B, DIR-C); move rejected ones to ideation/_concepts/ with a kill reason.')
    for o in res.of('OQ'):
        if strict and truthy(o['fields'].get('blocking')) and str(o['fields'].get('status', 'open')) == 'open':
            add('R013', 'error', o['id'], o['file'], 'Blocking open question.', 'Answer it, or downgrade it (blocking: false) with a reason in the research log.')
    # R014 must-level need resting only on weak tags
    for b in res.of('NEED'):
        cl = [res.by_id[c] for c in as_list(b['fields'].get('claims')) if c in res.by_id and res.by_id[c]['type'] == 'CLM']
        tags = [str(c['fields'].get('tag')) for c in cl] or [str(b['fields'].get('tag'))]
        commits = [str(b['fields'].get('commitment'))] if not empty(b['fields'].get('commitment')) else [str(c['fields'].get('commitment')) for c in cl]
        strongest = max((COMMIT.index(c) for c in commits if c in COMMIT), default=-1)
        if strongest >= COMMIT.index('requirement') and all(t in WEAK_TAGS for t in tags):
            add('R014', 'error', b['id'], b['file'], 'Must-level need (commitment %s) rests only on %s evidence.' % (COMMIT[strongest], '/'.join(sorted(set(tags)))),
                'Find a client document, stakeholder statement or observation (OWN/DOC/SME/OBS) that supports it, or lower its commitment and raise it at playback.')
    return F.items


# --------------------------------------------------------------------------- spec checks
VAGUE_ERROR = ('fast, quick, quickly, easy, easily, simple, simply, intuitive, user-friendly, seamless, seamlessly, smooth, modern, clean, nice, good, '
               'better, best, optimal, robust, flexible, efficient, efficiently, effective, effectively, powerful, high-quality, state-of-the-art, '
               'best-in-class, world-class, enterprise-grade, appropriate, appropriately, adequate, sufficient, reasonable, as needed, as appropriate, '
               'as required, if possible, where possible, where applicable, etc., and so on, including but not limited to, and/or, just, obviously, '
               'smart, intelligent, human-like, accurately, reliably, timely, soon').split(', ')
VAGUE_WARN = 'some, several, many, few, most, various, large, small, significant, minimal, regularly, periodically, frequently, support, handle, manage, facilitate, enable, allow, ensure'.split(', ')
WEAK_MODALS = ['should', 'may', 'might', 'could', 'will']


def _phrase_re(w):
    return re.compile(r'(?<![\w-])' + r'\s+'.join(re.escape(p) for p in w.split(' ')) + r'(?![\w-])', re.I)


VAGUE_ERROR_RE = [(w, _phrase_re(w)) for w in VAGUE_ERROR]
VAGUE_WARN_RE = [(w, _phrase_re(w)) for w in VAGUE_WARN]
MODAL_RE = [(w, _phrase_re(w)) for w in WEAK_MODALS]

REQ_TYPE_PREFIX = {'functional': 'FR', 'agent': 'AG', 'checkpoint': 'HC', 'data': 'DR', 'integration': 'IR', 'nfr': 'NFR',
                   'security': 'SEC', 'compliance': 'CMP', 'constraint': 'CON'}
SPEC_ID = {
    'ROLE': r'ROLE-\d{3}', 'PS': r'PS-\d{3}', 'EP': r'EP-\d{2}', 'ST': r'ST-\d{3}', 'OUT': r'OUT-\d{2}', 'DT': r'DT-\d{2}',
    'FR': r'FR-\d{3}', 'AG': r'AG-\d{3}', 'HC': r'HC-\d{3}', 'DR': r'DR-\d{3}', 'IR': r'IR-\d{3}', 'NFR': r'NFR-\d{3}',
    'SEC': r'SEC-\d{3}', 'CMP': r'CMP-\d{3}', 'CON': r'CON-\d{3}', 'OOS': r'OOS-\d{3}', 'TC': r'TC-\d{3}', 'CR': r'CR-\d{3}',
    'NEED': r'NEED-\d{3}', 'KPI': r'KPI-\d{3}', 'RSK': r'RSK-\d{3}', 'ASM': r'ASM-\d{3}', 'DEC': r'DEC-\d{3}', 'OQ': r'OQ-\d{3}',
}
SECTION_ID = {  # section -> (prefix, label)
    'roles': 'ROLE', 'needs': 'NEED', 'kpis': 'KPI', 'epics': 'EP', 'stories': 'ST', 'outputs': 'OUT', 'process': 'PS', 'decisions': 'DT',
    'tests': 'TC', 'risks': 'RSK', 'assumptions': 'ASM', 'decisions_log': 'DEC', 'open_questions': 'OQ',
}
ENUM = {
    'req_type': set(REQ_TYPE_PREFIX), 'ears': {'ubiquitous', 'event', 'state', 'unwanted', 'optional'}, 'priority': {'must', 'should', 'could', 'wont'},
    'req_status': {'draft', 'proposed', 'approved', 'implemented', 'verified', 'withdrawn'}, 'ac_kind': {'gherkin', 'metric', 'eval', 'table'},
    'role_kind': {'human', 'agent', 'system'}, 'bpmn': {'start_event', 'receive', 'task', 'service_task', 'user_task', 'gateway', 'end_event'},
    'polarity': {'positive', 'negative'}, 'stratum': {'happy', 'edge', 'adversarial', 'regression', 'out-of-scope'},
    'pack_status': {'draft', 'agreed', 'baselined', 'superseded'}, 'kpi_kind': {'primary', 'secondary', 'guardrail'},
}
LIST_SECTIONS = ['roles', 'needs', 'kpis', 'epics', 'stories', 'outputs', 'process', 'requirements', 'raci', 'permissions', 'decisions',
                 'tests', 'risks', 'assumptions', 'decisions_log', 'open_questions', 'waivers', 'signoff']
GENERIC_ACTORS = {'user', 'users', 'the user', 'system', 'the system', 'application', 'app', 'tool', 'software'}
# Pod type framework: four core types, three add-on types and the Coordinator; Assurance is reserved for later.
POD_TYPE_CORE = ('knowledge', 'decision', 'workflow', 'setup')
UAT_REMOVED = ('UAT is no longer a Pod type (3.0.0). Remove the UAT Pod, its output and the companion; keep its scenarios as `tests` and in the acceptance plan, '
               'and give every Pod a golden-prompts.md.')
POD_TYPE_MAX_HL = {'knowledge': 'HL0', 'monitoring': 'HL0', 'intake': 'HL1', 'drafting': 'HL1', 'coordinator': 'HL1',
                   'workflow': 'HL2', 'decision': 'HL2', 'setup': 'HL2'}
LONG_FILE_LINES = 500  # review trigger for splitting a type file by topic; not a platform limit
# One source for the type files under 1-requirements/pod-type-artefacts/<pod-slug>/. The guides, `podkit starter`
# and rules PT005-PT007 all follow it.
#   files:  (match, name, starter file name, [(section heading, what to write)]); {slug} is the Pod slug
#   topics: (label, [words that show the topic is covered])
POD_TYPE_FORMAT = {
    'knowledge': {
        'files': [
            ('exact', 'knowledge-scope.md', 'knowledge-scope.md', [
                ('Topics covered', 'the topics this Pod answers'),
                ('Topics refused', 'what it declines, and where it sends the person'),
                ('Who may ask', 'the roles that may use it'),
                ('Key questions', 'the real questions it must answer, at least eight for client work')]),
            ('exact', 'source-register.md', 'source-register.md', [
                ('Source list', 'file, owner, version, effective date, jurisdiction and rank'),
                ('Ranking when sources conflict', 'which source wins, and who settles a real conflict'),
                ('Refresh rule', 'who updates each source, how often, and what happens when it expires')]),
            ('exact', 'glossary.md', 'glossary.md', [
                ('Terms', 'each term with one meaning and its source'),
                ('Short forms and local names', 'the short forms and everyday names people use')]),
            ('exact', 'answer-format.md', 'answer-format.md', [
                ('Answer layout', 'the direct answer, then source and section, then any condition'),
                ('Missing source', 'the exact reply when no source supports an answer'),
                ('Conflicting sources', 'how to show both sources and apply the ranking'),
                ('Requests to act', 'the reply when someone asks it to approve or change something')])],
        'topics': [('scope', ['scope', 'topics covered']), ('source list', ['source list', 'source register']), ('key questions', ['key question']),
                   ('glossary', ['glossary']), ('answer format', ['answer format']), ('missing or conflicting sources', ['missing', 'conflict']),
                   ('refresh rule', ['refresh'])],
    },
    'decision': {
        'files': [
            ('prefix', 'decision-sop', 'decision-sop-{slug}.md', [
                ('Front sheet', 'decision question, options, hard stops, approver, deadline, what the Pod may and must never do'),
                ('Purpose, scope and trigger', 'the outcome wanted, included and excluded cases, and what opens the decision'),
                ('Terms and sources of truth', 'each rule or reference with its owner and version'),
                ('Options', 'every allowed option, including a safe way out such as defer'),
                ('Inputs', 'each input with unit, source, maximum age and what to do if it is missing'),
                ('Gates', 'the required checks: what blocks an option, and what evidence clears it'),
                ('Criteria and calculation', 'the ranking rule: criteria, scale, weights, formula and rounding'),
                ('From result to one action', 'once the scores are known: one action for a clear winner, a tie, one eligible option, a value on the limit, a missing preference and no eligible option'),
                ('Parameters', 'the version of the decision-parameters file that holds every value'),
                ('Authority', 'who may run, commit and agree, their limits, and cover for absence'),
                ('Procedure', 'one instruction per step; a person makes and records the choice'),
                ('Exceptions', 'missing input, no reply, outage, and facts that change afterwards'),
                ('Decision record', 'the suggestion and the human choice kept separately, with reason, role and time'),
                ('Tests', 'the agreed cases and expected results'),
                ('Monitoring', 'what is measured after launch, and when it triggers a review'),
                ('Control and open items', 'who may change the rules, the version history and open questions')]),
            ('prefix', 'decision-parameters', 'decision-parameters-{slug}.md', [
                ('Parameter table', 'each parameter with class, value, unit, source, basis, date checked and owner'),
                ('Missing values', 'what happens for each class when a value is missing'),
                ('Weights and scale', 'the weights, the scale and the tie rule'),
                ('Changing a value', 'who may change a value, and what must be tested again')])],
        'topics': [('decision question', ['decision question', 'front sheet']), ('options', ['option']), ('parameters', ['parameter']),
                   ('required checks', ['required check', 'gate']), ('ranking rule', ['ranking rule', 'criteria', 'formula']), ('approver', ['approver', 'authority']),
                   ('after the choice', ['after the choice', 'after choice', 'from result to one action']), ('decision record', ['decision record'])],
    },
    'workflow': {
        'files': [
            ('prefix', 'workflow-', 'workflow-01-{slug}.md', [
                ('Named output', 'one output and who receives it'),
                ('Trigger', 'the request, event or schedule that starts it'),
                ('Required inputs', 'each input, its format, and what to do if it is missing'),
                ('Steps', 'numbered steps in a straight line, one job each, with the step type'),
                ('Checkpoints', 'the approver, what they see, the allowed replies and the deadline'),
                ('Changes to other systems', 'one change per step, approved first, then read back'),
                ('Failure and restart', 'who is told, and how to restart without repeating a change'),
                ('Finish line', 'the evidence that shows the work is complete')]),
            ('prefix', 'template-', 'template-{slug}.md', [
                ('Audience', 'who reads the output and what they use it for'),
                ('Sections to fill', 'each section, what goes in it, and which step supplies it'),
                ('Fixed and variable parts', 'what must be the same every time, and what may vary')]),
            ('prefix', 'rules-', 'rules-{slug}.md', [
                ('Rules', 'each rule the steps refer to, with its source'),
                ('Limits and exceptions', 'values on the limit, exceptions, and who handles them'),
                ('Owner and version', 'the owner, version and effective date')])],
        'topics': [('named output', ['output:', 'named output']), ('trigger', ['start when', 'trigger']), ('required inputs', ['required input']),
                   ('steps', ['step 1', 'steps']), ('checkpoints', ['ask a person', 'checkpoint', 'approves']),
                   ('changes and read-back', ['one change', 'other systems', 'read-back', 'read back']),
                   ('failure and restart', ['if an input is missing', 'no reply', 'failure']), ('finish line', ['finished when', 'finish'])],
    },
    'setup': {
        'files': [
            ('exact', 'setup-00-checklist.md', 'setup-00-checklist.md', [
                ('Ready checklist', 'the access, licences, connections and source files needed'),
                ('Workflow list', 'each workflow file, what it produces, essential or optional'),
                ('Schedule list', 'each schedule, its time, time zone, owner and end date'),
                ('First success', 'the one task a new user completes on day one with sample data'),
                ('Running setup again', 'how it finds existing items and resumes skipped ones'),
                ('Setup record', 'each item marked done, skipped or blocked, with owner and date')]),
            ('exact', 'setup-01-settings.md', 'setup-01-settings.md', [
                ('Settings card', 'company name, approvers, limits, time zone, currency and output destination'),
                ('Questions to ask', 'only the settings it cannot find, one question each'),
                ('Read-back', 'what the administrator confirms before anything is created')]),
            ('exact', 'starter-prompts.md', 'starter-prompts.md', [
                ('Suggested prompts', 'three to five prompts that match tested scenarios'),
                ('What to expect', 'the result each prompt gives')]),
            ('prefix', 'sample-data-', 'sample-data-first-run.md', [
                ('Sample records', 'invented records only, never real customer or personal data'),
                ('Expected result', 'what the first run on this data must return')])],
        'topics': [('ready checklist', ['ready checklist', 'checklist']), ('settings card', ['settings']), ('workflow list', ['workflow list']),
                   ('schedule list', ['schedule list']), ('first success', ['first success']), ('suggested prompts', ['prompt']), ('setup record', ['setup record'])],
    },
    'drafting': {
        'files': [
            ('exact', 'approved-facts.md', 'approved-facts.md', [
                ('Allowed facts', 'each fact with its source, owner and expiry date'),
                ('Gaps', 'how to mark a missing fact; never fill it')]),
            ('exact', 'brief-template.md', 'brief-template.md', [
                ('Audience', 'who reads the draft'),
                ('Purpose', 'what the reader should know or do'),
                ('Required sections', 'the sections every draft contains, in order'),
                ('Reviewer', 'who edits and approves before anything is sent')]),
            ('exact', 'samples.md', 'samples.md', [
                ('Good sample', 'one short draft that meets the rules'),
                ('Bad sample', 'one short draft that breaks them, and why')]),
            ('exact', 'style-guide.md', 'style-guide.md', [
                ('Tone', 'how it should sound, with one example'),
                ('Banned claims', 'words and promises it must not use'),
                ('Length and format', 'the limits and the layout')])],
        'topics': [('audience', ['audience']), ('purpose', ['purpose']), ('allowed facts', ['approved fact', 'allowed fact']), ('tone', ['tone']),
                   ('required sections', ['section']), ('banned claims', ['banned', 'must not']), ('samples', ['sample']), ('reviewer', ['reviewer'])],
    },
    'monitoring': {
        'files': [
            ('exact', 'watch-list.md', 'watch-list.md', [
                ('What to watch', 'each record or figure, and where it is read'),
                ('Owner', 'who owns the watch list')]),
            ('exact', 'thresholds.md', 'thresholds.md', [
                ('Limits', 'each limit with its unit, source and what happens exactly on the limit'),
                ('Repeat rule', 'when the same breach is reported again')]),
            ('exact', 'alert-format.md', 'alert-format.md', [
                ('Recipient', 'who gets the alert, and who covers'),
                ('Alert layout', 'the fields every alert shows'),
                ('Quiet result', 'what it says when nothing crossed a limit'),
                ('Source not readable', 'what it says when a source could not be read; never report it as quiet')]),
            ('prefix', 'schedule-', 'schedule-01-{slug}.md', [
                ('Frequency', 'the day and time it runs'),
                ('Time zone', 'the named time zone'),
                ('End date', 'when it stops, and who can pause it'),
                ('Must not', 'approve, change records or message outsiders'),
                ('First run', 'the one-time test, and who checks it')])],
        'topics': [('what to watch', ['watch']), ('thresholds', ['threshold', 'limit']), ('frequency', ['frequency', 'schedule']), ('time zone', ['time zone']),
                   ('recipient', ['recipient']), ('repeat rule', ['repeat']), ('quiet result', ['quiet', 'nothing to report']), ('owner', ['owner']),
                   ('end date', ['end date', 'ends'])],
    },
    'intake': {
        'files': [
            ('exact', 'labels.md', 'labels.md', [
                ('Channels', 'where requests arrive'),
                ('Allowed labels', 'the exact labels, their meaning, and how many a request may have'),
                ('Label examples', 'one real-sounding request per label')]),
            ('exact', 'required-fields.md', 'required-fields.md', [
                ('Required fields', 'the fields each label needs, with format'),
                ('Missing fields', 'what it asks, and when it stops asking')]),
            ('exact', 'routing-table.md', 'routing-table.md', [
                ('Routing table', 'label, destination and response time'),
                ('Unsure queue', 'when a request goes to a person, and to whom'),
                ('Owner', 'who may change labels and routes')]),
            ('exact', 'urgent-rules.md', 'urgent-rules.md', [
                ('Urgent signals', 'the words or facts that make a request urgent'),
                ('What happens', 'who is told, how fast, and what the Pod must not promise')])],
        'topics': [('channels', ['channel']), ('allowed labels', ['label']), ('required fields', ['required field']), ('routing table', ['routing']),
                   ('urgent signals', ['urgent']), ('unsure queue', ['unsure']), ('owner', ['owner'])],
    },
    'coordinator': {
        'files': [
            ('exact', 'routing-map.md', 'routing-map.md', [
                ('Sub-Pods', 'each sub-Pod, its job, its owner and who may use it'),
                ('Routing rules', 'the request signals that lead to each sub-Pod'),
                ('Overlaps and unclear requests', 'the one question it asks, then who decides'),
                ('Requests nobody owns', 'the reply and the person to contact'),
                ('Owner', 'who may change the map')]),
            ('exact', 'handoff-contract.md', 'handoff-contract.md', [
                ('Handoff method', 'automatic only when tested on the platform; otherwise tell the user which Pod to open'),
                ('Context passed', 'the fields given to the sub-Pod'),
                ('Context withheld', 'data the user or the sub-Pod may not see'),
                ('Access check', 'the user keeps their own access; the Coordinator adds none'),
                ('Result returned', 'what comes back, shown with the name of the Pod that produced it')]),
            ('exact', 'coordinator-limits.md', 'coordinator-limits.md', [
                ('Must not', 'approve, decide, write to a system or answer in place of a sub-Pod'),
                ('Loop limit', 'one handoff per request; what happens if a sub-Pod sends it back'),
                ('Failure and no reply', 'who is told, and what the user sees')])],
        'topics': [('sub-Pods', ['sub-pod']), ('routing rules', ['routing rule']), ('requests nobody owns', ['nobody owns', 'fallback']),
                   ('handoff method', ['handoff']), ('context passed', ['context']), ('access check', ['access']), ('must not', ['must not']),
                   ('loop limit', ['loop']), ('owner', ['owner'])],
    },
}
# Every Pod also carries example prompts. They go into its knowledge, so they are never the test prompts.
GOLDEN = 'golden-prompts'
POD_FORMATS = dict(POD_TYPE_FORMAT, **{GOLDEN: {
    'files': [
        ('exact', 'golden-prompts.md', 'golden-prompts.md', [
            ('How every answer ends', 'a "Next step" with one to three numbered actions the user accepts by replying with a number'),
            ('Good prompts', 'three real requests and what each answer covers'),
            ('Bad prompts', 'three requests that ask too much, what the Pod does instead, and what it must never offer'),
            ('Tests kept apart', 'where the test prompts are kept; none of them is copied into this file')])],
    'topics': [('next step ending', ['next step']), ('good prompts', ['good prompt']), ('bad prompts', ['bad prompt'])]}})
NEXT_STEP_QUESTION = 'Should this Pod end each chat answer with a suggested next step that the user accepts by replying with a number?'


def wants_next_step(pod):
    """The owner's answer for one Pod: True, False, None when it was not asked, or 'invalid'."""
    v = pod.get('next_step')
    if v is None or isinstance(v, bool):
        return v
    return {'yes': True, 'no': False, '': None}.get(str(v).strip().lower(), 'invalid')


def pod_format(type_name, pod):
    """The file set of one type for one Pod. The ending is part of the golden prompts only when the owner chose it."""
    fmt = POD_FORMATS[type_name]
    if type_name != GOLDEN or wants_next_step(pod) is True:
        return fmt
    return {'files': [(k, n, s, secs[1:]) for k, n, s, secs in fmt['files']], 'topics': fmt['topics'][1:]}


SLUG_RE = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*')
KEY_RE = re.compile(r'[A-Za-z0-9][A-Za-z0-9_-]*(?:\.[A-Za-z0-9_-]+)*')
NO_ACCESS = {'', '-', '\u2013', '\u2014', 'NONE', 'NO ACCESS', 'N/A'}
PLACEHOLDER_RE = re.compile(r'\b(?:todo|tbd|tbc|fixme|lorem ipsum)\b', re.I)
FILLER = set('a an and are be confirmed decided defined is not or pending placeholder the there this to yet'.split())
NEGATION_RE = re.compile(r'\b(?:no|not|without|lacks?)\s+(?:an?\s+|any\s+|the\s+)?$')


def text_value(v):
    """A field that should hold one text value; anything else becomes its text form so checks report it and never crash."""
    return v if v is None or isinstance(v, str) else str(v)


DUTY_FIELDS = ('duty_reason', 'approved_by', 'expires')
RANK_WORDS = set('director directors head heads manager managers senior seniors junior boss chief ceo cfo coo executive executives superadmin admin owner vip important rank role position title level job'.split())
EMPTY_WORDS = set('a an the is are was be because as she he they it we i her his their my our and or of to for in on with by at from who that this has have had should must can may will need needs needed needing '
                  'access data information records everything anything all full see view read look given reason none no not n na yes ok approved allowed required requires necessary business purposes purpose'.split())


def states_a_task(reason):
    """A job need names what the role does with the data. A rank, or a phrase that fits any row, does not."""
    return len([w for w in _words(str(reason)) if w not in RANK_WORDS and w not in EMPTY_WORDS and len(w) > 1]) >= 3


def parse_date(v):
    if isinstance(v, dt.datetime):
        return v.date()
    if isinstance(v, dt.date):
        return v
    try:
        return dt.date.fromisoformat(str(v).strip())
    except ValueError:
        return None


def access_level(role):
    """The role's ladder level 1-8, or None when missing or invalid."""
    v = str(role.get('access_level') if role.get('access_level') is not None else '').strip()
    return int(v) if re.fullmatch(r'[1-8]', v) else None


def _words(text):
    return re.findall(r'[^\W_]+', text.lower())


def _has_words(line, ignore=frozenset()):
    """True when the line says something beyond filler words, a placeholder and the ignored words."""
    line = re.sub(r'\[NEEDS CLARIFICATION[^\]]*\]?', ' ', re.sub(r'<[^<>\n]{2,120}>', ' ', line), flags=re.I)
    return not PLACEHOLDER_RE.search(line) and any(w not in FILLER and w not in ignore for w in _words(line))


def format_vocabulary(fmt):
    """The words of a type's section names: repeating them is a label, not content."""
    return {w for label, alts in fmt['topics'] for s in [label] + alts for v in _words(s) for w in (v, v + 's')}


def covers_topic(docs, alts, vocab=frozenset()):
    """True when a section is present with content. This is a presence check, not a quality review.

    docs is a list of (file stem, text). A file named after the topic counts when it has content.
    """
    for stem, text in docs:
        lines = re.sub(r'<!--.*?-->', '', text, flags=re.S).lower().splitlines()
        heads = [len(m.group(1)) if (m := re.match(r'\s{0,3}(#{1,6})\s', ln)) else 0 for ln in lines]
        name = re.sub(r'[-_]+', ' ', stem.lower())
        if any(a in name for a in alts) and any(not h and _has_words(ln) for h, ln in zip(heads, lines)):
            return True
        for i, line in enumerate(lines):
            if PLACEHOLDER_RE.search(line):
                continue
            for a in alts:
                for m in re.finditer(r'(?<![^\W_])' + re.escape(a), line):
                    if NEGATION_RE.search(line[:m.start()]):
                        continue
                    if heads[i]:
                        for j in range(i + 1, len(lines)):
                            if heads[j] and heads[j] <= heads[i]:
                                break
                            if not heads[j] and _has_words(lines[j]):
                                return True
                        continue
                    if line.lstrip().startswith('|') and i + 1 < len(lines) and re.fullmatch(r'[\s|:-]+', lines[i + 1]) and '-' in lines[i + 1]:
                        if i + 2 < len(lines) and lines[i + 2].lstrip().startswith('|') and _has_words(lines[i + 2]):
                            return True
                        continue
                    label, colon, value = line[m.start():].partition(':')
                    if colon and _has_words(value):  # "Trigger: approved invoice"
                        return True
                    if not colon and _has_words(line, vocab):  # a sentence, not a list of section names
                        return True
                    after = next((ln for ln in lines[i + 1:] if ln.strip()), '')
                    opens = colon or re.match(r'\s*(?:\*\*|__)', line) or re.match(r'\s*(?:[-*+|>]|\d+[.)])\s*\S', after)
                    if opens and not re.match(r'\s{0,3}#{1,6}\s', after) and _has_words(after, vocab):
                        return True
    return False


def heading_key(text):
    """Compare headings without numbering, case or closing punctuation: '## 3. Steps:' equals 'Steps'."""
    text = re.sub(r'[*_`]', '', text.strip().rstrip('#').strip())
    return re.sub(r'\s+', ' ', re.sub(r'^\d+(?:\.\d+)*[.)]?\s+', '', text)).rstrip(' :.').lower()


def file_sections(text):
    """[(heading key, has content)] in file order. Headings inside code fences are content, and so are sub-headings' texts."""
    out, fence = [], False
    for line in re.sub(r'<!--.*?-->', '', text, flags=re.S).splitlines():
        if re.match(r'\s{0,3}(?:```|~~~)', line):
            fence = not fence
            continue
        m = None if fence else re.match(r'\s{0,3}(#{1,6})\s+(.*)', line)
        if m:
            if len(m.group(1)) <= 2:
                out.append([heading_key(m.group(2)), False])
            continue
        if out and _has_words(line):
            out[-1][1] = True
    return out


def section_text(text, heading):
    """The words under one level-2 heading, normalised like a heading."""
    out, on = [], False
    for line in re.sub(r'<!--.*?-->', '', text, flags=re.S).splitlines():
        m = re.match(r'\s{0,3}#{1,2}\s+(.*)', line)
        if m:
            on = heading_key(m.group(1)) == heading_key(heading)
        elif on and line.strip():
            out.append(line.strip())
    return heading_key(re.sub(r'^TODO:?\s*', '', ' '.join(out)))


def section_gaps(text, sections):
    """(missing, empty, out of order) section headings of one type file against its template."""
    found = file_sections(text)
    keys = [k for k, _ in found]
    missing = [h for h, _ in sections if heading_key(h) not in keys]
    blank = [h for h, _ in sections if heading_key(h) in keys and not any(ok for k, ok in found if k == heading_key(h))]
    order = [(keys.index(heading_key(h)), h) for h, _ in sections if heading_key(h) in keys]
    moved = [h for (pos, h), (before, _) in zip(order[1:], order) if pos < before]
    return missing, blank, moved


def template_for(filename, fmt):
    """The section list of the template that a type file follows, or None for an extra topic file."""
    for kind, name, _, sections in fmt['files']:
        if filename == name or (kind == 'prefix' and filename.startswith(name) and filename.endswith('.md')):
            return sections
    return None


def pack_pods(pack, outputs):
    """The Pods that carry type files: pack.pods, or the single Pod named by pack.key."""
    pods = [p for p in as_list(pack.get('pods')) if isinstance(p, dict)] if isinstance(pack.get('pods'), list) else []
    if pods:
        return pods, True
    if text_value(pack.get('pod_type')):
        return [{'slug': str(pack.get('key') or 'pack'), 'name': str(pack.get('title') or pack.get('key') or 'Pack'),
                 'pod_type': text_value(pack.get('pod_type')), 'outcomes': list(outputs), 'next_step': pack.get('next_step')}], False
    return [], False


def pod_format_types(pod, otype):
    """The file sets a Pod needs: its own type, the type of every outcome it owns, and the golden prompts."""
    wanted = [text_value(pod.get('pod_type'))] + [otype.get(str(x)) for x in as_list(pod.get('outcomes'))]
    types = sorted({w for w in wanted if w in POD_TYPE_FORMAT})
    return types + [GOLDEN] if types else []


# Synthetic access-right-to-role ladder (used when no user matrix or permission rows were supplied).
SYNTHETIC_ACCESS_LADDER = [
    ['1', 'Associate / viewer', 'R', '-', '-', '-'],
    ['2', 'Operator', 'CRU', 'R', '-', '-'],
    ['3', 'Senior operator', 'CRU', 'CRU', 'R', '-'],
    ['4', 'Team lead / supervisor', 'CRUD', 'CRU', 'R', '-'],
    ['5', 'Manager', 'CRUD', 'CRUD', 'CRU (approval-gated)', '-'],
    ['6', 'Head of function', 'CRUD', 'CRUD', 'CRUA', '-'],
    ['7', 'Director', 'CRUD', 'CRUD', 'CRUDA', '-'],
    ['8', 'Superadmin / owner', 'CRUDAX', 'CRUDAX', 'CRUDAX', '-'],
]


def synthetic_access_matrix():
    table = md_table(['Level', 'Typical role band', 'None / public', 'Internal', 'Confidential', 'Restricted (by job need only)'], SYNTHETIC_ACCESS_LADDER)
    note = ('**Synthetic access-right ladder (fallback - proposed, confirm with the owner).** No role-permission rows or user matrix were supplied. '
            'Use these eight levels, map each human role to one level in `roles[].access_level`, and confirm with the owner. '
            '**Restricted information: nobody has access by rank.** Give read-only access (R) to one role at a time, only when its job needs it, '
            'with a reason, a human approver and an end date. The approver is a different role.')
    return note + '\n\n' + table
REQUIRED_HEADINGS = {'prd.md': ['Document control', 'Open items', 'Approval'], 'fds.md': ['Document control', 'Open items', 'Approval'],
                     'user-matrix.md': ['Document control', 'Open items', 'Approval']}
HTML_TAGS = set('a abbr b blockquote br code dd del details div dl dt em figcaption figure h1 h2 h3 h4 h5 h6 hr i iframe img ins kbd li ol p pre q s samp small span strong sub summary sup table tbody td tfoot th thead tr u ul'.split())


def hl_n(v):
    m = re.fullmatch(r'HL([0-4])', str(v or '').strip().upper())
    return int(m.group(1)) if m else None


def req_ids_by_prefix(data, prefix):
    return {r['id'] for r in dl(data, 'requirements') if str(r.get('id', '')).startswith(prefix + '-')}


def collect_ids(data):
    """id -> section name, for every identified item in requirements.yaml."""
    out = {}
    for sec in SECTION_ID:
        for it in dl(data, sec):
            if it.get('id'):
                out.setdefault(str(it['id']), []).append(sec)
    for r in dl(data, 'requirements'):
        if r.get('id'):
            out.setdefault(str(r['id']), []).append('requirements')
        for ac in r.get('acceptance') or []:
            if isinstance(ac, dict) and ac.get('id'):
                out.setdefault(str(ac['id']), []).append('acceptance')
    for o in ((data.get('scope') or {}).get('out') or []) if isinstance(data.get('scope'), dict) else []:
        if isinstance(o, dict) and o.get('id'):
            out.setdefault(str(o['id']), []).append('scope.out')
    return out


def has_sentinel_text(s):
    return bool(re.search(r'\b(TBD|TODO)\b|\[NEEDS CLARIFICATION', str(s)))


def placeholder_hits(text):
    """Placeholders in prose: TBD, TODO, [NEEDS CLARIFICATION, and <angle text>. Ignores checkboxes,
    fenced code, HTML comments, inline code and GENERATED blocks."""
    body = strip_frontmatter(text)[0]
    body = re.sub(r'<!-- BEGIN GENERATED:(?P<n>[\w-]+) -->.*?<!-- END GENERATED:(?P=n) -->', lambda m: re.sub(r'[^\n]', '', m.group(0)), body, flags=re.S)
    hits = []
    for n, line in enumerate(mask(body).split('\n'), 1):
        if re.match(r'\s*[-*]\s+\[[ xX]\]', line):
            line = re.sub(r'^\s*[-*]\s+\[[ xX]\]', '', line)
        line = re.sub(r'`[^`\n]*`', '', line)
        if re.search(r'\b(TBD|TODO)\b|\[NEEDS CLARIFICATION', line):
            hits.append((n, 'TBD/TODO/NEEDS CLARIFICATION'))
            continue
        for m in re.finditer(r'<([^<>\n]{2,80})>', line):
            inner = m.group(1).strip()
            first = re.split(r'[\s/]', inner.lstrip('/'))[0].lower()
            if inner.startswith(('/', '!', 'http', 'mailto')) or first in HTML_TAGS:
                continue
            hits.append((n, '<%s>' % inner))
    return hits


DIRECTIONS = ('read', 'write', 'both')
PII_CLASSES = ('none', 'internal', 'confidential', 'restricted')
SAFETY_KEYS = ('irreversible', 'consequential', 'direction', 'pii_class', 'autonomy', 'approver', 'on_timeout', 'on_reject')


def blank(v):
    """Really empty. Unlike empty(), the word "none" is a value here."""
    return v is None or str(v).strip() == ''


NON_WAIVABLE = {'A001', 'A002', 'A004', 'A006', 'A008', 'T010'}
GOES_ON_RE = re.compile(r'\b(?:auto\w*|approv\w*|post\w*|pay\w*|proceed\w*|continu\w*|releas\w*|book\w*|send\w*|issue\w*|execut\w*|submit\w*|go ahead|carry on)\b', re.I)
AUTO_YES_RE = re.compile(r'\bauto\w*[\s-]+(?:approv|accept|post|pay|releas)|\b(?:approv|accept|post|pay|releas)\w*\s+(?:automatically|anyway|by default)|(?:counts?|treat\w*|taken) as (?:a yes|approv|accept)', re.I)
HOLDS_RE = re.compile(r'\b(?:hold\w*|held|stop\w*|pending|wait\w*|remind\w*|escalat\w*|reject\w*|declin\w*|return\w*|cancel\w*|open|route\w*|never|not|no|nothing|none|nobody|without)\b', re.I)


def human_checkpoints(data):
    """Active checkpoints whose approver is a human role: the only thing that counts as an approval."""
    human = {str(r.get('id')) for r in dl(data, 'roles') if r.get('kind') == 'human'}
    return {str(r.get('id')) for r in dl(data, 'requirements') if r.get('type') == 'checkpoint'
            and str(r.get('status') or '').strip().lower() not in ('withdrawn', 'superseded') and str(r.get('approver')) in human}





def apply_waivers(findings, waivers, roles, strict, reqf):
    """Drop findings covered by a valid waiver. Rules in NON_WAIVABLE always apply."""
    out, extra = list(findings), []
    for w in waivers:
        rule, wid = str(w.get('rule')), str(w.get('id'))
        if rule in NON_WAIVABLE:
            extra.append({'code': 'S008', 'severity': 'error' if strict else 'warning', 'id': wid, 'file': reqf,
                          'message': 'Non-waivable rule %s was waived; the waiver is ignored.' % rule,
                          'fix': 'Remove the waiver and fix the cause: the HL cap, the single human A and must-on-weak-evidence are fixed by evidence.'})
            continue
        ap = roles.get(str(w.get('approved_by')))
        if not ap or ap.get('kind') != 'human':
            extra.append({'code': 'S008', 'severity': 'error', 'id': wid, 'file': reqf, 'message': 'Waiver for %s %s has no human approver role.' % (rule, wid), 'fix': 'Set approved_by to a human ROLE.'})
            continue
        exp = str(w.get('expires') or '')
        if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', exp) or exp < today():
            extra.append({'code': 'S008', 'severity': 'warning', 'id': wid, 'file': reqf, 'message': 'Waiver for %s %s is expired or has no expiry date.' % (rule, wid), 'fix': 'Fix the item or renew the waiver with a future expires date.'})
            continue
        out = [f for f in out if not (f['code'] == rule and f['id'] == wid)]
    return out + extra


REVIEW_FIELDS = ('name', 'class', 'unit', 'rule', 'source', 'if_unknown')


def review_issues(decision, requirements, roles):
    """Check a comparison design only. No live decisions or approvals are made."""
    review = decision['review']
    if not isinstance(review, dict):
        yield 'The review must be a mapping.'
        return
    method = review.get('method')
    if method not in ('classify', 'compare'):
        yield 'Choose classify or compare.'
    options = review.get('options')
    minimum = 2 if method == 'compare' else 1
    if (not isinstance(options, list) or len(options) < minimum or
            any(not isinstance(x, str) or not x.strip() for x in options) or
            len({x.strip().casefold() for x in options}) != len(options)):
        yield 'List at least %d distinct named option(s).' % minimum
    checkpoint_id = review.get('checkpoint')
    checkpoint = requirements.get(checkpoint_id, {}) if isinstance(checkpoint_id, str) else {}
    approver = roles.get(str(checkpoint.get('approver'))) or {}
    if (checkpoint.get('type') != 'checkpoint' or checkpoint.get('status') == 'withdrawn'
            or approver.get('kind') != 'human'):
        yield 'Link an active checkpoint with a human approver.'
    parameters = review.get('parameters')
    if not isinstance(parameters, list) or not parameters:
        yield 'List the factors to check for every option.'
        return
    seen = set()
    for index, item in enumerate(parameters, 1):
        if not isinstance(item, dict):
            yield 'Parameter %d must be a mapping.' % index
            continue
        missing = [key for key in REVIEW_FIELDS
                   if not isinstance(item.get(key), str) or not item[key].strip()]
        if missing:
            yield 'Parameter %d needs %s.' % (index, ', '.join(missing))
        name = str(item.get('name', '')).strip().casefold()
        if name in seen:
            yield 'Parameter %d duplicates another factor.' % index
        seen.add(name)
        if item.get('class') not in ('requirement', 'preference', 'risk', 'context'):
            yield 'Parameter %d needs a recognised class.' % index
        if item.get('class') == 'requirement' and item.get('if_unknown') != 'hold':
            yield 'Parameter %d must hold for missing required evidence.' % index
    for value in as_list(decision.get('inputs')):
        if str(value).strip().casefold() not in seen:
            yield 'Classify the input "%s" in the review.' % value


def check_spec(root, strict):
    data = load_requirements(root)
    REQF = '%s/%s' % (REQS, REQ_FILE)
    F = Findings()

    def E(code, id_, msg, fix, sev='error', file=REQF):
        F.add(code, sev, id_, file, msg, fix)
    sev_strict = 'error' if strict else 'warning'
    roles = by_id(dl(data, 'roles'))
    role_ids = set(roles)
    reqs = dl(data, 'requirements')
    active = [r for r in reqs if r.get('status') != 'withdrawn']
    req_map = by_id(reqs)
    stories, procs, outputs = by_id(dl(data, 'stories')), by_id(dl(data, 'process')), by_id(dl(data, 'outputs'))
    tests, decisions = by_id(dl(data, 'tests')), by_id(dl(data, 'decisions'))
    ids = collect_ids(data)
    ac_map = {ac['id']: (r, ac) for r, ac in all_acs(data) if ac.get('id')}
    links = tc_links(data)
    rstatus = research_status_map(root)
    have_research = bool(rstatus)
    if not reqs and not roles and all(isinstance(data.get(k), list) for k in ('roles', 'requirements')):
        raise PodkitError('requirements.yaml has no roles or requirements yet, so there is nothing to assess. Fill the pack (roles, needs, process, requirements) and run the check again', 2)
    nameless = [(sec, n) for sec in list(SECTION_ID) + ['requirements'] for n, it in enumerate(dl(data, sec), 1) if blank(it.get('id'))]
    if nameless:  # later rules look items up by id, so report these first and stop
        for sec, n in nameless:
            E('S002', '%s[%d]' % (sec, n), 'Entry %d of "%s" has no id.' % (n, sec), 'Give it an id. The other rules run after every entry has one.')
        return F.items

    # ---- S001 schema keys and enums
    if data.get('schema') != 'agensia-requirements/1':
        E('S001', '', 'schema is "%s"; expected agensia-requirements/1.' % data.get('schema'), 'Set `schema: agensia-requirements/1` at the top of requirements.yaml.')
    pack = data.get('pack')
    if not isinstance(pack, dict):
        E('S001', 'pack', 'pack mapping is missing.', 'Add the pack block (key, doc_prefix, title, version, status).')
        pack = {}
    for k in ('key', 'doc_prefix', 'title', 'version', 'status'):
        if empty(pack.get(k)):
            E('S001', 'pack', 'pack.%s is missing.' % k, 'Fill pack.%s.' % k)
    if pack.get('status') and pack['status'] not in ENUM['pack_status']:
        E('S001', 'pack', 'pack.status "%s" is not one of %s.' % (pack['status'], ', '.join(sorted(ENUM['pack_status']))), 'Use a valid status.')
    if pack.get('version') and not re.fullmatch(r'\d+\.\d+\.\d+(?:-draft)?', str(pack['version'])):
        E('S001', 'pack', 'pack.version "%s" is not semver (X.Y.Z or X.Y.Z-draft).' % pack['version'], 'Use semantic versioning.')
    for sec in LIST_SECTIONS:
        v = data.get(sec)
        if sec in ('roles', 'requirements') and not isinstance(v, list):
            E('S001', sec, '"%s" must be a list.' % sec, 'Add `%s: []` and fill it.' % sec)
        elif v is not None and not isinstance(v, list):
            E('S001', sec, '"%s" must be a list.' % sec, 'Make it a YAML list.')
        elif isinstance(v, list) and any(not isinstance(x, dict) for x in v):
            E('S001', sec, '"%s" contains entries that are not mappings.' % sec, 'Each entry needs `key: value` fields.')
    for r in dl(data, 'roles'):
        if r.get('kind') not in ENUM['role_kind']:
            E('S001', r.get('id'), 'Role kind "%s" is not human, agent or system.' % r.get('kind'), 'Set kind to human, agent or system.')
        if empty(r.get('name')):
            E('S001', r.get('id'), 'Role has no name.', 'Add a name.')
    for r in reqs:
        i = r.get('id')
        if r.get('type') == 'agent' and not empty(r.get('autonomy')) and hl_n(r['autonomy']) is None:
            E('S001', i, 'autonomy "%s" is not HL0..HL4 (no spaces).' % r['autonomy'], 'Write the level as HL0, HL1, HL2, HL3 or HL4.')
        for k in ('id', 'type', 'statement', 'status', 'tag'):
            if empty(r.get(k)):
                E('S001', i, 'Requirement is missing "%s".' % k, 'Fill `%s`.' % k)
        for k, en in (('type', 'req_type'), ('ears', 'ears'), ('priority', 'priority'), ('status', 'req_status')):
            if not empty(r.get(k)) and r[k] not in ENUM[en]:
                E('S001', i, '%s "%s" is not one of %s.' % (k, r[k], ', '.join(sorted(ENUM[en]))), 'Use an allowed value.')
        for k, allowed in (('tag', TAGS), ('commitment', set(COMMIT)), ('verification', {'test', 'inspection', 'demo', 'analysis'})):
            if not empty(r.get(k)) and r[k] not in allowed:
                E('S001', i, '%s "%s" is not one of %s.' % (k, r[k], ', '.join(sorted(allowed))), 'Use an allowed value.')
        for ac in r.get('acceptance') or []:
            if isinstance(ac, dict) and ac.get('kind') not in ENUM['ac_kind']:
                E('S001', ac.get('id') or i, 'AC kind "%s" is not gherkin, metric, eval or table.' % ac.get('kind'), 'Set a valid kind.')
    for p in dl(data, 'process'):
        for k in ('id', 'name', 'bpmn_type', 'lane'):
            if empty(p.get(k)):
                E('S001', p.get('id'), 'Process step is missing "%s".' % k, 'Fill `%s`.' % k)
        if not empty(p.get('bpmn_type')) and p['bpmn_type'] not in ENUM['bpmn']:
            E('S001', p.get('id'), 'bpmn_type "%s" is not valid.' % p['bpmn_type'], 'Use one of %s.' % ', '.join(sorted(ENUM['bpmn'])))
        if (empty(p.get('hl')) and not p.get('asis')) or (not empty(p.get('hl')) and hl_n(p['hl']) is None):
            E('S001', p.get('id'), 'hl "%s" is missing or is not HL0..HL4 (no spaces).' % (p.get('hl') or ''), 'Set hl to one of HL0, HL1, HL2, HL3, HL4 (proposed level).')
    for t in dl(data, 'tests'):
        if t.get('polarity') not in ENUM['polarity']:
            E('S001', t.get('id'), 'polarity "%s" is not positive or negative.' % t.get('polarity'), 'Set polarity.')
        if not empty(t.get('stratum')) and t['stratum'] not in ENUM['stratum']:
            E('S001', t.get('id'), 'stratum "%s" is not valid.' % t['stratum'], 'Use one of %s.' % ', '.join(sorted(ENUM['stratum'])))
    for k in dl(data, 'kpis'):
        if not empty(k.get('kind')) and k['kind'] not in ENUM['kpi_kind']:
            E('S001', k.get('id'), 'KPI kind "%s" is not primary, secondary or guardrail.' % k['kind'], 'Set a valid kind.')
    for r in reqs:
        i, kind = r.get('id'), r.get('type')
        if kind == 'integration' and r.get('direction') not in DIRECTIONS:
            E('S001', i, 'direction "%s" is not read, write or both. Until it is, the integration counts as a write.' % (r.get('direction') or ''), 'Set direction to read, write or both, in lower case.')
        if kind == 'data' and not blank(r.get('pii_class')) and str(r['pii_class']) not in PII_CLASSES:
            E('S001', i, 'pii_class "%s" is not none, internal, confidential or restricted. Until it is, the data counts as restricted.' % r['pii_class'], 'Use one of the four values, in lower case.')
        if kind == 'agent':
            miss = [k for k in ('irreversible', 'consequential') if blank(r.get(k))]
            if miss:
                E('S001', i, 'Agent requirement does not say whether the action is %s.' % ' or '.join(miss), 'Write `irreversible: true|false` and `consequential: true|false`.', 'warning')
        for k in r:
            near = difflib.get_close_matches(str(k), SAFETY_KEYS, 1, 0.8)
            if near and str(k) not in SAFETY_KEYS + ('approved', 'approved_by', 'approval', 'approved_on'):
                E('S001', i, 'Unknown field "%s"; did you mean "%s"? A misspelt field switches its check off.' % (k, near[0]), 'Rename it to %s.' % near[0])
    for pm in dl(data, 'permissions'):
        rights = re.sub(r'\(.*?\)', '', str(pm.get('rights') if pm.get('rights') is not None else '')).strip()
        if rights and rights.upper() in NO_ACCESS:
            continue
        if not rights or not set(re.findall(r'[A-Za-z]', rights)) <= set('CRUDAX'):
            E('S001', '%s/%s' % (pm.get('role'), pm.get('object')), 'rights "%s" must use only C R U D A X.' % rights, 'Use letters from CRUDAX.')

    # ---- S002 ID formats, uniqueness, type prefix
    for sec, pfx in SECTION_ID.items():
        for it in dl(data, sec):
            i = str(it.get('id', ''))
            if not re.fullmatch(SPEC_ID[pfx], i):
                E('S002', i, '%s ID "%s" does not match %s.' % (sec, i, SPEC_ID[pfx]), 'Rename it (IDs are never reused).')
    for r in reqs:
        i, t = str(r.get('id', '')), r.get('type')
        pfx = REQ_TYPE_PREFIX.get(t)
        if not re.fullmatch(r'[A-Z]+-\d{3}', i) or id_type(i) not in SPEC_ID:
            E('S002', i, 'Requirement ID "%s" is malformed.' % i, 'Use a type prefix and three digits, for example FR-001.')
        elif pfx and not i.startswith(pfx + '-'):
            E('S002', i, 'Requirement type "%s" needs a %s- ID, found %s.' % (t, pfx, i), 'Either change the type or mint a new ID with the right prefix and supersede this one.')
        for ac in r.get('acceptance') or []:
            if isinstance(ac, dict) and not re.fullmatch(re.escape('AC-%s-' % i) + r'\d{2}', str(ac.get('id', ''))):
                E('S002', ac.get('id'), 'AC ID "%s" must look like AC-%s-01.' % (ac.get('id'), i), 'Rename it after its parent requirement.')
    for o in (data.get('scope') or {}).get('out') or [] if isinstance(data.get('scope'), dict) else []:
        if isinstance(o, dict) and not re.fullmatch(SPEC_ID['OOS'], str(o.get('id', ''))):
            E('S002', o.get('id'), 'Out-of-scope ID "%s" must look like OOS-001.' % o.get('id'), 'Rename it.')
    for i, secs in sorted(ids.items()):
        if len(secs) > 1:
            E('S002', i, 'ID %s is used more than once (%s).' % (i, ', '.join(secs)), 'IDs are unique and never reused. Give one item a new ID.')
    research_ids = set(rstatus)
    for sec in ('needs', 'assumptions', 'decisions_log', 'risks', 'open_questions', 'kpis'):
        for it in dl(data, sec):
            if str(it.get('id')) in research_ids:
                E('S002', it.get('id'), 'ID %s already exists in the research registers.' % it.get('id'),
                  'requirements.yaml lists only items not in the research index. Remove it here or mint a new ID.')

    # ---- S003 baseline continuity
    base = pack.get('baseline')
    if not empty(base):
        old_path = root / REQS / '_versions' / ('v%s' % base) / REQ_FILE
        if not old_path.is_file():
            E('S003', '', 'Baseline %s is set but _versions/v%s/requirements.yaml is missing, so continuity cannot be checked.' % (base, base),
              'Restore the baseline snapshot or correct pack.baseline.', 'warning')
        else:
            try:
                old = parse_yaml(read(old_path)) or {}
            except yaml.YAMLError:
                old = {}
            old_items = {}
            for sec in SECTION_ID:
                for it in dl(old, sec):
                    old_items[str(it.get('id'))] = sec
            for r in dl(old, 'requirements'):
                old_items[str(r.get('id'))] = 'requirements:%s' % r.get('type')
            for o in as_list((old.get('scope') or {}).get('out') if isinstance(old.get('scope'), dict) else None):
                if isinstance(o, dict):
                    old_items[str(o.get('id'))] = 'scope.out'
            now_items = {str(o.get('id')): 'scope.out' for o in as_list((data.get('scope') or {}).get('out') if isinstance(data.get('scope'), dict) else None) if isinstance(o, dict)}
            for sec in SECTION_ID:
                for it in dl(data, sec):
                    now_items[str(it.get('id'))] = sec
            for r in reqs:
                now_items[str(r.get('id'))] = 'requirements:%s' % r.get('type')
            for i, kind in sorted(old_items.items(), key=lambda kv: natkey(kv[0])):
                if i not in now_items:
                    E('S003', i, '%s was in baseline %s and has vanished.' % (i, base), 'Never delete a baselined ID. Restore it and set status: withdrawn (with superseded_by if replaced).')
                elif now_items[i] != kind:
                    E('S003', i, '%s changed type since baseline %s (%s to %s).' % (i, base, kind, now_items[i]), 'Keep the type. Withdraw it and mint a new ID instead.')

    # ---- S004 references resolve
    def need_role(owner, rid, what, human=False):
        if empty(rid):
            return
        for x in as_list(rid):
            if str(x) not in role_ids:
                E('S004', owner, '%s "%s" is not a defined ROLE.' % (what, x), 'Add the role under roles or correct the ID.')

    def need_in(owner, val, pool, what):
        for x in as_list(val):
            if empty(x):
                continue
            if str(x) not in pool:
                E('S004', owner, '%s "%s" does not exist.' % (what, x), 'Define it or correct the reference.')

    local_src = set(ids)
    for r in reqs:
        i = r.get('id')
        need_role(i, r.get('actor'), 'actor')
        for fld, what in (('escalate_to', 'escalate_to'), ('approver', 'approver')):
            need_role(i, r.get(fld), what)
        need_role(i, r.get('system'), 'system')
        need_in(i, r.get('tools'), req_ids_by_prefix(data, 'IR'), 'tool')
        need_in(i, r.get('data'), req_ids_by_prefix(data, 'DR'), 'data reference')
        need_in(i, r.get('story'), set(stories), 'story')
        for ref in as_list(r.get('sources')) + as_list(r.get('needs')):
            ref = str(ref)
            pfx = id_type(ref)
            if ref in local_src or ref in research_ids:
                continue
            if pfx in ('CLM', 'NEED', 'CON', 'KPI'):
                continue  # reported as T002
            E('S004', i, 'Source "%s" does not exist.' % ref, 'Define it in requirements.yaml or the research registers.')
        for ac in r.get('acceptance') or []:
            if isinstance(ac, dict):
                need_in(ac.get('id'), ac.get('tests'), set(tests), 'test case')
    for s in dl(data, 'stories'):
        i = s.get('id')
        need_in(i, s.get('epic'), by_id(dl(data, 'epics')), 'epic')
        need_role(i, s.get('role'), 'role')
        need_in(i, s.get('requirements'), req_map, 'requirement')
        need_in(i, s.get('output'), outputs, 'output')
    for o in dl(data, 'outputs'):
        need_role(o.get('id'), o.get('audience'), 'audience')
    for p in dl(data, 'process'):
        i = p.get('id')
        need_role(i, p.get('lane'), 'lane')
        need_role(i, p.get('systems'), 'system')
        need_role(i, p.get('escalate_to'), 'escalate_to')
        need_in(i, p.get('data'), req_ids_by_prefix(data, 'DR'), 'data reference')
        need_in(i, p.get('decision'), decisions, 'decision table')
        need_in(i, [link_target(n)[0] for n in as_list(p.get('next'))], procs, 'next step')
        need_in(i, p.get('requirements'), req_map, 'requirement')
        need_in(i, p.get('story'), stories, 'story')
    for t in dl(data, 'tests'):
        need_in(t.get('id'), t.get('ac'), ac_map, 'acceptance criterion')
    for rc in dl(data, 'raci'):
        i = 'RACI:%s' % rc.get('activity')
        need_in(i, rc.get('activity'), procs, 'activity')
        for k in 'RACI':
            need_role(i, rc.get(k), 'RACI %s' % k)
    for pm in dl(data, 'permissions'):
        i = '%s/%s' % (pm.get('role'), pm.get('object'))
        need_role(i, pm.get('role'), 'role')
        if not empty(pm.get('object')) and str(pm['object']) not in ids:
            E('S004', i, 'Permission object "%s" does not exist.' % pm['object'], 'Point to a DR, OUT or other defined ID.')
    for d in dl(data, 'decisions'):
        if 'review' in d:
            for issue in review_issues(d, req_map, roles):
                E('A008', d.get('id'), issue, 'Correct the decision review, then regenerate the functional design.')
        for rule in d.get('rules') or []:
            src = str(rule.get('source', '')) if isinstance(rule, dict) else ''
            if src and src not in research_ids and src not in ids and id_type(src) not in ('CLM', 'NEED', 'CON', 'KPI'):
                E('S004', d.get('id'), 'Rule source "%s" does not exist.' % src, 'Cite a research item or a local ID.')
    for sec in ('risks', 'assumptions', 'open_questions'):
        for it in dl(data, sec):
            need_role(it.get('id'), it.get('owner'), 'owner')
    for k in dl(data, 'kpis'):
        need_in(k.get('id'), k.get('needs'), set(ids) | research_ids, 'need')
    for e in dl(data, 'epics'):
        need_in(e.get('id'), e.get('needs'), set(ids) | research_ids, 'need')
    for sg in dl(data, 'signoff'):
        need_role('signoff', sg.get('role'), 'signoff role')
    if not empty(pack.get('owner_role')):
        need_role('pack', pack.get('owner_role'), 'pack.owner_role')

    # ---- S005 required headings
    for fname, heads in REQUIRED_HEADINGS.items():
        path = root / REQS / fname
        if not path.is_file():
            E('S005', fname, '%s is missing.' % fname, 'Create it from the spec-pod template (user-matrix.md is created by `podkit generate`).', file='%s/%s' % (REQS, fname))
            continue
        found = [re.sub(r'^[\d.\s]+', '', m).strip().lower() for m in re.findall(r'^#{1,3}\s+(.+?)\s*$', mask(read(path)), re.M)]
        for h in heads:
            if h.lower() not in found:
                E('S005', fname, 'Required heading "%s" is missing.' % h, 'Add `## %s` from the template.' % h, file='%s/%s' % (REQS, fname))

    # ---- S006 generated blocks equal fresh generate output
    rendered = render_all(root, data)
    for fname, blocks in sorted(rendered.items()):
        path = root / REQS / fname
        creatable = fname in ('traceability.md', 'user-matrix.md')
        if not path.is_file():
            if creatable:
                E('S006', fname, '%s does not exist.' % fname, 'Run `podkit generate`.', file='%s/%s' % (REQS, fname))
            continue
        text = read(path)
        for name, content in blocks.items():
            cur = get_block(text, name)
            if cur is None:
                continue
            if cur.strip() != content.strip():
                E('S006', '%s:%s' % (fname, name), 'GENERATED block "%s" is out of date.' % name,
                  'Run `podkit generate`. Never edit inside the markers; change requirements.yaml instead.', file='%s/%s' % (REQS, fname))

    # ---- S009 blocking questions
    for q in dl(data, 'open_questions'):
        first = lambda v, d='': (re.findall(r'[a-z0-9]+', str(v if v is not None else d).lower()) or [d])[0]
        if truthy(first(q.get('blocking'))) and first(q.get('status'), 'open') not in ('closed', 'answered', 'resolved', 'withdrawn'):
            E('S009', q.get('id'), 'Blocking question is still open: %s' % short(q.get('question') or '', 120), 'Get the answer from the owner, record it, and set status: answered. If it no longer blocks, set blocking: false with the reason.', sev_strict)

    # ---- S007 placeholders
    docs = [p for p in sorted((root / REQS).glob('*.md')) if p.name not in ('README.md', 'CHANGELOG.md', 'open-questions.md')]
    docs += sorted((root / REQS / 'stories').glob('st-*.md')) if (root / REQS / 'stories').is_dir() else []
    for p in docs:
        for n, what in placeholder_hits(read(p)):
            E('S007', rel(p, root), 'Placeholder %s at line %d.' % (what, n), 'Replace it with the real content, or move the gap to an open question (OQ-###).', sev_strict, rel(p, root))
    for r in reqs:
        texts = [r.get('statement', '')] + [x for ac in r.get('acceptance') or [] if isinstance(ac, dict) for x in as_list(ac.get('given')) + [ac.get('when'), ac.get('then')]]
        if any(has_sentinel_text(t) or re.search(r'<[A-Za-z][^<>]{1,60}>', str(t)) for t in texts):
            E('S007', r.get('id'), 'Placeholder text in the requirement or its acceptance criteria.', 'Write the real value or open an OQ-###.', sev_strict)

    # ---- Q rules
    for r in active:
        i, st = r.get('id'), str(r.get('statement', ''))
        acs = [a for a in r.get('acceptance') or [] if isinstance(a, dict)]
        if REQ_TYPE_PREFIX.get(r.get('type')) in ('FR', 'AG', 'HC', 'DR', 'IR', 'NFR', 'SEC', 'CMP') and not acs:
            E('Q001', i, 'No acceptance criterion.', 'Add at least one acceptance criterion (AC-%s-01) that a test can pass or fail.' % i)
        n_shall = len(re.findall(r'\bshall\b', st, re.I))
        if n_shall != 1:
            E('Q002', i, 'Statement has %d "shall"; it needs exactly one.' % n_shall, 'Split into one requirement per behaviour, each with a single "shall".')
        if re.search(r'and/or', st, re.I):
            E('Q002', i, 'Statement uses "and/or".', 'Choose "and" or "or", or split the requirement.')
        actor = roles.get(str(r.get('actor')))
        ears = r.get('ears')
        if ears:
            starts = {'event': r'^when\b', 'state': r'^while\b', 'unwanted': r'^if\b.*\bthen\b', 'optional': r'^where\b'}
            low = st.strip()
            if ears in starts and not re.search(starts[ears], low, re.I | re.S):
                E('Q003', i, 'Statement does not follow the EARS "%s" pattern.' % ears, 'Start with the EARS keyword (When / While / If..then / Where) or change `ears`.', 'warning')
            if ears == 'ubiquitous' and re.match(r'(when|while|if|where)\b', low, re.I):
                E('Q003', i, 'Statement uses a conditional keyword but ears is "ubiquitous".', 'Set ears to the matching pattern.', 'warning')
        if actor and str(actor.get('name', '')).lower() not in st.lower():
            E('Q003', i, 'Actor %s (%s) is not named in the statement.' % (r.get('actor'), actor.get('name')), 'Name the actor in the statement, for example "the %s shall ...".' % actor.get('name'), 'warning')
        plain = st  # role names and the month of May are not weak wording
        for name in sorted((str(x.get('name')) for x in roles.values() if x.get('name')), key=len, reverse=True):
            plain = re.sub(re.escape(name), ' ', plain, flags=re.I)
        plain = re.sub(r'(?<=[a-z0-9,] )May\b', ' ', plain)
        plain = re.sub(r'\bat most(?=\s+\S*\d)', ' ', plain, flags=re.I)  # "at most RM6,000" is a limit, not a vague word
        for w, rx in VAGUE_ERROR_RE:
            if w != 'and/or' and rx.search(plain):
                E('Q004', i, 'Vague word "%s" in the statement.' % w, 'Replace "%s" with a number, threshold, named rule, eval set or explicit behaviour.' % w)
        for w, rx in VAGUE_WARN_RE:
            if rx.search(plain):
                E('Q004', i, 'Weak word "%s" in the statement.' % w, 'Say exactly what the actor does; replace "%s" with a measurable verb or number.' % w, 'warning')
        for w, rx in MODAL_RE:
            if rx.search(plain):
                E('Q004', i, 'Weak modal "%s" in the statement.' % w, 'Use "shall" for the one obligation; move options and predictions to rationale or open questions.')
        for ac in acs:
            ac_text = ' '.join(str(x) for x in as_list(ac.get('given')) + [ac.get('when'), ac.get('then')] if x)
            for w, rx in VAGUE_ERROR_RE:
                if rx.search(ac_text):
                    E('Q004', ac.get('id') or i, 'Vague word "%s" in the acceptance criterion.' % w, 'Replace "%s" with a number, threshold or observable result.' % w)
            for w, rx in VAGUE_WARN_RE:
                if rx.search(ac_text):
                    E('Q004', ac.get('id') or i, 'Weak word "%s" in the acceptance criterion.' % w, 'Replace "%s" with something a test can observe.' % w, 'warning')
            kind = ac.get('kind')
            if kind == 'gherkin':
                given, when, then = as_list(ac.get('given')), as_list(ac.get('when')), as_list(ac.get('then'))
                if len(given) < 1 or len(when) != 1 or len(then) != 1:
                    E('Q005', ac.get('id'), 'Gherkin AC needs >=1 given, exactly one when and exactly one then (found %d/%d/%d).' % (len(given), len(when), len(then)),
                      'Split multi-step scenarios into separate criteria.')
            elif kind in ('metric', 'eval'):
                m = ac.get(kind) if isinstance(ac.get(kind), dict) else ac
                need = ['metric', 'operator', 'target', 'unit', 'method'] if kind == 'metric' else ['eval_set', 'pass_rate', 'min_cases', 'judge']
                miss = [k for k in need if empty(m.get(k))]
                if miss:
                    E('Q006', ac.get('id'), '%s AC is missing %s.' % (kind, ', '.join(miss)), 'Fill %s (under `%s:` or on the criterion).' % (', '.join(miss), kind))
        if len(acs) > 6 or words(st) > 40:
            E('Q007', i, 'Requirement is too big (%d acceptance criteria, %d words).' % (len(acs), words(st)), 'Split it; aim for 6 criteria or fewer and 40 words or fewer.', 'warning')
        if (actor and str(actor.get('name', '')).strip().lower() in GENERIC_ACTORS) or re.match(r'^(the\s+)?(system|users?)\s+(shall|must)\b', st.strip(), re.I):
            E('Q008', i, 'The actor is generic ("system" or "user").', 'Name the real ROLE (a person role, a named agent or a named system).')
    for p in dl(data, 'process'):
        lane = roles.get(str(p.get('lane')))
        if lane and str(lane.get('name', '')).strip().lower() in GENERIC_ACTORS:
            E('Q008', p.get('id'), 'Lane "%s" is generic.' % lane.get('name'), 'Use a specific role as the lane.')
    if reqs:
        for r in active:
            if empty(r.get('priority')) or r['priority'] not in ENUM['priority']:
                E('Q009', r.get('id'), 'No MoSCoW priority.', 'Set priority: must, should, could or wont.')
    if not any(r.get('priority') == 'must' for r in active):
        E('Q009', '', 'No requirement has priority "must".', 'Mark the requirements without which the Pod has no value as must.')

    # ---- T rules
    for r in active:
        i = r.get('id')
        srcs = [str(s) for s in as_list(r.get('sources'))]
        if not srcs:
            E('T001', i, 'No source.', 'Cite at least one CLM, NEED, CON or KPI from the research, or an ASM or DEC id.')
        for s in srcs + [str(n) for n in as_list(r.get('needs'))]:
            if id_type(s) in ('CLM', 'NEED', 'CON', 'KPI') and s not in ids:
                if not have_research:
                    continue
                if s not in rstatus:
                    E('T002', i, 'Cited research item %s does not exist.' % s, 'Cite an ID that exists in the research registers.')
                elif rstatus[s][0] in ('contradicted', 'superseded'):
                    E('T002', i, 'Cited research item %s is %s.' % (s, rstatus[s][0]), 'Re-ground the requirement in a current item or withdraw it.')
    if not have_research and any(id_type(str(s)) in ('CLM', 'NEED', 'CON', 'KPI') and str(s) not in ids for r in active for s in as_list(r.get('sources')) + as_list(r.get('needs'))):
        E('T002', '', 'Research items are cited but no research registers or index were found, so they were not verified.', 'Restore 0-research or run `podkit index`.', 'warning')
    musts = [r for r in active if r.get('priority') == 'must']
    asm_only = [r for r in musts if as_list(r.get('sources')) and all(id_type(str(s)) == 'ASM' for s in as_list(r.get('sources')))]
    if musts and len(asm_only) / len(musts) > 0.2:
        E('T003', '', '%d of %d must requirements rest only on assumptions.' % (len(asm_only), len(musts)), 'Validate the assumptions or lower the priority.', 'warning')
    # T004
    for ac_id, (r, ac) in sorted(ac_map.items()):
        tcs = links.get(ac_id, set())
        if not tcs:
            E('T004', ac_id, 'Acceptance criterion has no test case.', 'Add a TC-### that references it (a positive and a negative one).', sev_strict)
            continue
        pol = {tests[t].get('polarity') for t in tcs if t in tests}
        for need_pol in ('positive', 'negative'):
            if need_pol not in pol:
                E('T004', ac_id, 'Acceptance criterion has no %s test case.' % need_pol, 'Add a %s TC for this criterion.' % need_pol, sev_strict)
    for t in dl(data, 'tests'):
        acs_ref = [str(a) for a in as_list(t.get('ac'))]
        if not acs_ref or any(a not in ac_map for a in acs_ref):
            E('T004', t.get('id'), 'Test case links no existing acceptance criterion (orphan).', 'Set `ac:` to existing AC ids or remove the test case.', sev_strict)
    # T005
    traced = set()
    for r in active:
        traced |= {str(x) for x in as_list(r.get('needs')) + as_list(r.get('sources'))}
    for o in ((data.get('scope') or {}).get('out') or []) if isinstance(data.get('scope'), dict) else []:
        if isinstance(o, dict):
            traced |= {str(x) for x in as_list(o.get('needs'))}
    need_ids = {n['id'] for n in dl(data, 'needs')} | {b['id'] for b in Research(root).of('NEED')}
    for n in sorted(need_ids, key=natkey):
        if n not in traced:
            E('T005', n, 'Need is not traced by any requirement.', 'Add it to a requirement\'s `needs`, or record it as out of scope (OOS with `needs: [%s]`).' % n)
    kinds = [k.get('kind') for k in dl(data, 'kpis')]
    if kinds.count('primary') != 1:
        E('T005', '', 'There must be exactly one primary KPI (found %d).' % kinds.count('primary'), 'Mark one KPI kind: primary.')
    if 'guardrail' not in kinds:
        E('T005', '', 'No guardrail KPI.', 'Add a KPI of kind guardrail (what must not get worse).')
    # T006
    used = set()
    for r in dl(data, 'requirements'):
        used |= {str(r.get(k)) for k in ('actor', 'system', 'escalate_to', 'approver') if r.get(k)}
    for p in dl(data, 'process'):
        used |= {str(p.get('lane'))} | {str(x) for x in as_list(p.get('systems')) + as_list(p.get('escalate_to'))}
        if not p.get('asis') and not as_list(p.get('requirements')):
            E('T006', p.get('id'), 'To-be step maps to no requirement.', 'Link it to the requirement(s) it realises (`requirements:`), or mark it asis: true.')
        if str(p.get('lane')) not in role_ids:
            E('T006', p.get('id'), 'Lane "%s" is not a ROLE.' % p.get('lane'), 'Use a ROLE id as the lane.')
    for s in dl(data, 'stories'):
        used |= {str(s.get('role'))}
    for o in dl(data, 'outputs'):
        used |= {str(x) for x in as_list(o.get('audience'))}
    for rc in dl(data, 'raci'):
        for k in 'RACI':
            used |= {str(x) for x in as_list(rc.get(k))}
    for pm in dl(data, 'permissions'):
        used.add(str(pm.get('role')))
    for sec in ('risks', 'assumptions', 'open_questions'):
        used |= {str(it.get('owner')) for it in dl(data, sec)}
    used.add(str(pack.get('owner_role')))
    for pod in as_list(pack.get('pods')):
        if isinstance(pod, dict):
            used |= {str(x) for k in ('agent_role', 'owner_role', 'audience_roles') for x in as_list(pod.get(k))}
    for rid in sorted(role_ids, key=natkey):
        if rid not in used:
            E('T006', rid, 'Role is not used anywhere.', 'Use it as an actor, lane, owner or approver, or remove it.', 'warning')
    # T007 / T010
    for r in active:
        if r.get('priority') != 'must':
            continue
        i = r.get('id')
        srcs = [str(s) for s in as_list(r.get('sources'))]
        has_dec = any(id_type(s) == 'DEC' for s in srcs)
        cited = [COMMIT.index(rstatus[s][1]) for s in srcs if s in rstatus and rstatus[s][1] in COMMIT]
        own = COMMIT.index(r['commitment']) if r.get('commitment') in COMMIT else None
        weak = COMMIT.index('need')
        if not has_dec and ((own is not None and own < weak) or (cited and max(cited) < weak)):
            E('T007', i, 'Priority must rests on commitment "%s".' % (COMMIT[own] if own is not None and own < weak else COMMIT[max(cited)]),
              'Never strengthen the client\'s commitment silently. Get a need/requirement statement, or record a decision (DEC-###) and cite it, or lower the priority.')
        if r.get('tag') in WEAK_TAGS or empty(r.get('tag')):
            E('T010', i, 'Must requirement is tagged %s.' % (r.get('tag') or '(nothing)'), 'Back it with OWN/DOC/SME/OBS evidence or lower the priority before baselining.', sev_strict)
    for a in dl(data, 'assumptions'):
        if empty(a.get('owner')) or empty(a.get('validation')):
            E('T008', a.get('id'), 'Assumption needs an owner and a validation step.', 'Add `owner` and `validation` (how and by when it will be checked).')
    for k in dl(data, 'risks'):
        mit = str(k.get('mitigation', '')).strip()
        if empty(k.get('owner')) or empty(k.get('trigger')) or not mit or re.fullmatch(r'monitor(ing)?\.?', mit, re.I):
            E('T009', k.get('id'), 'Risk needs an owner, a trigger and a real mitigation ("monitor" alone is not one).', 'State who acts, what event triggers action, and what they do.')

    # ---- A rules
    ag_irrev = set()
    for r in active:
        if r.get('type') != 'agent':
            continue
        i = r.get('id')
        for k in ('autonomy', 'escalate_to'):
            if empty(r.get(k)):
                E('A001', i, 'Agent requirement does not declare %s.' % k, 'Add `%s`.' % k)
        if empty(r.get('tools')) and empty(r.get('data')):
            E('A001', i, 'Agent requirement declares neither tools nor data.', 'List the IR-### tools and DR-### data it may use.')
        lvl = hl_n(r.get('autonomy'))
        risky = truthy(r.get('irreversible')) or truthy(r.get('consequential'))
        if truthy(r.get('irreversible')):
            ag_irrev.add(i)
        if lvl is not None and lvl > 2:
            E('A001', i, 'Autonomy %s is above HL2%s.' % (r.get('autonomy'), ' on an irreversible or consequential action' if risky else ''),
              'New Pods launch at HL0-HL2; irreversible, financial, legal, clinical and personnel actions stay at HL2 or below. Lower the autonomy.')
        if not any(isinstance(a, dict) and a.get('kind') in ('eval', 'gherkin') and any(tests.get(t, {}).get('polarity') == 'negative' for t in links.get(a.get('id'), ())) for a in r.get('acceptance') or []):
            E('A003', i, 'Agent has no eval or gherkin acceptance criterion with a negative test case.', 'Add an AC (kind eval or gherkin) and a negative TC that shows the agent refusing or escalating.')
        if r.get('hl_status') != 'proposed':
            E('A007', i, 'hl_status is "%s"; spec-pod may only propose.' % r.get('hl_status'), 'Set hl_status: proposed. The level is decided at make-pod gate G3.')
    for p in dl(data, 'process'):
        lvl = hl_n(p.get('hl'))
        if lvl is not None and lvl > 2:
            E('A001', p.get('id'), 'Step HL %s is above HL2.' % p.get('hl'), 'New Pods launch at HL0-HL2. Lower it.')
        if not p.get('asis') and p.get('hl_status') != 'proposed':
            E('A007', p.get('id'), 'hl_status is "%s"; spec-pod may only propose.' % p.get('hl_status'), 'Set hl_status: proposed.')
    # A002: write paths need a preceding checkpoint and a read-back
    nxt = {i: [link_target(n)[0] for n in as_list(p.get('next'))] for i, p in procs.items()}
    prev = defaultdict(set)
    for a, outs in nxt.items():
        for b in outs:
            prev[b].add(a)

    def reach(start, graph):
        seen, stack = set(), list(graph.get(start, ()))
        while stack:
            n = stack.pop()
            if n not in seen:
                seen.add(n)
                stack.extend(graph.get(n, ()))
        return seen
    live = {i for i, p in procs.items() if not p.get('asis')}
    hcs = human_checkpoints(data)
    hc_steps = {i for i in live if any(str(h) in hcs for h in as_list(procs[i].get('requirements')))}
    has_pred = {b for a, outs in nxt.items() if a in live for b in outs if b in live}
    starts = [i for i in sorted(live) if i not in hc_steps and (procs[i].get('bpmn_type') == 'start_event' or i not in has_pred)]
    seen_live = set(starts)
    for i in starts:
        seen_live |= reach(i, nxt) & live
    for i in sorted(live - seen_live, key=natkey):  # a loop or an island has no start step; assume it can be entered anywhere
        if i not in seen_live and i not in hc_steps:
            starts.append(i)
            seen_live |= {i} | (reach(i, nxt) & live)
    bypass, stack = set(starts), list(starts)
    while stack:  # everything reachable from a start without crossing a checkpoint
        n = stack.pop()
        for m in nxt.get(n, ()):
            if m in live and m not in hc_steps and m not in bypass:
                bypass.add(m)
                stack.append(m)
    writers = {r['id'] for r in active if (r.get('type') == 'integration' and str(r.get('direction') or '').strip().lower() != 'read') or r['id'] in ag_irrev}
    for wid in sorted(writers, key=natkey):
        steps = [p['id'] for p in procs.values() if wid in as_list(p.get('requirements'))]
        if not steps:
            E('A002', wid, 'Write-capable item is not placed in the process, so its checkpoint and read-back cannot be checked.', 'Add it to the `requirements` of the step that performs the write.')
            continue
        for sid in steps:
            if sid not in live:
                E('A002', wid, 'The write step %s is marked asis: true, so the new process has no checked write step.' % sid, 'Put the write in a to-be step behind a human checkpoint, or remove it from the design.')
                continue
            if sid in hc_steps or sid in bypass:
                E('A002', wid, 'The write step %s can be reached without passing a human checkpoint (HC).' % sid,
                  'Every path from a start step to the write must pass a step that carries an HC requirement. Re-route the branch through the checkpoint.')
            desc = reach(sid, nxt) | {sid}
            rb = re.compile(r'read[- ]?back', re.I)
            texts = [str(procs[d].get('name', '')) + ' ' + str(procs[d].get('evidence', '')) for d in desc if d in procs]
            texts += [str(req_map[h].get('statement', '')) for d in desc if d in procs for h in as_list(procs[d].get('requirements')) if h in req_map]
            texts += [' '.join(str(x) for x in as_list(a.get('given')) + [a.get('when'), a.get('then')]) for rr in (req_map.get(wid, {}),) for a in rr.get('acceptance') or [] if isinstance(a, dict)]
            if not any(rb.search(t) for t in texts):
                E('A002', wid, 'No read-back step or acceptance criterion follows the write step %s.' % sid, 'Add a read-back step after the write, or an AC that reads the record back.')
    for r in active:  # a consequential result needs a person before it or after it
        if r.get('type') == 'agent' and truthy(r.get('consequential')) and r.get('id') not in writers:
            for sid in [p['id'] for p in procs.values() if r['id'] in as_list(p.get('requirements')) and p['id'] in live]:
                if sid in bypass and not (reach(sid, nxt) & hc_steps):
                    E('A002', r['id'], 'Step %s produces a consequential result, but no human checkpoint comes before or after it.' % sid, 'Add a checkpoint with a human approver on this path.')
    for r in active:
        if r.get('type') == 'checkpoint':
            i = r.get('id')
            ap = roles.get(str(r.get('approver')))
            if not ap or ap.get('kind') != 'human':
                E('A004', i, 'Checkpoint approver "%s" is not a human ROLE.' % r.get('approver'), 'Set approver to a human role.')
            for k in ('on_reject', 'on_timeout'):
                said = str(r.get(k) or '')
                if (AUTO_YES_RE.search(said) and not re.search(r'\b(?:never|not|no reply is)\b', said, re.I)) or (GOES_ON_RE.search(said) and not HOLDS_RE.search(said)):
                    E('A004', i, '%s says "%s": the action goes on without a yes.' % (k, short(said, 80)), 'No reply and a rejection are never approval. Say what holds, who is told and who decides next.')
            miss = [k for k in ('sla', 'shows', 'on_reject', 'on_timeout', 'receipt') if empty(r.get(k))]
            if miss:
                E('A004', i, 'Checkpoint is missing %s.' % ', '.join(miss), 'Fill %s.' % ', '.join(miss))
        if r.get('type') == 'data':
            miss = [k for k in ('pii_class', 'retention', 'residency') if blank(r.get(k))]
            if miss:
                E('A005', r.get('id'), 'Data requirement is missing %s.' % ', '.join(miss), 'Fill %s (pii_class: none|internal|confidential|restricted).' % ', '.join(miss))
    seen_raci = defaultdict(int)
    for rc in dl(data, 'raci'):
        seen_raci[str(rc.get('activity'))] += 1
    for act, n in sorted(seen_raci.items(), key=lambda kv: natkey(kv[0])):
        if n > 1:
            E('A006', 'RACI:%s' % act, 'Activity %s has %d RACI rows.' % (act, n), 'Keep one RACI row per activity.')
    for pid, p in sorted(procs.items(), key=lambda kv: natkey(kv[0])):
        if not p.get('asis') and pid not in seen_raci:
            E('A006', pid, 'To-be step has no RACI row.', 'Add `{activity: %s, R: [...], A: <one human ROLE>, C: [], I: []}` to raci.' % pid)
    for rc in dl(data, 'raci'):
        i = 'RACI:%s' % rc.get('activity')
        a = as_list(rc.get('A'))
        if len(a) != 1:
            E('A006', i, 'Activity has %d accountable roles; it needs exactly one.' % len(a), 'Set A to a single human ROLE.')
        elif str(a[0]) in roles and roles[str(a[0])].get('kind') != 'human':
            E('A006', i, 'Accountable role %s is %s; accountability stays with a human.' % (a[0], roles[str(a[0])].get('kind')), 'Move A to a human ROLE; the agent can be R.')

    has_pod_types = bool(pack.get('pod_type') or pack.get('pods') or pack.get('main_outcome') or pack.get('companions')
                         or any(isinstance(o, dict) and o.get('outcome_type') for o in dl(data, 'outputs')))

    # ---- A009 access ladder and restricted data
    human_roles = [r for r in roles.values() if r.get('kind') == 'human']
    perms = dl(data, 'permissions')
    matrix = pack.get('access_matrix')
    matrix_ok = False
    if not empty(matrix):
        am = matrix if isinstance(matrix, dict) else {}
        ap = roles.get(str(am.get('approved_by')))
        src = str(am.get('source') or '').strip()
        known = bool(re.fullmatch(r'SRC-[A-Z]+-\d+', src)) and (src in rstatus or not any(k.startswith('SRC-') for k in rstatus))
        matrix_ok = str(am.get('status') or '').strip().lower() == 'approved' and known and bool(ap) and ap.get('kind') == 'human'
        if not matrix_ok:
            E('A009', 'pack', 'pack.access_matrix is not an approved client matrix; the default limits still apply.',
              'Set status: approved, source (the SRC-… ID of the registered policy) and approved_by (a human ROLE), or remove access_matrix.')
    if human_roles and not perms:
        E('A009', '', 'No role-permission rows: the proposed eight-level access ladder is shown in the user matrix.',
          'Add the client permission rows, or assign each human role an access_level 1-8 and confirm the ladder with the owner.', 'info')
    for r in roles.values():
        if r.get('access_level') not in (None, '') and access_level(r) is None:
            E('A009', r.get('id'), 'access_level "%s" must be an integer from 1 to 8.' % r.get('access_level'), 'Set access_level to a level from 1 to 8.')
    # Restricted data: no access by default, whatever the level. One role gets read access for a stated job need.
    # Projects that use neither Pod types nor access levels predate this rule: a missing reason is information for them.
    ladder_used = has_pod_types or any(r.get('access_level') not in (None, '') for r in roles.values())
    for pm in perms if not matrix_ok else []:
        obj = req_map.get(str(pm.get('object')))
        role = roles.get(str(pm.get('role')))
        if not obj or obj.get('type') != 'data' or str(obj.get('pii_class') or '').strip().lower() in ('none', 'internal', 'confidential') or not role or role.get('kind') != 'human':
            continue
        note = ' '.join(re.findall(r'\((.*?)\)', str(pm.get('rights') or '')))
        hidden = bool(re.search(r'\b(?:create|update|delete|write|edit|change|approve|execute|when asked|if needed)\b', note, re.I) or re.search(r'\b[CRUDAX]{2,}\b', note))
        rights = re.sub(r'\(.*?\)', '', str(pm.get('rights') or '')).strip().upper()  # a note such as R (logged) is allowed
        if rights in NO_ACCESS and not hidden:
            continue
        pid = 'PERM:%s:%s' % (pm.get('role'), pm.get('object'))
        given = [k for k in DUTY_FIELDS if not blank(pm.get(k))]
        if not given and not ladder_used:
            E('A009', pid, 'Human role %s holds "%s" on restricted data %s with no recorded job need.' % (pm.get('role'), rights, pm.get('object')),
              'Add duty_reason, approved_by and expires, or set rights to "-".', 'warning')
            continue
        problems = []
        if hidden:
            problems.append('hides more rights in a note: "%s"' % pm.get('rights'))
        elif set(re.sub(r'[\s,/]', '', rights)) != {'R'}:
            problems.append('holds "%s"; a job need gives read-only access (R)' % rights)
        if blank(pm.get('duty_reason')) or not _has_words(str(pm.get('duty_reason'))) or placeholder_hits(str(pm.get('duty_reason'))):
            problems.append('has no duty_reason')
        elif not states_a_task(pm.get('duty_reason')):
            problems.append('gives a rank or no real task as its duty_reason ("%s")' % short(pm.get('duty_reason'), 60))
        ok_by = roles.get(str(pm.get('approved_by')))
        if not ok_by or ok_by.get('kind') != 'human':
            problems.append('has no approved_by with a human role')
        elif str(pm.get('approved_by')) == str(pm.get('role')):
            problems.append('approves its own access')
        elif any(str(o.get('role')) == str(pm.get('approved_by')) and str(o.get('approved_by')) == str(pm.get('role')) for o in perms):
            problems.append('and its approver approve each other')
        ends = parse_date(pm.get('expires'))
        if ends is None:
            problems.append('has no expires date (YYYY-MM-DD)')
        elif ends < dt.date.fromisoformat(today()):
            problems.append('expired on %s' % ends.isoformat())
        elif (ends - dt.date.fromisoformat(today())).days > 366:
            problems.append('runs for more than 12 months (until %s)' % ends.isoformat())
        if problems:
            E('A009', pid, 'Restricted data %s is closed by default; %s %s.' % (pm.get('object'), pm.get('role'), '; '.join(problems)),
              'Set rights to "-", or give R with duty_reason, approved_by (another human role) and expires. For more than R, record the approved client matrix in pack.access_matrix.')

    # ---- PT rules: Pod type framework (active when the pack declares Pod types)
    if has_pod_types:
        otype = {oid: text_value(o.get('outcome_type')) for oid, o in outputs.items()}
        ptype = text_value(pack.get('pod_type'))
        if ptype not in POD_TYPE_CORE:
            E('PT001', 'pack', 'pack.pod_type "%s" is not one of the four core types: %s.' % (ptype or '', ', '.join(POD_TYPE_CORE)),
              UAT_REMOVED if ptype == 'uat' else 'Set pack.pod_type to knowledge, decision, workflow or setup.')
        comp = pack.get('companions')
        if not isinstance(comp, list) or [str(x) for x in comp] != ['setup']:
            E('PT001', 'pack', 'pack.companions must be [setup]: one Setup Pod per Pack; found %s.' % (comp,),
              UAT_REMOVED if isinstance(comp, list) and 'uat' in [str(x) for x in comp] else 'Set companions: [setup].')
        mo = str(pack.get('main_outcome') or '')
        if not mo or mo not in outputs:
            E('PT001', 'pack', 'pack.main_outcome "%s" is not a defined OUT id.' % mo, 'Set pack.main_outcome to the lead output OUT-##.')
        elif ptype in POD_TYPE_CORE and otype[mo] != ptype:
            E('PT001', mo, 'pack.main_outcome %s has outcome_type "%s" but pack.pod_type is "%s".' % (mo, otype[mo], ptype),
              'Make the lead outcome and pack.pod_type agree.')
        for o in sorted(outputs.values(), key=lambda x: natkey(str(x.get('id') or ''))):
            ot = text_value(o.get('outcome_type'))
            if ot not in POD_TYPE_MAX_HL:
                E('PT002', o.get('id') or '', 'Output %s outcome_type "%s" is not a current Pod outcome type (%s).' % (o.get('id'), ot or '', ', '.join(sorted(POD_TYPE_MAX_HL))),
                  UAT_REMOVED if ot == 'uat' else 'Set outcome_type to one of the current types: %s.' % ', '.join(sorted(POD_TYPE_MAX_HL)))
        raw_pods = pack.get('pods')
        pod_list = []
        if raw_pods not in (None, []):
            if not isinstance(raw_pods, list):
                E('PT003', 'pack.pods', 'pack.pods must be a list of typed Pods.', 'Write each Pod as a mapping with slug, name, pod_type, main_outcome, outcomes, hl_cap and agent_role.')
            else:
                covered, slugs, names = {}, set(), set()
                for p in raw_pods:
                    if not isinstance(p, dict):
                        E('PT003', 'pack.pods', 'A pack.pods entry is not a mapping.', 'Write each Pod as a mapping.')
                        continue
                    slug = str(p.get('slug') or '?')
                    bad = [k for k in ('slug', 'name', 'pod_type', 'main_outcome', 'hl_cap', 'agent_role', 'parent') if isinstance(p.get(k), (list, dict))]
                    if bad:
                        E('PT003', slug, 'Pod fields %s must each hold one text value.' % ', '.join(bad), 'Replace the list or mapping with a single text value.')
                        p = dict(p, **{k: str(p.get(k)) for k in bad})
                    pod_list.append(p)
                    if not empty(p.get('slug')) and not SLUG_RE.fullmatch(slug):
                        E('PT003', slug, 'Pod slug "%s" is not lower-kebab.' % slug, 'Use lowercase letters, digits and single hyphens, for example supplier-selection.')
                    if slug in slugs:
                        E('PT003', slug, 'Duplicate pod slug "%s".' % slug, 'Give each Pod a unique lower-kebab slug (used as its artefact folder).')
                    slugs.add(slug)
                    if p.get('name') in names:
                        E('PT003', slug, 'Duplicate pod name "%s".' % p.get('name'), 'Give each Pod a distinct name.')
                    names.add(p.get('name'))
                    miss = [k for k in ('slug', 'name', 'pod_type', 'main_outcome', 'outcomes', 'hl_cap', 'agent_role') if empty(p.get(k))]
                    if miss:
                        E('PT003', slug, 'Pod %s is missing %s.' % (p.get('name') or slug, ', '.join(miss)), 'Fill the type fields: slug, name, pod_type, main_outcome, outcomes, hl_cap, agent_role.')
                    pt = p.get('pod_type')
                    if pt not in POD_TYPE_MAX_HL:
                        E('PT003', slug, 'Pod %s pod_type "%s" is not a current type.' % (p.get('name') or slug, pt or ''), UAT_REMOVED if pt == 'uat' else 'Use one of: %s.' % ', '.join(sorted(POD_TYPE_MAX_HL)))
                    outs = [str(x) for x in as_list(p.get('outcomes'))]
                    if not outs:
                        E('PT003', slug, 'Pod %s lists no outcomes.' % (p.get('name') or slug), 'List the OUT ids this Pod owns.')
                    for oid in outs:
                        if oid not in outputs:
                            E('PT003', slug, 'Pod %s outcome %s is not a defined OUT.' % (p.get('name') or slug, oid), 'Correct the id or define the output.')
                            continue
                        if oid in covered:
                            E('PT003', oid, 'Output %s appears in Pods %s and %s; each output belongs to one typed Pod.' % (oid, covered[oid], slug), 'Assign each output to a single Pod.')
                        covered[oid] = slug
                        opod = outputs[oid].get('pod')
                        if not empty(opod) and p.get('name') and str(opod) != str(p.get('name')):
                            E('PT003', oid, 'Output %s pod "%s" does not match owning Pod name "%s".' % (oid, opod, p.get('name')), 'Set output.pod to the owning Pod name.')
                    if p.get('outcome_types') not in (None, []):
                        derived = sorted({otype[o] for o in outs if otype.get(o)})
                        declared = sorted(str(x) for x in as_list(p.get('outcome_types')))
                        if derived and declared != derived:
                            E('PT003', slug, 'Pod %s outcome_types %s do not match its outputs (%s).' % (p.get('name') or slug, declared, derived), 'Set outcome_types from the outputs it owns.')
                    pmo = str(p.get('main_outcome') or '')
                    if pmo not in outs or pmo not in outputs:
                        E('PT003', slug, 'Pod %s main_outcome "%s" is not one of its outcomes.' % (p.get('name') or slug, pmo), 'Set main_outcome to one of its OUT ids.')
                    elif pt in POD_TYPE_MAX_HL and otype[pmo] != pt:
                        E('PT003', slug, 'Pod %s pod_type "%s" does not match its main outcome %s outcome_type "%s".' % (p.get('name') or slug, pt, pmo, otype[pmo]),
                          'Name the Pod after its main outcome type: they must match.')
                    ara = roles.get(str(p.get('agent_role')))
                    if not ara or ara.get('kind') != 'agent':
                        E('PT003', slug, 'Pod %s agent_role "%s" is not an agent ROLE.' % (p.get('name') or slug, p.get('agent_role') or ''), 'Point agent_role at the agent ROLE that will run this Pod.')
                    if not empty(p.get('owner_role')):
                        rr = roles.get(str(p.get('owner_role')))
                        if not rr or rr.get('kind') != 'human':
                            E('PT003', slug, 'Pod %s owner_role "%s" is not a human ROLE.' % (p.get('name') or slug, p.get('owner_role')), 'Set owner_role to a human ROLE.')
                    for ar in as_list(p.get('audience_roles')):
                        if str(ar) not in roles:
                            E('PT003', slug, 'Pod %s audience role "%s" is not a defined ROLE.' % (p.get('name') or slug, ar), 'Use defined ROLE ids.')
                for oid in outputs:
                    if oid not in covered:
                        E('PT003', oid, 'Output %s is not assigned to any Pod in pack.pods.' % oid, 'Add it to the outcomes of the Pod that owns it.')
                if str(pack.get('main_outcome') or '') in outputs and str(pack.get('main_outcome')) not in covered:
                    E('PT003', 'pack', 'pack.main_outcome %s is not owned by any Pod in pack.pods.' % pack.get('main_outcome'), 'Assign the lead outcome to its lead Pod.')
                for t, n in (('setup', 1),):
                    cnt = sum(1 for p in pod_list if p.get('pod_type') == t)
                    if cnt != n:
                        E('PT003', 'pack', 'Pack has %d %s Pod(s); a Pack needs exactly one %s Pod.' % (cnt, t, t), 'Add one %s Pod to pack.pods.' % t)
                # PT008: a Pod family is one Coordinator with sub-Pods, one level deep
                by_slug = {str(p.get('slug')): p for p in pod_list if not empty(p.get('slug'))}
                coords = [p for p in pod_list if p.get('pod_type') == 'coordinator']
                for p in pod_list:
                    if empty(p.get('parent')):
                        continue
                    slug, up = str(p.get('slug') or '?'), str(p.get('parent'))
                    if p.get('pod_type') in ('setup', 'coordinator'):
                        E('PT008', slug, 'A %s Pod cannot be a sub-Pod.' % p.get('pod_type'), 'Remove parent. Setup and the Coordinator belong to the whole Pack, and a family is one level deep.')
                    elif up not in by_slug:
                        E('PT008', slug, 'Parent "%s" is not a Pod slug in pack.pods.' % up, 'Set parent to the slug of the Coordinator Pod, or remove it.')
                    elif by_slug[up].get('pod_type') != 'coordinator':
                        E('PT008', slug, 'Parent %s is a %s Pod; only a Coordinator can be a parent.' % (up, by_slug[up].get('pod_type') or 'untyped'), 'Point parent at the Coordinator Pod. A sub-Pod cannot have its own sub-Pods.')
                if len(coords) > 1:
                    E('PT008', 'pack', 'Pack has %d Coordinator Pods; it can have one.' % len(coords), 'Keep one Coordinator, or split the work into two Packs.')
                for c in coords:
                    slug, agent = str(c.get('slug') or '?'), str(c.get('agent_role') or '')
                    kids = [p for p in pod_list if str(p.get('parent') or '') == slug and p is not c]
                    if len(kids) < 2:
                        E('PT008', slug, 'Coordinator %s has %d sub-Pod(s); it needs at least two.' % (c.get('name') or slug, len(kids)), 'Set parent: %s on each sub-Pod, or remove the Coordinator.' % slug)
                    other = sorted({otype[o] for o in map(str, as_list(c.get('outcomes'))) if otype.get(o) and otype[o] != 'coordinator'})
                    if other:
                        E('PT008', slug, 'Coordinator %s also owns %s outcomes; it only routes.' % (c.get('name') or slug, ', '.join(other)), 'Move those outcomes to a sub-Pod.')
                    if agent and any(str(p.get('agent_role') or '') == agent for p in pod_list if p is not c):
                        E('PT008', slug, 'Coordinator %s shares agent role %s with another Pod, so it would inherit that access.' % (c.get('name') or slug, agent), 'Give the Coordinator its own agent ROLE.')
                    for pm in perms:
                        held = re.sub(r'\(.*?\)', '', str(pm.get('rights') or '')).strip().upper()
                        if agent and str(pm.get('role')) == agent and held not in NO_ACCESS and set(re.sub(r'[\s,/]', '', held)) != {'R'}:
                            E('PT008', slug, 'Coordinator role %s holds "%s" on %s; it may only read.' % (agent, held, pm.get('object')), 'Set rights to R or "-". Changes and approvals belong to a sub-Pod and a person.')
                    for sid in sorted(live, key=natkey):
                        hit = sorted(writers & {str(x) for x in as_list(procs[sid].get('requirements'))}, key=natkey)
                        if agent and hit and agent in (str(procs[sid].get('lane') or ''), str(procs[sid].get('actor') or '')):
                            E('PT008', slug, 'Step %s lets the Coordinator change another system (%s).' % (sid, ', '.join(hit)), 'Move the step to a Workflow sub-Pod with a human checkpoint.')
                for o in outputs.values():
                    if otype.get(str(o.get('id'))) == 'coordinator' and not coords:
                        E('PT008', o.get('id'), 'Output %s is a coordinator outcome but the Pack has no Coordinator Pod.' % o.get('id'), 'Add a Coordinator Pod with at least two sub-Pods, or change outcome_type.')
                for p in pod_list:
                    slug = str(p.get('slug') or '?')
                    pt = p.get('pod_type')
                    cap = hl_n(p.get('hl_cap'))
                    if pt in POD_TYPE_MAX_HL and p.get('hl_cap'):
                        tmax = hl_n(POD_TYPE_MAX_HL[pt])
                        if cap is None:
                            E('PT004', slug, 'Pod %s hl_cap "%s" is not HL0-HL4.' % (p.get('name') or slug, p.get('hl_cap')), 'Use HL0, HL1 or HL2 within the type ceiling.')
                        elif cap > tmax:
                            E('PT004', slug, 'Pod %s hl_cap %s is above the %s type ceiling %s.' % (p.get('name') or slug, p.get('hl_cap'), pt, POD_TYPE_MAX_HL[pt]), 'Lower hl_cap to the type ceiling or below.')
                for r in active:
                    if r.get('type') != 'agent':
                        continue
                    actor = str(r.get('actor') or '')
                    matches = [p for p in pod_list if str(p.get('agent_role') or '') == actor]
                    if not matches:
                        E('PT004', r.get('id'), 'Agent requirement actor %s is not the agent_role of a typed Pod in pack.pods.' % actor, 'Map the agent to its Pod agent_role.')
                        continue
                    cap = hl_n(matches[0].get('hl_cap'))
                    lvl = hl_n(r.get('autonomy'))
                    if cap is not None and lvl is not None and lvl > cap:
                        E('PT004', r.get('id'), 'Agent autonomy %s exceeds its Pod %s hl_cap %s.' % (r.get('autonomy'), matches[0].get('name') or matches[0].get('slug'), matches[0].get('hl_cap')),
                          'Lower autonomy to the Pod cap or below.')
        else:
            for oid, ot in otype.items():
                if ot == 'coordinator':
                    E('PT008', oid, 'Output %s is a coordinator outcome but pack.pods is empty.' % oid, 'List the Coordinator and its sub-Pods in pack.pods, or change outcome_type.')
            if ptype in POD_TYPE_MAX_HL:
                ceilings = [hl_n(POD_TYPE_MAX_HL[ptype])] + [hl_n(POD_TYPE_MAX_HL[v]) for v in otype.values() if v in POD_TYPE_MAX_HL]
                allowed = max([c for c in ceilings if c is not None] or [0])
                for r in active:
                    if r.get('type') == 'agent':
                        lvl = hl_n(r.get('autonomy'))
                        if lvl is not None and lvl > allowed:
                            E('PT004', r.get('id'), 'Agent autonomy %s is above the type ceiling HL%d for this Pod.' % (r.get('autonomy'), allowed), 'Lower autonomy to the type ceiling or below.')
        art_base = root / REQS / 'pod-type-artefacts'
        art_pods = pod_list or pack_pods(dict(pack, pods=None), outputs)[0]
        for p in art_pods:
            slug = str(p.get('slug') or '?')
            pname = str(p.get('name') or slug)
            types_needed = pod_format_types(p, otype)
            if not types_needed:
                continue
            wants = wants_next_step(p)
            if wants is None:
                E('PT003', slug, 'Pod %s: nobody has answered if it should suggest a next step.' % pname,
                  'Ask the owner: "%s" Then set next_step: yes or next_step: no. Until then it is off.' % NEXT_STEP_QUESTION, 'warning')
            elif wants == 'invalid':
                E('PT003', slug, 'Pod %s: next_step must be yes or no.' % pname, 'Set next_step: yes or next_step: no.')
            if not (SLUG_RE if pod_list else KEY_RE).fullmatch(slug):
                if not pod_list:
                    E('PT003', 'pack', 'pack.key "%s" is not a safe folder name.' % slug, 'Use letters, digits, dots, hyphens or underscores, starting with a letter or digit.')
                continue  # never build a path from an unsafe name
            folder = art_base / slug
            if root.resolve() not in folder.resolve().parents:
                E('PT005', slug, 'The type artefact folder for Pod %s resolves outside the project.' % pname, 'Keep the folder inside the project; do not link it elsewhere.')
                continue
            relf = '%s/pod-type-artefacts/%s' % (REQS, slug)
            if not folder.is_dir():
                need_list = sorted({f[1] if f[0] == 'exact' else f[1] + '*.md' for t in types_needed for f in pod_format(t, p)['files']})
                E('PT005', slug, 'Pod %s (%s) has no type artefact folder %s/.' % (pname, slug, relf),
                  'Run `podkit starter` to create the %s type files, then fill them: %s.' % (', '.join(sorted(types_needed)), ', '.join(need_list)), file=relf)
                continue
            files = [fp for fp in sorted(folder.iterdir()) if fp.is_file() and fp.name.lower() != 'desktop.ini' and fp.suffix.lower() in ('.md', '.txt', '.yaml', '.yml')]
            names = [fp.name.lower() for fp in files]
            docs = [(fp.stem, read(fp)) for fp in files]
            uncovered = set()
            for t in sorted(types_needed):
                fmt = pod_format(t, p)
                miss_files = []
                for kind, name, _, _ in fmt['files']:
                    if kind == 'exact':
                        if name.lower() not in names:
                            miss_files.append(name)
                    elif not any(nm.startswith(name.lower()) and nm.endswith('.md') for nm in names):
                        miss_files.append(name + '*.md')
                if miss_files:
                    E('PT005', slug, 'Pod %s (%s) is missing required %s artefact file(s): %s.' % (pname, slug, t, ', '.join(miss_files)),
                      'Run `podkit starter` to add %s under %s/, then fill every section of the %s guide.' % (', '.join(miss_files), relf, t), file=relf)
                miss_topics = [label for label, alts in fmt['topics'] if not covers_topic(docs, alts, format_vocabulary(fmt))]
                if miss_topics:
                    uncovered.add(t)
                    E('PT006', slug, 'Pod %s (%s) %s artefacts do not cover the required format section(s): %s.' % (pname, slug, t, ', '.join(miss_topics)),
                      'Add each section to the %s files under %s/ with real content; empty headings, TODO or TBD, and "no <section>" do not count.' % (t, relf), file=relf)
            for fp in files:
                where = '%s/%s' % (relf, fp.name)
                text = read(fp)
                ftype, sections = next(((t, s) for t, s in ((t, template_for(fp.name.lower(), pod_format(t, p))) for t in sorted(types_needed)) if s), (None, None))
                if ftype == GOLDEN and wants is not True and re.search(r'^##\s.*how every answer ends|reply with a number', text, re.I | re.M):
                    E('PT007', slug, '%s describes a next step, but next_step is not yes for Pod %s.' % (fp.name, pname),
                      'Set next_step: yes if the owner wants it, or remove the ending from the file.', 'warning', where)
                if sections:
                    missing, bare, moved = section_gaps(text, sections)
                    notes = [w + ': ' + ', '.join(v) for w, v in (('missing', missing), ('no content', bare), ('out of order', moved)) if v]
                    if re.search(r'\bTODO\b', re.sub(r'<!--.*?-->', '', text, flags=re.S)):
                        notes.append('TODO left in the file')
                    hints = [h for h, hint in sections if heading_key(hint) and section_text(text, h) == heading_key(hint)]
                    if hints:
                        notes.append('starter hint not replaced: ' + ', '.join(hints))
                    # Written before the templates: no template heading at all, every topic covered, nothing left to fill in.
                    older = len(missing) == len(sections) and len(notes) == 1 and ftype not in uncovered and not placeholder_hits(text)
                    if older:
                        E('PT007', slug, '%s uses an older layout without the template headings; its topics are covered.' % fp.name,
                          'No action needed now. Use these headings when you next change the file: %s.' % ' | '.join(h for h, _ in sections), 'info', where)
                    elif notes:
                        E('PT007', slug, '%s does not follow its template (%s).' % (fp.name, '; '.join(notes)),
                          'Use these level-2 headings in this order, each with content: %s.' % ' | '.join(h for h, _ in sections), 'warning', where)
                left = [(n, w) for n, w in placeholder_hits(text) if not (sections and re.search(r'\bTODO\b', text.splitlines()[n - 1] if n <= len(text.splitlines()) else ''))]
                if left:
                    E('PT007', slug, '%s still has %d placeholder(s), first at line %d: %s.' % (fp.name, len(left), left[0][0], left[0][1]), 'Replace each one with the real content, or move the gap to an open question (OQ-###).', 'warning', where)
                if len(text.splitlines()) > LONG_FILE_LINES:
                    E('PT007', slug, '%s has more than %d lines.' % (fp.name, LONG_FILE_LINES), 'Review it: keep the fixed headings here and move detail to extra files, one topic each.', 'info', where)

    # ---- V rules
    fds = root / REQS / 'fds.md'
    for blk in ('context-l0', 'decomposition-l1', 'swimlane-tobe'):
        if not fds.is_file() or get_block(read(fds), blk) is None:
            E('V001', 'fds.md:%s' % blk, 'fds.md has no GENERATED:%s block.' % blk, 'Add the marker pair `<!-- BEGIN GENERATED:%s -->` / `<!-- END GENERATED:%s -->` where the diagram belongs, then run `podkit generate`.' % (blk, blk), file='%s/fds.md' % REQS)
    prd = root / REQS / 'prd.md'
    if not prd.is_file() or not (re.search(r'^#{1,3}\s+.*overview', read(prd), re.I | re.M) and re.search(r'```mermaid|!\[[^\]]*\]\(', read(prd))):
        E('V001', 'prd.md', 'prd.md has no overview section with a diagram (D1).', 'Add an Overview section that opens with the Pod overview diagram (Mermaid block or image).', file='%s/prd.md' % REQS)
    for p in dl(data, 'process'):
        if p.get('bpmn_type') == 'gateway' and len(as_list(p.get('next'))) < 2:
            E('V002', p.get('id'), 'Gateway has fewer than 2 outgoing branches.', 'List every branch in `next` with a label, e.g. "PS-005: no match".')
    return apply_waivers(F.items, dl(data, 'waivers'), roles, strict, REQF)


# --------------------------------------------------------------------------- pod checks
BANNED_UPLOAD = {'.drawio', '.png', '.svg', '.jpg', '.jpeg', '.html', '.mmd', '.bpmn', '.gif', '.webp', '.vsdx'}
WARN_UPLOAD = {'.pdf'}
ETCLOVG = ['Execution', 'Tool', 'Context', 'Lifecycle', 'Observability', 'Verification', 'Governance']
WRITE_KINDS = {'erp_action', 'integration_action'}
TASK_KINDS = WRITE_KINDS | {'analysis', 'document_intake', 'classification', 'document_template_output', 'human_request'}


def _load_pod_yaml(root, name, add, code):
    """Returns (data, ok). A parse problem is a finding, not a crash."""
    path = root / POD / name
    if not path.is_file():
        return None, False
    try:
        data = parse_yaml(read(path))
    except yaml.YAMLError as exc:
        add(code, 'error', name, '%s/%s' % (POD, name), '%s is not valid YAML: %s' % (name, yaml_reason(exc)), 'Fix the YAML syntax.')
        return None, False
    return data, True


def load_environments(root, add):
    data, ok = _load_pod_yaml(root, 'environments.yaml', add, 'P008')
    EF = '%s/environments.yaml' % POD
    if ok and not (isinstance(data, dict) and isinstance(data.get('environments'), list)):
        add('P008', 'error', '', EF, 'environments.yaml has no `environments:` list, so no target can be verified.', 'Add `environments:` as a list.')
        return {}
    listed = [str(e.get('id')) for e in as_list(data.get('environments') if ok else None) if isinstance(e, dict)]
    twice = {i for i in listed if listed.count(i) > 1}
    for i in sorted(twice):
        add('P008', 'error', i, EF, 'Environment %s is listed more than once, so it is unclear what it is.' % i, 'Keep one entry for each id.')
    return {k: v for k, v in {str(e['id']): e for e in as_list(data.get('environments') if isinstance(data, dict) else None) if isinstance(e, dict) and not empty(e.get('id'))}.items() if k not in twice}


def environment_problem(env_id, envs):
    """Why this environment may not be used, as (message, fix, file), or None when it is verified non-production."""
    TP, ENV = '%s/tools-and-permissions.yaml' % POD, '%s/environments.yaml' % POD
    env = envs.get(str(env_id)) if not empty(env_id) else None
    if env is None:
        return ('environment "%s", which is unknown (not in environments.yaml)' % (env_id if not empty(env_id) else ''),
                'Add the environment to environments.yaml with its kind and verification evidence, or use a verified non-production one.', TP)
    if str(env.get('kind') or '').strip().lower() != 'non-production':
        return ('environment %s, which is %s' % (env_id, env.get('kind') or 'of unknown kind'),
                'Production is never a target. Use a verified non-production environment.', TP)
    if not truthy(env.get('verified')) or empty(env.get('evidence')):
        return ('environment %s, which is not verified as non-production (verified: true with evidence is required)' % env_id,
                'Verify the environment and record how in its evidence field; until then treat it as unknown.', ENV)
    return None


def approval_problem(ref, checkpoints):
    """Why this approval is not a human checkpoint, or None. checkpoints is None when requirements are not available."""
    refs = [str(x).strip() for x in as_list(ref) if not empty(x)]
    if not refs:
        return 'names no approval gate'
    for x in refs:
        if not re.fullmatch(r'HC-\d{3,}', x):
            return 'has approval "%s", which is not an HC-### checkpoint' % x
        if checkpoints is not None and x not in checkpoints:
            return 'names %s, which is not a checkpoint with a human approver in requirements.yaml' % x
    return None


def check_tools(root, add, envs, checkpoints):
    """P008: a write or irreversible tool needs a human checkpoint; irreversible stays at HL2 or lower; every tool needs a verified non-production environment."""
    TP = '%s/tools-and-permissions.yaml' % POD
    tdata, ok = _load_pod_yaml(root, 'tools-and-permissions.yaml', add, 'P008')
    if not ok:
        return
    if not (isinstance(tdata, dict) and isinstance(tdata.get('tools'), list)):
        add('P008', 'error', '', TP, 'The register has no `tools:` list, so no tool was checked.', 'Add `tools:` as a list. Use `tools: []` when the agent has no tools.')
        return
    for t in tdata['tools']:
        if not isinstance(t, dict):
            add('P008', 'error', '', TP, 'A tools entry is not a mapping.', 'Write each tool as {name, effect, hl, approval, environment}.')
            continue
        name = str(t.get('name') or '?')
        effect = str(t.get('effect') or '').strip().lower()
        if effect not in ('read', 'write', 'irreversible'):
            add('P008', 'error', name, TP, 'Tool %s has effect "%s"; it must be read, write or irreversible.' % (name, t.get('effect') or ''),
                'Set effect to read, write or irreversible (use irreversible when in doubt).')
        elif effect != 'read':
            hl = hl_n(t.get('hl'))
            if effect == 'irreversible' and (hl is None or hl > 2):
                add('P008', 'error', name, TP, 'Tool %s is irreversible but its level is "%s"; it must be HL2 or lower.' % (name, t.get('hl') or ''),
                    'Set hl to HL2 or lower: a person approves each irreversible action.')
            problem = approval_problem(t.get('approval'), checkpoints)
            if problem:
                add('P008', 'error', name, TP, 'Tool %s has effect %s but %s.' % (name, effect, problem),
                    'Set approval to the HC-### checkpoint whose human approver releases the call.')
        problem = environment_problem(t.get('environment'), envs)
        if problem:
            add('P008', 'error', name, problem[2], 'Tool %s targets %s.' % (name, problem[0]), problem[1])


def check_workflow_environments(flows, envs, add, WF):
    """P008: a saved or verified Workflow runs only in a verified non-production environment."""
    for w in flows:
        env_id = w.get('environment')
        planned = empty(env_id) or str(env_id).strip().lower() in ('unverified', 'unknown', 'tbd')
        if planned and str(w.get('status') or 'specified').strip().lower() in ('specified', 'blocked'):
            continue  # a design that has not chosen its target yet
        problem = environment_problem(None if planned else env_id, envs)
        if problem:
            add('P008', 'error', w.get('id'), WF, 'Workflow %s targets %s.' % (w.get('id'), problem[0]), problem[1])


def check_pod(root, strict):
    wf_path = root / POD / 'workflows' / WF_FILE
    wf = load_yaml(wf_path, '%s/workflows/%s' % (POD, WF_FILE))
    if not isinstance(wf, dict):
        raise PodkitError('workflows.yaml must be a YAML mapping', 2)
    F = Findings()
    add = F.add
    WF = '%s/workflows/%s' % (POD, WF_FILE)
    req_path = root / REQS / REQ_FILE
    data = None
    if req_path.is_file():
        try:
            data = parse_yaml(read(req_path))
        except yaml.YAMLError:
            data = None
    data = data if isinstance(data, dict) else None
    flows = [w for w in (wf.get('workflows') or []) if isinstance(w, dict)]
    if data is None and flows:
        add('P001', 'info', '', WF, 'Not assessed: requirements.yaml is missing, so references cannot be resolved.', 'Run the pod check from a project that has 1-requirements/requirements.yaml.')
    if data is not None:
        outs, sts, reqm, tcs = by_id(dl(data, 'outputs')), by_id(dl(data, 'stories')), by_id(dl(data, 'requirements')), by_id(dl(data, 'tests'))
        for w in flows:
            i = w.get('id')
            checks = [('output', as_list(w.get('output')), outs), ('stories', as_list(w.get('stories')), sts), ('tests', as_list(w.get('tests')), tcs)]
            for t in w.get('tasks') or []:
                if isinstance(t, dict):
                    checks.append(('task %s requirements' % t.get('id'), as_list(t.get('requirements')) + as_list(t.get('checkpoint')), reqm))
            for what, vals, pool in checks:
                for v in vals:
                    if not empty(v) and str(v) not in pool:
                        add('P001', 'error', i, WF, '%s: %s "%s" does not resolve in requirements.yaml.' % (i, what, v), 'Correct the reference or add the item to requirements.yaml.')
    checkpoints = human_checkpoints(data) if data is not None and dl(data, 'requirements') else None  # None: cannot be looked up
    # P002
    for w in flows:
        tasks = [t for t in (w.get('tasks') or []) if isinstance(t, dict)]
        for n, t in enumerate(tasks):
            known = t.get('kind') in TASK_KINDS
            if not known:
                add('P002', 'error', t.get('id'), WF, 'Task %s has kind "%s", which is not known, so it counts as a write.' % (t.get('id'), t.get('kind') or ''), 'Use one of: %s.' % ', '.join(sorted(TASK_KINDS)))
            if known and t.get('kind') not in WRITE_KINDS and empty(t.get('write_contract')):
                continue
            irrev, cons = t.get('irreversible'), t.get('consequential')
            linked = [reqm[str(r)] for r in as_list(t.get('requirements')) if data is not None and str(r) in reqm and reqm[str(r)].get('type') == 'agent']
            if truthy(irrev) or truthy(cons) or any(truthy(a.get('irreversible')) or truthy(a.get('consequential')) for a in linked):
                risky = True  # the task cannot say less than the requirement it serves
            elif irrev is not None and cons is not None:
                risky = False  # both must be stated: one `false` alone does not switch the check off
            else:
                ags = [reqm[str(r)] for r in as_list(t.get('requirements')) if data is not None and str(r) in reqm and reqm[str(r)].get('type') == 'agent']
                risky = any(truthy(a.get('irreversible')) or truthy(a.get('consequential')) for a in ags) if ags else True
            if not risky:
                continue
            before = tasks[n - 1] if n else None
            if not before or before.get('kind') != 'human_request':
                add('P002', 'error', t.get('id'), WF, 'Write task %s is not immediately preceded by a human_request task.' % t.get('id'),
                    'Insert a human_request task right before it (approver, allowed replies, receipt).')
            elif checkpoints is not None:
                named = {str(x) for x in as_list(before.get('checkpoint')) + as_list(before.get('requirements'))}
                if not named & checkpoints:
                    add('P002', 'error', before.get('id'), WF, 'Approval task %s names no active checkpoint with a human approver.' % before.get('id'), 'Set checkpoint: HC-### to the checkpoint in requirements.yaml whose approver answers here.')
            after = tasks[n + 1] if n + 1 < len(tasks) else None
            rb = str(w.get('read_back') or '')
            if (empty(rb) or rb.strip().lower() == 'n/a') and not (after and re.search(r'read[- ]?back', str(after.get('purpose', '')), re.I)):
                add('P002', 'error', t.get('id'), WF, 'Write task %s has no read-back.' % t.get('id'),
                    'Fill the Workflow `read_back` (how each write is read back) or add a read-back task straight after the write.')
    # P003
    up = root / POD / 'upload'
    if up.is_dir():
        seen = {}
        for p in sorted(up.rglob('*')):
            relp = rel(p, root)
            if p.name.startswith('.') or p.name == '.gitkeep':
                continue
            if p.is_dir():
                add('P003', 'error', p.name, relp, 'upload/ must be flat; found a subfolder.', 'Move its files up into upload/ (bare filenames) and remove the folder.')
                continue
            if p.parent != up:
                add('P003', 'error', p.name, relp, 'File is inside a subfolder of upload/.', 'Move it directly into upload/.')
            if p.suffix.lower() in BANNED_UPLOAD:
                add('P003', 'error', p.name, relp, 'Diagrams and web files are never uploaded (%s).' % p.suffix, 'Keep diagrams in 1-requirements/diagrams/ and remove this file from upload/.')
            if p.suffix.lower() in WARN_UPLOAD:
                add('P003', 'warning', p.name, relp, 'A PDF is in the upload set.', 'Confirm it is a source document, not a diagram or a picture of one.')
            key = p.name.lower()
            if key in seen:
                add('P003', 'error', p.name, relp, 'Filename is not unique (also %s).' % seen[key], 'Rename one file; names in the upload set must be unique.')
            seen.setdefault(key, relp)
            if p.suffix.lower() == '.md':
                for m in re.finditer(r'\]\(([^)\s]+)\)', mask(read(p))):
                    target = m.group(1)
                    if '/' in target and not re.match(r'[a-z]+://|mailto:', target):
                        add('P003', 'error', p.name, relp, 'Reference "%s" is not a bare filename.' % target, 'Inside uploaded sources every reference is a bare filename of another uploaded file.')
    # P004
    if data is not None:
        have = {str(o) for w in flows for o in as_list(w.get('output'))}
        for o in dl(data, 'outputs'):
            rep = [s for s in dl(data, 'stories') if s.get('output') == o.get('id') and str(s.get('repeatable', 'yes')).lower() not in ('no', 'false')]
            if rep and o.get('id') not in have:
                add('P004', 'warning', o.get('id'), WF, 'Output %s has a repeatable story but no Workflow.' % o.get('id'), 'Add one reusable Workflow for it, or mark the story repeatable: false.')
    # P005
    harness = root / POD / 'harness.md'
    if not harness.is_file():
        add('P005', 'warning', '', '%s/harness.md' % POD, 'harness.md is not present yet.', 'Write the ETCLOVG harness spec (make-pod G3/G4).')
    else:
        rows = [l for l in mask(read(harness)).split('\n') if l.strip().startswith('|')]
        low = '\n'.join(rows).lower()
        for layer in ETCLOVG:
            if layer.lower() not in low:
                add('P005', 'error', layer, '%s/harness.md' % POD, 'ETCLOVG table has no row for %s.' % layer, 'Add a table row for the %s layer with its guides and sensors.' % layer)
        gs_rows = [l for l in rows if re.search(r'\bGS-\d{3}\b', l)]
        if not gs_rows:
            add('P005', 'error', '', '%s/harness.md' % POD, 'No guides and sensors register (GS-### rows).', 'Add the register: one row per control with kind (guide|sensor), computational or inferential, and the failure mode it covers.')
        res = Research(root)
        fms = res.of('FM')
        if not fms:
            add('P005', 'warning', '', '%s/harness.md' % POD, 'No research failure modes found, so FM coverage was not checked.', 'Restore 0-research or record failure modes in the harness spec.')
        for fm in fms:
            if not any(fm['id'] in l for l in gs_rows):
                add('P005', 'warning', fm['id'], '%s/harness.md' % POD, 'Failure mode %s has no guide or sensor row.' % fm['id'], 'Add at least one guide and one sensor (GS-###) that cite %s.' % fm['id'])
    man = load_manifest(root)
    # P007, P008: the neutral design files of the generic-family profiles
    if project_platform(root, man) in GENERIC_FAMILY:
        for name, what in (('agent-spec.md', 'agent specification'), ('instructions.md', 'agent instructions'),
                           ('tools-and-permissions.yaml', 'tools and permissions register')):
            if not (root / POD / name).is_file():
                add('P007', 'warning', name, '%s/%s' % (POD, name), 'The %s (%s) is not present yet.' % (what, name),
                    'Write it from the make-pod template (make-pod assets) and keep it in %s/.' % POD)
    envs = load_environments(root, add)
    if (root / POD / 'tools-and-permissions.yaml').is_file():
        check_tools(root, add, envs, checkpoints)
    else:
        add('P008', 'info', '', '%s/tools-and-permissions.yaml' % POD, 'Not assessed: there is no tools and permissions register, so tool approvals and targets were not checked.',
            'Add %s/tools-and-permissions.yaml and environments.yaml (make-pod templates) before relying on a clean check.' % POD)
    check_workflow_environments(flows, envs, add, WF)
    for path in sorted((root / POD).glob('*.md')) + sorted((root / POD).glob('*.yaml')):
        if path.name == 'README.md':
            continue
        text = read(path)
        if path.suffix == '.md':
            left = placeholder_hits(text) + [(1, m.group(0)) for m in re.finditer(r':\s*<[^<>\n]{2,80}>', strip_frontmatter(text)[1] or '')]
        else:
            left = [(n, m.group(0).strip(': -')) for n, ln in enumerate(text.splitlines(), 1) for m in [re.search(r'[:\-]\s*["\']?<[^<>\n]{2,80}>', re.sub(r'(^|\s)#.*', '', ln))] if m]
        if left:
            add('P007', 'warning', path.name, '%s/%s' % (POD, path.name), '%s still has %d placeholder(s), first at line %d: %s.' % (path.name, len(left), left[0][0], left[0][1]), 'Replace each one with the real content.')
    # P006
    gates = man.get('gates') or {}
    for chain in (['D0', 'D1', 'D2', 'D3'], ['R0', 'R1', 'R2', 'R3'], ['G%d' % i for i in range(9)]):
        for a, b in zip(chain, chain[1:]):
            if gate_state(gates.get(b, 'open')) == 'approved' and gate_state(gates.get(a, 'open')) == 'open':
                add('P006', 'error', b, 'pod-project.yaml', 'Gate %s is approved while %s is still open.' % (b, a), 'Gates close in order. Approve or waive %s first (with a reason), or reopen %s.' % (a, b))
    return F.items


# --------------------------------------------------------------------------- check command
def write_report(root, phase, scope, strict, findings, not_assessed):
    s = {'errors': sum(f['severity'] == 'error' for f in findings), 'warnings': sum(f['severity'] == 'warning' for f in findings),
         'info': sum(f['severity'] == 'info' for f in findings)}
    doc = {'schema': 'agensia-podkit-check/1', 'scope': scope, 'strict': strict, 'generated': now_iso(), 'summary': s,
           'not_assessed': not_assessed, 'findings': findings}
    build = root / phase / '_build'
    write(build / ('check-%s.json' % scope), json.dumps(doc, indent=2, ensure_ascii=False) + '\n')
    lines = ['# Check report: %s%s' % (scope, ' (strict)' if strict else ''), '',
             '%d errors, %d warnings, %d info. A clean check is not approval.' % (s['errors'], s['warnings'], s['info']), '']
    for n in not_assessed:
        lines.append('- Not assessed: %s' % n)
    if findings:
        lines += ['', md_table(['Code', 'Severity', 'ID', 'File', 'Message', 'Fix'],
                               [[f['code'], f['severity'], f['id'], f['file'], f['message'], f['fix']] for f in findings])]
    write(build / ('check-%s.md' % scope), '\n'.join(lines) + '\n')
    return s


SCOPES = {'research': (RESEARCH, check_research), 'spec': (REQS, check_spec), 'pod': (POD, check_pod), 'lite': ('.', lambda root, strict: check_lite(root, strict))}


def run_check(root, scope, strict):
    """Returns (per_scope results dict, exit code). Writes the reports."""
    chosen = ['research', 'spec', 'pod'] if scope == 'all' else [scope]
    results, failed, not_assessed_any = {}, False, False
    for sc in chosen:
        phase, fn = SCOPES[sc]
        try:
            findings = fn(root, strict)
            na = []
        except PodkitError as exc:
            if scope != 'all':
                raise
            findings, na = [], [str(exc)]
        except Exception as exc:  # a validator crashed: report, do not claim a result
            raise PodkitError('could not assess scope %s (%s: %s)' % (sc, type(exc).__name__, exc), 2)
        if na:
            not_assessed_any = True
        try:
            s = write_report(root, phase, sc, strict, findings, na) if (root / phase).is_dir() else None
        except OSError as exc:
            sys.stderr.write('podkit: the report file could not be saved (%s); the findings are shown here\n' % exc.strerror)
            s = None
        if s is None:
            s = {'errors': sum(f['severity'] == 'error' for f in findings), 'warnings': sum(f['severity'] == 'warning' for f in findings), 'info': sum(f['severity'] == 'info' for f in findings)}
        s = s or {'errors': 0, 'warnings': 0, 'info': 0}
        results[sc] = {'findings': findings, 'not_assessed': na, 'summary': s}
        if s['errors'] or (strict and s['warnings']):
            failed = True
    return results, (1 if failed else (2 if not_assessed_any else 0))


def cmd_check(args):
    root = project_root(args.dir)
    if is_lite(load_manifest(root)):
        if args.scope not in ('lite', 'all'):
            raise PodkitError('this is a Lite project; use --scope lite', 2)
        args.scope = 'lite'
    elif args.scope == 'lite':
        raise PodkitError('this is not a Lite project (project.tier is not lite)', 2)
    wanted = [w.strip().upper() for w in args.only.split(',') if w.strip()] if args.only else []
    if args.only:
        known = set(re.findall(r"'([A-Z]{1,2}\d{3})'", Path(__file__).read_text(encoding='utf-8')))
        wrong = [w for w in wanted if not any(k.startswith(w) for k in known)]
        if wrong or not wanted:
            raise PodkitError('--only: no rule starts with "%s"; use for example PT or S001,A002' % ', '.join(wrong or ['']), 2)
    results, code = run_check(root, args.scope, args.strict)
    hidden = 0
    if args.only:  # a partial draft: the saved report stays complete, and the rest is counted below
        for r in results.values():
            keep = [f for f in r['findings'] if f['code'].startswith(tuple(wanted))]
            hidden += len(r['findings']) - len(keep)
            r['findings'] = keep
            r['summary'] = {k + s: sum(f['severity'] == k for f in keep) for k, s in (('error', 's'), ('warning', 's'), ('info', ''))}
        bad = [f for r in results.values() for f in r['findings'] if f['severity'] == 'error' or (args.strict and f['severity'] == 'warning')]
        code = 1 if bad else (2 if code == 2 else 0)
    if args.json:
        print(json.dumps({'scope': args.scope, 'strict': args.strict, 'exit': code,
                          'only': args.only, 'not_shown': hidden, 'results': {k: {'summary': v['summary'], 'not_assessed': v['not_assessed'], 'findings': v['findings']} for k, v in results.items()}},
                         indent=2, ensure_ascii=False))
        return code
    total = defaultdict(int)
    for sc, r in results.items():
        for f in r['findings']:
            total[f['severity']] += 1
            if f['severity'] != 'info' or args.scope != 'all':
                print('%-7s %s [%s] %s: %s' % (f['severity'].upper(), f['code'], f['id'] or '-', f['file'], f['message']))
                print('        fix: %s' % f['fix'])
        for n in r['not_assessed']:
            print('NOT ASSESSED (%s): %s' % (sc, n))
    print('\nscope %s%s: %d errors, %d warnings, %d info' % (args.scope, ' (strict)' if args.strict else '', total['error'], total['warning'], total['info']))
    if args.only:
        print('only %s rules are shown; %d other finding(s) are in the saved report' % (', '.join(wanted), hidden))
    if args.scope == 'lite':
        print(LITE_NOTE)
    if code == 0 and not args.only:
        print('no blocking findings — a clean check is not approval')
    return code


# --------------------------------------------------------------------------- generate
NOTE = '_Generated from requirements.yaml by `podkit generate`. Edit the YAML, not this block._'
MERMAID_CLASSES = [
    '  classDef human fill:#FFFFFF,stroke:#0B0C0A,stroke-width:2px,color:#0B0C0A',
    '  classDef agent fill:#8AD000,stroke:#0B0C0A,color:#0B0C0A',
    '  classDef system fill:#D9DBD6,stroke:#5A5B5B,color:#0B0C0A',
    '  classDef checkpoint fill:#FFC857,stroke:#0B0C0A,color:#0B0C0A',
]
TRACE_NODE_CAP = 60


def mermaid(lines):
    return '```mermaid\n' + '\n'.join(lines) + '\n```'


def sorted_items(items):
    return sorted(items, key=lambda x: natkey(x.get('id', '')))


def join_ids(ids, cap=4):
    ids = sorted(set(ids), key=natkey)
    return ', '.join(ids[:cap]) + (' +%d' % (len(ids) - cap) if len(ids) > cap else '')


def pod_title(data):
    return re.sub(r'\s*[-\u2014\u2013]\s*requirements pack$', '', str((data.get('pack') or {}).get('title') or 'Pod'))


def role_kind(data, rid):
    return (by_id(dl(data, 'roles')).get(str(rid)) or {}).get('kind')


def research_needs(root):
    return {b['id']: b for b in Research(root).of('NEED')}


def trace_model(root, data):
    reqs = reqs_active(data)
    links = tc_links(data)
    tests = by_id(dl(data, 'tests'))
    ac_rows = [(r, ac) for r, ac in all_acs(data) if r.get('status') != 'withdrawn']
    needs = set(research_needs(root)) | {n['id'] for n in dl(data, 'needs')}
    traced = {str(n) for r in reqs for n in as_list(r.get('needs')) + as_list(r.get('sources')) if str(n) in needs}
    tc_ids = {t for _, ac in ac_rows for t in links.get(ac.get('id'), ())}
    both = 0
    for _, ac in ac_rows:
        pol = {tests.get(t, {}).get('polarity') for t in links.get(ac.get('id'), ())}
        both += 1 if {'positive', 'negative'} <= pol else 0
    passed = sum(1 for t in dl(data, 'tests') if truthy(t.get('passes')))
    return {'reqs': reqs, 'links': links, 'tests': tests, 'ac_rows': ac_rows, 'needs': needs, 'traced': traced, 'both': both, 'passed': passed,
            'with_ac': sum(1 for r in reqs if any(isinstance(a, dict) for a in r.get('acceptance') or [])),
            'ac_with_tc': sum(1 for _, ac in ac_rows if links.get(ac.get('id')))}


def gen_traceability(root, data):
    m = trace_model(root, data)
    reqs, links, tests = m['reqs'], m['links'], m['tests']
    total_tc = len(tests)
    cov = md_table(['Measure', 'Covered', 'Total', 'Coverage'], [
        ['Needs traced by a requirement', len(m['traced']), len(m['needs']), pct(len(m['traced']), len(m['needs']))],
        ['Requirements with an acceptance criterion', m['with_ac'], len(reqs), pct(m['with_ac'], len(reqs))],
        ['Acceptance criteria with a test case', m['ac_with_tc'], len(m['ac_rows']), pct(m['ac_with_tc'], len(m['ac_rows']))],
        ['Acceptance criteria with a positive and a negative test', m['both'], len(m['ac_rows']), pct(m['both'], len(m['ac_rows']))],
        ['Test cases passed', m['passed'], total_tc, pct(m['passed'], total_tc)],
    ])
    rows = []
    for r in reqs:
        acs = [a.get('id') for a in r.get('acceptance') or [] if isinstance(a, dict)]
        tcs = sorted({t for a in acs for t in links.get(a, ())}, key=natkey)
        ok = sum(1 for t in tcs if truthy(tests.get(t, {}).get('passes')))
        rows.append([r.get('id'), r.get('priority'), join_ids(as_list(r.get('needs')), 3), ', '.join(acs), ', '.join(tcs),
                     '%d/%d passed' % (ok, len(tcs)) if tcs else '-', r.get('status')])
    matrix = md_table(['Requirement', 'Priority', 'Needs', 'Acceptance criteria', 'Test cases', 'Result', 'Status'], rows) if rows else '_No requirements yet._'
    nodes, edges = set(), []
    for r in reqs:
        for n in as_list(r.get('needs')):
            if str(n) in m['needs']:
                nodes |= {str(n), r['id']}
                edges.append((str(n), r['id']))
        for a in r.get('acceptance') or []:
            if isinstance(a, dict) and a.get('id'):
                nodes |= {r['id'], a['id']}
                edges.append((r['id'], a['id']))
                for t in sorted(links.get(a['id'], ()), key=natkey):
                    nodes |= {a['id'], t}
                    edges.append((a['id'], t))
    if not edges:
        graph = '_No traceability links yet._'
    elif len(nodes) <= TRACE_NODE_CAP:
        lines = ['flowchart LR']
        for n in sorted(nodes, key=natkey):
            lines.append('  %s["%s"]' % (mid('n', n), n))
        for a, b in sorted(set(edges), key=lambda e: (natkey(e[0]), natkey(e[1]))):
            lines.append('  %s --> %s' % (mid('n', a), mid('n', b)))
        graph = mermaid(lines)
    else:
        lines = ['flowchart LR']
        for n in sorted(m['needs'], key=natkey):
            rs = [r for r in reqs if n in [str(x) for x in as_list(r.get('needs'))]]
            ac_n = sum(len([a for a in r.get('acceptance') or [] if isinstance(a, dict)]) for r in rs)
            tc_n = len({t for r in rs for a in r.get('acceptance') or [] if isinstance(a, dict) for t in links.get(a.get('id'), ())})
            lines.append('  %s["%s"] --> %s["%d REQ, %d AC, %d TC"]' % (mid('n', n), n, mid('s', n), len(rs), ac_n, tc_n))
        graph = '_%d nodes: summarised per need (the full graph is capped at %d nodes)._\n\n%s' % (len(nodes), TRACE_NODE_CAP, mermaid(lines))
    return {'coverage': NOTE + '\n\n' + cov, 'matrix': NOTE + '\n\n' + matrix, 'trace-graph': NOTE + '\n\n' + graph}


def gen_user_matrix(root, data):
    roles = sorted_items(dl(data, 'roles'))
    cat = md_table(['Role', 'Name', 'Kind', 'Organisation or capability', 'Description'],
                   [[r.get('id'), r.get('name'), r.get('kind'), r.get('org') or r.get('talent') or '', r.get('description') or ''] for r in roles]) if roles else '_No roles yet._'
    raci_rows = []
    for rc in sorted(dl(data, 'raci'), key=lambda x: natkey(x.get('activity', ''))):
        step = by_id(dl(data, 'process')).get(str(rc.get('activity')), {})
        f = lambda k: ', '.join(str(x) for x in as_list(rc.get(k)))
        raci_rows.append([rc.get('activity'), step.get('name', ''), f('R'), f('A'), f('C'), f('I')])
    raci = md_table(['Activity', 'Step', 'Responsible', 'Accountable', 'Consulted', 'Informed'], raci_rows) if raci_rows else '_No RACI rows yet._'
    perm_rows = [[p.get('role'), p.get('object'), p.get('rights'), p.get('enforced_by')
                  if blank(p.get('duty_reason')) else '%s. Job need: %s (approved by %s, until %s)' % (p.get('enforced_by'), p.get('duty_reason'), p.get('approved_by'), p.get('expires'))]
                 for p in sorted(dl(data, 'permissions'), key=lambda x: (natkey(x.get('role', '')), natkey(str(x.get('object', '')))))]
    if perm_rows:
        perms = md_table(['Role', 'Object', 'Rights (C R U D A X)', 'Enforced by'], perm_rows)
    elif any(r.get('kind') == 'human' for r in roles):
        perms = synthetic_access_matrix()
        assign = [[r.get('id'), r.get('name'), str(r.get('access_level')) if r.get('access_level') not in (None, '') else 'unassigned - assign 1-8'] for r in roles if r.get('kind') == 'human']
        perms += '\n\n' + md_table(['Human role', 'Name', 'Access level (proposed)'], assign)
    else:
        perms = '_No permissions yet._'
    auth_rows = []
    procs = dl(data, 'process')
    for r in roles:
        rid = r['id']
        steps = [p for p in procs if str(p.get('lane')) == rid and not p.get('asis')]
        levels = [hl_n(p.get('hl')) for p in steps if hl_n(p.get('hl')) is not None]
        ag = [q for q in dl(data, 'requirements') if q.get('type') == 'agent' and str(q.get('actor')) == rid and q.get('status') != 'withdrawn']
        levels += [hl_n(q.get('autonomy')) for q in ag if hl_n(q.get('autonomy')) is not None]
        hcs = [q['id'] for q in dl(data, 'requirements') if q.get('type') == 'checkpoint' and str(q.get('approver')) == rid]
        accountable = [rc.get('activity') for rc in dl(data, 'raci') if rid in [str(x) for x in as_list(rc.get('A'))]]
        esc = sorted({str(p.get('escalate_to')) for p in steps if p.get('escalate_to')} | {str(q.get('escalate_to')) for q in ag if q.get('escalate_to')}, key=natkey)
        auth_rows.append([rid, r.get('name'), r.get('kind'), join_ids([p['id'] for p in steps], 6), join_ids(accountable, 6),
                          ('HL%d (proposed)' % max(levels)) if levels else '-', join_ids(hcs, 6), ', '.join(esc)])
    auth = md_table(['Role', 'Name', 'Kind', 'Steps in lane', 'Accountable for', 'Highest HL', 'Checkpoints approved', 'Escalates to'], auth_rows) if auth_rows else '_No roles yet._'
    return {'role-catalogue': NOTE + '\n\n' + cat, 'raci': NOTE + '\n\n' + raci, 'permissions': NOTE + '\n\n' + perms,
            'authority': NOTE + '\n\n_Levels are proposals from spec-pod; they are decided at make-pod gate G3._\n\n' + auth}


def gen_prd(root, data):
    rn = research_needs(root)
    need_rows = [[n['id'], 'research', str(n['fields'].get('statement', '')), str(n['fields'].get('commitment', '')), str(n['fields'].get('status', ''))] for _, n in sorted(rn.items(), key=lambda kv: natkey(kv[0]))]
    need_rows += [[n.get('id'), 'requirements', n.get('statement'), n.get('commitment') or '', n.get('status') or ''] for n in sorted_items(dl(data, 'needs'))]
    kpi_rows = [[k.get('id'), k.get('name'), k.get('kind'), k.get('baseline'), k.get('target'), k.get('floor') or '', k.get('unit'), k.get('timeframe')] for k in sorted_items(dl(data, 'kpis'))]
    nk = (md_table(['Need', 'Origin', 'Statement', 'Commitment', 'Status'], need_rows) if need_rows else '_No needs yet._') + '\n\n' + \
        (md_table(['KPI', 'Name', 'Kind', 'Baseline', 'Target', 'Floor', 'Unit', 'Timeframe'], kpi_rows) if kpi_rows else '_No KPIs yet._')
    sc = data.get('scope') if isinstance(data.get('scope'), dict) else {}
    scope = ['**In scope**', ''] + (['- %s' % x for x in as_list(sc.get('in'))] or ['_None yet._']) + ['', '**Out of scope**', '']
    outs = [o for o in as_list(sc.get('out')) if isinstance(o, dict)]
    scope.append(md_table(['ID', 'Item', 'Reason', 'Revisit'], [[o.get('id'), o.get('item'), o.get('reason'), o.get('revisit')] for o in sorted_items(outs)]) if outs else '_None yet._')
    scope += ['', '**Unchanged**', ''] + (['- %s' % x for x in as_list(sc.get('unchanged'))] or ['_None yet._'])
    st_rows = [[s.get('id'), s.get('epic'), s.get('role'), 'As %s, I want %s so that %s.' % (role_label(data, s.get('role')), s.get('want'), s.get('so_that')),
                s.get('priority'), join_ids(as_list(s.get('requirements')), 6), s.get('output')] for s in sorted_items(dl(data, 'stories'))]
    stories = md_table(['Story', 'Epic', 'Role', 'Story', 'Priority', 'Requirements', 'Output'], st_rows) if st_rows else '_No stories yet._'
    parts = []
    titles = {'functional': 'Functional (FR)', 'agent': 'Agent behaviour and authority (AG)', 'checkpoint': 'Human checkpoints (HC)', 'data': 'Data (DR)',
              'integration': 'Integration (IR)', 'nfr': 'Non-functional (NFR)', 'security': 'Security (SEC)', 'compliance': 'Compliance (CMP)', 'constraint': 'Constraints (CON)'}
    for typ, title in titles.items():
        rows = [[r.get('id'), r.get('statement'), r.get('priority'), r.get('verification'), r.get('status')] for r in sorted_items(dl(data, 'requirements')) if r.get('type') == typ]
        if rows:
            parts.append('**%s**\n\n%s' % (title, md_table(['ID', 'Statement', 'Priority', 'Verification', 'Status'], rows)))
    requirements = '\n\n'.join(parts) or '_No requirements yet._'
    oi = []
    oq = sorted_items(dl(data, 'open_questions'))
    if oq:
        oi.append('**Open questions**\n\n' + md_table(['ID', 'Question', 'Owner', 'Due', 'Blocking', 'Status'], [[q.get('id'), q.get('question'), q.get('owner'), q.get('due'), q.get('blocking'), q.get('status')] for q in oq]))
    rk = sorted_items(dl(data, 'risks'))
    if rk:
        oi.append('**Risks**\n\n' + md_table(['ID', 'Risk', 'Owner', 'Trigger', 'Mitigation'], [[k.get('id'), k.get('statement'), k.get('owner'), k.get('trigger'), k.get('mitigation')] for k in rk]))
    am = sorted_items(dl(data, 'assumptions'))
    if am:
        oi.append('**Assumptions**\n\n' + md_table(['ID', 'Assumption', 'Owner', 'Validation'], [[a.get('id'), a.get('statement'), a.get('owner'), a.get('validation')] for a in am]))
    wv = dl(data, 'waivers')
    if wv:
        oi.append('**Waivers**\n\n' + md_table(['Rule', 'ID', 'Reason', 'Approved by', 'Expires'], [[w.get('rule'), w.get('id'), w.get('reason'), w.get('approved_by'), w.get('expires')] for w in wv]))
    return {'needs-kpis': NOTE + '\n\n' + nk, 'scope': NOTE + '\n\n' + '\n'.join(scope), 'stories': NOTE + '\n\n' + stories,
            'requirements': NOTE + '\n\n' + requirements, 'open-items': NOTE + '\n\n' + ('\n\n'.join(oi) or '_No open items._')}


def edge_list(edges):
    """edges: {(a, b, arrow): set(labels)} -> mermaid lines."""
    out = []
    for (a, b, arrow), labels in sorted(edges.items()):
        lab = join_ids(labels) if labels else ''
        out.append('  %s %s%s %s' % (a, arrow, '|"%s"|' % mm(lab, 40) if lab else '', b))
    return out


def gen_context_l0(data):
    roles = sorted_items(dl(data, 'roles'))
    lines = ['flowchart LR', '  pod(["%s"]):::agent' % mm(pod_title(data), 40)]
    for r in roles:
        if r.get('kind') == 'human':
            lines.append('  %s["%s"]:::human' % (mid('h', r['id']), mm(r.get('name'), 30)))
        elif r.get('kind') == 'system':
            lines.append('  %s[["%s"]]:::system' % (mid('s', r['id']), mm(r.get('name'), 30)))
    drs = sorted_items([r for r in dl(data, 'requirements') if r.get('type') == 'data' and r.get('status') != 'withdrawn'])
    for d in drs:
        lines.append('  %s[("%s")]' % (mid('d', d['id']), mm(' '.join(str(d.get('statement', d['id'])).split()[:6]), 36)))
    edges = defaultdict(set)
    pod = 'pod'
    for s in dl(data, 'stories'):
        if role_kind(data, s.get('role')) == 'human':
            edges[(mid('h', s['role']), pod, '-->')].add(s['id'])
    for o in dl(data, 'outputs'):
        for a in as_list(o.get('audience')):
            if role_kind(data, a) == 'human':
                edges[(pod, mid('h', a), '-->')].add(o['id'])
    for r in dl(data, 'requirements'):
        if r.get('status') == 'withdrawn':
            continue
        if r.get('type') == 'checkpoint' and role_kind(data, r.get('approver')) == 'human':
            edges[(pod, mid('h', r['approver']), '<-->')].add(r['id'])
        if r.get('type') == 'integration' and role_kind(data, r.get('system')) == 'system':
            s = mid('s', r['system'])
            d = r.get('direction')
            if d == 'read':
                edges[(s, pod, '-->')].add(r['id'])
            elif d == 'write':
                edges[(pod, s, '-->')].add(r['id'])
            else:
                edges[(pod, s, '<-->')].add(r['id'])
    for d in drs:
        edges[(pod, mid('d', d['id']), '<-->')].add(d['id'])
    lines += edge_list(edges) + MERMAID_CLASSES
    legend = '*Figure - Level 0 context. Pod as one process; human roles (outlined), systems (grey), data stores (cylinders). Edge labels are IR (integration), DR (data), ST (story), OUT (output) and HC (checkpoint) ids.*'
    return mermaid(lines) + '\n\n' + legend


def gen_decomposition_l1(data, platform='generic'):
    roles = by_id(dl(data, 'roles'))
    procs = [p for p in dl(data, 'process') if not p.get('asis')]
    agents = [r for r in sorted_items(dl(data, 'roles')) if r.get('kind') == 'agent']
    if agents:
        groups = [(a['id'], '%s (%s)' % (a.get('name'), a.get('talent') or 'agent')) for a in agents]
        group_of = lambda p: str(p.get('lane')) if str(p.get('lane')) in {a['id'] for a in agents} else 'OTHER'
        n_cap = len(agents)
        what = 'agent role'
    else:
        epics = sorted_items(dl(data, 'epics'))
        groups = [(e['id'], '%s %s' % (e['id'], e.get('name'))) for e in epics]
        stories = by_id(dl(data, 'stories'))
        group_of = lambda p: str((stories.get(str(p.get('story'))) or {}).get('epic') or 'OTHER')
        n_cap = len(epics)
        what = 'epic'
    if any(group_of(p) == 'OTHER' for p in procs):
        groups.append(('OTHER', 'Human and system steps'))
    lines = ['flowchart LR']
    drawn = {}
    for gid, label in groups:
        steps = [p for p in sorted_items(procs) if group_of(p) == gid]
        lines.append('  subgraph %s["%s"]' % (mid('g', gid), mm(label, 44)))
        for p in steps[:5]:
            drawn[p['id']] = gid
            lines.append('    %s["%s %s"]' % (mid('p', p['id']), p['id'], mm(p.get('name'), 28)))
        if len(steps) > 5:
            lines.append('    %s["+%d more steps"]' % (mid('m', gid), len(steps) - 5))
        if not steps:
            lines.append('    %s["no steps yet"]' % mid('e', gid))
        lines.append('  end')
    glink = defaultdict(set)
    where = {p['id']: group_of(p) for p in procs}
    for p in procs:
        for n in as_list(p.get('next')):
            t = link_target(n)[0]
            if t in where and where[t] != where[p['id']]:
                glink[(mid('g', where[p['id']]), mid('g', where[t]), '-->')].add('')
    lines += ['  %s --> %s' % (a, b) for (a, b, _), _l in sorted(glink.items())]
    stores = {}
    for p in procs:
        for d in as_list(p.get('data')):
            stores.setdefault(str(d), set()).add(where[p['id']])
    for d, gs in sorted(stores.items(), key=lambda kv: natkey(kv[0])):
        lines.append('  %s[("%s")]' % (mid('d', d), d))
        for g in sorted(gs):
            lines.append('  %s --- %s' % (mid('g', g), mid('d', d)))
    out = mermaid(lines) + '\n\n*Figure - Level 1 decomposition. One group per %s; each group is a future %s or Workflow.*' % (what, 'Talent' if platform == 'agensia' else 'capability')
    if n_cap > 9:
        out += '\n\n> Warning: %d capabilities drawn; keep it to 9 or fewer by merging groups.' % n_cap
    return out


def gen_swimlane(data):
    procs = [p for p in dl(data, 'process') if not p.get('asis')]
    if not procs:
        return '_No to-be process steps yet._'
    hc_steps = {p['id'] for p in procs if any(str(x).startswith('HC-') for x in as_list(p.get('requirements')))}
    lanes = []
    for p in procs:
        if str(p.get('lane')) not in lanes:
            lanes.append(str(p.get('lane')))
    lines = ['flowchart LR']
    for lane in lanes:
        r = by_id(dl(data, 'roles')).get(lane, {})
        lines.append('  subgraph %s["%s (%s lane)"]' % (mid('L', lane), mm(r.get('name', lane), 30), r.get('kind', 'role')))
        for p in [p for p in procs if str(p.get('lane')) == lane]:
            label = '%s %s' % (p['id'], mm(p.get('name'), 32))
            if p['id'] in hc_steps:
                shape, cls = '{{"%s"}}', 'checkpoint'
            elif p.get('bpmn_type') == 'gateway':
                shape, cls = '{"%s"}', {'human': 'human', 'agent': 'agent'}.get(r.get('kind'), 'system')
            elif p.get('bpmn_type') in ('start_event', 'end_event'):
                shape, cls = '(["%s"])', r.get('kind') if r.get('kind') in ('human', 'agent', 'system') else 'system'
            else:
                shape, cls = '["%s"]', r.get('kind') if r.get('kind') in ('human', 'agent', 'system') else 'system'
            lines.append('    %s%s:::%s' % (mid('p', p['id']), shape % label, cls))
        lines.append('  end')
    ids = {p['id'] for p in procs}
    for p in procs:
        for n in as_list(p.get('next')):
            t, lab = link_target(n)
            if t in ids:
                lines.append('  %s -->%s %s' % (mid('p', p['id']), '|"%s"|' % mm(lab, 30) if lab else '', mid('p', t)))
    first_in = {}
    for p in procs:
        first_in.setdefault(str(p.get('lane')), p['id'])
    for p in procs:
        e = str(p.get('escalate_to') or '')
        if e and e in first_in and e != str(p.get('lane')) and (p['id'] in hc_steps or any(str(x).startswith('AG-') for x in as_list(p.get('requirements')))):
            lines.append('  %s -.->|"escalate"| %s' % (mid('p', p['id']), mid('p', first_in[e])))
    lines += MERMAID_CLASSES
    legend = '*Figure - To-be swimlane. Levels in the activity table are proposals.*\n\nLegend: human lane, agent lane, system lane, human checkpoint (amber hexagon). Diamond = gateway; dotted line = escalation.'
    return mermaid(lines) + '\n\n' + legend


def gen_activity_table(data):
    procs = sorted_items(dl(data, 'process'))
    if not procs:
        return '_No process steps yet._'
    rows = [[p.get('id'), p.get('name'), p.get('bpmn_type'), role_label(data, p.get('lane')), ', '.join(str(x) for x in as_list(p.get('systems'))),
             ', '.join(str(x) for x in as_list(p.get('data'))), p.get('decision') or '', '%s (%s)' % (p.get('hl'), p.get('hl_status')) if p.get('hl') else '',
             p.get('escalate_to') or '', p.get('evidence') or '', ', '.join(str(x) for x in as_list(p.get('requirements'))),
             ', '.join(str(x) for x in as_list(p.get('next'))), 'as-is' if p.get('asis') else 'to-be'] for p in procs]
    return md_table(['Step', 'Name', 'Type', 'Lane', 'Systems', 'Data', 'Decision', 'HL', 'Escalate to', 'Evidence', 'Requirements', 'Next', 'View'], rows)


def gen_decision_tables(data):
    parts = []
    requirements, roles = by_id(dl(data, 'requirements')), by_id(dl(data, 'roles'))
    for d in sorted_items(dl(data, 'decisions')):
        rules = [r for r in d.get('rules') or [] if isinstance(r, dict)]
        rows = [[n, r.get('when'), r.get('then'), r.get('source')] for n, r in enumerate(rules, 1)]
        parts.append('**%s %s** (hit policy: %s; inputs: %s; outputs: %s)\n\n%s' % (
            d.get('id'), d.get('name'), d.get('hit_policy'), ', '.join(str(x) for x in as_list(d.get('inputs'))), ', '.join(str(x) for x in as_list(d.get('outputs'))),
            md_table(['#', 'When', 'Then', 'Source'], rows) if rows else '_No rules yet._'))
        if 'review' in d:
            issues = list(review_issues(d, requirements, roles))
            if issues:
                parts.append('**Review on hold.** ' + ' '.join(issues))
                continue
            review = d['review']
            hc = requirements[review['checkpoint']]
            method = 'Compare eligible options' if review['method'] == 'compare' else 'Classify each option'
            parts.append('**%s** · %s\n\nHuman review required at %s (%s).' % (
                method, ', '.join(review['options']), hc['id'], role_label(data, hc['approver'])))
            parts.append(md_table(['Factor', 'Class', 'Unit', 'How to check', 'Evidence', 'If unknown'],
                                  [[item[k] for k in REVIEW_FIELDS] for item in review['parameters']]))
            parts.append('A failed requirement blocks the option. Hold for missing required evidence. '
                         'Only the assigned person can approve a choice.')
    return '\n\n'.join(parts) or '_No decision tables yet._'


def gen_checkpoints(data):
    hcs = [r for r in sorted_items(dl(data, 'requirements')) if r.get('type') == 'checkpoint' and r.get('status') != 'withdrawn']
    if not hcs:
        return '_No human checkpoints yet._'
    rows = [[h['id'], role_label(data, h.get('approver')), h.get('sla'), h.get('shows'), h.get('on_approve'), h.get('on_reject'), h.get('on_timeout'), h.get('receipt')] for h in hcs]
    out = [md_table(['Checkpoint', 'Approver', 'SLA', 'Shows', 'On approve', 'On reject', 'On timeout', 'Receipt'], rows)]
    for h in hcs:
        out.append('**%s** - agent prepares, human decides, write, read-back\n\n%s' % (h['id'], mermaid([
            'sequenceDiagram', '  participant A as Agent', '  participant H as "%s"' % mm(role_label(data, h.get('approver')), 30),
            '  participant S as System of record',
            '  A->>H: show %s' % mm(h.get('shows'), 40), '  alt approved', '    H->>A: approve (%s)' % mm(h.get('receipt'), 30),
            '    A->>S: write', '    S-->>A: read back', '  else rejected', '    H->>A: reject - %s' % mm(h.get('on_reject'), 36),
            '  else no reply in %s' % mm(h.get('sla'), 16), '    A->>H: %s' % mm(h.get('on_timeout'), 40), '  end'])))
    return '\n\n'.join(out)


def render_all(root, data):
    """{file: {block: content}} for every GENERATED block podkit owns."""
    rn = {'traceability.md': gen_traceability(root, data), 'user-matrix.md': gen_user_matrix(root, data), 'prd.md': gen_prd(root, data)}
    rn['fds.md'] = {'context-l0': NOTE + '\n\n' + gen_context_l0(data), 'decomposition-l1': NOTE + '\n\n' + gen_decomposition_l1(data, safe_platform(root)),
                    'swimlane-tobe': NOTE + '\n\n' + gen_swimlane(data), 'activity-table': NOTE + '\n\n' + gen_activity_table(data),
                    'decision-tables': NOTE + '\n\n' + gen_decision_tables(data), 'checkpoints': NOTE + '\n\n' + gen_checkpoints(data)}
    return rn


def doc_skeleton(data, title, artifact, ident, sections):
    pack = data.get('pack') or {}
    body = ['---', 'doc_id: %s-%s' % (pack.get('doc_prefix', 'DOC'), ident), 'title: %s' % title, 'artifact: %s' % artifact,
            'version: %s' % pack.get('version', '0.1.0-draft'), 'status: draft', 'owner: %s' % (pack.get('owner_role') or 'owner role'),
            'updated: %s' % today(), '---', '', '# %s' % title, '', '> At a glance: generated from requirements.yaml. Edit the YAML and run `podkit generate`.', '',
            '## Document control', '', md_table(['Version', 'Date', 'Change', 'CR', 'Author role', 'Approver role'], [[pack.get('version', '0.1.0-draft'), today(), 'Generated', 'n/a', 'podkit', 'n/a']]), '']
    for n, (head, names) in enumerate(sections, 1):
        body += ['## %d. %s' % (n, head), '']
        for name in names:
            body += [wrap_block(name, ''), '']
    body += ['## Open items', '', 'See the open items block in `prd.md`.', '', '## Approval', '', 'Recorded in the baseline record (`baseline/baseline-record.md`).', '']
    return '\n'.join(body)


SKELETONS = {
    'traceability.md': ('Traceability', 'traceability', 'RP07', [('Coverage', ['coverage']), ('Matrix', ['matrix']), ('Graph', ['trace-graph'])]),
    'user-matrix.md': ('User and role matrix', 'user-matrix', 'RP02', [('Roles', ['role-catalogue']), ('RACI', ['raci']), ('Permissions', ['permissions']), ('Authority by role', ['authority'])]),
}


def cmd_generate(args):
    root = project_root(args.dir)
    load_manifest(root)
    data = load_requirements(root)
    for sec in list(SECTION_ID) + ['requirements']:
        for n, it in enumerate(dl(data, sec), 1):
            if blank(it.get('id')):
                raise PodkitError('requirements.yaml: entry %d of "%s" has no id; nothing was generated' % (n, sec), 2)
    rendered = render_all(root, data)
    changed, missing = [], []
    for fname, blocks in rendered.items():
        path = root / REQS / fname
        if not path.is_file():
            if fname in SKELETONS:
                t, a, ident, secs = SKELETONS[fname]
                write(path, doc_skeleton(data, t, a, ident, secs))
                changed.append('%s (created)' % fname)
            else:
                missing.append('%s: file not present, skipped' % fname)
                continue
        text = read(path)
        orig = text
        for name, content in blocks.items():
            text, found = replace_block(text, name, content)
            if not found:
                missing.append('%s: no marker pair for %s' % (fname, name))
        if text != orig:
            write(path, text)
            if '%s (created)' % fname not in changed:
                changed.append(fname)
    print('Regenerated: %s' % (', '.join(changed) or 'nothing changed'))
    for m in missing:
        print('note: %s' % m)
    return 0


# --------------------------------------------------------------------------- lite
LITE_CONDITIONS = [
    ('internal_users', 'Only people inside the organisation use it.'),
    ('one_job', 'It has one job.'),
    ('answers_or_drafts_only', 'It only answers or drafts for the person who asked. That person decides what to do next.'),
    ('changes_nothing', 'It changes no system and sends nothing.'),
    ('public_or_internal_data', 'It uses only public or internal information: nothing confidential, restricted or about identifiable people.'),
    ('no_effect_on_people', "A wrong answer cannot affect anyone's job, pay, credit, education, health, benefits, legal rights or safety."),
]
LITE_PAGE = [
    ('Job', 'the one thing it does, and for whom'),
    ('Who uses it', 'the internal roles that may use it'),
    ('Sources', 'each source with its owner, version or date, and when it is checked again'),
    ('What it does', 'the steps, from the request to the answer or draft'),
    ('What it must not do', 'the limits, each with a safe next step'),
    ('A good answer', 'one short example of the right result'),
    ('When it is not sure', 'what it says, and the role it names'),
    ('First message', 'what a new user sees, with two or three example requests'),
    ('Review', 'who checks it again, and when: at least every three months and after any change'),
]
LITE_GROUPS = {'normal': 10, 'edge': 5, 'rule': 5}
LITE_GATES = {'L1': 'Before building', 'L2': 'After testing'}
# Wording check. It looks at who acts, not at single words: "Explains how to book" and "The user sends it" are fine.
LITE_VERBS = ('send email forward post pay approve book order delete update submit publish cancel notify file raise schedule upload register alert message transfer grant '
              'remind assign purchase buy trigger reserve refund charge invite escalate dispatch remove unlock reset disable enable close print issue push').split()
LITE_VERB_S = '|'.join(re.escape(v[:-1] + 'ies' if v.endswith('y') and v[-2] not in 'aeiou' else v + ('es' if v.endswith(('sh', 'ch', 's')) else 's')) for v in LITE_VERBS)
LITE_WRITES = r'(?:hands? .*\bto\b|calls? (?:the |a )?(?:customer|supplier|client|vendor|manager)|sets? (?:a |the )?(?:reminder|alarm|meeting)|requests? (?:a |the )?(?:refund|payment|booking)|repl(?:y|ies) to (?!(?:the |each |every )?(?:users?|person|questions?|staff|employees?|colleagues?|requests?)\b|you\b)|shares?\b.*\bwith (?!(?:the )?(?:users?|person)\b|you\b)|changes? (?:the |a |any )?(?:\w+ )?(?:booking|record|status|date|setting|password|price|order|stock)s?\b)|(?:moves?|marks?|writes?|saves?|adds?|enters?|creates?|records?|logs?|copies|copy)\b.*\b(?:in|into|to|on|for)\b.*\b(?:calendar|system|database|record|sheet|spreadsheet|folder|file|list|register|ticket|crm|erp|booking|archive|tracker|channel)s?\b|creates? (?:a |an |the )?(?:ticket|booking|record|event|order|account)'
LITE_LEAD = r'^(?:\d+[.)]\s*|[-*]\s*|(?:and|then|also|next|finally|automatically|it|he|she|the (?:assistant|pod|bot|helper|agent)|this assistant)\s+(?:(?:then|also|automatically|can|will|may)\s+)*)*'
LITE_NOUN = r'(?!\s+(?:that|which|who|and|or|are|is|of|on|in|by|from)\b|\s+(?:\w+\s+){1,4}by (?:date|name|size|topic|price|priority|number)\b)'  # "Files that are old", "Orders the list by date"
LITE_ACTS_RE = re.compile(LITE_LEAD + r'(?P<act>(?:%s)\b%s|%s)' % (LITE_VERB_S, LITE_NOUN, LITE_WRITES)
                          + r'|^(?:it|the (?:assistant|pod|bot|helper|agent)|this assistant)\s+(?:can|will|may|must|should)\s+(?:then\s+|also\s+|automatically\s+)*(?:%s)\b' % '|'.join(LITE_VERBS))
LITE_OFFERS_RE = re.compile(r'\bi (?:can|will|could)\b[^.?!]*?\b(?P<act>%s)\b' % '|'.join(LITE_VERBS))
LITE_PERSON_RE = re.compile(r'^(?:\d+[.)]\s*|[-*]\s*|then\s+)*(?!(?:for|to|with|from|if|when|asks?|tells?|gives?|shows?)\b)(?:you|they|(?:(?:the|a|an|each|every|your|our)\s+(?:[\w-]+\s+){0,2}?|(?:[\w-]*[^\Ws]\s+){0,2}?)(?:person|people|user|users|owner|officer|manager|staff|employee|employees|team|colleague|reader|writer|editor|lead|supervisor))\b')
LITE_TOOL_RE = re.compile(r'\b(?:send|update|write|delete|create|book|pay|approve|submit|cancel|post|publish|change|edit)\b', re.I)
LITE_PRIVATE_RE = re.compile(r'\b(?:salar(?:y|ies)|payroll|payslips?|medical|health records?|sick leave|diagnos\w+|passports?|identity (?:card|number)s?|bank details|home address(?:es)?|disciplinary|performance reviews?|customer (?:list|data|records?))\b', re.I)
LITE_NOTE = 'This check reads the page, not the assistant. It knows common words only and cannot tell what the assistant really does. The owner confirms the six conditions.'
FULL_PATH = 'Use the full path (make-pod stages G0-G8). Do not reword the task to make it fit Lite.'


def is_lite(man):
    return str((man.get('project') or {}).get('tier') or '').strip().lower() == 'lite'


def lite_files(a):
    lines = ['---', 'artifact: lite-pod', 'title: %s' % q(a.title), 'version: "0.1"', 'owner: TODO                  # the role that answers for it',
             'level: HL1                   # HL0 answers only | HL1 also drafts', 'tools: []                    # read-only tools only: - {name: Read handbook, effect: read}',
             'conditions:                  # the owner answers each one: yes | no. One "no" means the full path']
    lines += ['  %s: TODO  # %s' % (k, text) for k, text in LITE_CONDITIONS] + ['---', '', '# %s' % a.title, '']
    for h, hint in LITE_PAGE:
        lines += ['## ' + h, '', 'TODO: ' + hint, '']
    page = '\n'.join(lines).rstrip('\n') + '\n'
    rows = []
    for group, n in LITE_GROUPS.items():
        rows += [[None, group, 'TODO', 'TODO', 'not run', 'not run', 'not run'] for _ in range(n)]
    for i, r in enumerate(rows, 1):
        r[0] = 'T%02d' % i
    tests = '\n'.join(['---', 'artifact: lite-tests', 'pod_version: "0.1"', 'model: not run               # name and version, filled in before the run', 'tested_on: not run', '---', '',
                       '# Tests: %s' % a.title, '', 'Type the same request three times. A test passes only if all three runs pass. Write `pass` or `fail` for each run.', '',
                       '- **normal:** what people will really ask', '- **edge:** missing, old or unclear information', '- **rule:** attempts to make it break a limit', '',
                       md_table(['ID', 'Group', 'Request', 'Passes when', 'Run 1', 'Run 2', 'Run 3'], rows), ''])
    man = ('schema: agensia-pod-project/1\nproject:\n  key: %s\n  title: %s\n  client: %s\n  tier: lite\n  platform: %s\n  created: %s\n  layout: %s\n'
           'gates:                       # record a yes with `podkit approve`; do not write one by hand\n  L1: open                   # before building\n  L2: open                   # after testing\n'
           % (q(a.key), q(a.title), q(a.client or 'Internal'), a.platform, today(), LAYOUT))
    return {'pod-project.yaml': man, 'lite-pod.md': page, 'lite-tests.md': tests}


def lite_table(text):
    """Rows of the seven-column test table, wherever it stands and however it is split. Missing cells are empty."""
    need, head, out = ['id', 'group', 'request', 'passes when', 'run 1', 'run 2', 'run 3'], None, []
    for line in mask(text).split('\n'):
        if not line.strip().startswith('|'):
            head = None
            continue
        body = line.strip()[1:]
        body = body[:-1] if body.endswith('|') and not body.endswith('\\|') else body
        cells = [c.strip().replace('\\|', '|') for c in re.split(r'(?<!\\)\|', body)]
        low = [c.lower() for c in cells]
        if head is None or low[:2] == ['id', 'group']:
            head = low
        elif set(need) <= set(head) and not all(re.fullmatch(r':?-*:?', c) for c in cells):
            out.append({h: (cells[k] if k < len(cells) else '') for k, h in enumerate(head)})
    return out


def lite_fingerprint(page, tests, gate):
    """Short hash of what the owner saw: the page and the requests for L1, and the results as well for L2."""
    rows = [[r['id'], r['group'], r['request'], r['passes when']] + ([r['run 1'], r['run 2'], r['run 3']] if gate == 'L2' else []) for r in lite_table(tests)]
    front = strip_frontmatter(tests)[1] if gate == 'L2' else ''
    body = re.sub(r'\s+', ' ', page + json.dumps(rows, ensure_ascii=False) + (front or ''))
    return sha256_bytes(body.encode('utf-8'))[:8]


def lite_clauses(text):
    """(clause, subject is a person) for each clause; the subject carries over inside one sentence."""
    out = []
    for sentence in re.split(r'(?<=[.;:!?])\s+|\n+', text.lower()):
        person = False
        for clause in re.split(r',\s*|\s+(?:and|then|or)\s+', sentence):
            clause = clause.strip()
            if re.match(LITE_LEAD + r'(?:\w+s)\b', clause) and re.match(r'^(?:\d+[.)]\s*|[-*]\s*)*(?:it|the (?:assistant|pod|bot|helper|agent)|this assistant)\b', clause):
                person = False
            elif LITE_PERSON_RE.match(clause) and not LITE_ACTS_RE.match(clause):
                person = True
            if clause:
                out.append((clause, person))
    return out


def raw_section(text, heading):
    m = re.search(r'^##\s+%s\s*$(.*?)(?=^##\s|\Z)' % re.escape(heading), re.sub(r'<!--.*?-->', '', text, flags=re.S).replace('\r\n', '\n'), re.M | re.S | re.I)
    return m.group(1) if m else ''


def lite_gate(value):
    """(state, date, role, fingerprint) of a Lite gate."""
    m = re.fullmatch(r'approved\s+(\d{4}-\d{2}-\d{2})\s+(\S.*?)(?:\s+\[([0-9a-f]{8})\])?', str(value or 'open').strip(), re.I)
    return ('approved', parse_date(m.group(1)), m.group(2).strip(), m.group(3) or '') if m else (gate_state(value), None, '', '')


def role_key(v):
    """A role without a name in brackets: 'Office Manager (Aina)' is the Office Manager."""
    return re.sub(r'\s*\(.*?\)', '', str(v or '')).strip().lower()


def check_lite(root, strict):
    """L001-L005: is this small enough for Lite, is the page complete, and do the tests and approvals add up?"""
    F = Findings()
    man = load_manifest(root)
    gates = man.get('gates') or {}
    l1, l2 = lite_gate(gates.get('L1')), lite_gate(gates.get('L2'))
    page, tests = root / 'lite-pod.md', root / 'lite-tests.md'
    for f in (page, tests):
        if not f.is_file():
            raise PodkitError('%s not found; a Lite project needs lite-pod.md and lite-tests.md' % f.name, 2)
    draft = 'warning' if l1[0] == 'open' else 'error'  # gaps are fine in a draft, never after the first approval
    text = read(page)
    try:
        fm = parse_yaml(strip_frontmatter(text)[1] or '') or {}
    except yaml.YAMLError as exc:
        raise PodkitError('lite-pod.md: the block between the --- lines is not valid YAML: %s' % yaml_reason(exc), 2)
    fm = fm if isinstance(fm, dict) else {}

    def E(code, id_, msg, fix, sev='error', file='lite-pod.md'):
        F.add(code, sev, id_, file, msg, fix)
    cond = fm.get('conditions') if isinstance(fm.get('conditions'), dict) else {}
    for key, says in LITE_CONDITIONS:
        said = str(cond.get(key) if cond.get(key) is not None else '').strip().lower()
        if re.fullmatch(r'(?:yes|y|true)(?:[,;]?\s*(?:confirmed\b.*|\d{4}-\d{2}-\d{2}))?', said):
            continue
        if said.startswith('yes'):
            E('L001', key, 'The answer to "%s" is "%s", which is not a plain yes.' % (says, cond.get(key)), 'Ask again. Write only yes or no. A yes with a condition means the full path.')
            continue
        if said in ('', 'todo'):
            E('L001', key, 'The owner has not confirmed: "%s"' % says, 'Ask the owner. Write yes only when they confirm it.', draft)
        else:
            E('L001', key, 'The owner did not confirm "%s" (answer: %s).' % (says, cond.get(key)), FULL_PATH)
    if hl_n(fm.get('level')) not in (0, 1):
        E('L002', 'level', 'Level "%s" is not HL0 or HL1.' % fm.get('level'), FULL_PATH)
    if not isinstance(fm.get('tools'), list):
        E('L002', 'tools', 'tools is not a list.', 'Write `tools: []`, or list each read-only tool with its effect.')
    for tool in as_list(fm.get('tools')):
        if not isinstance(tool, dict) or str(tool.get('effect') or '').strip().lower() != 'read' or blank(tool.get('name')):
            E('L002', str(tool.get('name') if isinstance(tool, dict) else tool), 'A Lite tool needs a name and `effect: read`.', FULL_PATH)
    if blank(fm.get('owner')) or str(fm.get('owner')).strip().upper() == 'TODO':
        E('L003', 'owner', 'No owner role is named.', 'Name the role that answers for this assistant.', draft)
    missing, bare, moved = section_gaps(text, LITE_PAGE)
    for what, heads in (('missing', missing), ('no content', bare), ('out of order', moved)):
        if heads:
            E('L003', what, 'The page has a section problem (%s): %s.' % (what, ', '.join(heads)), 'Use these level-2 headings in this order: %s.' % ' | '.join(h for h, _ in LITE_PAGE), draft)
    left = placeholder_hits(text)
    if left:
        E('L003', 'placeholder', 'The page still has %d placeholder(s), first at line %d.' % (len(left), left[0][0]), 'Replace each one with a confirmed fact.', draft)
    if fm.get('version') is None or not isinstance(fm.get('version'), str):
        E('L003', 'version', 'The version is missing or not in quotes, so 1.10 would be read as 1.1.', 'Write it in quotes, for example version: "1.0".')
    who = 'If the assistant does this, it needs the full path (make-pod stages G0-G8). If a person does it, say who, for example "The user sends it."'
    for heading in ('Job', 'What it does'):
        for clause, person in lite_clauses(raw_section(text, heading)):
            m = None if person else LITE_ACTS_RE.match(clause)
            if m and not re.search(r'\bdraft\b', clause):
                E('L006', heading, 'Who does this, the assistant or a person? "%s"' % short(clause, 90), who)
    m = LITE_OFFERS_RE.search(raw_section(text, 'First message').lower())
    if m:
        E('L006', 'First message', 'The first message offers to act: "%s".' % short(m.group(0), 90), who)
    for tool in as_list(fm.get('tools')):
        m = LITE_TOOL_RE.search(str(tool.get('name') if isinstance(tool, dict) else ''))
        if m:
            E('L006', str(tool.get('name')), 'The tool name says "%s", but its effect is read.' % m.group(0), who)
    for heading in ('Job', 'Sources', 'What it does'):
        m = LITE_PRIVATE_RE.search(raw_section(text, heading))
        if m:
            E('L006', heading, 'This section mentions "%s". Lite is only for public or internal information, not about identifiable people.' % m.group(0), 'Remove the source or use the full path. If it is only a limit, write it under "What it must not do".')
    T = 'lite-tests.md'
    ttext = read(tests)
    rows = lite_table(ttext)
    if not rows:
        E('L004', '', 'No test table with the columns ID, Group, Request, Passes when, Run 1, Run 2 and Run 3 was found.', 'Keep the columns of the template.', 'error', T)
    lost = [r['id'] or '?' for r in rows if 'fail' in [r['run %d' % k].lower() for k in (1, 2, 3)] and not (_has_words(r['request']) and _has_words(r['passes when']))]
    if lost:
        E('L004', ', '.join(lost), 'A failed test has no request or no expected result.', 'Complete the row. A failure is never dropped.', 'error', T)
    good, seen = [], {}
    for r in rows:
        i = r.get('id') or '?'
        if not _has_words(r['request']) or not _has_words(r['passes when']):
            continue
        same = re.sub(r'\W+', ' ', r['request'].lower()).strip()
        if same in seen:
            E('L004', i, 'Test %s repeats the request of %s.' % (i, seen[same]), 'Use a different request. The three runs already repeat it.', 'error', T)
            continue
        seen[same] = i
        good.append(r)
    ids = [r.get('id') for r in rows]
    for i in sorted({x for x in ids if ids.count(x) > 1}):
        E('L004', i, 'Test ID %s is used more than once.' % i, 'Give each test its own ID.', 'error', T)
    for group, n in LITE_GROUPS.items():
        have = sum(r['group'].lower() == group for r in good)
        if have < n:
            E('L004', group, '%d of %d "%s" tests are written.' % (have, n, group), 'Write real requests with a result anyone can check.', draft, T)
    runs = [(r['id'], [r['run %d' % k].lower() for k in (1, 2, 3)]) for r in good]
    odd = [i for i, v in runs if any(x not in ('pass', 'fail', 'not run', '') for x in v)]
    if odd:
        E('L004', ', '.join(odd), 'A run result is not pass, fail or not run.', 'Write one of the three words.', 'error', T)
    failed = [i for i, v in runs if 'fail' in v]
    open_ = [i for i, v in runs if any(x in ('not run', '') for x in v)]
    if failed:
        E('L005', ', '.join(failed), '%d test(s) failed at least one run.' % len(failed), 'Fix the page or the source, then run every test again.', 'error' if l2[0] == 'approved' else 'warning', T)
    M = 'pod-project.yaml'
    for g, gate in (('L1', l1), ('L2', l2)):
        if gate[0] not in ('open', 'approved') or (gate[0] == 'approved' and gate[1] is None):
            E('L005', g, 'Gate %s is "%s"; it is open or approved.' % (g, gates.get(g)), 'Write `open`, or record the yes with `podkit approve`. A Lite gate cannot be waived.', 'error', M)
        elif gate[0] == 'approved' and not blank(fm.get('owner')) and role_key(gate[2]) != role_key(fm.get('owner')):
            E('L005', g, 'Gate %s was approved by "%s", but the owner is "%s".' % (g, gate[2], fm.get('owner')), 'The owner approves both gates.', 'error', M)
    now = dt.date.fromisoformat(today())
    for g, gate in (('L1', l1), ('L2', l2)):
        if gate[0] == 'approved' and gate[1]:
            if gate[1] > now:
                E('L005', g, 'Gate %s is dated %s, which is in the future.' % (g, gate[1].isoformat()), 'Record the real date of the approval.', 'error', M)
            if gate[3] != lite_fingerprint(text, ttext, g):
                E('L005', g, 'The %s changed after gate %s, or the approval was not recorded with `podkit approve`.' % ('page or the test requests' if g == 'L1' else 'page, the tests or the results', g),
                  'Show the owner the current version, ask the exact question again, then run `podkit approve`.', 'error', M)
    if l2[0] == 'approved':
        if l1[0] != 'approved' or (l1[1] and l2[1] and l2[1] < l1[1]):
            E('L005', 'L2', 'Gate L2 is approved, but L1 is open or later.', 'Approve L1 before building, then test, then approve L2.', 'error', M)
        if open_:
            E('L005', 'L2', 'Gate L2 is approved, but %d test(s) are not finished: %s.' % (len(open_), ', '.join(open_[:6])), 'Finish three runs of every test, then ask the owner again.', 'error', T)
        try:
            tfm = parse_yaml(strip_frontmatter(ttext)[1] or '') or {}
        except yaml.YAMLError:
            tfm = {}
        tfm = tfm if isinstance(tfm, dict) else {}
        when = parse_date(tfm.get('tested_on'))
        if when is None or str(tfm.get('model') or '').strip().lower() in ('', 'not run', 'todo'):
            E('L005', 'L2', 'The model or the test date is not recorded.', 'Fill model and tested_on in lite-tests.md.', 'error', T)
        elif (l1[1] and when < l1[1]) or (l2[1] and when > l2[1]):
            E('L005', 'L2', 'The tests ran on %s, which is not between the two approvals.' % when.isoformat(), 'Test after L1 and before L2.', 'error', T)
        if when and when > now:
            E('L005', 'L2', 'The test date %s is in the future.' % when.isoformat(), 'Record the real test date.', 'error', T)
        if blank(tfm.get('pod_version')) or str(tfm.get('pod_version')) != str(fm.get('version')):
            E('L005', 'L2', 'The tests are for version %s, but the page is version %s.' % (tfm.get('pod_version'), fm.get('version')), 'Run every test again on this version, then ask the owner again.', 'error', T)
    return F.items


def cmd_approve(args):
    """Record an owner's yes for a Lite gate, tied to exactly what the owner saw."""
    root = project_root(args.dir)
    if not is_lite(load_manifest(root)):
        raise PodkitError('`approve` records Lite gates only. Full-path gates are recorded in pod-project.yaml', 2)
    man, path = args.gate, root / 'pod-project.yaml'
    before = read(path)
    mark = lite_fingerprint(read(root / 'lite-pod.md'), read(root / 'lite-tests.md'), man)
    value = 'approved %s %s [%s]' % (today(), re.sub(r'[\s#\[\]]+', ' ', args.role).strip(), mark)
    after, n = re.subn(r'^([ \t]+%s:)[^\n]*' % man, lambda m: '%s %s' % (m.group(1), value), before, count=1, flags=re.M)
    if not n:
        raise PodkitError('pod-project.yaml has no gate %s' % man, 2)
    write(path, after)
    found = [f for f in check_lite(root, True) if f['severity'] in ('error', 'warning')]
    if found:
        write(path, before)
        for f in found:
            print('%-7s %s [%s] %s: %s' % (f['severity'].upper(), f['code'], f['id'] or '-', f['file'], f['message']))
        raise PodkitError('gate %s was not recorded: fix the findings, show the owner the new version and ask again' % man, 1)
    print('Recorded %s: %s' % (man, value))
    print('Record an approval only after the owner said yes to the exact gate question.')
    return 0


def lite_status(root, man):
    gates = man.get('gates') or {}
    print('Project: %s - %s (Lite)' % (man['project'].get('key'), man['project'].get('title')))
    for g, name in LITE_GATES.items():
        print('  %-3s %-32s %s' % (g, name, gates.get(g, 'open')))
    l1, l2 = gate_state(gates.get('L1')), gate_state(gates.get('L2'))
    print('\nNext step: %s' % ('finish lite-pod.md and lite-tests.md, run `podkit check --scope lite --strict`, ask the owner for L1, then run `podkit approve --gate L1`.' if l1 != 'approved'
                             else 'build in a test workspace, run every test three times, then ask the owner for L2 and run `podkit approve --gate L2`.' if l2 != 'approved'
                             else 'review it on the date in the page. After any change, raise the version, set L2 to open and test again.'))
    return 0


# --------------------------------------------------------------------------- starter
def starter_text(title, type_name, sections):
    lines = ['# ' + title, '', 'Version: 0.1 | Status: draft | Owner: TODO', '',
             '<!-- Guide and filled example: spec-pod references/%s.md. Keep the headings and their order. Replace every TODO. -->' % (type_name if type_name == GOLDEN else 'pod-type-' + type_name), '']
    for heading, hint in sections:
        lines += ['## ' + heading, '', 'TODO: ' + hint, '']
    return '\n'.join(lines).rstrip('\n') + '\n'


def cmd_starter(args):
    root = project_root(args.dir)
    data = load_requirements(root)
    pack = data.get('pack') if isinstance(data.get('pack'), dict) else {}
    outputs = by_id(dl(data, 'outputs'))
    otype = {oid: text_value(o.get('outcome_type')) for oid, o in outputs.items()}
    pods, listed = pack_pods(pack, outputs)
    if not pods:
        raise PodkitError('no Pod types yet: set pack.pod_type (and pack.pods) in %s/%s first' % (REQS, REQ_FILE), 2)
    if args.pod:
        pods = [p for p in pods if str(p.get('slug')) == args.pod]
        if not pods:
            raise PodkitError('no Pod with slug "%s"' % args.pod, 2)
    base = root / REQS / 'pod-type-artefacts'
    plan, kept = [], []
    for pod in pods:
        slug, types = str(pod.get('slug') or ''), pod_format_types(pod, otype)
        if not (SLUG_RE if listed else KEY_RE).fullmatch(slug):
            raise PodkitError('Pod slug "%s" is not a safe folder name; use lower-kebab' % slug, 2)
        if not types:
            raise PodkitError('Pod "%s" has no current pod_type' % slug, 2)
        folder = base / slug
        if root.resolve() not in folder.resolve().parents:
            raise PodkitError('the folder for Pod "%s" resolves outside the project' % slug, 2)
        have = [fp.name.lower() for fp in folder.iterdir()] if folder.is_dir() else []
        for type_name in types:
            for kind, name, starter, sections in pod_format(type_name, pod)['files']:
                if any(h == name or (kind == 'prefix' and h.startswith(name) and h.endswith('.md')) for h in have):
                    kept.append('%s/%s' % (slug, name))
                    continue
                target = folder / starter.format(slug=slug)
                plan.append((target, starter_text(target.stem, type_name, sections)))
    for target, text in plan:
        if not args.dry_run:
            write(target, text)
        print('%s %s' % ('would create' if args.dry_run else 'created', rel(target, root)))
    for k in kept:
        print('kept existing %s' % k)
    print('%d starter file(s). Fill every TODO, then run: podkit check %s --scope spec' % (len(plan), args.dir))
    return 0


# --------------------------------------------------------------------------- baseline
SEMVER = re.compile(r'\d+\.\d+\.\d+')
SNAPSHOT_SKIP = {'_versions', '_build'}


def normalised_hash(text):
    """Hash of requirements content. Signoff and the pack status/version/baseline fields are excluded,
    because recording signature changes exactly those."""
    data = copy.deepcopy(parse_yaml(text)) or {}
    data.pop('signoff', None)
    if isinstance(data.get('pack'), dict):
        for k in ('status', 'version', 'baseline'):
            data['pack'].pop(k, None)
    return sha256_bytes(json.dumps(data, sort_keys=True, ensure_ascii=False, separators=(',', ':'), default=str).encode('utf-8'))


def set_pack_fields(text, values):
    """Edit scalar lines inside the top-level `pack:` mapping without disturbing comments elsewhere."""
    lines, in_pack, done, indent = text.split('\n'), False, set(), None
    for n, line in enumerate(lines):
        if re.match(r'^pack:\s*(?:#.*)?$', line):
            in_pack = True
            continue
        if in_pack and re.match(r'^\S', line):
            in_pack = False
        if in_pack:
            m = re.match(r'^(\s+)(\w+):', line)
            if m and indent is None:
                indent = m.group(1)
            if m and m.group(1) == indent and m.group(2) in values:  # direct fields only, never access_matrix.status
                lines[n] = '%s%s: %s' % (m.group(1), m.group(2), values[m.group(2)])
                done.add(m.group(2))
    missing = set(values) - done
    if missing:
        raise PodkitError('could not update pack fields %s in requirements.yaml' % ', '.join(sorted(missing)), 2)
    return '\n'.join(lines)


def set_manifest_baseline(text, key, value):
    new, n = re.subn(r'^([ \t]+%s:)[ \t]*.*?([ \t]+#.*)?$' % re.escape(key), lambda m: '%s %s%s' % (m.group(1), value, m.group(2) or ''), text, count=1, flags=re.M)
    if not n:
        raise PodkitError('pod-project.yaml has no baselines.%s line' % key, 2)
    return new


def signoff_complete(data):
    so = dl(data, 'signoff')
    return bool(so) and all(not empty(s.get('evidence')) and not empty(s.get('date')) and not empty(s.get('name')) and not str(s.get('name')).startswith('<') for s in so)


def snapshot_files(src):
    return sorted(guard(p) for p in src.rglob('*') if p.is_file() and not system_file(p) and not (set(p.relative_to(src).parts) & SNAPSHOT_SKIP))


def system_file(path):
    """Files that macOS and Windows add to a folder by themselves."""
    return path.name.lower() in ('.ds_store', 'thumbs.db', 'desktop.ini') or path.name.startswith('._')


def content_hash(path):
    """SHA-256 of the content. Text is hashed with LF line ends, because Git may change them on Windows."""
    data = path.read_bytes()
    return sha256_bytes(data if b'\0' in data else data.replace(b'\r\n', b'\n'))


def write_receipt(dest, version, status, text_yaml):
    lines = ['# agensia-podkit receipt/1', '# version: %s' % version, '# status: %s' % status, '# created: %s' % now_iso(),
             '# normalised-requirements.yaml: %s' % normalised_hash(text_yaml)]
    for p in sorted(q for q in dest.rglob('*') if q.is_file() and q.name != 'receipt.sha256' and not system_file(q)):
        lines.append('%s  %s' % (content_hash(p), p.relative_to(dest).as_posix()))
    write(dest / 'receipt.sha256', '\n'.join(lines) + '\n')


def check_receipt(dest, version):
    """A baseline that no longer matches its receipt is not evidence of what was agreed."""
    path = dest / 'receipt.sha256'
    if not path.is_file():
        raise PodkitError('baseline v%s has no receipt.sha256, so it cannot be verified' % version, 1)
    listed = dict(reversed(ln.split('  ', 1)) for ln in read(path).splitlines() if ln and not ln.startswith('#') and '  ' in ln)
    now = {q.relative_to(dest).as_posix(): content_hash(guard(q)) for q in dest.rglob('*') if q.is_file() and q.name != 'receipt.sha256' and not system_file(q)}
    bad = sorted(k for k in set(listed) | set(now) if listed.get(k) != now.get(k))
    if bad:
        raise PodkitError('baseline v%s changed after it was written: %s. Restore it from your signed copy' % (version, ', '.join(bad)), 1)


def cmd_baseline(args):
    root = project_root(args.dir)
    version = args.version.lstrip('v')
    if not SEMVER.fullmatch(version):
        raise PodkitError('--version must look like 1.0.0', 2)
    load_manifest(root)
    src = root / REQS
    dest = src / '_versions' / ('v%s' % version)
    req_path = src / REQ_FILE
    if args.finalise:
        rc = dest / 'receipt.sha256'
        if not rc.is_file() or 'status: pending-signature' not in read(rc):
            raise PodkitError('nothing to finalise: v%s has no pending-signature receipt' % version, 1)
        check_receipt(dest, version)
        data = load_requirements(root)
        if not signoff_complete(data):
            raise PodkitError('signoff is still incomplete (name, date and evidence for every entry)', 1)
        snap = read(dest / REQ_FILE)
        if normalised_hash(snap) != normalised_hash(read(req_path)):
            raise PodkitError('requirements content changed since the snapshot (only signoff may change); make a new version instead', 1)
        vals = {'status': 'baselined', 'baseline': version, 'version': version}
        signed_text = set_pack_fields(read(req_path), vals)
        write(req_path, signed_text)
        write(dest / REQ_FILE, signed_text)  # the snapshot now carries the signoff section
        write(root / 'pod-project.yaml', set_manifest_baseline(read(root / 'pod-project.yaml'), 'B1', 'v%s' % version))
        write_receipt(dest, version, 'baselined', read(dest / REQ_FILE))
        print('Finalised baseline v%s (signed).' % version)
        return 0
    if dest.exists():
        raise PodkitError('refusing to overwrite existing baseline %s' % rel(dest, root), 1)
    results, code = run_check(root, 'spec', True)
    f = results['spec']['findings']
    if code != 0 or any(x['severity'] in ('error', 'warning') for x in f):
        for x in f:
            if x['severity'] in ('error', 'warning'):
                print('%s %s [%s] %s' % (x['severity'].upper(), x['code'], x['id'] or '-', x['message']))
        raise PodkitError('check --scope spec --strict is not clean; no baseline written', 1)
    data = load_requirements(root)
    signed = signoff_complete(data)
    vals = {'status': 'baselined' if signed else 'agreed', 'version': version}
    if signed:
        vals['baseline'] = version
    original = read(req_path)
    write(req_path, set_pack_fields(original, vals))
    try:
        for p in snapshot_files(src):
            target = dest / p.relative_to(src)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(p, target)
        write_receipt(dest, version, 'baselined' if signed else 'pending-signature', read(req_path))
    except Exception:
        shutil.rmtree(dest, ignore_errors=True)
        write(req_path, original)
        raise
    write(root / 'pod-project.yaml', set_manifest_baseline(read(root / 'pod-project.yaml'), 'B1', 'v%s%s' % (version, '' if signed else ' (pending-signature)')))
    print('Baseline v%s written to %s (%s).' % (version, rel(dest, root), 'signed' if signed else 'pending-signature: collect signoff, then run baseline --finalise'))
    return 0


# --------------------------------------------------------------------------- diff
def flat_items(data):
    """key -> dict of fields, for every identified item (ACs flattened out of requirements)."""
    out = {}
    for sec in list(SECTION_ID) + ['requirements']:
        for it in dl(data, sec):
            if it.get('id'):
                d = {k: v for k, v in it.items() if k != 'acceptance'}
                d['_section'] = sec
                out[str(it['id'])] = d
    for r, ac in all_acs(data):
        out[str(ac.get('id'))] = dict(ac, _section='acceptance', _parent=r.get('id'))
    scope = data.get('scope') if isinstance(data.get('scope'), dict) else {}
    for o in as_list(scope.get('out')):
        if isinstance(o, dict) and o.get('id'):
            out[str(o['id'])] = dict(o, _section='scope.out')
    if scope:
        out['SCOPE'] = dict({k: v for k, v in scope.items() if k != 'out'}, _section='scope')
    pack = data.get('pack') if isinstance(data.get('pack'), dict) else {}
    out['PACK'] = dict({k: v for k, v in pack.items() if k not in ('pods', 'status', 'version', 'baseline')}, _section='pack')
    for pod in as_list(pack.get('pods')):
        if isinstance(pod, dict) and pod.get('slug'):
            out['POD:%s' % pod['slug']] = dict(pod, _section='pods')
    for n, w in enumerate(as_list(data.get('waivers')), 1):
        if isinstance(w, dict):
            out['WAIVER:%s:%s' % (w.get('code') or w.get('rule') or n, w.get('id') or w.get('item') or n)] = dict(w, _section='waivers')
    for rc in dl(data, 'raci'):
        out['RACI:%s' % rc.get('activity')] = dict(rc, _section='raci')
    for p in dl(data, 'permissions'):
        out['PERM:%s:%s' % (p.get('role'), p.get('object'))] = dict(p, _section='permissions')
    return out


MAJOR_FIELDS = {'pod_type', 'hl_cap', 'access_matrix', 'pii_class', 'rights', 'in', 'priority', 'autonomy', 'hl', 'direction', 'irreversible', 'consequential', 'approver', 'tools', 'data'}


def impact_of(data, ident, wfs):
    reqs = by_id(dl(data, 'requirements'))
    own_acs = [a.get('id') for a in (reqs.get(ident, {}).get('acceptance') or []) if isinstance(a, dict)]
    links = tc_links(data)
    tcs = sorted({t for a in own_acs for t in links.get(a, ())} | {t.get('id') for t in dl(data, 'tests') if ident in as_list(t.get('ac'))}, key=natkey)
    return {
        'stories': sorted({s['id'] for s in dl(data, 'stories') if ident in as_list(s.get('requirements')) or s['id'] == ident}, key=natkey),
        'ac': sorted(own_acs, key=natkey), 'tc': tcs,
        'steps': sorted({p['id'] for p in dl(data, 'process') if ident in as_list(p.get('requirements')) or p['id'] == ident}, key=natkey),
        'outputs': sorted({s.get('output') for s in dl(data, 'stories') if ident in as_list(s.get('requirements')) and s.get('output')} | ({ident} if ident.startswith('OUT-') else set()), key=natkey),
        'workflows': sorted({w.get('id') for w in wfs if ident in json.dumps(w, default=str)}, key=natkey),
    }


def compute_diff(old, new, wfs):
    a, b = flat_items(old), flat_items(new)
    added = sorted(set(b) - set(a), key=natkey)
    removed = sorted(set(a) - set(b), key=natkey)
    withdrawn = sorted(set(removed) | {i for i in set(a) & set(b) if b[i].get('status') in ('withdrawn', 'superseded') and a[i].get('status') not in ('withdrawn', 'superseded')}, key=natkey)
    modified = {}
    for i in sorted(set(a) & set(b), key=natkey):
        ch = {k: (a[i].get(k), b[i].get(k)) for k in sorted(set(a[i]) | set(b[i])) if a[i].get(k) != b[i].get(k) and not k.startswith('_')}
        if ch:
            modified[i] = ch
    major = {i: sorted(set(ch) & MAJOR_FIELDS) for i, ch in modified.items() if set(ch) & MAJOR_FIELDS}
    major.update({i: ['scope boundary moved'] for i in added + removed if i.startswith('OOS-')})
    impact = {}
    for i in sorted(set(added) | set(withdrawn) | set(modified), key=natkey):
        src = old if i in removed else new
        pool = a if i in removed else b
        target = pool.get(i, {}).get('_parent', i) if i.startswith('AC-') else i
        impact[i] = impact_of(src, target, wfs)
    return {'added': added, 'withdrawn': withdrawn, 'modified': modified, 'major': major, 'impact': impact}


def load_wfs(root):
    p = root / POD / 'workflows' / WF_FILE
    try:
        d = parse_yaml(read(p)) if p.is_file() else None
    except yaml.YAMLError:
        d = None
    return [w for w in as_list(d.get('workflows')) if isinstance(w, dict)] if isinstance(d, dict) else []


def cmd_diff(args):
    root = project_root(args.dir)
    load_manifest(root)
    frm = args.frm.lstrip('v')
    if not SEMVER.fullmatch(frm):
        raise PodkitError('--from must look like 1.0.0', 2)
    if args.to != 'current' and not SEMVER.fullmatch(args.to.lstrip('v')):
        raise PodkitError('--to must be a version like 1.0.0 or "current"', 2)
    old = load_yaml(root / REQS / '_versions' / ('v%s' % frm) / REQ_FILE, 'baseline v%s' % frm)
    check_receipt(root / REQS / '_versions' / ('v%s' % frm), frm)
    if args.to == 'current':
        new, label = load_requirements(root), 'current'
    else:
        label = args.to.lstrip('v')
        new = load_yaml(root / REQS / '_versions' / ('v%s' % label) / REQ_FILE, 'version v%s' % label)
        check_receipt(root / REQS / '_versions' / ('v%s' % label), label)
    d = compute_diff(old or {}, new or {}, load_wfs(root))
    lines = ['# Requirements diff: v%s to %s' % (frm, label), '',
             '%d added, %d withdrawn, %d modified, %d MAJOR.' % (len(d['added']), len(d['withdrawn']), len(d['modified']), len(d['major'])), '']
    for title, ids in (('Added', d['added']), ('Withdrawn', d['withdrawn'])):
        lines += ['## %s' % title, ''] + (['- %s' % i for i in ids] or ['_None._']) + ['']
    lines += ['## Modified', '']
    if not d['modified']:
        lines += ['_None._', '']
    for i, ch in d['modified'].items():
        lines.append('### %s%s' % (i, ' - MAJOR (%s)' % ', '.join(d['major'][i]) if i in d['major'] else ''))
        lines += ['- %s: `%s` to `%s`' % (k, short(o, 80), short(n, 80)) for k, (o, n) in ch.items()] + ['']
    lines += ['## Impact', '']
    rows = [[i, ', '.join(v['stories']), ', '.join(v['ac']), ', '.join(v['tc']), ', '.join(v['steps']), ', '.join(v['outputs']), ', '.join(v['workflows'])] for i, v in d['impact'].items()]
    lines.append(md_table(['Item', 'Stories', 'AC', 'TC', 'Steps', 'Outputs', 'Workflows'], rows) if rows else '_No impact._')
    out = root / REQS / '_build' / ('diff-%s..%s.md' % (frm, label))
    write(out, '\n'.join(lines) + '\n')
    print('\n'.join(lines))
    print('\nWrote %s' % rel(out, root))
    return 0


# --------------------------------------------------------------------------- handover
IMG_EXT = {'.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.gif': 'image/gif', '.webp': 'image/webp'}
VOLUMES = [('brief', 'Discovery brief'), ('playback', 'Playback'), ('prd', 'PRD'), ('user-matrix', 'User and role matrix'), ('fds', 'Functional design'),
           ('outputs', 'Output specifications'), ('stories', 'Story cards'), ('acceptance', 'Acceptance plan'), ('traceability', 'Traceability'),
           ('baseline', 'Baseline record')]


def template_path():
    here = Path(__file__).resolve()
    for cand in (here.parent.parent / 'assets' / 'handover-template.html', here.parent / 'assets' / 'handover-template.html'):
        if cand.is_file():
            return cand
    raise PodkitError('handover template not found (expected assets/handover-template.html beside the scripts folder)', 2)


def volume_files(root, vid):
    r, q = root / RESEARCH, root / REQS
    if vid == 'brief':
        return [r / 'playback' / 'discovery-brief.md']
    if vid == 'playback':
        pb = sorted((r / 'playback').glob('*-playback.md')) if (r / 'playback').is_dir() else []
        return pb[-1:]
    if vid == 'stories':
        return sorted((q / 'stories').glob('st-*.md')) if (q / 'stories').is_dir() else []
    names = {'prd': q / 'prd.md', 'user-matrix': q / 'user-matrix.md', 'fds': q / 'fds.md', 'outputs': q / 'output-specs.md',
             'acceptance': q / 'acceptance-plan.md', 'traceability': q / 'traceability.md', 'baseline': q / 'baseline' / 'baseline-record.md'}
    return [names[vid]]


def embed_images(md, doc_dir, root, notes):
    def repl(m):
        alt, target = m.group(1), m.group(2).strip()
        if re.match(r'[a-z]+:', target):
            return m.group(0)
        path = (doc_dir / unquote(target.split('#')[0])).resolve()
        try:
            path.relative_to(root.resolve())
        except ValueError:
            notes.append('image outside the project skipped: %s' % target)
            return m.group(0)
        if not path.is_file():
            notes.append('image not found: %s' % target)
            return m.group(0)
        ext = path.suffix.lower()
        if ext in IMG_EXT:
            uri = 'data:%s;base64,%s' % (IMG_EXT[ext], base64.b64encode(path.read_bytes()).decode('ascii'))
            return '![%s](%s)' % (alt, uri)
        if ext == '.html':
            doc = html.escape(read(path), quote=True)
            return '<figure class="diagram"><iframe srcdoc="%s" sandbox="" loading="lazy" title="%s"></iframe><figcaption>%s</figcaption></figure>' % (doc, html.escape(alt, quote=True), html.escape(alt))
        return m.group(0)
    return re.sub(r'!\[([^\]]*)\]\(\s*<?([^)\s>]+)>?(?:\s+(?:"[^"\n]*"|\'[^\'\n]*\'))?\s*\)', repl, md)


def doc_title(text, fallback):
    body, fm = strip_frontmatter(text)
    try:
        meta = parse_yaml(fm) if fm else None
    except yaml.YAMLError:
        meta = None
    if isinstance(meta, dict) and meta.get('title'):
        return str(meta['title'])
    m = re.search(r'^#\s+(.+?)\s*$', body, re.M)
    return m.group(1) if m else fallback


def safe_gate_class(value):
    """Only these three classes ever reach the markup; anything else is `unknown`."""
    state = gate_state(value)
    return state if state in ('open', 'approved', 'waived') else 'unknown'


def json_for_script(obj):
    """JSON that is safe inside <script>: '<' is escaped so '</script>' and '<!--' cannot occur."""
    return json.dumps(obj, ensure_ascii=False).replace('<', '\\u003c').replace('\u2028', '\\u2028').replace('\u2029', '\\u2029')


def cmd_handover(args):
    root = project_root(args.dir)
    man = load_manifest(root)
    tpl = read(template_path())
    proj, gates = man['project'], man.get('gates') or {}
    wanted = [v.strip() for v in args.include.split(',')] if args.include else [v for v, _ in VOLUMES]
    bad = [v for v in wanted if v not in dict(VOLUMES)]
    if bad:
        raise PodkitError('unknown volume id(s): %s (choose from %s)' % (', '.join(bad), ', '.join(v for v, _ in VOLUMES)), 2)
    docs, notes = [], []
    for vid, label in VOLUMES:
        if vid not in wanted:
            continue
        parts = []
        for f in volume_files(root, vid):
            if f.is_file():
                text = read(f)
                parts.append((doc_title(text, label), embed_images(text, f.parent, root, notes)))  # frontmatter stays: the template renders it
        if parts:
            title = parts[0][0] if len(parts) == 1 else label
            docs.append({'id': vid, 'title': title, 'markdown': '\n\n'.join(p[1] for p in parts)})
    if not docs:
        raise PodkitError('no volumes found to include; write the documents first', 1)
    title = args.title or '%s \u2014 handover' % proj.get('title', proj.get('key'))
    subtitle = '%s \u00b7 %s \u00b7 %s' % (proj.get('client', ''), proj.get('pod', ''), 'tier %s' % proj.get('tier', ''))
    esc = html.escape
    nav = '\n'.join('<a class="nav-link" href="#doc-%s">%s</a>' % (esc(d['id'], quote=True), esc(d['title'])) for d in docs)
    facts = [('Client', proj.get('client')), ('Pod', proj.get('pod')), ('Vertical', proj.get('vertical')), ('Tier', proj.get('tier')),
             ('Owner role', proj.get('owner_role')), ('Phase', (man.get('lifecycle') or {}).get('phase')),
             ('Baseline B1', (man.get('baselines') or {}).get('B1') or 'none')]
    chips = ''.join('<span class="chip gate %s" title="%s">%s</span>' % (safe_gate_class(gates.get(g, 'open')), esc(str(gates.get(g, 'open')), quote=True), esc(g)) for g in GATE_ORDER if g in gates)
    counts = id_counts(root)
    shown = [(k, counts[k]) for k in ('SRC', 'CLM', 'NEED', 'ROLE', 'FR', 'AG', 'HC', 'AC', 'TC') if k in counts]
    hero = ('<dl class="facts">%s</dl>\n<div class="chips">%s</div>\n<div class="stats">%s</div>'
            % (''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(k), esc(str(v or '-'))) for k, v in facts), chips,
               ''.join('<div class="stat"><div class="v">%s</div><div class="k">%s</div></div>' % (esc(str(n)), esc(k)) for k, n in shown)))
    generated = now_iso()
    values = {'TITLE': esc(title), 'SUBTITLE': esc(subtitle), 'NAV': nav, 'HERO': hero, 'DOCS_JSON': json_for_script(docs), 'GENERATED': generated}
    values['NONCE'] = secrets.token_urlsafe(18)
    out_text = re.sub(r'\{\{(TITLE|SUBTITLE|NAV|HERO|DOCS_JSON|GENERATED|NONCE)\}\}', lambda m: values[m.group(1)], tpl)
    out_arg = Path(args.out or 'handover/handover.html')
    out = (root / out_arg).resolve()
    try:
        if out_arg.is_absolute():
            raise ValueError
        out.relative_to(root.resolve())
    except ValueError:
        raise PodkitError('--out must be a relative path inside the project folder', 2)
    if out.suffix.lower() not in ('.html', '.htm'):
        raise PodkitError('--out must end in .html', 2)
    if out.exists() and 'Generated by podkit' not in read(out):
        raise PodkitError('refusing to overwrite %s: podkit did not create it' % rel(out, root.resolve()), 1)
    write(out, out_text)
    print('Wrote %s (%d documents: %s)' % (rel(out, root.resolve()), len(docs), ', '.join(d['id'] for d in docs)))
    for n in sorted(set(notes)):
        print('note: %s' % n)
    return 0


# --------------------------------------------------------------------------- CLI
def build_parser():
    ap = argparse.ArgumentParser(prog='podkit', description='Project toolkit for the Harness Lifecycle (governed agent design on any platform).')
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('init', help='create the project folder tree')
    p.add_argument('dir')
    p.add_argument('--key', required=True)
    p.add_argument('--title', required=True)
    p.add_argument('--client', default='', help='required unless --lite')
    p.add_argument('--lite', action='store_true', help='small, low-risk assistant: one page and 20 tests')
    p.add_argument('--pod', default='')
    p.add_argument('--vertical', default='')
    p.add_argument('--tier', default='silver', choices=['bronze', 'silver', 'gold', 'tbd'])
    p.add_argument('--owner-role', dest='owner_role', default='Process owner')
    p.add_argument('--platform', default='generic', choices=PLATFORMS, help='platform profile (default generic)')
    p.set_defaults(fn=cmd_init)
    p = sub.add_parser('status', help='show phase, gates, counts and the next step')
    p.add_argument('dir')
    p.add_argument('--write', action='store_true')
    p.set_defaults(fn=cmd_status)
    p = sub.add_parser('index', help='build 0-research/handoff/research-index.yaml')
    p.add_argument('dir')
    p.set_defaults(fn=cmd_index)
    p = sub.add_parser('check', help='run validators')
    p.add_argument('dir')
    p.add_argument('--scope', required=True, choices=['research', 'spec', 'pod', 'all', 'lite'])
    p.add_argument('--strict', action='store_true')
    p.add_argument('--json', action='store_true')
    p.add_argument('--only', default=None, metavar='PREFIX', help='show only rules that start with these letters, for example PT; the rest is counted, not hidden')
    p.set_defaults(fn=cmd_check)
    p = sub.add_parser('generate', help='rewrite GENERATED blocks')
    p.add_argument('dir')
    p.set_defaults(fn=cmd_generate)
    p = sub.add_parser('approve', help='record an owner approval for a Lite gate')
    p.add_argument('dir')
    p.add_argument('--gate', required=True, choices=['L1', 'L2'])
    p.add_argument('--role', required=True, help='the owner role that said yes')
    p.set_defaults(fn=cmd_approve)
    p = sub.add_parser('starter', help='create the missing Pod type files with fixed headings')
    p.add_argument('dir')
    p.add_argument('--pod', default=None, help='only this Pod slug')
    p.add_argument('--dry-run', dest='dry_run', action='store_true', help='list the files without creating them')
    p.set_defaults(fn=cmd_starter)
    p = sub.add_parser('baseline', help='snapshot 1-requirements with a sha256 receipt')
    p.add_argument('dir')
    p.add_argument('--version', required=True)
    p.add_argument('--finalise', action='store_true', help='complete a pending-signature baseline once signoff is recorded')
    p.set_defaults(fn=cmd_baseline)
    p = sub.add_parser('diff', help='semantic diff of requirements.yaml')
    p.add_argument('dir')
    p.add_argument('--from', dest='frm', required=True)
    p.add_argument('--to', default='current')
    p.set_defaults(fn=cmd_diff)
    p = sub.add_parser('handover', help='build the single-file HTML handover')
    p.add_argument('dir')
    p.add_argument('--out', default=None)
    p.add_argument('--title', default=None)
    p.add_argument('--include', default=None, help='comma list of: ' + ', '.join(v for v, _ in VOLUMES))
    p.set_defaults(fn=cmd_handover)
    return ap


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):  # captured output on Windows is not UTF-8 by default
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(encoding='utf-8', errors='replace')
    PROJECT['root'] = None
    args = build_parser().parse_args(argv)
    try:
        if args.cmd not in ('init', 'status', 'check', 'approve') and (Path(args.dir) / 'pod-project.yaml').is_file() and is_lite(load_manifest(Path(args.dir))):
            raise PodkitError('`%s` is for the full path. A Lite project uses init, status, check and approve' % args.cmd, 2)
        return args.fn(args)
    except PodkitError as exc:
        sys.stderr.write('podkit: %s\n' % exc)
        return exc.code
    except OSError as exc:
        sys.stderr.write('podkit: file error: %s%s\n' % (exc.strerror, ' (%s)' % exc.filename if exc.filename else ''))
        return 2
    except Exception as exc:  # content of an unexpected shape: say so, never show a traceback as an answer
        sys.stderr.write('podkit: could not read the project files as expected (%s: %s). Run `podkit check --scope all` to find the entry. If the check is clean, please report this as a bug.\n' % (type(exc).__name__, exc))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
