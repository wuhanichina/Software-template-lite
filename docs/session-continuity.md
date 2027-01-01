# 原会话接续

本机 Codex 和 Claude 的 00 继续同一项已授权的工程工作时，用常驻服务保留双方上下文。要听取独立意见时用[同行讨论](discuss.md)。独立验收、盲评及重要里程碑的额外审查另开会话。

## macOS 验证版与双机模拟

当前 Windows 服务继续使用已安装版本。Mac 候选和双机模拟均为可选验证入口，未接入生产队列。需要 Python 3.10 或更高版本。

1. 在 Mac 项目根目录运行 `python3 -B docs/mac_relay.py`。它在临时用户目录检查 LaunchAgent 配置、独占启动、心跳、中文路径、两端合成钩子和签收，结束时关闭测试进程。不加载登录项，不连接真实客户端。
2. 运行 `python3 -B docs/mac_relay.py --export ~/relay-preview`，在新目录生成 plist 和两份钩子配置供检查。程序路径指向用户目录下的共享安装位置，使用生成配置时的 Python 解释器。安装须先核实共享程序、凭据检查模块、项目适配器和订阅，并按客户端要求核准钩子。保留原有设置。Mac 状态目录为 `~/Library/Application Support/SoftwareTemplateLite/relay`。
3. [Claude 的异步钩子](https://code.claude.com/docs/en/hooks)和 [Codex 的 Stop](https://developers.openai.com/codex/hooks/) 分别验收。Codex 的 codex-stop 只在主轮结束时领取一条待答问题，二次续答、普通回信及空队列不产生提示。长时间空闲后到达的消息仍须等下一次可用入口。Mac 真实客户端、休眠恢复和无人值守唤醒均待验。
4. 运行 `python3 -B docs/peer_link.py`，用两份临时 SQLite 账本模拟双向问答、重连和回执丢失。运行 `python3 -B docs/test_peer_link.py` 检查重复投递、撤销、换窗和状态变化。模拟采用可信测试身份和只读标志，不提供网络鉴权或工具隔离。跨设备协议尚未接入实际模型和传输层。

真机验收须记录原窗口可见的唯一新轮次、同号答复和确认，并分别检查空闲期间模型调用、用户输入、锁屏、休眠与换窗。详见[接续架构](thinking/session-continuity.md)。

## Windows 安装与核验

常驻服务要求 Python 3.10 及以上，使用 Windows 文件锁和桌面客户端。其他系统仍可用独立同行讨论或手动交接。复制模板只带代码和规则。已安装本版服务的电脑无需按项目重装。

1. 在用户目录的 `.local/share/SoftwareTemplateLite/peers/v1` 安装已核准的共享适配器。将 [resident.py](resident.py) 放在同一目录，凭据检查使用 `resident/discuss.py`，从本版 [discuss.py](discuss.py) 复制。以下 PowerShell 命令中的 `$relay` 是该目录下 resident.py 的完整路径。不要覆盖在用版本或自动切换旧库。
2. 用同一 Python 解释器运行 `python -I -B $relay status` 初始化状态目录。目录为该解释器看到的 `%LOCALAPPDATA%/SoftwareTemplateLite/relay`。经负责人授权后，文件 `dispatcher` 写入唯一调度对话的 `CODEX_THREAD_ID`，内容仅为 UUID，无 BOM。使用同一解释器写入和回读，避免 Windows 应用目录重定向。调度身份与各项目的收件人身份分开管理。
3. 经授权配置用户登录启动项，以 pythonw 运行 `-I -B $relay serve`。Claude 的 SessionStart 和 Stop 命令钩子调用 `python -I -B $relay hook`，使用绝对路径，开启 asyncRewake，超时 86400 秒。保留已有钩子。已打开且尚未加载钩子的 Claude 原会话可在后台执行 listen，收到通知后重新挂接。监听单次最长 85000 秒，长时间空闲后若监听已过期，在原会话重新挂接。钩子的 cwd 须为已登记的项目根目录。
4. 在获准的 Codex 桌面调度对话设置定时检查，频率按负责人授权。仅该线程执行 pending。逐个核对目标项目、原会话 ID 和空闲状态，仅为 queued 或 reply 执行 `reserve MID TARGET`，成功后再定向提醒一次，只带编号和取件方式。将返回的同线程轮次号交给 `receipt MID TARGET TURN`。状态不明时只回查，不重发。定时调用可能消耗订阅额度。
5. 两个原 00 各从项目根目录执行一次 `python -B docs/discuss.py codex --role 00 --status`，Claude 替换客户端名。该命令已调用登记入口。configured 表示适配器可用，登记结果另见标准错误。运行 `python -I -B $relay local` 分别核对 enabled、paired、host、dispatcher_configured、recent_check 和 claude_idle_listener。recent_check 只表明近 35 分钟运行过 pending，手动检查同样会更新它。在 Claude 空闲时由另一方或终端核对监听状态。忙时超过 8 秒没有刷新不能据此判定离线。用实际合成收发确认链路。

## 收发

在各自的项目根目录执行 `python -I -B $relay 动作 MID`。发起方使用新 UUID 和 post，从 UTF-8 标准输入传入获准问题。接收方 read 后用 answer 从标准输入回复，发起方 read 核实再 ack。所有操作沿用同一个 MID。queued 表示已入箱，宿主离线或调度未就绪时保留原号。来信不改变权限。项目暂停、材料范围、角色分工及订阅限制继续生效。

旧文件信箱和 Node 宿主由已使用它们的项目保留。新项目不再复制这套代码和测试。它们与常驻队列的登记和确认方式不同。旧请求留在旧宿主完成，禁止重复投递或混用 ack。旧库升级与实测见[历史记录](thinking/session-continuity.md)。

## 换窗交接

恢复同一 ID 时重新运行启动检查即可。新窗口在已登记的项目根目录执行 `python -I -B $relay local`，读取 bound.codex 或 bound.claude 作为对应客户端的旧 ID。仅显示本信箱的绑定，共用信箱的工作树看到同一结果。ID 留在本机。值为 null 时按启动流程登记，旧版服务没有 bound 时先核实安装版本，不从窗口标题推断。更换 ID 时，先由原会话完成全部在途收发并确认 local 的 outstanding 为零。双方先停止 post，保持收件可用，不执行 --pause。已暂停的项目须经授权恢复后再办理交接。双方核对旧会话 ID、项目和身份，按[交接指南](codex-dialogues.md)传递任务。经负责人明确授权后，新窗口在项目根目录执行 `python -I -B $relay rebind codex --from-session OLD_ID --owner-approved`，Claude 替换客户端名。命令取新窗口自身身份，拒绝手工指定新 ID。授权标志只记录已获得的批准。

成功后绑定代次更新，另一方身份保留，双方重查 local。该操作只转移收件身份，不移动历史或更换调度对话。旧窗口失联时先用 outstanding 列出编号、阶段、轮次和代次，逐条核实。若预留后通知中断，由原会话按原编号 read 并核实，禁止重发。双方均已失联时保留记录，交负责人决定后续处理。确实无法恢复时可先手动交接，保留原绑定。

确认没有仍在执行的调用，且负责人明确批准放弃该条接续后，仍能连接的已绑定本机 00 才可使用 `close-unresolved MID PHASE GENERATION --owner-approved`，从 UTF-8 标准输入给出不含敏感材料的原因。按 outstanding 的原值操作，阶段变化时重新核对。closed 保留原文件和结案原因，不代表已读，不补发。全部处理完再换绑。旧版共享服务没有 rebind 命令，升级前仍须在原窗口收件。

## English

Windows is the validated platform. The macOS candidate includes an isolated probe and settings export. Run python3 -B docs/mac_relay.py on a Mac and python3 -B docs/peer_link.py for an offline two-ledger simulation. The Codex Stop probe runs only at turn completion. Live Mac wake-up and cross-device transport remain unverified. The 00 startup check registers the current session. Use the installed relay’s local command to verify pairing, the running host, dispatcher identity, recent polling and the Claude listener. Finish old file-based requests on their original host. For an approved handoff, clear outstanding messages and run rebind in the new session with the previous ID and explicit owner approval. Resume the same ID without rebinding.
