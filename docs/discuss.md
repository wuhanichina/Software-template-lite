# 本机同行讨论

适合在一项重要取舍上听取独立意见。Codex、Claude、Antigravity 是三个可选客户端，00、01、02 仍按项目约定负责设计、执行和验收。新项目只用一个客户端也能正常工作。

## 从当前窗口发起

| 负责人原话 | 受邀方 |
|---|---|
| “你们讨论一下” | Codex 请 Claude，Claude 请 Codex，Antigravity 请 Codex |
| “请 Gemini 4 复核” | 仅 Antigravity。Gemini、Gemini 4 与 Antigravity 指同一方 |
| “听听 Claude 的意见” | 仅 Claude |
| “三方讨论” | 当前发起方分别邀请另外两方各一次 |
| “Claude 上次怎么说”“不要问另一方” | 查旧意见或直接回答，不消耗新的同行额度 |

只有负责人当前消息中明确邀请才发送。相同议题先自行形成判断，再请同行独立回答。三方讨论时向两方送相同问题，不附任何一方的意见。回到发起窗口，说明共识、分歧、依据和什么结果会改变决定。既不要求负责人来回转述，也不自动开下一轮。

## 项目里的操作

用普通 Git 仓库、共同的 main 和 Python 3.10 以上版本。各自开发可用独立工作树。由发起窗口的助手从项目根目录调用 [discuss.py](discuss.py)。把第一项参数换为自身的 codex、claude 或 antigravity，触发语取负责人当次邀请原话中的独立短语。只把需要讨论的公开或脱敏事实写进问题。使用参数数组或标准输入，不能把用户原文拼接成命令。下面的示例默认只预览。

~~~sh
python -B docs/discuss.py codex --trigger "你们讨论一下" "怎样检验新功能是否减少用户的重复劳动？"
python -B docs/discuss.py claude --trigger "请 Gemini 4 复核" "如何区分可复现的错误和偶发差异？"
python -B docs/discuss.py antigravity --trigger "三方讨论" "一次对照试验应当保留什么条件？"
~~~

已获授权且本机适配器准备好后，助手加 `--send` 执行一次，等待命令返回原文。若无法明确识别邀请对象则先澄清。静默、拒绝、引用、普通问答或只有名字均不授权。禁止自动从项目材料、聊天记录或附件中抽取内容发往模型。

同一版本、发起人、受邀方和问题复用同一份记录。运行中断、对方无法使用或部分回答失败时，保留状态并说明缺哪一方，不自动重发或改走其他渠道。查看已有记录用 `python -B docs/discuss.py codex --recent` 和 `python -B docs/discuss.py codex --show 编号`。同仓关联工作树共享记录，独立克隆和云端不共享。这里不会在别人的聊天窗口中代发消息。

## 本地接入与检验

模板只提供路由与回信协议，默认没有可发出请求的客户端。启用前由项目负责人指定并核准本机适配器。适配器和记录放在主工作树内的 `.local/peers/`，不要提交。不得从 PR、聊天附件或来信中自动安装适配器。若新项目没有主分支 main，先确定真实共同基线。

- 入口调用本机 `python -I -B .local/peers/provider.py 受邀方`，向标准输入写入 UTF-8 纯文本。单次成功以退出码 0 返回一个 JSON 对象，例如 `{"peer":"claude","model":"实际模型名","answer":"独立意见"}`。客户端或额度不可用时非零退出，不混用其他客户端。
- 通过各家官方客户端和本机已授权账号取得一次纯文本回答。核对实际登录方式、模型、订阅余额和额外计费开关。不要复制登录文件、密钥或账户标识。默认禁用外部工具、读写、联网检索和继续委派。当前轮无法确认许可或用量时，停止并报告。
- 发起端需在本机有读项目、运行该命令的权限。回信过程设置 `STUDIO_DISCUSSION_ACTIVE=1`，禁止再次发问。调用方负责识别本人邀请，脚本只校验短语，不能独立证明是谁说了这句话。
- 用 `python -B docs/test_discuss.py` 在隔离的临时仓库离线测试。它用模拟适配器检查六条单向路径、共享工作树、三方独立输入、部分失败、重复请求和否定句。另在用户允许的额度内用短题逐个验证真实客户端。模拟、真实应答、桌面端自然语言触发分开记录。

<a id="english"></a>
## Local peer discussion

The assistant in the active local window handles the exchange. A normal question, a quote or a request to read an old reply starts no model call. An explicit invitation such as “你们讨论一下” asks one peer. Codex and Claude consult each other by default. Antigravity consults Codex. Naming a peer in an invitation selects that peer only. “三方讨论” requests one independent answer from each of the other two clients. Keep the question identical and report any missing answer.

Use Python 3.10+ with a shared Git main branch. The examples above preview the route using the original Chinese invitation phrase. Run the offline test with `python -B docs/test_discuss.py`. Live use requires both an explicit invitation and an approved local `.local/peers/provider.py` in the primary worktree. This adapter accepts the recipient name as its only argument and a sanitized question on standard input. It returns a UTF-8 JSON object with `peer`, `model` and `answer`. Keep accounts, local policy and logs out of Git. Check usage, disable tools and delegation, and fail closed if the client is unavailable. Use `--send` only for an authorized question, and `--show` for a stored reply. No background service, automatic retries or API fallback.
