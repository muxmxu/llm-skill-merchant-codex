# exp watch — waiting for a running job

Do not wait inside the turn for a job or CI: no sleep, no short waits, no
reading the log at intervals.

- Start a job expected to take more than 5 minutes with the job command named by
  the workspace contract. It runs the job in the background and wakes this
  session when the job completes, fails, stalls, or its process disappears.
  Give it the whole chain, not only the training step, then end the turn. For a
  job already running without that alarm, attach the command to its process id
  and log.
- Without that command, tell the user before starting a long job that nothing
  will wake this session. For a running job, run one health check, report, and
  stop.
- When woken, read the relevant log segment, diagnose, and notify the user (push
  notification if available). Never auto-stop the run on anomaly — report,
  propose, ask.
- If a workspace hook reminds you to use that command, use it; with a real
  reason, run the original once more unchanged.
