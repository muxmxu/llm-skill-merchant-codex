# Public skill authoring

When producing or editing a skill in this public repository, keep it abstract: describe roles, steps, and interfaces in generic terms. Do not include machine names, user names, host or network addresses, local paths, repository names, or other personal or environment-specific facts. Put those facts in the consuming workspace's private contract and have the skill read them through declared contract-interface placeholders. Before committing, check the diff for these literals.

# Repository maintenance

`master` is the sole source for these skills. Work directly on it and leave no task branches.
After changing a plugin, bump its manifest version and run `python3 scripts/check_skills.py`.
Commit and push to `origin/master`, refresh the Git marketplace and reinstall the affected plugins.
Use the installed plugins. Keep no separate skill copies in the Codex home directory.
