import json
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / 'plugins/human-ai-research-assistant-kit/skills/research-assistant/scripts/bus_watch.py'

class WatchTest(unittest.TestCase):
    def test_wait_and_recovery(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); repo = root / 'repo'; repo.mkdir()
            def git(*args): return subprocess.run(['git', '-C', str(repo), *args], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            git('init'); git('config', 'user.email', 'fixture@example.invalid'); git('config', 'user.name', 'Fixture')
            task = repo / 'task.md'
            task.write_text('# Task\n\n## Metadata\n**task_id**: `example`\nrevision: `2`\n- status: `completed`\n\n## Log\n- state: `completed`; revision: `1`\n## Completion report (revision 1)\n')
            git('add', 'task.md'); git('commit', '-m', 'fixture')
            base = git('rev-parse', 'HEAD').stdout.decode().strip()
            cmd = ['python3', str(SCRIPT), '--repo', str(repo), '--ref', 'HEAD', '--task', 'task.md', '--task-id', 'example', '--revision', '2', '--baseline', base, '--state', str(root / 'state')]
            out = subprocess.run(cmd + ['--ack-timeout', '.1', '--interval', '.05', '--deadline', '1'], capture_output=True, text=True)
            events = [json.loads(x) for x in out.stdout.splitlines()]; self.assertEqual(events[-1]['event'], 'ack_timeout'); self.assertEqual(events[0]['states'], [])
            proc = subprocess.Popen(cmd + ['--interval', '.1', '--deadline', '3', '--ack-timeout', '2'], stdout=subprocess.PIPE, text=True)
            self.assertEqual(json.loads(proc.stdout.readline())['event'], 'heartbeat')
            task.write_text(task.read_text().replace('## Completion report (revision 1)', '- state: `received`; revision: `2`\n## Completion report (revision 1)') + '## Completion report (revision 2)\n')
            git('add', 'task.md'); git('commit', '-m', 'update')
            rest, _ = proc.communicate(timeout=5); self.assertEqual(json.loads(rest.splitlines()[-1])['event'], 'change')
            event = json.loads(subprocess.check_output(cmd + ['--once'])); self.assertEqual(event['event'], 'change'); self.assertEqual(event['states'], ['received']); self.assertEqual(len(event['reports']), 1)
            self.assertEqual(json.loads(subprocess.check_output(cmd + ['--once']))['event'], 'change')
            git('remote', 'add', 'fixture', str(repo)); branch = git('branch', '--show-current').stdout.decode().strip()
            remote = cmd.copy(); remote[remote.index('HEAD')] = 'refs/heads/' + branch
            self.assertEqual(json.loads(subprocess.check_output(remote + ['--fetch', 'fixture', '--once']))['event'], 'change')
            (root / 'state.lock').mkdir(); self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)

class FormatTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import importlib.util
        spec = importlib.util.spec_from_file_location('bus_watch', SCRIPT)
        cls.watch = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.watch)

    def test_structural_acknowledgements(self):
        content = """# Task
## Objective
- state: received; revision: 1
## Executor acknowledgement log
- received: 2026-12-19T08:55:04+09:00; revision 1; baseline abc
- `accepted` — 2026-12-20T18:07:13+09:00; revision 1; baseline abc
- in_progress: 2026-12-20; revision 2
- Example: `state: blocked; revision: 1`
```markdown
- state: completed; revision: 1
## Log
- state: paused; revision: 1
```
## Other
- state: cancelled; revision: 1
## Log
- state: `in_progress` revision: `1`
"""
        self.assertEqual(self.watch.acknowledgement_states(content, 1), ['received', 'accepted', 'in_progress'])
        self.assertEqual(self.watch.acknowledgement_states(content, 2), ['in_progress'])
        self.assertEqual(self.watch.acknowledgement_states('## Objective\n- state: received; revision: 1', 1), [])

    def test_fence_suffix_and_heading_boundaries(self):
        fenced = "## Executor acknowledgement log\n```markdown\n```inner\n- state: received; revision: 1\n```\n"
        self.assertEqual(self.watch.acknowledgement_states(fenced, 1), [])
        for level in range(1, 7):
            content = "## Log\n" + "#" * level + " Notes\n- state: received; revision: 1\n"
            self.assertEqual(self.watch.acknowledgement_states(content, 1), [], level)
        content = "## Log\n~~~text\n~~~inner\n- state: received; revision: 1\n~~~  \n- state: accepted; revision: 1\n"
        self.assertEqual(self.watch.acknowledgement_states(content, 1), ['accepted'])

    def test_transport_allowlist(self):
        for remote in ('host:repo.git', 'user@host:/tmp/repo.git', 'ssh://host/repo', 'https://host/repo', '/tmp/repo.git'):
            self.assertTrue(self.watch.supported_remote(remote), remote)
        for remote in ('-host:path', 'user@-host:path', 'host:-option', 'host:path;command', 'ext::command', 'git://host/repo', 'host:path with space'):
            self.assertFalse(self.watch.supported_remote(remote), remote)

    def test_scp_transport_attempts_fetch_without_contacting_remote(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); repo = root / 'repo'; repo.mkdir()
            def git(*args): return subprocess.run(['git', '-C', str(repo), *args], check=True, capture_output=True)
            git('init'); git('config', 'user.email', 'fixture@example.invalid'); git('config', 'user.name', 'Fixture')
            (repo / 'task.md').write_text('# Task\n## Metadata\ntask_id: example\nrevision: 1\n## Objective\n- state: received; revision: 1\n')
            git('add', 'task.md'); git('commit', '-m', 'fixture')
            base = git('rev-parse', 'HEAD').stdout.decode().strip()
            git('remote', 'add', 'fixture', 'user@fixture:repo.git')
            branch = git('branch', '--show-current').stdout.decode().strip()
            fake = root / 'ssh'; marker = root / 'called'
            fake.write_text('#!/bin/sh\nprintf called > "' + str(marker) + '"\nexit 1\n'); fake.chmod(0o755)
            import os
            env = dict(os.environ, GIT_SSH=str(fake), GIT_SSH_VARIANT='ssh')
            cmd = ['python3', str(SCRIPT), '--repo', str(repo), '--ref', 'refs/heads/' + branch, '--task', 'task.md', '--task-id', 'example', '--revision', '1', '--baseline', base, '--state', str(root / 'state'), '--fetch', 'fixture', '--once']
            result = subprocess.run(cmd, capture_output=True, text=True, env=env)
            self.assertNotEqual(result.returncode, 0)
            self.assertTrue(marker.exists())
            self.assertEqual(json.loads(result.stdout)['message'], 'poll failed; verify task identity, ref, remote and connectivity')

    def test_localized_report_and_status(self):
        content = """# Task
## Executor acknowledgement log
- `in_progress` — 2026-01-01; revision 1
## 执行报告 · `example` · 修订 1
### 校验
- `completed` — 2026-01-02，revision 1，agent_model `example`
## Other
- blocked: revision 1
```
## Completion report revision 2
- completed: revision 2
```
"""
        self.assertEqual(self.watch.acknowledgement_states(content,1), ['in_progress','completed'])
        self.assertEqual(self.watch.signals(content,2), ([],[]))
        self.assertEqual(self.watch.signals(content.replace('修订 1','修订 2'),1), (['in_progress'],[]))

    def test_delivery(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            repo=root/'bus'
            repo.mkdir()
            def git(*args):
                return subprocess.check_output(['git','-C',str(repo),*args],stderr=subprocess.DEVNULL)
            git('init')
            git('config','user.name','Test')
            git('config','user.email','test@example.invalid')
            txt='# Task\n## Metadata\ntask_id: example\nrevision: 1\n## Log\n'
            path=repo/'task.md'
            path.write_text(txt+'- received: revision 1\n')
            git('add','task.md')
            git('commit','-m','fixture')
            base=git('rev-parse','HEAD').decode().strip()
            cmd=['python3',str(SCRIPT),'--repo',str(repo),'--ref','HEAD','--task','task.md',
                 '--task-id','example','--revision','1','--baseline',base,
                 '--state',str(root/'lock'),'--once','--inbox',str(root/'inbox'),'--deliverables','out']
            def event():
                return json.loads(subprocess.run(cmd,capture_output=True,check=False).stdout)
            for status,expected in [('in_progress','heartbeat'),('blocked','attention'),('completed','error')]:
                path.write_text(txt+f'- {status}: revision 1\n')
                git('commit','-am',status)
                self.assertEqual(event()['event'],expected)
            (repo/'out').mkdir()
            artifact=repo/'out'/'result'
            artifact.symlink_to('../task.md')
            git('add','out')
            git('commit','-m','link')
            self.assertEqual(event()['event'],'error')
            artifact.unlink()
            artifact.write_bytes(b'a\x00b')
            git('add','out')
            git('commit','-m','delivery')
            artifact.write_text('local edits')
            e=event()
            self.assertEqual(e['event'],'delivered')
            self.assertEqual((Path(e['directory'])/'out/result').read_bytes(),b'a\x00b')
            self.assertEqual(artifact.read_text(),'local edits')
            self.assertEqual(event()['event'],'error')

if __name__ == '__main__': unittest.main()
