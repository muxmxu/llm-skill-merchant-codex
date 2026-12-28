# Waiting for bus signals

`scripts/bus_watch.py` waits for one task on the delivery bus and exits when it
needs the responsible assistant. Run one watcher per task, through the job
command named by the workspace contract, then end the turn: the job command
wakes the session when the watcher exits.

```sh
python3 scripts/bus_watch.py --repo <bus clone> --ref refs/heads/<branch> --fetch <remote> \
  --task progress/<date>/tasks/<task>.md --task-id <id> --revision <n> \
  --baseline <last reviewed commit> --state <private lock path> \
  --deliverables <directory in the bus> --inbox <private directory> --deadline <seconds>
```

It reads the bus and never executes bus text, starts an executor, or changes
the checkout. Its output is a hint: check the report against the artifacts.

- **Baseline.** The last bus commit the assistant reviewed; it must exist in the
  local bus clone and never advances by itself. After reviewing a change, start
  again from the commit you reviewed.
- **Signals.** `change`: the task file changed. `attention`: a report, blocker or
  pause needs a look. `delivered`: a matching `completed` entry was exported.
- **Delivery.** With `--deliverables` and `--inbox`, ordinary acknowledgements
  keep the watcher running, and a completed task is exported from that exact
  commit into `<inbox>/<commit>/`. Use a separate inbox for each task revision.
- **Limits.** `--interval` (default 900 seconds), `--ack-timeout` (900) and
  `--deadline` (3600). Choose a deadline that covers the job. `--once` reads
  once.
- **Exit code.** 0: a signal, or a finished single read. 1: error. 2: timeout,
  which does not mean the executor failed.
- **Without `--fetch`** only the local ref is read.
- **Lock.** `--state` is a lock, not a checkpoint. If one survives a crash,
  confirm its process is dead before removing it.
