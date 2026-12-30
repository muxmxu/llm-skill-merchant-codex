---
name: vsr-based-listening-page
description: "suit-for-ai-research-assistant: Prepare or open a VSR listening page for matched research audio. Use for 试听页, 试听对比, comparing synthesized speech across experiments, or replaying a listening pack, including private remote listening. For a single recording edit, use the editor workflow."
---

# VSR listening page

## Resolve the two sources

- **Research and delivery.** Read `<listening-contract>` (`LISTENING.md`). Follow the research-assistant skill's Doc Resolution order for this user-level contract. Check the explicit pointer in `RESEARCH-CONTEXT.md`, then the workspace RA contract directory, workspace root, and finally the user-level contract directory. Read the applicable node entry. The contract owns pack placement, comparison criteria, provenance, delivery checks and access settings.
- **Tool operation.** Resolve `<vsr-root>` from the contract or the workspace's VSR checkout. Read `<vsr-root>/skills/vsr-listening/SKILL.md` for pack format, supported commands and verification. Use the guide matching the installed version directly.

If the new contract is unavailable, an existing local pack can still be opened with VSR. Use any project `LISTENING-PAGE.md` for applicable research requirements during migration. Identify missing instructions before relying on project-specific conventions or sharing remotely.

## Carry out the request

1. **Open or prepare.** For an existing pack, reuse its `comparison.toml`, `manifest.json`, condition order, labels and audio. For new comparisons, match the requested runs by scene and time, prepare the pack under the contract and record verified differences. Preserve original audio and historical pages.
2. **Choose the entry point.** For local use open the listening view with `vsr listen "<pack>"` or the equivalent launcher from the tool guide. For remote delivery use only the contract-authorized read-only listening service and requested sources. Verify that the installed version supports this mode. Keep the full workbench and its credentials private. If remote access is unavailable, report what is missing and the usable local result.
3. **Deliver.** Verify the requested scenes and conditions load and compare the same interval when switching sources. For a remote request check access from the listening side when available. Give the listener the verified entry point through the authorized channel, the comparison question and any material limitation. Keep access tokens out of logs and committed files. Distinguish checks performed from human listening judgments.
