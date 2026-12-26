# Software-template-lite

[简体中文](README.md) · **English**

A lightweight template for building software with AI.

Version: 2026.12.26

[![Use this template](https://img.shields.io/badge/Use_this_template-2da44e?style=for-the-badge&logo=github&logoColor=white)](https://github.com/wuhanichina/Software-template-lite/generate) · [MIT License](LICENSE)

**You decide what to build and why.** Use separate conversations to design a feature, implement it, and find out whether it works for the people who need it.

You’ll start with Markdown files and empty `src/` and `tests/` directories. Choose your own language, framework, and build tools. There’s no app to run yet.

## Start a project

[Create a repository from this template](https://github.com/wuhanichina/Software-template-lite/generate), clone it, and open the folder in your coding tool. If you copy a local folder, leave out `.git/` and `.local/peers/` so the new project starts with its own history. For an existing project, bring over just the files you need and merge any overlapping instructions.

The project notes are in Chinese. You can write your own in English. If you use an AI assistant, open a design chat and try this prompt:

> Help me design a word counter for writers. Read AGENTS.md and work with me in English. Ask what should count as a word. Once we agree, update VISION.md, docs/acceptance.md, and STATUS.md in English. Wait for my go-ahead before writing code.

**Already have local commits?** Create an empty repository to preserve your history and tags. Use a normal Git push first. If only the GitHub connector can write to a new private repository, see the [import guide (Chinese)](github-import/README.md). Run `python github-import/prepare.py OWNER/REPO ../git-import-output v0.1.0 v0.2.0` with your own tag names to prepare files locally. This command does not upload anything. Verify the remote branch and tag object IDs after import.

### What to put in each file

You can also edit these files yourself. Replace the sample text with your own decisions.

| File | Example for a word counter |
| --- | --- |
| [VISION.md](VISION.md) | A writer pastes a paragraph and sees the word count as they edit. The original text stays intact. |
| [docs/acceptance.md](docs/acceptance.md) | Count groups of characters separated by whitespace. “Hello world” counts as two words, even with extra spaces. Clearing the text resets the count to zero. |
| [STATUS.md](STATUS.md) | The counting rule is agreed. Next, build a text box with a live count. File import can wait. |

**You’re ready to build** when someone opening the repository can tell who the feature is for, how to check it, and what to do next. Commit those decisions so every chat starts from the same version.

## One project, three conversations

You can use the same assistant for all three roles. Keep the design chat as **00** and open a fresh chat for each of the other two. Give each chat the agreed files.

- **00 · Design** — Decide what the first version should do and which trade-offs need your input.
- **01 · Implementation** — Build the counter and test it. Share the candidate commit, sample inputs, and instructions for running it. Keep the developer’s assessment separate.
- **02 · Independent review** — Try the candidate in a clean checkout. Paste text with tabs and line breaks. Record what happened before reading the developer’s assessment.

Send defects back to 01. If the expected behavior is unclear, return to 00. After the first working build, replace this introduction with your setup, run, and test commands. Record the template version and commit for future updates.

For a usability check, give a first-time tester the app and a task without telling them which controls to use. Keep their feedback separate from the test results.

## Optional automation

**[Local peer discussion](docs/discuss.md#english)** starts automatically when role 00 finds the shared adapter. Install it once per user. Without it, the project runs with a single assistant. Each project keeps its own peer selection, model settings, history and pause state. The design lead can share relevant project excerpts, invite one or two peers and ask one follow-up. Questions and replies have no template-imposed character limit. Use UTF-8 standard input for long documents. You can skip a discussion, pause future invitations, or request a specific peer. One AI leads implementation and another reviews the result in a fresh session. A single client can still cover all roles in separate sessions.

You can run the entire workflow by hand. If your team already uses these tools, you can automate individual steps. Neither tool ships with this template.

- `$ai-research-dispatcher` coordinates work in private GitHub repositories. Research and engineering teams can work in parallel and review the same build. Projects can share a pool of workers, with priorities and limits set per project. While a milestone is running, you can keep committing notes and decisions to the default branch. Leave the goal, acceptance criteria, and fixed inputs unchanged until it ends. Older dispatcher versions lock the project on any default-branch commit, so check your version first.
- `$ard-device` runs approved builds on authorized devices. Request a one-off test or have the dispatcher send builds automatically at selected stages, such as the final release check.

Before a large run, check each output volume with `python -B docs/check_space.py . --peak-mib 2048 --reserve-mib 512 --files 300`. Replace the examples with your combined peak growth across concurrent jobs, extra space for recovery, and expected new file and directory count. The [read-only check](docs/check_space.py) returns 0 when capacity is sufficient and 2 for insufficient capacity or invalid arguments. Check user and container quotas as well. Use the smaller of the available disk space and the remaining quota. If inode counts are unavailable, check file quotas separately. Save and verify a checkpoint after each batch. On interruption, confirm the previous worker has exited before resuming. At completion, [check live resource usage](docs/cloud.md#中断恢复和资源释放) separately from the milestone history.

## Related template

[project-template-lite](https://github.com/wuhanichina/project-template-lite/blob/main/README.en.md) helps you trace figures and findings in a power systems paper back to MATLAB code and data.

## License

[MIT](LICENSE).
