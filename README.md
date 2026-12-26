# Software-template-lite

**简体中文** · [English](README.en.md)

**面向人机协作的轻量级软件工程模板**

*A lightweight software engineering template for human–AI collaboration.*

Version: 2026.12.26

[![Use this template](https://img.shields.io/badge/Use_this_template-2da44e?style=for-the-badge&logo=github&logoColor=white)](https://github.com/wuhanichina/Software-template-lite/generate) · [MIT License](LICENSE)

> 让人决定做什么、为什么做，让 AI 承担更多实现和验证工作。

个人开发者、研究人员和小团队可以从一次对话开始。模板基于 Markdown 和 Git，遵循[奥卡姆剃刀原则](VISION.md)。基础协作无需额外服务。

- **三角色协作**：你与 00 共同确定方向，01 实现，02 先独立试用并记录判断，再看开发自评。
- **跨对话接续**：保留设计取舍和验收依据，换窗时从[当前状态](STATUS.md)继续。
- **按需扩展**：邀请产品体验官从首次使用者的角度提出删减建议，或接入[云端研发与跨平台真机测试](#按需扩展)。

## 第一次使用

1. **选择起点**。推荐点击 [Use this template](https://github.com/wuhanichina/Software-template-lite/generate) 创建仓库，再克隆到本地。
   - **本地复制**：保留隐藏配置文件，排除 `.git/` 和 `.local/peers/`，独立初始化 Git。
   - **已有项目**：对照模板版本按需同步，保留原仓库和项目约定。
   - **已有本地 Git 历史**：按[推送与核验指南](github-import/README.md)保留原提交和标签。首次导入请创建空仓，跳过 GitHub 模板初始化。
2. 在 Codex、Antigravity 或其他 AI 编程工具中打开项目，确认已读取 [AGENTS.md](AGENTS.md)，先建 **00 概念设计**，用一句话描述产品和用户，逐步形成[产品愿景](VISION.md)与[概念设计](docs/concept.md)。
3. 确定第一项可演示的功能，约定一个应改变的行为和一个应保持的行为。按需建立 **01 执行** 和 **02 验收**。首条消息见[角色与交接指南](docs/codex-dialogues.md)。
4. 副本换用项目名称和简介，按下文登记模板版本。首次运行成功后填写已验证的命令。源码、测试默认放在 `src/`、`tests/`，可随技术栈调整。

## 模板版本与同步

母版每次修改都同步更新页首 Version、下方记录与相关引用，一同提交。保留最近 10 个日期版本，同日合并。

### 版本更新记录

- 2026.12.26 新项目启动 00 时自动检测[本机共享同行适配器](docs/discuss.md#本地接入与检验)。已安装则默认启用自主讨论，未安装则使用单 AI。每个项目独立选择同行和 Gemini 型号，分别保存讨论记录、轮次与暂停状态。旧项目可先备份再切换。

- 2026.12.24 增加[工作区空间预检与分批封存](docs/archive.md#空间预检与分批封存)，补充[中断恢复和资源释放](docs/cloud.md#中断恢复和资源释放)的核对方法。预检结果兼容中文路径和旧编码管道。本机配置多 AI 后默认启用 [00 自主讨论](docs/discuss.md)。支持独立探索、方案评议、一次追问和跨窗口暂停。更换主持客户端后，同一议题沿用原轮次。取消同行讨论提问和回复的固定字符数限制，支持通过标准输入传入长文。01 由一个 AI 主导，02 在新对话中独立验收。
- 2026.12.23 新增 [GitHub 推送与核验指南](github-import/README.md)和离线准备脚本。区分常规推送、连接器提交及私有空仓的一次性历史导入，补充标签核验与失败恢复。增加可选的本机同行讨论。Codex、Claude 和 Antigravity 可从当前窗口邀请另一方，只有明确发起三方讨论才分别询问另外两方。提供离线路由测试和本机适配器约定，复制模板不会触发模型调用。补充[云端里程碑进行中的文档更新规则](docs/cloud.md#里程碑进行中更新文档)，避免沉淀文档时中断研发。
- 2026.12.21 新增英文快速入门和语言切换，明确双语同步规则，补充从零开始的示例和初始化检查。补充 GitHub 模板创建入口、MIT 许可和科研论文模板链接。云端研发支持换窗、交接恢复、同仓续轮、多线联合验收、共享额度和分阶段自动送测。
- 2026.12.20 已接入并获准启动的自动研发项目优先通过 Webhook 即时唤醒，每小时检查一次作为后备。精简接入和验证指南，已有项目的运行配置保持不变。
- 2026.12.17 将[奥卡姆剃刀原则](VISION.md)纳入设计、实现与验收。在[产品路线](docs/roadmap.md)补充成熟方法仍有反例时的跨学科检索、迁移与否证方法。保留三个固定角色。产品体验官按需在新对话中独立体验，设计建议由负责人和 00 讨论决定。补充真机执行器的使用条件与结果交接。
- 2026.12.16 首次入库。明确独立验收与项目同步方式，补充多角色自动研发、服务器调度和按轮恢复，归档校验兼容大小写散列。分离母版讨论档案与项目副本，通用化调度和归档示例。

母版部署记录另行保存。`docs/thinking/` 包含[写作指南](docs/thinking/README.md)和[多 AI 协作示例](docs/thinking/multi-ai.md)。新项目可另建专题，按需保留示例。

### 下游项目

项目副本用一行“模板版本”替换母版版本号和更新记录。将下面的占位符换成实际采用的日期与母版完整提交号。

```markdown
本项目的维护规范已同步至 [Software-template-lite YYYY.MM.DD](https://github.com/wuhanichina/Software-template-lite/commit/COMMIT)。
```

下次同步在母版用 `git diff <上次提交> <目标提交>` 比较，选择适用的变更，验证后更新链接并注明保留差异。保留项目愿景、进度、验收判据和专属约定。运行中的调度协议、角色绑定、计划和权限单独切换。

## 运行与验证

| 项目 | 在项目副本中填写 |
|---|---|
| 用途 | 用户、典型任务、可观察的结果 |
| 环境与安装 | 平台、工具版本、依赖安装命令 |
| 启动 | 工作目录、启动命令、示例输入 |
| 验证 | 最短测试命令、预期现象、产物位置 |

## 日常使用

- **沉淀** 整理本轮认识，留在当前对话。**交接** 再更新进度，给出可复制的新窗口首条消息。手动交接时自行打开新对话。已接入调度的云端角色由本地 00 按[换窗与续轮](docs/cloud.md#换窗与续轮)处理。
- 计划看[路线](docs/roadmap.md)，实现看[架构](docs/architecture.md)，检查结果看[验收](docs/acceptance.md)。其余材料按需查[知识目录](docs/index.md)。
- 每次讨论只更新有变化的部分。一项小修通常只需要复现、修复、复验和更新当前状态。

## 按需扩展

**[本机同行讨论](docs/discuss.md)**　同一用户只需安装一次适配器。新项目启动 00 时[自动接入](docs/discuss.md#本地接入与检验)，00 自行决定是否请一至两位同行参与设计。可直接使用相关项目原文，长文建议通过 UTF-8 标准输入传入。说“这次不用讨论”可跳过本次，“暂停自主讨论”持续到“恢复自主讨论”。仍可点名邀请或要求三方讨论。未配置时照常使用单 AI。

默认[手动交接](docs/codex-dialogues.md)。已安装对应 Skill 并配置服务时，可在目标项目的本地 00 对话中直接提出以下请求。两项可独立使用，复制模板不会启动任务。

| 场景 | 可复制的请求 |
|---|---|
| [云端持续开发](docs/cloud.md) | 使用 `$ai-research-dispatcher` 接入当前项目，暂不启动。 |
| [多线协作](docs/cloud.md#按需扩展里程碑) | 研究线和工程线并行开发，联合验收同一候选。按项目优先级共享并发名额，只在发布前自动送测。 |
| [04 真机测试](docs/acceptance.md#04-真机执行器) | 使用 `$ard-device` 安排已核准候选版本的 Windows 和 macOS 测试，交 02 分平台复核。 |

- 试用原型、调整关键流程或发布前，可用独立的新对话邀请[产品体验官](docs/codex-dialogues.md#产品体验官)完成一项真实任务。
- 研究和工程并行时，可用 [R/E 轮次编号](docs/roadmap.md)分别管理任务书、开发分支和验收目录。
- 自行搭建调度服务时，参考 [Webhook 交接演练](docs/webhook.md)。
- 批量运行前用[只读预检工具](docs/archive.md#空间预检与分批封存)估算空间，分批保存可恢复的成果。任务结束后[核对实际占用](docs/cloud.md#中断恢复和资源释放)。
- 历史结果、回放或安装包占用空间时，按[冷数据归档](docs/archive.md)存入 Google Drive、其他云盘或内部存储。先验证能恢复，再决定本地保留范围。

## 相关模板 · Related template

[project-template-lite](https://github.com/wuhanichina/project-template-lite)

用 MATLAB 做电力系统研究时，可以把论文中的图表与生成它们的脚本和数据对应起来。

Writing a power systems paper? Trace each figure and table back to the MATLAB scripts and data behind it.
