# Software-template-lite

[简体中文](README.md) · **English**

A lightweight template for building software with AI.

Version: 2027.01.02

[![Use this template](https://img.shields.io/badge/Use_this_template-2da44e?style=for-the-badge&logo=github&logoColor=white)](https://github.com/wuhanichina/Software-template-lite/generate) · [MIT License](LICENSE)

**We want one person with a long-term idea to be able to lead a team of AI assistants that can design, build and challenge its own work.**

The project keeps design decisions, candidate versions and test results together so a new contributor can understand earlier choices, reproduce the results and continue the work.

You’ll start with Markdown files and empty `src/` and `tests/` directories. Choose your own language, framework, and build tools. There’s no app to run yet.

## Start a project

[Create a repository from this template](https://github.com/wuhanichina/Software-template-lite/generate), clone it, and open the folder in your coding tool. If you copy a local folder, leave out `.git/` and `.local/peers/` so the new project starts with its own history. For an existing project, bring over just the files you need and merge any overlapping instructions.

Start with **00, the project lead**. Agree on the goal, scope and acceptance criteria. The lead handles routine maintenance directly and coordinates implementation and review for larger changes.

**Already have local commits?** Create an empty repository to preserve your history and tags. Use a normal Git push first. If only the GitHub connector can write to a new private repository, see the [import guide (Chinese)](github-import/README.md). Run `python github-import/prepare.py OWNER/REPO ../git-import-output v0.1.0 v0.2.0` with your own tag names to prepare files locally. This command does not upload anything. Verify the remote branch and tag object IDs after import.

### What to put in each file

| File | Purpose |
| --- | --- |
| [VISION.md](VISION.md) | Long-term ambition, design choices and open questions. |
| [docs/acceptance.md](docs/acceptance.md) | Observable outcomes, existing behavior to preserve and edge cases. |
| [STATUS.md](STATUS.md) | Task assignments, acknowledgments, dependencies and the next checkpoint for each role. |

**You’re ready to build** when someone opening the repository can tell who the feature is for, how to check it, and what to do next. Commit those decisions so every chat starts from the same version.

### Keep the design charter current

Open [VISION.md](VISION.md) with the change you want to make and why it matters. Explain how the parts fit together, what takes priority when goals conflict and how far the project has come.

Distinguish agreed principles, long-term ambitions and assumptions to test.

## One project, three roles

- **00 · Project lead** sets priorities, coordinates work and makes design decisions within the scope you approve. The lead maintains the charter, reviews the cumulative effect of design changes and records key [decisions](docs/adr/README.md).
- **01 · Implementation** works in a dedicated conversation that can cover related assignments. Reproduce the issue, implement the agreed change and deliver a candidate, inputs and instructions. Keep self-assessment separate.
- **02 · Independent review** checks the candidate in a clean workspace and records findings before reading the developer’s assessment. Report departures from the charter separately.

Use [stable conversation titles](docs/codex-dialogues.md#对话命名与复用) such as `00 | Atlas 项目负责人`, `01 执行 | 数据导入` and `02 验收 | 功能与集成`. Keep natural titles for support chats such as `模板同步`. For routine template updates, 00 can check the changes directly or leave them with the existing maintenance chat. Reuse the relevant 01 and an independent 02 for related work and retests. Start another chat only when no suitable one is available, parallel work requires it or the review needs a clean context.

When a request comes from you or another conversation, 00 checks the [task list](STATUS.md#00-任务总表) for existing work, confirms the scope and [assigns the work](docs/codex-dialogues.md#收件与分派). Independent tasks can run in parallel. Sequence edits to shared files. Record who accepted each task and when to check back. If no execution session is available, keep the task pending and prepare a handoff. After review, 00 reports back to each requester within their permissions.

One client can host separate conversations for each role. Prefer a reviewer who did not implement or repair the candidate. If all available assistants contributed code, use a session isolated from development and disclose their involvement. An important milestone still needs an additional reviewer who did not develop the candidate.

Send defects back to 01. If the expected behavior is unclear, return to 00. After the first working build, replace this introduction with your setup, run, and test commands. Record the template version and commit for future updates.

For a usability check, give a first-time tester the app and a task without telling them which controls to use. Keep their feedback separate from the test results.

## Default milestone checks

The three roles run [milestone checks](docs/milestone.md) as part of their normal work. No background service is required. Role 01 tests the combined result in a disposable Git clone and fixes reproducible defects within the agreed scope. Role 02 independently verifies each revised candidate. Role 00 checks version history, compatibility, regressions, data, documentation, maintainability and product direction. If the target advances, refresh it and repeat affected checks. After delivery, 01 runs a smoke test and 00 checks the delivered version and results.

For engineering discussions and milestone reviews, use the latest available high-end model in each family with high reasoning by default and at least medium. For major releases or changes to architecture, shared interfaces, permissions, data formats or recovery, local role 00 invites one AI that did not participate in development. Supply the complete developer list and approved neutral material. The reviewer examines architecture, compatibility and potential defects. A paused or unavailable reviewer leaves the review pending. Continue other checks and refer the gap to the owner before merging or releasing. Cloud workers hand this step back to local 00.

~~~sh
python -B docs/milestone.py check --target origin/main --candidate feature/save -- python -m unittest discover -s tests
python -B docs/milestone.py repair M3 --issue save-title --candidate feature/save
python -B docs/milestone.py review M3 --target origin/main --candidate feature/save --host codex --developers codex claude < review.txt
python -B docs/milestone.py smoke --candidate RELEASE_SHA --tree TREE_ID -- python tests/smoke.py
~~~

Use trusted project commands and refreshed Git refs. Record each repair before starting. Stop after two attempts per issue or sooner if the approved budget runs out, a new failure appears, or the expected behavior is unclear. Keep developer assessments and repair history out of shared status until role 02 records an initial verdict. For the smoke test, use the exact delivered commit as RELEASE_SHA and the accepted file tree as TREE_ID. If the tree differs, investigate and verify the changed scope before updating the accepted ID. The review command sends the supplied text to one eligible peer. Publishing still requires the project's usual authorization.

## Optional automation

The [macOS preview](docs/session-continuity.md) provides an isolated startup probe and a two-device simulation. It does not install hooks or connect to a live model.

On Windows, the local 00 startup check registers the project and current session with the installed [resident relay](docs/session-continuity.md). Run the installed resident.py local command to check pairing, host health and listener activity. New databases isolate message IDs by mailbox. Existing databases retain their constraints until migrated. Stop posting new questions without pausing delivery. Inspect pending IDs with outstanding. Close unrecoverable items only with owner approval and a recorded reason. Once the queue is clear, transfer the role with rebind after explicit approval. Keep old file-based requests and their tests on their original host. New projects ship only the resident relay.

Before sending a milestone review, the template checks the shared adapter’s receipt format locally. Custom adapters require a matching review-capabilities.json in the ignored project mailbox. See the [review protocol](docs/milestone.md#独立审查回执). For milestone reviews, list design and acceptance participants with `--prior`. Use `--peer` to select an eligible reviewer. Missing model provenance or requested effort keeps a review pending. An unreported actual effort is shown as unknown.

Discussions and milestone checks use local `main`, then `origin/HEAD`, then local `master`. For `check` and `review`, use `--target` to select another branch. On timeout or interruption, `check` and `smoke` stop the command and its child processes. Timeout messages include the limit in seconds.

Milestone checks report file names and line numbers. Whitespace warnings allow tests to continue. Conflict markers and Git errors stop the check.

Local discussions and reviews screen the original input for common credentials and report the category and line number. Remove credentials before sending. The filter can miss some formats.

With explicit owner approval, repeat the original command and input with `--retry-unavailable ID` once after a failed reply or confirmed interruption. For two invitees, keep both names in the command. Only peers without a saved reply are contacted. Use `--show ID` to read a reply saved without a receipt. The review remains pending until verified. A retry may use quota twice. If the process lock is missing or inconclusive, check the original terminal, running processes and adapter logs. Active, uncertain and answered requests stay closed to retries.

At startup, 00 automatically detects the shared adapter and decides when to invite peers for a [local discussion](docs/discuss.md#english). Install it once per user. Without it, skip peer consultation and keep the roles in separate conversations. Each project keeps its own peer selection, model settings, history and pause state. The project lead can share relevant project excerpts, invite one or two peers and ask one follow-up. Questions and replies have no template-imposed character limit. Use UTF-8 standard input for long documents. You can skip a discussion, pause future invitations, or request a specific peer.

You can run the entire workflow by hand. If your team already uses these tools, you can automate individual steps. Neither tool ships with this template.

- `$ai-research-dispatcher` coordinates work in private GitHub repositories. Research and engineering teams can work in parallel and review the same build. Projects can share a pool of workers, with priorities and limits set per project. While a milestone is running, you can keep committing notes and decisions to the default branch. Leave the goal, acceptance criteria, and fixed inputs unchanged until it ends. Older dispatcher versions lock the project on any default-branch commit, so check your version first.
- `$ard-device` runs approved builds on authorized devices. Request a one-off test or have the dispatcher send builds automatically at selected stages, such as the final release check.

Before a large run, check each output volume with `python -B docs/check_space.py . --peak-mib 2048 --reserve-mib 512 --files 300`. Replace the examples with your combined peak growth across concurrent jobs, extra space for recovery, and expected new file and directory count. The [read-only check](docs/check_space.py) returns 0 when capacity is sufficient and 2 for insufficient capacity or invalid arguments. Check user and container quotas as well. Use the smaller of the available disk space and the remaining quota. If inode counts are unavailable, check file quotas separately. Save and verify a checkpoint after each batch. On interruption, confirm the previous worker has exited before resuming. At completion, [check live resource usage](docs/cloud.md#中断恢复和资源释放) separately from the milestone history.

## Related template

[project-template-lite](https://github.com/wuhanichina/project-template-lite/blob/main/README.en.md) helps you trace figures and findings in a power systems paper back to MATLAB code and data.

## License

[MIT](LICENSE).
