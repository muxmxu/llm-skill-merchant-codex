#!/usr/bin/env python3
"""Wait for a bus task signal. All findings require RA review."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
from urllib.parse import urlsplit

ENV = dict(os.environ, GIT_TERMINAL_PROMPT='0', GIT_ALLOW_PROTOCOL='file:https:ssh',
           GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull)


def git(repo, *args):
    return subprocess.run(['git', '-c', 'protocol.ext.allow=never', '-C', str(repo), *args],
                          check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          timeout=180 if args[0] == "fetch" else 60, env=ENV).stdout


def emit(event, **values):
    print(json.dumps({'event': event, **values}), flush=True)


STATES = r'(received|accepted|in_progress|paused|superseded|completed|blocked|cancelled)'


REVISION = re.compile(r'(?i)(?:^|[;,(，；（·]|\s)(?:revision|修订(?:版)?)\s*[:：=]?\s*`?(\d+)`?(?=\s|[;,.，。；)`）]|$)')
TERMINAL = {'completed', 'blocked', 'cancelled', 'paused', 'superseded'}


def signals(content, revision):
    states, reports = [], []
    in_log = in_report = False
    fence = None
    for line in content.splitlines():
        marker = re.match(r'^ {0,3}(`{3,}|~{3,})', line)
        if marker:
            token = marker.group(1)
            if fence is None:
                fence = token
            elif token[0] == fence[0] and len(token) >= len(fence) and not line[marker.end():].strip():
                fence = None
            continue
        if fence is not None:
            continue
        heading = re.match(r'^ {0,3}(#{1,6})(?:[ \t]+|$)(.*?)\s*#*\s*$', line)
        if heading:
            depth = len(heading.group(1))
            title = heading.group(2).strip().lower()
            in_log = depth == 2 and title in ('log', 'executor acknowledgement log')
            # A report may end with an explicit status below several subsections.
            report = re.search(r'(?:\b(?:completion|executor) report\b|执行报告|完成报告)', title)
            if depth <= 2 or report:
                rev = REVISION.search(title)
                in_report = bool(report and rev and int(rev[1]) == revision)
                if in_report:
                    reports.append(line)
            continue
        if not (in_log or in_report):
            continue
        entry = re.match(r'^ {0,3}[-*]\s+(?:state[:：]\s*`?' + STATES +
                         r'`?(?:\s*[;,；，]|\s+)|`?' + STATES + r'`?\s*[:：—–-])', line, re.I)
        rev = REVISION.search(line)
        if entry and rev and int(rev.group(1)) == revision:
            states.append((entry.group(1) or entry.group(2)).lower())
    return states, reports


def acknowledgement_states(content, revision):
    return signals(content, revision)[0]


def supported_remote(url):
    if not url or url.startswith('-') or '::' in url or any(c.isspace() or ord(c) < 32 for c in url):
        return False
    # Git interprets host:path as SSH before URL parsing. Restrict both parts
    # to unambiguous non-option tokens; no remote helpers or shell syntax.
    if '://' not in url and re.fullmatch(r'(?:[A-Za-z0-9_][A-Za-z0-9_.-]*@)?[A-Za-z0-9_][A-Za-z0-9_.-]*:(?:/|~|[A-Za-z0-9_])[A-Za-z0-9_./~+-]*', url):
        return True
    parsed = urlsplit(url)
    if parsed.scheme:
        return parsed.scheme in ('file', 'https', 'ssh') and (parsed.scheme == 'file' or bool(parsed.hostname) and not parsed.hostname.startswith('-'))
    return ':' not in url

def observe(repo, ref, task, task_id, revision):
    commit = git(repo, 'rev-parse', '--verify', ref + '^{commit}').decode().strip()
    content = git(repo, 'show', commit + ':' + task).decode('utf-8', 'replace')
    # Metadata must match; historical status in metadata is not an acknowledgement.
    meta = content[:content.find('\n## ', content.find('\n## ') + 1)] if content.count('\n## ') >= 2 else content
    def field(name):
        m = re.search(r'(?im)^\s*(?:[-*]\s*)?(?:\*\*)?' + name + r'(?:\*\*)?:\s*`?([^`\s]+)', meta)
        return m.group(1) if m else None
    if field('task_id') != task_id or field('revision') != str(revision):
        raise ValueError('task metadata does not match requested task and revision')
    states, reports = signals(content, revision)
    return {'commit': commit, 'blob': git(repo, 'rev-parse', commit + ':' + task).decode().strip(),
            'states': states, 'reports': reports}


def plain_path(value):
    return all(p and p not in ('.', '..') and p.casefold() != '.git'
               for p in value.split('/')) and not value.startswith(('-', ':'))


def collect(source, commit, task, delivery, inbox):
    """Export regular blobs of exactly the observed tree, without checkout or filters."""
    raw = git(source, '--literal-pathspecs', 'ls-tree', '-rz', commit, '--', task, delivery)
    files = {}
    for item in raw.split(b'\0'):
        if not item:
            continue
        info, name = item.decode().split('\t', 1)
        mode, kind, oid = info.split()
        if (kind != 'blob' or mode not in ('100644', '100755') or not plain_path(name)
                or not (name == task or name.startswith(delivery + '/'))):
            raise ValueError('unsafe delivery entry')
        files[name] = oid
    if task not in files or len(files) < 2:
        raise ValueError('missing task file or empty delivery')
    inbox.mkdir(mode=0o700, parents=True, exist_ok=True)
    target = inbox / commit
    if target.exists():
        raise FileExistsError('delivery destination exists')
    with tempfile.TemporaryDirectory(dir=inbox) as tmp, tempfile.TemporaryFile() as stream:
        # Batch output goes to a temporary file so peak memory is independent of delivery size.
        subprocess.run(['git', '-C', str(source), 'cat-file', '--batch'], check=True,
                       input=''.join(oid+'\n' for oid in files.values()).encode(),
                       stdout=stream, timeout=180, env=ENV)
        stream.seek(0)
        for name, oid in files.items():
            actual, kind, size = stream.readline().decode().split()
            if actual != oid or kind != 'blob':
                raise ValueError('unexpected delivery object')
            path = Path(tmp) / name
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open('xb') as out:
                left = int(size)
                while left:
                    chunk = stream.read(min(left, 1 << 20))
                    if not chunk:
                        raise ValueError('truncated delivery')
                    out.write(chunk)
                    left -= len(chunk)
            if stream.read(1) != b'\n':
                raise ValueError('invalid delivery record')
        Path(tmp).rename(target)
    return {'directory': str(target), 'files': len(files)-1}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo', required=True); p.add_argument('--ref', required=True)
    p.add_argument('--task', required=True); p.add_argument('--task-id', required=True)
    p.add_argument('--revision', type=int, required=True)
    p.add_argument('--baseline', required=True, help='last RA-reviewed commit, never advanced automatically')
    p.add_argument('--state', required=True, help='private lock path outside checkout')
    p.add_argument('--fetch', help='explicitly approved existing remote name')
    p.add_argument('--deliverables', help='task-specific directory relative to the bus root')
    p.add_argument('--inbox', type=Path, help='private destination outside the checkout')
    p.add_argument('--interval', type=float, default=900); p.add_argument('--deadline', type=float, default=3600)
    p.add_argument('--ack-timeout', type=float, default=900); p.add_argument('--once', action='store_true')
    a = p.parse_args()
    if (a.interval <= 0 or a.deadline <= 0 or a.ack_timeout <= 0 or a.revision < 1 or
        a.ref.startswith('-') or a.baseline.startswith('-') or a.task.startswith('/') or
        '..' in Path(a.task).parts or ':' in a.task): p.error('invalid arguments')
    repo = Path(a.repo).resolve(); raw_state = Path(os.path.abspath(a.state)); state = raw_state.parent.resolve() / raw_state.name
    if bool(a.deliverables) != bool(a.inbox):
        p.error('specify --deliverables and --inbox together')
    if a.inbox:
        a.inbox = a.inbox.resolve()
        if (not plain_path(a.task) or not plain_path(a.deliverables) or a.inbox == repo
                or repo in a.inbox.parents or a.task.startswith(a.deliverables + '/')):
            p.error('unsafe delivery paths')
    if state == repo or repo in state.parents or raw_state.is_symlink(): p.error('invalid private lock path')
    state.parent.mkdir(parents=True, exist_ok=True)
    lock = Path(str(state) + '.lock')
    try: lock.mkdir(mode=0o700)
    except FileExistsError:
        emit('error', message='watcher lock exists; check owner before manual recovery'); return 1
    try:
        (lock / 'owner.json').write_text(json.dumps({'pid': os.getpid(), 'host': __import__('socket').gethostname()}))
        started = time.monotonic()
        with tempfile.TemporaryDirectory() as tmp:
            source = repo; ref = a.ref
            if a.fetch:
                if a.fetch.startswith('-') or a.fetch not in git(repo, 'remote').decode().splitlines(): raise ValueError('remote must be an existing remote name')
                url = git(repo, 'remote', 'get-url', a.fetch).decode().strip()
                if not supported_remote(url):
                    raise ValueError('unsupported remote transport')
                subprocess.run(['git', 'init', '--bare', tmp], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=ENV)
                source = Path(tmp); ref = 'refs/watch/current'
                if not a.ref.startswith('refs/heads/'): raise ValueError('fetch requires a full branch ref')
            # The reviewed commit is resolved from the local bus, never from a mutable checkpoint.
            base_blob = git(repo, 'rev-parse', '--verify', a.baseline + ':' + a.task).decode().strip()
            acknowledged = False
            while True:
                try:
                    if a.fetch: git(source, 'fetch', '--depth=1', '--no-tags', '--no-write-fetch-head', '--', url, '+' + a.ref + ':refs/watch/current')
                    current = observe(source, ref, a.task, a.task_id, a.revision)
                    acknowledged |= bool(current['states'])
                    last = current['states'][-1] if current['states'] else None
                    if a.inbox and last == 'completed':
                        try:
                            result = collect(source, current['commit'], a.task, a.deliverables, a.inbox)
                        except (OSError, ValueError, subprocess.SubprocessError):
                            emit('error', message='completed but delivery copy failed', commit=current['commit'])
                            return 1
                        emit('delivered', **result, **current)
                        return 0
                    if not a.inbox and current['blob'] != base_blob:
                        emit('change', **current); return 0
                    if current['reports'] or last in TERMINAL:
                        emit('attention', **current); return 0
                    emit('heartbeat', **current)
                except (subprocess.SubprocessError, OSError, ValueError):
                    emit('error', message='poll failed; verify task identity, ref, remote and connectivity')
                    return 1
                if a.once: return 0
                elapsed = time.monotonic() - started
                if not acknowledged and elapsed >= a.ack_timeout:
                    emit('ack_timeout'); return 2
                if elapsed >= a.deadline:
                    emit('deadline'); return 2
                remaining = min(a.deadline - elapsed, a.ack_timeout - elapsed if not acknowledged else a.deadline - elapsed)
                time.sleep(min(a.interval, max(0, remaining)))
    finally:
        (lock / 'owner.json').unlink(missing_ok=True); lock.rmdir()


if __name__ == '__main__':
    try: sys.exit(main())
    except (OSError, ValueError, subprocess.SubprocessError):
        emit('error', message='setup failed; check arguments and repository'); sys.exit(1)
