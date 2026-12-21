# Software-template-lite

[简体中文](README.md) · **English**

A lightweight template for building software with AI.

Version: 2026.12.21

[![Use this template](https://img.shields.io/badge/Use_this_template-2da44e?style=for-the-badge&logo=github&logoColor=white)](https://github.com/wuhanichina/Software-template-lite/generate) · [MIT License](LICENSE)

**You decide what to build and why.** Use separate conversations to design a feature, implement it, and find out whether it works for the people who need it.

Start with Markdown, Git, and your preferred AI coding tool. You can run the entire workflow by hand. Add automation only when it solves a problem you’ve run into.

## Try it with one small change

1. [Create a repository from this template](https://github.com/wuhanichina/Software-template-lite/generate) and clone it. For an existing project, copy only the files you need and merge any overlapping instructions. Keep your Git history and build tools.
2. Open the project in your coding tool. Describe one user, one task, and what a good outcome looks like in [VISION.md](VISION.md).
3. Write down what should change **and what must stay the same** in [docs/acceptance.md](docs/acceptance.md). For example, suppose you’re adding a way to rename a document.

| Try this | Check this |
| --- | --- |
| Change the title, save, and reopen the document. | The new title appears. |
| Compare the body with the original. | Paragraph order and formatting are unchanged. |
| Change the title again, then cancel. | The last saved title remains. |

## Work in three roles

Start with design. Open separate chats for implementation and review when you're ready. One person can manage all three.

| Role | A prompt you can use |
| --- | --- |
| **00 · Design** | Help me decide how renaming should work. Write down the trade-offs and acceptance criteria. Wait for my go-ahead before assigning work. |
| **01 · Implementation** | Implement the agreed change and run the relevant tests. Give me the commit, sample document, and steps to reproduce. Keep your assessment separate. |
| **02 · Independent review** | Try the change on a clean checkout. Record what happened and look for a counterexample before reading the developer’s assessment. |

Give the reviewer the agreed design and original inputs. Keep the developer’s conclusions out of the checkout and handoff until the reviewer has recorded an initial judgment. Send defects back to 01. Bring questions about the intended behavior to 00.

To test discoverability, open a fresh chat with just the product, a user profile, and a task. Ask the tester to rename the document without giving away the steps. A feature can pass every check above and still be hard to find.

## Pick up where you left off

- Keep the current version, open questions, and next step in [STATUS.md](STATUS.md).
- Use [docs/](docs/index.md) for design notes, decisions, and test cases. Put code in `src/` and tests in `tests/`, or follow your stack’s conventions.
- Replace the template introduction with your project’s setup, run, and test commands. Record the template commit so you can compare changes later.

Most supporting documents are in Chinese. To work in English, start a project chat with:

> Read AGENTS.md and the project notes relevant to your role. Work with me in English. Summarize the current goal and the next decision.

## Optional tools

If configured, `$ai-research-dispatcher` coordinates cloud development and review for private GitHub projects. Use `$ard-device` separately to test an approved build on authorized devices. Neither tool is required or bundled with this template.

## Related template

[project-template-lite](https://github.com/wuhanichina/project-template-lite/blob/main/README.en.md) helps you trace figures and findings in a power systems paper back to MATLAB code and data.

## License

[MIT](LICENSE).
