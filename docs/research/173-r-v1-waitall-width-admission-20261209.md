# R v1：WaitAll 候选的 64 项离线边界

2026-12-09，承接 [M1 矩阵的 server WaitAll 修复](85-m1-acceptance-matrix-20261024.md#server-waitall-的重复等待对象校验)。保留 `65e1cdf0…` 候选、已有九项原生验证、签名 App 启动回执和之前的不完整实机结果。不启动 Wine、切换瓶子或清理缓存。

重新读回 `wineserver`、`thread.c`、补丁和先前的候选／对照证据，摘要与原构建和原生回执匹配。严格签名检查返回 0。新控制使用同一个已冻结的候选提取头文件（`d80f9541f6d8b8b91c88996928229468b86e67b49d570207c321555b12d0226c`）。它不是一个新的 `wineserver` 构建。

用 macOS 15.4 SDK 编译 arm64 和 Rosetta x86-64 原生夹具，启用 `-O2 -DNDEBUG`，不以断言改变对象引用。原生测试以替身提供句柄解析、同步对象及提交，记录非空进程身份、请求访问、输入顺序、入队槽的对象指针和结束时的引用。独立对抗复查后增加错误先后和访问路径校验，再复核修订版。源策略通过。

| 64 槽控制 | 句柄检查数 | 同步对象取引用数 | 替身入队次数 |
|---|---:|---:|---:|
| 独立 WaitAll 对象 | 64 | 64 | 1 |
| 末槽映射到已见同步对象 | 64 | 64 | 0 |
| 前部含别名，末槽分别无效／无权限 | 各 64 | 各 0 | 各 0 |
| 先无权限后无效、先无效后无权限 | 各 61 | 各 0 | 各 0 |
| WaitAny 不启用 WaitAll 的查重 | 64 | 0 | 1 |

两种架构各 7/7、退出均为 0，JSONL 逐字节相同（`22bfeb19e139b4418d5dba833821f682637074efda9fbf608218f658d360f711`）。先发生的句柄错误保持原状态，所有对象及同步对象引用归回原值。结果只覆盖候选提取逻辑的边界，不冒称是真实 Wine、Windows 行为、吞吐或 M1 验收，也不替代原 20 项队列。该队列仍按 [路线图](../plan/13-roadmap.md) 的空间准入、隔离锁、配对和清理条件执行。

[测试源码](/Users/cervantes/Cider/out/r-v1-m1-offline-20261209/wait-all-width-control.c) · [arm64 原记录](/Users/cervantes/Cider/out/r-v1-m1-offline-20261209/arm64-v2.jsonl) · [Rosetta 原记录](/Users/cervantes/Cider/out/r-v1-m1-offline-20261209/x86_64-v2.jsonl)

接续预检：项目卷读数在约 14.06–17.40 GiB 波动，最近一次为 17.40 GiB，距该队列的 20 GiB 加 128 MiB 还差约 2.72 GiB。当前独立瓶目录的 12 处 Swift 编译缓存测得 APFS 私有分配约 0.376 GiB；沿项目 `out`、`App`、`Tools` 和 `Packages` 对同名目录只读巡查，52 处共 867,942,400 字节（0.808 GiB），不将其视为已准入回收量，连这一规模也不足以补缺口。当时 `/Volumes` 未见独立可写卷。未删除数据、修改基线或启动队列；恢复实机前须取得有效余量及独占的执行窗口。

## 冗余测试载荷的定向回收

用户授权回收可重建的冗余项目测试容器。只处理已完成并未采用的 `waiter-yield`、`wait-reuse` 两组四只无账号瓶中 `drive_c/windows` 的匹配普通文件。独立保留的 `ready-wait-preflight` 参考瓶持有完整匹配字节。保留受影响瓶的 `Installer`、所有 `explorer.exe`、目录、链接、注册表、测试程序和日志；其 Windows 载荷已不完整，不当作可直接重放的瓶使用。无生产瓶、保留快照、签名 App 或源文件删除。

首次回收在首个文件的隔离读回处拒绝，实际删除 0，确认原前缀 inode 返回。`explorer.exe` 的内容摘要未变，macOS 移动时改变了 `com.apple.provenance` 的值；原失败记录保持。最终版明确排除各层 `explorer.exe`，在移动之前核对所有原属性，隔离后再次核对实际 inode、内容和属性，只接受逐字节原属性或这一个已观察到的系统属性摘要变化，任何其他属性漂移拒绝。未写入或移除系统属性。回收程序经过独立复查、源策略和聚焦正负例。

冻结清单 `3fba9c2ed10a9334d9ee9864568dd601843dedc633a4409285601c19d2e94eda` 绑定参考、收尾回执和确切文件。四组各确认删除 1,826 项，共 7,304 项，原前缀 inode 均复归，保留的目录、链接、安装器和注册表核对一致，参考树复算一致，无搁置项目。观察空闲由 18,556,190,720 字节增至 25,306,828,800 字节（23.57 GiB），实际读数而非目录总量解除本批空间限制。[首次拒绝](/Users/cervantes/Cider/out/r-v1-test-prefix-retirement-20261209/progress.jsonl) · [回收结果](/Users/cervantes/Cider/out/r-v1-test-prefix-retirement-20261209/result-v5.json) · [逐项日志](/Users/cervantes/Cider/out/r-v1-test-prefix-retirement-20261209/progress-v5.jsonl)。

`65e1cdf0…` 的原 20 项队列在回收后再次通过离线 `--preflight`。实机前另读到电池供电且 `lowpowermode=1`；现有控制器的 `power_receipt` 要求 `pmset -g custom` 中所有配置的低电量模式值为 0（不只当前供电配置）。没有启动 Wine、改变系统设置或放宽原准入。等用户将低电量模式设为「从不」，再重新核对供电和空间后进行原队列。

## 2026-12-12 接续读回

原控制器摘要仍为 `009460956e5e19712f56d55b1b378d4ee0e6bb69d2ae2fde6ce46493a70a3d98`，再次通过 `--preflight`，正式输出目录仍不存在。实测空闲在约 21.40–22.40 GiB 间波动，最后一次为 22.39 GiB，高于 20.125 GiB，恢复时仍须重测。当前插电，电池／交流电配置仍为 1／0。仅插电不能通过全配置 LPM0 检查。

原瓶配置仍为 `53ba251f…`。两条原 `wineserver` 入口均为 `7b0cb109…`、同 inode `17557729`、链接数 2；原 NTDLL 为 `3c80363b…`、inode `17557754`、链接数 1。隔离试验总锁在取样时未占用，瓶进程清点为空；控制器绑定的 14 个不同 App 路径均未见运行中的 Cider 宿主或已登记的私有 XPC。另发现该瓶的 `/private/tmp/.wine-501/server-100000f-10bfda1/lock` 及其父目录均不存在。原 `idle_server(prefix)` 此时会报 `FileNotFoundError`，不能当作 `unlocked`；静态预检并不读此锁。未运行 `--run`，未伪造锁。

待供电达标后，先重新读回锁。原 `--run` 会早于目标锁检查创建结果目录和 NTDLL 硬链接保护，收尾时也依赖同一锁检查，不能以试跑代替准入。若锁依旧缺失，只用既有签名 App 内的 `ciderctl`，沿用控制器的 `CIDER_APP`、`CIDER_HOME` 和 `TMPDIR` 隔离环境与原装 `3c80363b…`／`7b0cb109…`。在同一隔离瓶用 `run --wait` 执行一次 `C:\windows\system32\cmd.exe /c exit 0`，让 `wineserver` 自行创建锁。瓶内 `cmd.exe` 与已装引擎的原 PE 逐字节匹配（`93dc55db…`）。该步骤单独留证，不计入 20 项；持有试验总锁，绑定实际 CLI 会话和唯一标识，结束私有运行时和 XPC 后再确认原配置及组件不变、原锁探针返回 `unlocked`。任一条件失败都不提交队列，无需用户操作其他瓶。这是恢复方案，尚未实跑。

另以只读核对器复核 `95675140…` 的 14 份已存在短测，原日志、会话、启动意图及 CLI 输出逐项匹配。12 项从各 4,096 条 QPC 样本重算 p50、p99、p99.9 和最大值；两项 PE64 自动事件只有来宾统计可核对，不声称重算样本。另用两位宽 WaitAll 和生命周期的四份既有原日志校验功能回执契约。21 项聚焦检查通过，包括旧 App 会话误绑、冷切换顺序、未登记 dump、漏断言、生命周期子项失败和原模块硬链接恢复负例，以及合法零 tick 样本。此处没有新的 Wine 成绩；正式 N、U、稳定性与应用顺序不变。 [独立读回](/Users/cervantes/Cider/out/r-v1-waitall-receipt-check-20261212/reference.json) · [核对器](/Users/cervantes/Cider/out/r-v1-waitall-receipt-check-20261212/check_queue.py)

### 空锁已恢复

01:50 后重新采到交流供电、电池和交流两套 LPM 均为 0，可用 22.36 GiB。没有修改系统设置。执行一次已声明的原装私有 `cmd.exe /c exit 0`，真实 CLI 日志和启动参数、MSync、唯一标识与签名 App 临时目录匹配。启动和退出两端供电达标；同一瓶的 wineserver 自行创建锁，私有进程与 XPC 已收尾，锁为 `unlocked`。原瓶配置、两条 server 链及 NTDLL 的摘要、inode、链接数和权限读回不变。这个启动不计入 20 项。原控制器摘要未改，空锁确认后再次预检并提交同一 `--run`。 [空锁恢复回执](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/server-waitall-lock-seed-v1/result.json)

### 首项实机：查重通过，APC 仍未通过

正式输出原目录已保留。首项 PE32 `server` 实际来宾退出 1，完成 825 项检查，其中 5 项失败。重复对象子项 `duplicate.WaitAll_rejected_without_consumption` 通过，旧信号量计数断言未出现。失败全部在同一已排队用户 APC 遇到已就绪 WaitAll 的分支：先返回对象成功 `0` 而非 APC `192`，未分发回调，信号量许可和自动重置事件均提前消耗，APC 直到下一次 alertable 等待才分发。普通非 alertable 仍通过。旧未修查重的原始日志在断言前已经记录相同 5 个失败，此问题不是由新查重引入。仅首项尝试；合格功能 0／6，短测 0／14。未自动重试或把部分结果计入 N。

来宾原日志 `d8ca41a6…`、会话 `115657b0…`、结果 `de608437…` 保持。独立实际读回已确认原瓶设置和 NTDLL、两个 server 入口均还原，无硬链接保护滞留，目标服务器锁空闲、运行清点无待结束进程、私有 XPC 不存在。启动器停止器的扫描范围是整个专用试验根，不能用于含其他活动瓶的根；本轮收尾捕获列表为空，未触及其他瓶。

源码定位：`check_wait()` 在内核 APC 和挂起检查之后先判断对象，再判断用户 APC；已就绪的 WaitAll 在后者之前返回。继续在保留原失败的前提下核对仅限 alertable WaitAll 的新候选，维持内核 APC、挂起、WaitAny 及信号后等待的先后。`95675140…` 继续作为整合参考，原性能门槛及默认均不变。 [失败回执](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/server-waitall-unique-wine-v1/result.json) · [实际来宾日志](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/private-home/Logs/sessions/private-single-semaphore-7d06d321-8e6e-4def-b319-480f373a1b38/20261211T175242-waitall-i686-52EF5F36-0581-4514-BC5E-DFEBD0C7E814/wine.log)

### APC 优先级候选

实验候选 `de595fc9…` 在 `65e1cdf0…` 上只变更已探测就绪且多对象的 alertable WaitAll：已排队的用户 APC 优先返回，`end_wait()` 不提交该次对象获取；就绪探测及其钩子保持原顺序。范围不包括 WaitAny、单对象、SignalAndWait、non-alertable、挂起及内核 APC。收益是待执行回调不会被该次已就绪的多对象获取延后，原信号量和事件状态保留；代价是成功路径加一次边界和 APC 判定，第三方程序的实际行为及交接性能须按原门槛验证。回退为 `65e1cdf0…`，也不将回退认定为验收通过。

微软的[可等待计时器与 APC 说明](https://learn.microsoft.com/en-us/windows/win32/sync/using-waitable-timers-with-an-asynchronous-procedure-call)区分了调用前已有 APC 和进入等待后才到达的 APC；前者在 alertable 调用当中分发，不必睡眠。[WaitForMultipleObjectsEx 参考](https://learn.microsoft.com/en-us/windows/win32/api/synchapi/nf-synchapi-waitformultipleobjectsex)列出 `WAIT_IO_COMPLETION`，但未单列两项同时满足的优先级表。相反，旧 [Windows Research Kernel](https://github.com/HighSchoolSoftwareClub/Windows-Research-Kernel-WRK-/blob/master/WRK-v1.2/base/ntos/ke/wait.c#L807-L828) 的多对象分支先获取就绪对象，[Linux ntsync 回归测试](https://github.com/torvalds/linux/blob/master/tools/testing/selftests/drivers/ntsync/ntsync.c#L1193-L1214) 也这样断言，两者都不能替代当前 Windows 11 的 Win32 实测。这份候选只用于诊断 Cider 夹具中的分歧；即使此队列全过，也不据此接受兼容性修复或通过完整 M1。

针对实际提取的 `check_wait` 与 `end_wait`，分别用 arm64、Rosetta x86-64 执行控制和候选各 13 项。各角色双架构输出逐字节相同。2／64 个已就绪对象的探测次数未变，控制分别提交 2／64，候选返回 192 且提交 0；其他 11 项结果一致。用原参数重放父版 `thread.o` 的非调试区段一致，重链复用其余 45 个输入，候选严格签名通过。模型只用于返回和提交顺序，不是 APC 回调端到端或 Windows 原生证据。候选另建非默认私有 App，保持 `65e1cdf0…` 的实机失败不变；只有新的、明确绑定的实机结果能解除原门槛。 [候选构建和模型](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/v1/result.json)

新签名 App 的同源工具、`engine list` 和私有 App／XPC 收尾通过。另名队列显式标记为诊断，沿用原 6 功能和 14 短测的原始顺序与时长，不覆盖原队列。该批只在同批供电和模式下配对，不将其交流电绝对值同旧电池短测直接比较。现代 Windows 对照单独准备无预设赢家的 [Win32 夹具](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/windows_order_control.c)：覆盖零／正超时、已就绪／未全部就绪和 WaitAny／non-alertable 对照，分别记录首次返回值、回调次数、两对象状态和下一次 `SleepEx`，不接受矛盾或漏回调。只计划在已授权的独立 Windows 时段执行，未连接 Windows 或调整预算。

运行和读回的独立审查确认候选摘要、私有 App、原队列矩阵以及旧失败回执没有交叉混用。若现代对照显示对象优先，保留两份实机、拒绝采用 APC 优先候选，并同时核对 `msync` 路径与原夹具期望；不删除那 5 检查来换取通过。若现代对照支持 APC 优先，也仍要按原 N、U 和候选自己的小时验证。

### 候选诊断实机完成

`de595fc9…` 在交流电、两套 LPM0 下完成 6 项功能及 14 项跨模式短测。四次 WaitAll 各 825 项零失败，两次生命周期各 5,780 项零失败，原 APC 与查重子项均通过。独立审核逐会话核对原始 CLI、发起参数及四次冷切换，12 项各从 4,096 条源样本复算，两项自动事件核对来宾统计；两个原 server 别名、NTDLL、配置按 inode／摘要读回，锁已释放，私有 XPC 和运行进程为空。

| 对象 | PE32 p50 加速 | PE64 p50 加速 |
|---|---:|---:|
| 信号量 | 3.863× | 4.318× |
| 互斥锁 | 3.157× | 4.289× |
| 手动事件 | 4.3125× | 4.512× |
| 自动事件 | 未测 | 5.182× |

仅 PE64 自动事件达到 5 倍，七对 p99 均低于 `server`。每格一对，不能替代正式 N 或跨供电比较。原失败仍保留，候选未采用，完整 M1 未通过。无预设赢家的 Windows 对照夹具已交叉编译 PE32／PE64，尚未连接或执行实际 Windows。 [新实机回执](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/server-waitall-apc-priority-wine-v1/result.json) · [独立核读](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/diagnostic-audit-v1.json)

### 原 N 工作量的同瓶交流电交叉

在现有预留空间内复用已证实的隔离瓶。冻结的原 N v4 PE、六轮模式顺序、自动事件 250,000 次／采样与私有 CS 四线程每线程 2.56 亿次负载保持；仍用三轮中位数、5 倍唤醒、CS ±3% 和原时间上限。区别是用同一瓶冷切换模式，消除两瓶字节差异，但引入冷切换与共享前缀的顺序影响。本批只比较每轮两端的墙钟和单调钟，缺少原执行器逐秒的不连续性检查；因此不将它冒充原两瓶正式 N，也不声称证明中途无时钟跳变。已从前一组 AC 真实 CLI 输出与会话日志复算，原汇总逐项一致。

已完成 5 轮（`server` 3 轮、`msync` 2 轮）；第 6 轮来宾请求未提交。向最后一个 `msync` 冷切换时，既有私有停止器非零，原控制器拒绝继续。停止器的错误明细未记录，不能把假设的 PID 退出竞态当作已知根因。终态通过了原组件、配置、两入口、私有进程、XPC 和空瓶锁的独立核读。全部五份有效原件保留，不补跑一轮或计算不平衡中位数。 [原回执](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/server-waitall-apc-priority-n-ac-crossover-v1/result.json) · [部分结果和收尾核读](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/n-crossover-abort-audit-v2.json)

新停止器把 PID 和出生时间固定为同一份快照，只在内核证实原进程退出或 PID 已复用时放行退出竞争；仍拒绝无法读取的身份。Wine 停止仅限目标瓶的物理前缀，其他私有瓶只清点。四种身份判断测试与独立复审通过。无 Wine 的 App 冒烟首轮因初始化子进程尚未安定在调用停止器前拒绝，原失败保持；安定后用新停止器结束同一实际 Cider 进程并保存原返回，XPC 注销、空锁和 Wine 审计摘要保持。此验证不证明此前 N 拒绝的原因，也不冒充其第六轮。 [恢复证据](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/server-waitall-apc-checked-stop-smoke-v1/recovery-v1.json)

另名 `v2` 从第一格独立开始，不拼接前五轮。它使用已验证的新停止器，逐次保留停止器原始退出和输出，并以至多 0.25 秒的客户端等待片重查墙钟／单调钟差，拒绝运行中或整轮大于 2 秒的偏差；时钟失败不重放来宾。保持同一签名 App、两组件、v4 负载、原门槛和同瓶诊断分类。项目卷当时约 21.92 GiB，不满足另建瓶的 20 GiB 加 3 GiB 原预留。未删除文件或缩减预留。

独立复查指出 `v2` 执行器在异常路径可能缺停止器或时钟回执，且仅用执行器 `passed` 不能排除晚于 150 秒的退出或含 `error` 行的来宾。保留正在执行的冻结版本；终态读取必须另行拒绝这些情形，逐次验证原始时钟序列、完整连续编号的停止器回执和来宾错误行。将来正式执行时须在捕获超时／执行失败后也写回执，并在最终退出点复核期限；不复用本诊断执行器作为正式验收工具。

`v2` 六轮独立完成。复读实际原日志无 `error` 或失败检查，最长客户端 54.581 秒、相邻时钟采样最大 262.468 ms，7 份编号停止回执通过；原 inode／配置及私有进程、XPC、锁全部核对。唤醒 p50 中位为 `server` 16.8 µs／`msync` 3.4 µs，4.941×；私有 CS 为 1.304／1.444 ns/op，`msync` +10.74%。两门均未过，不提升 N 或 M1。

按 CS 墙钟取两侧各自中位轮（01 和 02），gate-to-join 差 286.4065 ms；四线程批计时之和除以 4 后差 275.059875 ms（墙钟差的 96.04%），剩余项差 11.346625 ms。同模式墙钟范围分别为 426.885 和 523.286 ms，均大于两中位轮差。批内数值是包含离核时间的 elapsed 括取，不是 CPU 时间、四组区间并集或因果归因。旧 CS-only 试验已做过，不原样重跑；接续用同一 PE 比较 CS 放在四个等待组之前或之后，检验同进程工作历史这一变量。新的 x86-64 夹具已编译，复核 `bench_worker`、`bench_iteration`、`benchmark` 的 1,249 条归一化反汇编及 24 个重定位常量内容与 v4 一致；原始地址差异保留。 [N 数字与收尾核读](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/n-clocked-audit-v1.json) · [CS 括取复算](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/cs-window-readback.json) · [新夹具读回](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/cs-order-build-v1/relocation-readback.json)

CS 位置试验固定 8 次，两种同步模式和两种位置各两次，每种位置按模式正反序各一对。相同 PE 与全部负载，只改变 CS 相对四个等待组的位置，最后自动事件组不换位。不采纳为验收；即便发现位置效应，也先保留原 N 原顺序与阈值。此执行器对客户端等待返回后的期限、来宾 `error` 行和停机异常原始输出另加验证；通过空间／供电／隔离预检后已在私有瓶提交。

复审确认机器码／重定位对应，但当前序列每个四轮区块均先跑 CS 在前，03／07 两个 CS 在后轮没有强制模式切换收尾。结果只列四格的实际观察，不把位置作用与时序、重启历史分离；如需因果确认，须在新协议反转第二个区块的前后位置并使每格都是冷启动。440 秒在切换前检查，不作为本批最终墙钟硬上限；客户端每轮 150 秒从原始时钟复核。异常路径虽保留时钟和回收状态，仍应另记录停止后的实际退出码，不能把 `null` 当做退出状态。

8 轮完成，逐一复核来宾基准顺序及原始样本，两个 server 入口、NTDLL、配置、进程和 XPC 按原样恢复。CS 在前时 `server`／`msync` 中位为 1.3915／1.4800 ns/op（+6.36%），在后为 1.6555／1.5240 ns/op（−7.94%），两个位置的各两对方向均一致而相反。由于位置和冷历史共变，不把方向反转归为位置效应、不计正式 N。另声明一组次序互逆且每格冷收尾的诊断，先不改引擎或负载。 [诊断独立核读](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/cs-order-audit-v1.json)

全冷版仍使用相同 PE 和零改动引擎。第二个四轮区块用第一个区块的逆序，每格两次的平均位置均为 4.5；同模式仍必须经目标 App、私有 XPC 和服务器空锁收尾后才能启动，八份冷收据分别绑定启动标签。首次切换前开始计滚动总时，切换后和每次实际返回再核 440 秒；每轮 150 秒不变。该设计削弱连续顺位和 App 重启这两项混杂，但单机单批仍不能排除非线性时间漂移。瓶内和所装引擎的 `kernel32.dll`、`ntdll.dll` PE64 文件逐字节相同，实际 Enter／Leave 导出转发至 NTDLL。夹具四线程各用自己的 CS，`SpinCount=0`；静态快路径只有原子计数和所有者更新，等待和唤醒在有竞争的分支，仍须用真实宿主线程取证区分执行速率与调度。不对活动用户瓶或 Windows 操作。

全冷版八项完成，从首格切换开始到最后客户端退出约 293.382 秒，逐格确认冷收尾与会话对应。12 份停止回执均成功，原组件、配置、空锁和进程/XPC 独立恢复核对通过。CS 在前时两对 `msync` 相对差分别为 +21.60% 和 +21.85%，在后两对为 −23.55% 和 +9.40%。两个较早 CS 配对的墙钟差各为约 580／577 ms，其中约 577／575 ms 对应四线程批区间的平均累计 elapsed 差。这个设计下有一组稳定的同向现象，但不把后置结果或一个宿主的负载变化算作因果或正式 N。当前 Wine 的 `ThreadTimes` 走系统相关读取；Darwin 无 `get_thread_times` 实作且伪句柄可回退至整个进程的 `times()`，故不拿 Win32 `GetThreadTimes` 做逐线程归因。接续用准确命名并按 PID 出生时间、线程 ID 和 QPC 窗口绑定的宿主读数。 [全冷实机核读](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/cs-order-cold-audit-v2.json)

宿主读数另预声明 4 轮冷启动，`server`／`msync`／`msync`／`server`。复用经验证的 CS-only 线程命名 PE，原计数、热身、16,000,000／256,000,000 次不变；不重复该 PE 在旧候选上的电池批次。本批唯一组合是 `24d01c75…`／`de595fc9…`、同一隔离瓶、交流电。用同次 spawn 记录、PID 出生时间／加载器、线程标签及起止 QPC 对齐限定四个宿主线程；只计算各线程计时窗口内的宿主 P/E 指令、周期、CPU 时间和局部占用，不冒称整段资源或未加探针的正式 N。合格先决条件为同轮取得四个相关线程，否则保留失败。

首版实际来宾已启动，但宿主适配缺少 `ENGINE` 别名路径字段，未接纳采样。该来宾与私有 App／XPC 收尾，空锁、原配置和模块均恢复，保留原失败和恢复回执。第二版在启动前从冻结的采样入口核查所需字段，并要求宿主加载器和引擎原路径是同一 inode、摘要一致；另名输出重新执行四格，不写回首版。 [首版拒绝回执](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/server-waitall-apc-priority-cs-native-observation-ac-v1/result.json)

第二版四轮完成并核对同轮来宾、PID 出生时间、四原生 TID、采样实体与校准两端。局部结果按 `server/msync/msync/server` 顺序：

| 同步模式 | CS 墙钟 | 线程 CPU／区间 | 指令／周期 | P 核 CPU 时间占比 |
|---|---:|---:|---:|---:|
| server | 2.862 s | 85.5% | 5.274 | 51.2% |
| msync | 4.622 s | 76.3% | 4.259 | 52.6% |
| msync | 3.208 s | 88.1% | 4.741 | 53.5% |
| server | 5.175 s | 52.7% | 4.050 | 35.2% |

两个配对方向相反。两个模式内部，慢轮的局部 CPU 占用与每周期指令均低于自己的快轮；本次采样没有把慢档归为某一同步模式或猜定原因，也不能拿中位数替换 N。目标锁、引擎别名和原 NTDLL／配置在现场恢复，私有进程和 XPC 清空。优先回到可定位的单对象等待路径，不再靠重复 CS 成绩尝试通过。 [原始宿主读数与会话](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/server-waitall-apc-priority-cs-native-observation-ac-v2/result.json) · [独立核读](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/cs-cpu-audit-v2-recheck.json)

### 已就绪互斥锁的单次状态快照

`95675140…` 的 x86-64 对象在已通过 epoch 和类型检查后，仍调用通用 `prepare_acquire()`，对互斥锁的双 DWORD 状态有通用读入和后续类型分派。候选 `5e9dbef8…` 仅在缓存的已就绪互斥锁路径，在原 owner 门内用一次 acquire 读取取得 owner 和递归数。保留 epoch、记录类型和取消检查、非本线程拒绝、放弃结果、`UINT_MAX` 饱和拒绝、提交和回退顺序。收益预期是省通用调用、类型分派及重复状态读，代价是多一份专用代码和必须维持槽布局保证。回退为精确 `95675140…`。

初编因新源目录缺少同层冻结 `msync.h` 拒绝，保留原失败；改用已核摘要的同层头文件后通过。arm64 与 Rosetta 各 16 项与原通用准备函数的返回和提交值对照通过。300 导出及链接依赖匹配，反汇编验证原快路径的通用调用消失而原提交仍在。独立审查复核布局、递归、放弃和内存顺序。候选和原版均保持原 native 签名状态，另用签名隔离 App 同模式比较双位宽的就绪获取及实际交接，附信号量和手动事件控制；没有 M1 或默认切换。 [构建及原生检查](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-snapshot-build-v2/result.json)

实际 22 项同瓶 `msync` 完成，双位宽矩阵各 114 项通过，20 项短测经来宾日志复算并核对原配置、NTDLL、server 双入口、私有进程、XPC 和空锁。就绪获取 p50 两位宽均未变（PE32 500 ns、PE64 458 ns）。完整互斥锁交接 p50 双轮中位差为 PE32 −50 ns／PE64 +150 ns，并非一致收益；PE64 信号量控制仅一对，p99 多 7.7 µs，不能据此归因但保留为反证。拒绝采用 `5e9dbef8…`，参考仍为 `95675140…`。下一步先区分标准交接的快入口实际尝试、成功与回退，不再盲选单个微基准的指令数量。 [22 项回执](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/mutex-ready-snapshot-pilot-v1/result.json) · [独立核读](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-snapshot-audit-v1.json)

在原参考上另构建路径探针 `3bb7e994…` 及双位宽同负载 PE。只对确切来宾名、`mutex trace` 参数和本轮 nonce 记录；关闭档不输出路径。按实际两角色 TID 区分次数，`K` 为记录键或描述符未就绪，`N` 为入口前置条件拒绝，`O` 为外部 owner，`F` 为通过 owner 预读后仍未满足后续快路条件，`R/A` 为普通／放弃获取成功。独立保存混槽或溢出并拒绝当作分类，汇总不将没到达 helper 的调用猜定为某一内部路径。两架构原生开关、角色和混槽负例及 ABI 已通过，独立签名 App 已实测冒烟和退出，随后提交双位宽各一对开／关四项。插桩结果不可替代无插桩性能门槛。 [探针构建](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-route-build-v1/result.json)

独立复查限定首版读数：关闭档不调用取回入口，仅凭无输出不能确认未武装；共有对象槽和角色 TID 也不是来宾实际句柄绑定，不能仅据计数从全轮获取数相减。首版资格文件继承的控制器路径名亦不精确，不作为源码绑定证明。后续须让开／关均返回本轮 nonce 下的显式武装状态，在原等待调用处将实际来宾句柄与已缓存的槽同记，并保持原结果分开。成功的当前工作量不容许把 `A` 放弃返回计作正常取证。

首版四格都完整结束，按原日志核读后空锁、原配置、NTDLL 和 App／XPC 保持。按接收 TID 读到的 33,792 次 helper 尝试分别有 PE32 `O=19,784、R=13,999、F=9` 和 PE64 `O=20,486、R=13,296、F=10`。该证据只说明探针记录的 helper 尝试，不宣称逐轮或无插桩真实路径比例。第二版把来宾实际句柄记录在已固定缓存、调用原 helper 的同一处，两档均在关闭对象之前取显式武装状态。双架构的开关及不同句柄拒绝通过，另名签名 App 正在构建。 [首版原始核读](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-route-audit-v1.json) · [第二版构建](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-route-build-v2/result.json)

第二版四格已通过独立读回：开关状态均有本轮 nonce 回执，两个角色的来宾句柄和 slot 匹配，资格文件也对应本版控制器。接收端两位宽各 33,792 次：PE32 `O=19,545`（57.84%）、`R=14,232`、`F=15`；PE64 `O=19,739`（58.41%）、`R=14,039`、`F=14`。`O` 只证明该入口看到其他 owner 并返回 pending，不证明下一步已停驻或真实成本。原槽、配置、私有运行进程／XPC 和空锁读回。 [第二版真实路径与终态](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-route-audit-v2.json)

由于仅优化就绪成功分支未覆盖多数接收调用，另从 `95675140…` 构建 `30c45cad…`。只在唯一缓存互斥锁调用点把当前线程已经保存在私有帧的 `frame.data` 显式传给 ready helper，不重复查同一 pthread TLS。保留协调器 TLS、线程 ID、epoch、owner、事务和普通等待回退检查，不改变通知或调度。反汇编显示该函数的 TLS 查询从两次减到一次，相关提交和准备调用及 300 导出不变。收益假设覆盖就绪和外部 owner 两路，代价是内部 helper 增加对当前帧生命周期的依赖。回退为 `95675140…`；以原双位宽就绪、交接及无关对象短测做独立 A/B，尚不作采用承诺。 [构建](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-ready-frame-data-build-v1/result.json)

现有 owner 预读在协调器描述符和 epoch 资格检查之后。`fork` 子路径会标记描述符 retired 并禁止重进旧实例，故不能仅凭 `O` 占比把共享槽访问移到这些检查前。若当前 TLS 改动仍无收益，下一份证据应在同一接收线程、句柄、槽和来宾采样序号上，把 `O` 后的 frame 提升、句柄重查、协调器登记以及实际 spin／park 分开；以探针关闭的固定工作量保留可比性。该项是诊断计划，尚未实现或运行。

`30c45cad…` 实际完成前 18 项：两份矩阵各 114 检查通过，就绪 p50 两宽均未改变（500／458 ns）；完整互斥锁交接 p50 双轮中位差为 PE32 +350 ns、PE64 −150 ns，PE32 p99 多 8,350 ns。进入控制组前旧运行器报告私有 XPC label 仍登记，后四项无实际请求。已独立核对 18 份原始回执、原 inode／配置和两个 server 别名；隔离进程、XPC 和服务器锁终态正常。保留失败，不补跑、不采用。 [部分结果与终态](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-frame-data-abort-readback.json)

单独做了四次仅 App 的 XPC 注销诊断。保持同一签名 App 身份和原出生时间检查，不操作其他 job；只在本 job 已撤回后作两次明确 113 回读，若服务重现或宿主再出现即拒绝，并保留 `bootout`／`print` 的原返回。四次 `bootout` 均返回 0，随后的两次查询均为 113，Wine 启动审计恒定，没有复现旧瞬态，不能反推旧失败根因。该方法供新诊断使用，不回写之前失败。 [XPC 原始回执](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/mutex-frame-xpc-withdrawal-probe-v1/result.json)

复查指出首个停止后读取可能已为 113，原包装器却没有把这个观察传入后续防重现窗口。新等待函数保留首个停止后／失败撤回后已见的 113，任何再现均拒绝，最后仍须两次缺失和宿主空态。六项针对读序和非自有 job 的控制通过；四份原实测不改写。

在第二版已绑定句柄的 `O` 路径上编译独立 `7184cf79…`，以原 PE 记录 `O` 至普通等待入口、普通等待及其中的原始 ulock 括取，逐次统计是否调用 ulock、是否在 spin 重试及是否做迟登记。阶段总和是同一宿主的原始 TSC elapsed，未换算 CPU 周期、未证明 ulock 内真的睡眠，仍不能当作原门槛。x86-64 原生控制核对开始／结束计数、一次调用多次 ulock 及旧标记清空；第一次测试头文件同名遮挡和修复版均保留。链接后 300 导出和依赖不变，新签名私有 App 只在原 20 GiB 加已声明峰值仍获准时构建；没删缓存、数据或历史。 [探针构建](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-fallback-phase-build-v2/result.json)

真实四格完成。接收端 PE32 的 19,172 个 `O` 回退有 12,068 个调用 ulock（62.95%），PE64 19,454 个中有 11,945 个（61.40%）。普通等待括取内，ulock 子括取占 80.85%／79.95% 的累计 TSC；普通括取包含控制状态切换、探针和可能的信号重放，其余部分不是纯等待逻辑开销。两宽迟登记 12,412／12,254 次，spin 观察到变化 2,990／2,786 次。不把括取占比当作 p50 当轮归因或实际睡眠。实机中的两份新 XPC 收尾栅栏及终态独立读回通过；App-only 冒烟仍走已通过的旧逻辑。 [实机核读](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-fallback-audit-v1-verified.json)

下一项单变量候选 `0dd0b2b2…` 仅把一个有资格发布提示、不可 alertable 的互斥锁的有界轮询从 2,048 迭代改为 4,096。接近原期限仍减至零，其它对象、多对象、owner 协议、通知和重复进入内核等待时不续预算的规则不变。可能用更多 CPU 忙轮询换少量较近的内核往返，也可能抢占对端或恶化尾部；不能仅凭上方括取预言收益。回退为精确 `95675140…`。原生双宿主各 12 项预算检查与 ABI 通过，未进 Wine。另盘点四套已收尾私有 App 的 `.pcm` 生成缓存，候选回收只限这些文件，不触及对照引擎、原始证据、源码、应用本身、用户瓶或历史。 [单变量构建](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-spin-budget-build-v1/result.json)

按精确清单 `cd700606…` 回收四个已退出私有宿主的 2,004 个 Clang `CPCH` `.pcm`，每套 501 个。独立复核范围、物理路径、原字节及 12 个保留 App 执行文件。仅在隔离锁、构建进程、PID／XPC 和文件打开检查通过后，按原目录及 inode 逐文件移除。执行前后分别 21,980,033,024 和 22,200,365,056 可用字节，实测增加 220,332,032 字节，约 210 MiB；保留执行文件全部摘要再匹配。未删除保留历史或快照，不依赖目录体积宣称释放。恢复超过 20 GiB 加 640 MiB 构建准入后提交 `0dd0b2b2…` 的私有签名 App 构建。 [冻结清单](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/obsolete-pcm-plan-v1.json) · [执行回执](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/obsolete-pcm-reclaim-v1.json)

`0dd0b2b2…` 签名 App 冒烟通过，私有短测已提交。复查发现两处限制：该批的旧试验根停止器在非协作者并发启动时能看到同根其它测试瓶，新的 XPC 缺失栅栏不缩小该扫描。终态审计额外逐次核捕获列表，下一份试验需在绑定／冒烟／实测三个入口均使用单瓶停止器。另有现存的期限竞争：若轮询期间线程离核，观察到 owner 变化后会先重查获取，再核期限；延长轮询放大该窗口。12 项预算检查并未验证此竞态，因此即使短测变快也不采用当前延长版本；需独立过期对照或将额外预算限定到无限等待并分别验证。

已独立核验 `0dd0b2b2…` 的 22 项真实结果，两位宽矩阵各 114 检查通过。互斥锁交接 p50 双轮中位差为 PE32 −250 ns／PE64 −950 ns，p99 分别 **+1,350／+900 ns**；就绪快路两宽 p50 未动。无关对象的单对只作波动控制。冒烟和测试中的 1＋16 份 XPC 缺失栅栏均通过，已返回停止器回执中未捕获非目标瓶，终态原字节、inode、进程与空锁确认。保留该批，不采用、不将低 p50 抵消尾部及期限风险。 [22 项及 17 份收尾核读](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-spin-budget-audit-v1.json)

增强停止器已用相同签名 App 实际验证空作用域和错误 App 拒绝，使用固定 PID／出生时间及单一目标瓶前缀；不替换历史 App 内原停止器。另以逐字提取的 `msync_wait_single`、可控时钟及等待替身做双架构各 7 项。模拟期限在第 2,000 步，状态第 3,000 步变化：原 2,048 上限返回 `TIMEOUT`，4,096 上限发现超时后变化而返回 `PENDING`；普通上层仍在下一次期限检查前尝试提交。原上限内也能构造同类序列。这是原代码的确定性边界证据，不等同于 Windows 实时验收。仅无限等待延长的 `6bb268cc…` 另行构建，在归一化 `TIMEOUT_INFINITE` 后才用 `!timeout` 选择扩展档；两个宿主架构各 12 项预算控制通过，有限等待回原值。不宣称修复旧有限竞态，也不借有限负载宣布优化。 [定向停止器](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-spin-scoped-stopper-v1/result.json) · [期限控制](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/spin-deadline-order-v1/result.json) · [无限等待候选](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-infinite-spin-build-v1/result.json)

双位宽新 PE 只改接收端被测互斥锁的等待期限，可显式选有限／无限，发送端和握手的安全期限不变；仅作为诊断。原参考四次已实机通过，PE32 两档 p50 均 5.2 µs，PE64 均 4.6 µs，一对尾部不判断稳定收益；两份新单瓶停止器和 XPC 收尾原件读回。候选 A/B 单独保留有限控制，只有无限样本可检验扩展分支，不混入正式负载。 [参考控制实测](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-timeout-reference-audit-v1.json)

第二组只回收六套已关闭私有 App 的 3,006 个 `CPCH` 编译缓存，与第一组路径及 inode 均不重叠。18 个保留执行件及原资料不变；实际可用量增加 330,575,872 字节，满足独立 App 构建原预留后才启动。两组未删除用户瓶、App、快照或备份。 [第二组清单](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/obsolete-pcm-plan-set2.json) · [第二组回执](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/obsolete-pcm-reclaim-set2.json)

### 无限等待候选的实机结论

现有输出已由较早控制器 `0684b486…` 完成；后续改进的绑定在独占锁忙时未提交新工作，也未覆盖或复跑原批次。原 `order.json` 是旧模板，不能当新版完整预声明，用 14 份实际来宾回执、意图和原始日志独立核实际顺序。双位宽各 114 项矩阵通过。无限组的交接 p50 中位差为 PE32 −0.50 µs、PE64 −0.75 µs，p99 分别 +0.60／+1.05 µs；有限控制各一对 p50 +0.20／+0.30 µs，不作跨运行因果归因。11 份实际单瓶停止回执可核对，原配置、NTDLL、server 两入口和空锁恢复，进程及 XPC 无残留。候选不采用：虽保留原有限预算，实测尾部仍无可靠收益，也没有修复旧期限行为。新版只读绑定、完整 older App 清册与明确 14 项记录另外通过源审，不把它们追认给较早实测。 [核读](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-infinite-spin-audit-legacy-v1.json)

### 恢复验收所需条件

保留 `95675140…` 作精确整合参考，不再重复已拒绝的组合。单瓶诊断不能替代原两瓶 N；按现有独立建瓶峰值须实读至少 23 GiB。两次小批缓存回收后仍只有 20.387 GiB；随后按下方清单回收 SDK 缓存，独立复核时为 23.43 GiB，建瓶空间门槛当次已满足，提交前仍须重测。桌面低电量设置已实读电池／交流均为 0，不再要求用户改这项。

实际 Windows 的私有可用状态仍 `user_busy=true`，不连接或自动清除。为获授权后的一次短参考已准备 [PE32](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/windows-order-i686.exe) 和 [PE64](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/windows-order-x86_64.exe)，均是普通无账号 Win32 控制台程序，不需管理员。两者在现代 Windows 的原 stdout 应记录 `wine:false`、系统 build、首次状态、回调次数、两对象的状态和后续 alertable 读数；两位宽结果若不同则分别记录。未执行 Windows，也不借文档或诊断数据改写 APC 判据。

### 回收 SDK 缓存及两瓶 N 输入核对

只清理 18 套已关闭的私有 App 构建缓存中的 2,006 个 arm64 Mach-O `__CLANG,__clangast` `.pcm` 和 34 个 `STAT` `.sdkstatcache`。不包含已回收的两批 `CPCH`、现用工作树或最新无限等待 App 的缓存。未改动任何瓶、快照、备份、签名 App、源码或原始结果。看似很大的旧暂存树多为共享 APFS 数据块，未按目录体积推算回收量，也未清理那些暂存树。

首轮因把最终释放试验构建误作整合参考而在只读检查拒绝；改绑精确的 `r-v1-integrated-object-waits-v1/ntdll.so`。随后首份清单写出后因审计目录范围拒绝同步，保留未执行的清单。实际以另名清单 `f05fa27d…` 为准，按每个路径／inode／SHA 核验，经独立文件类型与范围复核，验证并发锁和错误清单均会拒绝。在私有锁、App／Wine／XPC、编译进程及文件占用检查通过后，才执行逐文件移除。实际可用量从 **22,607,659,008** 增至 **25,164,996,608** 字节，净增加 **2,557,337,600 字节（2.38 GiB）**。独立终态复核确认 2,040 个目标缺失、34 个同目录非目标文件保留、116 个保护文件的原 inode 和 SHA 不变，18 套 App 严格签名验证通过。 [冻结清单](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/sdk-cache-plan-v2.json) · [范围复核](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/sdk-cache-scope-review-v1.json) · [终态读回](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/sdk-cache-terminal-readback-v1.json)

两瓶 N 的只读预备回执绑定同一 `95675140…`、原 server 两入口、签名隔离 App、现有 `msync` 瓶、v4 夹具及原 `server/msync/msync/server/server/msync` 顺序。用历史真实 CLI 输出验证日志路径格式及会话对应；样本只作解析夹具，不计新轮次。原 150 秒单轮／440 秒整组、唤醒 ≥5× 和私有 CS ±3% 门槛不变。现场仍观察到另一项目路径的 Wine 会话，不关闭或借用它，正式计时仍要记录背景负载。 [两瓶输入预备回执](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/n-two-bottle-inputs-v1.json)

### 整合参考的独立两瓶 N

在共享试验锁内通过原 23 GiB 准入后，用签名隔离 App 固定在同一 `95675140…` 建立无账号 `Private Integrated N Server 20261212`。标准创建先在 `msync` 完成唯一一次 `wineboot --init`；随后精确停止新瓶和隔离 App、确认 XPC 连续缺失，再只把这只新瓶的同步模式改为 `server`。原四瓶配置摘要保持，两只测量瓶的 PE32／PE64 `ntdll.dll`、`kernel32.dll`、`kernelbase.dll` 均与同一安装匹配。新停止器分别以 App 路径、瓶 ID 和前缀设备／inode 绑定目标，负例拒绝其它 App、根、同实验区旧瓶和错误 inode。初始化收尾实际捕获目标 App 的 PID，并保留了 XPC 缺失原回执；不存在把 `bootout` 返回独立当作缺失的情况。原模块按 inode 恢复，两个空锁独立核对。建瓶没有计入正式 N。 [建瓶实机](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-n-two-bottle-setup-v1/result.json) · [独立读回](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/n-two-bottle-setup-readback-v1.json)

正式 v4 六轮以原顺序分别进各自的瓶，全部 CLI 0、每轮 215 项正确性检查通过、3,906 个唤醒及 3,906 个往返样本。供电端点均为交流电、两套 LPM0；每次退出后确认目标停止、XPC 连续缺失且另一瓶空闲。整个六轮 189.564 秒，最长 CLI 47.537 秒，相邻时钟采样最大 260.430 ms。独立复核按每轮的瓶 ID、前缀、模式、nonce、来宾参数和原日志复算，双瓶空锁、原模块 inode、原有配置及私有 XPC 保持。未把 4.941× 的同瓶诊断拼入这一批。

| 原 v4 指标 | `server` 中位 | `msync` 中位 | 结果 |
|---|---:|---:|---|
| 单自动事件唤醒 p50 | 14.6 µs | 2.9 µs | **5.034×**，达到此项 5× 门槛 |
| 私有临界区 | 1.207 ns/op | 1.443 ns/op | **+19.55%**，超出 ±3% |

因此本批执行完整，但两项性能门槛未同时通过，完整 N、M1 和应用门槛也不放行。私有 CS 的两侧中位是 01／03：gate-to-join 差 **483.5002 ms**，四线程批内 elapsed 的平均差 **469.0628 ms（97.01%）**。该括取可包含离核时间，并非 CPU 时间，不证明同步模式导致低速。最慢第 06 轮另见 1,610 页写出及一个 Codex CPU 取样约 59.9%，不是两侧中位对；保留这些背景记录，不能扣除或据此排除轮次。 [六轮原件](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-n-two-bottle-ac-v1/result.json) · [独立核读](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/n-two-bottle-ac-readback-v1.json) · [CS 分段复算](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/n-two-bottle-cs-elapsed-readback-v1.json)

接续另声明一个诊断提案：同一整合镜像、同两只瓶，以原 CS 工作量的命名线程夹具做八轮冷启动。前四轮覆盖各瓶各模式，后四轮逆序；在每轮用实际 spawn、PID 出生时间和四个线程 ID 绑定 QPC 工作窗，分别读 CPU 时间、指令／周期和 P/E 核占用。背景压力只用于解释，不当作排除规则；两只配置及模块按原样恢复。此方案能削弱瓶和顺位的混杂，但不等于完整 v4，也不自动授权采用实现；控制器尚未资格验证或执行。原 U 15 格／90 项及双位宽夹具已只读核验，未提交 U。 [CS 诊断提案](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/n-exact-cs-crossover-proposal-v1.json) · [U 输入](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/integrated-u-input-inventory-v1.json)

### 整合参考的两瓶临界区交叉诊断

2026-12-12 已按冻结顺序完成 8 次冷启动，耗时 104.357 秒。前四次覆盖两个瓶各两种模式，后四次反序。每轮只运行独立临界区夹具，4 个线程分别热身 1,600 万次，再执行 2.56 亿次进入／离开。两瓶均使用 `95675140…` 与 `7b0cb109…`，交流电且两套低电量设置均关闭。只在各自 QPC 工作区间内对宿主计数取差，CPU 占比的分母是四个线程各自采样区间时长之和。性能核和能效核的 IPC 分别用该类核心上四线程的指令总数除以周期总数。 [运行声明](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-cs-two-bottle-crossover-ac-v1/order.json) · [八轮原件](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-cs-two-bottle-crossover-ac-v1/result.json) · [独立复算](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/n-exact-cs-crossover-readback-v1.json)

| 轮次 | 瓶的原模式 | 实测模式 | 墙钟 ms | 区间内 CPU 占比 | 性能核占 CPU 时间 | 性能核 IPC | 能效核 IPC | 写出页数 |
|---:|---|---|---:|---:|---:|---:|---:|---:|
| 1 | msync | msync | 3546.689 | 83.23% | 54.04% | 5.259 | 3.648 | 733 |
| 2 | server | server | 3198.794 | 83.72% | 57.70% | 5.317 | 3.562 | 270 |
| 3 | server | msync | 2588.785 | 91.52% | 54.12% | 6.632 | 3.670 | 277 |
| 4 | msync | server | 2560.328 | 90.03% | 52.91% | 6.567 | 3.661 | 269 |
| 5 | msync | server | 2461.179 | 89.99% | 59.11% | 6.573 | 3.586 | 278 |
| 6 | server | msync | 3184.583 | 89.96% | 58.59% | 4.983 | 3.579 | 320 |
| 7 | server | server | 2555.253 | 89.65% | 57.54% | 6.543 | 3.588 | 153 |
| 8 | msync | msync | 2720.088 | 89.94% | 59.45% | 6.572 | 3.576 | 264 |

按原瓶分别配对，`msync` 相对 `server` 的墙钟差在原 `msync` 瓶为 +38.52%／+10.52%，原 `server` 瓶为 −19.07%／+24.63%。跨瓶各四轮的中位数为 2952.335／2557.790 ms（+15.43%）。最慢三轮分属两种模式、两只瓶，性能核 IPC 为 4.983–5.317，其余五轮为 6.543–6.632。第 5、6 轮的区间 CPU 占比和性能核时间占比相近，但性能核 IPC 相差约 24%。该关联支持继续查同一进程内的执行速率，尚不能归因于同步模式、翻译器或后台负载。保留所有背景页写出和宿主样本，正式六轮的 +19.55% 仍为失败。

复核覆盖 8 份进程启动、出生时间、加载器、命令行和来宾日志，32 个唯一线程 ID、149 次采样的 596 个线程读数均与请求和 QPC 窗口对齐。每轮 51 项检查，原配置、原模块 inode、两瓶空锁和私有 App／XPC 终态通过。首版控制器的活动模块和两瓶身份在下一轮入场及最终恢复时复查，异常中断时内存中的样本有丢失风险。后续版本将检查前移到每次停止后，并在采样结束或异常时写出已取得的样本。

### 同一进程内更换临界区工作线程

两次调用同一 `benchmark`，每次重新创建四个工作线程并执行原预热与计时工作量。来宾改动只有第二次调用，`bench_iteration`、`bench_worker`、`benchmark` 的 506、257、893 行归一化反汇编分别与单组夹具一致。首版第一轮完成 98 项来宾检查，第二组宿主采样器报 `worker process executable differs`，没有合格配对。保留第一组原始读数及失败回执，确认原槽、配置和私有进程恢复。第二版在第二组重新清点启动进程并绑定加载器，要求 PID、出生时间、设备、inode、UID、加载器 SHA 全部相同，两次实际路径也相同。首版失败原因尚未证实。 [夹具核对](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/cs-same-process-v1/comparison.json) · [首版失败](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-cs-same-process-ac-v1/result.json)

第二版用同一参考、两瓶和原八格顺序独立运行 127.831 秒。每进程 98 项通过。逐一复核 64 个不同的工作线程、288 次采样、两次 QPC 窗口和初末校准。取差的宿主采样只覆盖每个线程工作窗的 34.2%–55.9%。 [运行原件](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-cs-same-process-ac-v2/result.json) · [宿主计数与终态复算](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/n-cs-same-process-readback-v2.json)

| 原瓶／实测模式 | 第一组／第二组墙钟 ms | 第一组／第二组性能核 IPC |
|---|---:|---:|
| msync／msync | 3990.863／4001.889 | 4.454／4.423 |
| server／server | 2646.823／2528.399 | 6.577／6.649 |
| server／msync | 2459.271／2690.194 | 6.590／6.589 |
| msync／server | 3407.217／3418.548 | 5.141／5.201 |
| msync／server | 2741.280／2727.617 | 5.670／5.687 |
| server／msync | 3484.727／3323.947 | 5.294／5.329 |
| server／server | 3091.296／3071.457 | 5.337／5.339 |
| msync／msync | 2932.657／3061.179 | 5.584／5.498 |

同一进程两组的性能核 IPC 绝对差中位为 **0.034**、最大 **0.087**，16 组的总范围为 **4.423–6.649**。第三轮更换线程后 IPC 接近，墙钟却增加 9.39%。本组只支持同一进程内局部执行速率相近，仍有线程在核比例、其它时段和工作历史等差异。两瓶各自的模式对照均保留，未套用到正式 N。

### 零自旋临界区入口布局候选

实装 PE64 的 Kernel32 入口转发到 NTDLL。`RtlEnterCriticalSection` 零自旋且无竞争时，原机器码先跳到函数后部递增锁计数，再跳回写入持有者。仅在原两处分支加编译器预测提示，双位宽反汇编都改为顺序执行，PE64 同时省去保存和恢复 RBX。原子递增、递归、等待和释放语义保持。预期减少无竞争入口的跳转开销，代价是有自旋和竞争的路径可能变慢。回退为原 PE32 `4bc4aaf0…`、PE64 `31f626b2…`。先检验两种模式与两种位宽的实际入口、递归和 U/S 矩阵，再比较每瓶正序、反序各一对独立启动。每次启动内的两组是重复观测。入口指纹由单独的身份测试确认，计时进程按启动前后 DLL 身份及实际来宾会话核对。该批用于筛选，采用仍须复验原 N、其它单对象、U 和稳定性。 [两位宽重放和链接](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/cs-entry-layout-v1/result.json) · [候选差异](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/cs-entry-layout-v1/cs-entry-layout.patch)

两种位宽的参考对象和重链 DLL 均复现原字节，布局候选 PE32 为 `7165823b…`、PE64 为 `5928c390…`，导出分别保持 1,500／1,479 项。首个预检因原 Makefile 为 53,274,338 字节，超过通用读取限制而拒绝。按精确路径、大小和摘要改为分块核对后通过。四个独立身份进程验证 Kernel32 转发、入口指纹、零自旋和 4,000 次自旋配置的递归取放。双位宽、双模式功能矩阵每轮 114 项通过。

| 同步模式 | 启动顺序 | 参考双组均值 ms | 候选双组均值 ms | 耗时变化 |
|---|---|---:|---:|---:|
| msync | 09 参考 → 11 候选 | 3221.099 | 2259.365 | −29.86% |
| msync | 14 候选 → 16 参考 | 3380.678 | 2954.447 | −12.61% |
| server | 10 候选 → 12 参考 | 2542.521 | 2332.438 | −8.26% |
| server | 13 参考 → 15 候选 | 3072.733 | 2303.569 | −25.03% |

四对降幅中位 **18.82%**，分开看进程内第一组和第二组时八次同序号比较同向。第 14 轮仍有较低的性能核 IPC（5.574／5.539），候选仍有跨进程波动。16 次启动总耗时 199.308 秒，独立复算计时阶段 8 个进程的 64 个工作线程和 302 次采样。实测末六处 PE、原生模块、两瓶配置和空锁均恢复。该筛选支持继续执行新 PE 的正式六轮，跨模式差值另看原门槛。[布局 A/B 原件](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-cs-layout-ab-v1/result.json) · [复算和恢复](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/cs-entry-layout-readback-v1.json)

### 布局候选的正式两瓶 N

新 PE 两宽固定在原生 `95675140…` 和服务端 `7b0cb109…` 上。使用已有两只无账号瓶、原 v4 夹具和原顺序，单轮上限 150 秒，全组上限 440 秒。每轮停止后读回六个实际 PE 位置和候选 inode。六轮共 192.879 秒，每轮 215 项检查通过，唤醒和往返各 3,906 个样本。逐一复核进程收尾、XPC 连续缺失、启动会话、时钟和所有原始日志。末次恢复原六处 PE 与原生模块的字节和 inode，两瓶配置和空锁均通过。 [候选与顺序绑定](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-cs-layout-n-ac-v1/layout-order.json) · [正式原件](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-cs-layout-n-ac-v1/result.json) · [单独复算](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/cs-entry-layout-n-ac-readback-v1.json)

| 轮次 | 模式 | 唤醒 p50 µs | 唤醒 p99 µs | 私有 CS ns/op |
|---:|---|---:|---:|---:|
| 1 | server | 14.1 | 80.6 | 1.121 |
| 2 | msync | 2.9 | 21.2 | 1.603 |
| 3 | msync | 3.2 | 23.9 | 1.373 |
| 4 | server | 15.3 | 82.7 | 1.100 |
| 5 | server | 14.6 | 85.1 | 1.135 |
| 6 | msync | 3.0 | 24.0 | 1.549 |

两侧中位唤醒 **14.6／3.0 µs，4.867 倍**，私有 CS **1.121／1.549 ns/op，+38.18%**。两门均未通过，候选保留供复现，恢复原 PE，后续以 `95675140…` 的原组合作参考。单模式布局配对的改善不能用来抵消这轮失败，同样不与旧正式批拼接。六轮的前四组等待耗时合计在 `server` 下约 26 秒，`msync` 下约 1.6 秒。该时间差是观测结果，对后续 CS 执行速率的影响待检验。

### 同一进程内插入四组等待

在已复核的连续两组夹具中增加一个可选的中间阶段。对照直接重新创建第二组工作线程，试验组在两次 CS 间运行 v4 原顺序的信号量、两个手动事件、双信号量和四个线程各自的信号量基准。两种条件使用同一 PE。每个瓶固定其正式同步模式，前四轮覆盖四格，后四轮逆序。比较同一进程第二组相对第一组的变化，再与同模式连续两组的变化对照。中间阶段同时影响工作量和经过的时间，不能单独判定为某个 API 的因果效果。该批仅诊断，原正式判定保留。 [来宾与引用常量核对](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/cs-v4-history-v1/comparison.json)

原序前四轮取得完整的两组计数。第 5 轮第二组和随后单独提交的第 6 轮第一组，在宿主采样器建立握手时返回 `process identity differs`。这两次来宾各自正常退出、完成 231／98 项检查，第 5 轮保留了第一组的 18 次采样。两轮缺失完整的同进程计数，继续保留失败。第 7、8 轮使用单独的采样器验证加载器两条固定路径，二者必须指向同一台机器、本用户、同一设备和指定 inode 的双硬链接文件。原 PID 出生时间与加载器 SHA 校验保留。最后两轮都记录到了两个路径名，前两次拒绝没有保存导致拒绝的路径，不能反推当时根因。

| 轮次 | 模式 | 中间负载 ms | CS 第一组 → 第二组 ms | 局部性能核 IPC |
|---:|---|---:|---:|---|
| 1 | msync | 1728.18 | 3385.53 → 3336.45 | 5.314 → 5.310 |
| 2 | server | 无 | 2576.18 → 2570.67 | 6.615 → 6.581 |
| 3 | msync | 无 | 2601.83 → 2500.58 | 6.564 → 6.605 |
| 4 | server | 25576.41 | 2572.64 → 2538.40 | 6.603 → 6.573 |
| 5 | server | 26042.43 | 2466.31 → 2574.92 | 第二组未取得 |
| 6 | msync | 无 | 2580.63 → 2463.16 | 第一组未取得 |
| 7 | server | 无 | 3430.25 → 3349.18 | 5.340 → 5.331 |
| 8 | msync | 1607.90 | 2607.86 → 2552.95 | 6.540 → 6.592 |

前四轮中插入原四组等待后，第二组 CS 墙钟在 `msync` 和 `server` 分别缩短 1.45% 和 1.33%，直接连续两组分别缩短 3.89% 和 0.21%。本批未看到先行等待使同一进程的后续 CS 出现正式对照那样的大幅减速。这里前置了一轮 CS，不能排除首次执行、不同进程或运行环境的影响。第 7、8 轮独立列示。八个位置分别只启动一次，六个位置有双组宿主计数，整批不计通过。三次作用域均按原字节和 inode 恢复，原 N 两次失败不变。 [原序及第 5 轮拒绝](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-cs-v4-history-ac-v1/result.json) · [第 6 轮拒绝](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-cs-v4-history-tail-ac-v1/result.json) · [第 7、8 轮](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-cs-v4-history-end-ac-v1/result.json) · [分段复核](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/cs-v4-history-segments-v1.json)

### 互斥锁轮询后复核截止时间

恢复原 PE 和整合参考后，单独处理早先有限轮询跨过期限仍返回 `STATUS_PENDING` 的已知分支。候选 `472cc9bd…` 延用 2,048 次上限。仅在有限的互斥锁等待从轮询发现状态变化时多读一次时钟，若剩余时间为零即返回 `STATUS_TIMEOUT`。初次就绪、登记后的复查和内核唤醒不走这个新判定。收益是缩小到期后再尝试获取的窗口，代价是增加有限轮询命中时的读钟成本，而且释放已发生、读钟前被抢占也可能走超时。回退为 `95675140…`，真实调度下的返回顺序及性能均需复查。

首轮只在提取的函数上改变模拟时钟，所设有限期限低于真实调用方启用该轮询的阈值。复审后在 `test-deadlines.c` 修正对象枚举并加入真实预算与近截止限制的源码片段。宿主 arm64 与 Rosetta x86_64 各完成 1,820 个函数对照，384 项增加读钟，136 项在到期情形改变返回值。另各完成 18 个准入对照。初始剩余 9,999 个 100 ns 单位时禁用轮询，10,000／10,001 档在第 1,536 步模拟长时间离核和读钟延迟，12 项中 10 项超时、2 项保留重查。该模型只验证时钟读取和返回选择。300 个导出及链接依赖匹配，候选仅进入私有试验。 [构建回执](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-post-spin-deadline-v1/result.json) · [准入夹具](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-post-spin-deadline-v1/test-deadlines.c)

在上述夹具目录分别执行 `/usr/bin/xcrun clang -arch arm64 -O2 -DNDEBUG -std=c17 -Wall -Wextra -Werror -Wno-sign-compare test-deadlines.c -o test-deadlines-arm64` 及同参数的 `x86_64` 版本。输入含同目录的 `budget.inc`、`wait-single.inc` 和上级 `spin-deadline-order-v1/wait-single.inc`。原有的 4,096 步只用于离线压力对照。

### 有限互斥锁等待的 Wine 交接和到期观察

同一隔离 `msync` 瓶固定原 PE、服务端和工作负载，在 `95675140…` 与 `472cc9bd…` 间切换。14 次来宾均完成，PE32 和 PE64 功能矩阵各过 114 项，12 份计时各 4,096 项。2 秒有限等待用正反序各一对，按两次启动的中位数计算候选减参考。PE32 的 p50 两对分别 −0.3、+1.2 µs，合计中位差 **+0.45 µs**，p99 差 −0.50 µs。PE64 的 p50 差 **−0.65 µs**，p99 差 −4.05 µs。无限等待各一对作对照，PE32／PE64 的 p50 差为 −0.4／0 µs，p99 差为 +1.0／−1.4 µs。该批未测出一致的双位宽收益，也没有证明命中到期分支。 [运行队列](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/mutex-post-spin-deadline-pilot-v1/order.json) · [运行结果](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/mutex-post-spin-deadline-pilot-v1/result.json) · [49,152 项核读](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-post-spin-readback-v1.json)

另以 3 ms 绝对期限从来宾调用 `NtWaitForSingleObject`。每次启动 128 次，其中 16 次持有互斥锁直至等待线程退出，其余按计划时点释放。等待返回后检查双方的释放权限、是否泄漏递归所有权和能否重新取得。用同次系统时间读数区分释放调用的起止边界。下表将已到期限定义为释放调用前的读数大于或等于期限，跨期限指释放前读数早于期限且释放后读数已到期限。

| 位宽与模块 | 释放完成早于期限且取得 | 释放跨期限且取得 | 已到期限才开始释放且取得 | 已到期限才开始释放且超时 | 持锁至结束且超时 |
|---|---:|---:|---:|---:|---:|
| PE32 参考 | 44 | 4 | 37 | 27 | 16 |
| PE32 候选 | 43 | 5 | 33 | 31 | 16 |
| PE64 候选 | 44 | 4 | 34 | 30 | 16 |
| PE64 参考 | 39 | 8 | 43 | 22 | 16 |

512 次调用前读数均早于释放开始及期限，64 次持续持锁均按期或更晚超时。没有读到超时返回早于期限、成功返回早于释放开始或所有权检查失败。338 次取得、174 次超时。147 次取得的释放起始读数达到或超过期限，其中 60 次恰好相等、87 次严格晚于期限。这 147 次中，释放开始相对期限的中位偏移四轮均为 +5 µs，最大值分别为 +200、+200、+200、+216 µs。调用前读数不能证明线程已进入内核，释放括取也不是提交时刻。不能把这些成功归给轮询，或凭次数减少推断已修复。两批结束均核对原模块 inode、配置、单瓶停止、XPC 退出及空锁。 [边界夹具](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-post-spin-deadline-v1/mutex-deadline.c) · [四轮原件](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/mutex-deadline-edges-v1/result.json) · [边界读回](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-deadline-edges-readback-v1.json)

继续采用 `95675140…` 作为试验参考。下一步用同次等待的原生记录核对首次就绪、轮询变值、迟登记、内核等待返回、重查与最终提交，明确哪条路径出现越过期限后仍取得的观察，再判断是否调整。保留正式 N 失败，U、小时和应用门槛均未通过。

### 同一次等待的原生路径

2026-12-12 从 `95675140…` 编译私有诊断版 `988dd23c…`。双位宽各启动一次关闭记录和一次开启记录，使用独立签名 App 和原无账号 `msync` 瓶。按会话启动标识、轮次、接收线程 ID、句柄、绝对截止时间及同步槽绑定。线程在工作中仅写内存，所有工作线程退出后统一输出。两架构各六个启用及拒绝对照通过。读回只接收本批逐项核验的两种路径，若有其它返回或多次重试，保留原始日志单独解析。 [诊断构建](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/deadline-native-route-v1/result.json) · [四次 Wine](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/mutex-deadline-route-pilot-v1/result.json) · [逐次复核](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/deadline-native-route-readback-v1.json)

| 观察范围 | PE32 | PE64 |
|---|---:|---:|
| 开启记录时成功／超时 | 81／47 | 82／46 |
| 释放开始恰好到期／严格晚于期限且成功 | 10／23 | 14／20 |
| 释放已提前返回，等待调用返回记录达到或超过期限且成功 | 13 | 11 |
| 关闭记录时释放开始已到期限且成功 | 35 | 38 |

开启记录的 **256** 次均先读到其它持有者，进入普通等待、确认未就绪、发布迟登记，再调用一次原始 `ulock`。163 次原始返回 0，经撤销登记、重查取得并提交，93 次原始返回 −60 后超时。轮询中途发现变值的分支为 **0 次**。67 项释放启动已到期限仍取得的样本，等待前标记都早于期限，等待后标记较期限晚 5–251 µs，提交前后标记晚 5–253 µs。另有 24 项释放已在期限前 1–2 µs 内返回，接收端记录却在到期时或之后。只凭接收端返回时间一律改判超时会同时影响这些记录。

用请求的相对等待时长反推原剩余时间的读钟点，至等待前标记的差值有 248 项为 0、7 项为 1 µs、1 项为 17 µs。标记会加长进入系统调用前的路径，原始等待首尾也只能括取用户态调用。这里没有直接观察内核开始休眠、唤醒或计时器生效的时刻，关闭记录的诊断镜像也有代码布局差异。四轮 512 次来宾测试、64 次持锁对照、原生模块 inode、配置、私有进程和空锁均已复核。

下一候选只在能把最终释放时点与同次等待所见的未就绪状态相联系时，才考虑让已到期的等待返回超时。保留首次就绪和按时释放后线程晚返回的结果，回退为 `95675140…`。

### 最后一次释放的时钟候选

候选 `ff4e370b…` 先检验一个有限条件。释放方在递归计数为 1 且提示桶中存在等待者时，在协调锁内、事务提交前取一次系统时钟。提交后先写入时钟，再发布事务序号。两字段占现有共享映射内偏移 2048 起的 16 字节，位于事务头与统计区之间，不增加映射大小。等待方只对一个非 alertable、有限且非零超时的互斥锁，在已记录未就绪、其后看到空闲时核对。仅当最后一次事务比未就绪时新，且事务为同槽单条最终释放，时钟与该事务的序号相同，释放前读数达到期限，才在取得前返回超时。最初已就绪、递归、放弃和无匹配记录时沿原路径。会走到该处的相对等待和 SignalAndWait 也在影响范围。

预期能区分及时释放后延迟运行与过期后才发生的释放，代价是等待者提示读取、部分释放的读钟及共享写入。较新的无关事务会覆盖上次提交记录，提示碰撞、未登记阶段或记录发布前退出也会影响可用性。读数是提交前下界，不能证明实际唤醒来源或抗系统时间跳变。仅在隔离瓶验证，回退为原 `95675140…`，生产配方未引用。 [源码差异](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-release-clock-v1/mutex-release-clock.patch) · [构建及基础对照](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-release-clock-v1/result.json)

两种宿主架构各通过 22 项基础控制。另用共享载荷、独立文件描述和实际协调锁验证六种状态。人工构造 COMMITTED 中断，延迟通知替身产生 APPLIED，分别在时钟未发布、写入时间但未发布序号及已发布时退出，父进程经原租约回收逻辑取得协调锁。恢复回调各三次；两组子进程以不同期限竞争，终态仅有效者持有。该额外测试核的是共享状态与回收，不证明内核实际通知送达，也没有强制两个竞争者同时起跑。 [跨进程控制](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-release-clock-v1/shared-control-result.json)

原 3 ms 来宾再次以参考和本候选配对运行。参考 PE32／PE64 的释放前读数已到期限而等待仍取得分别为 40／36 次。候选的 66／66 次该类等待全部超时，41／42 次释放在期限前完成的等待全部成功。释放括取跨过期限的候选样本中 7 次取得、2 次超时，单列。两版本共 64 次持锁对照均正常超时，复查 512 条返回和所有权以及原槽恢复。该批仅使用一把被测锁，接续检验其它对象插入与同模式交接开销。 [原始边界](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/mutex-release-clock-edges-v1/result.json) · [分组读回](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-release-clock-edges-readback-v1.json)

首版交接与干扰复核。两宽矩阵各 114 项通过。有限交接 p50／p99 的候选减参考中位差为 PE32 −0.15／−1.25 µs、PE64 +0.30／+1.15 µs。无限各一对，为 PE32 +0.60／−0.70 µs、PE64 +1.00／+1.60 µs。未见一致改善。 [同瓶配对复核](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-release-clock-readback-v1.json)

第二个 512 次对照在被测锁释放后立即释放另一把无关锁。原参考在释放开始读数达到或超过期限的 129 次中取得 79 次，首版候选同类 129 次中取得 **76 次**，其中 50 次严格晚于期限。候选 76 条中有 74 条无关锁释放后的读数早于被测等待返回后的读数。这与全局最后一笔事务被覆盖相容，不能由两侧返回后的读数推断两个 API 精确返回或提交的先后顺序。首版不采用。 [干扰夹具](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-release-clock-v1/mutex-interleaved.c) · [原件](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/mutex-release-clock-interleave-v1/result.json) · [独立核读](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-release-clock-interleave-readback-v1.json)

### 按互斥锁槽位记录释放时钟

第二版 `f4ac13f7…` 将全局单条时钟改为同一共享映射内的 2,048 个定长记录，使用偏移 8,192 至 57,344 之前的 48 KiB。每条用完整对象槽号识别，以槽号余数定位。写入先将序号清零，再写时钟和对象槽号，最后发布序号。读取要求序号比当前等待最近一次看到未就绪时新、不超过当前事务、槽号匹配、释放前时钟已到期，并再核一次当前时钟仍已到期。其它对象的普通事务不再自动使记录失效。两种位宽均走相同原生模块。

代价是额外的共享读写和命中时的时钟检查。碰撞会覆盖记录，未登记、写端不参与或发布中断时可能缺失。槽复用受原有句柄引用和事务序号限制。不能据此断言某次记录就是唯一一次唤醒来源。同一槽先后多次释放且后一次未发布时，较早的记录仍可能匹配，尤其还需考虑系统时钟多次越过期限的情形。保持原参考作为回退。

两个架构分别通过 25 项状态检查与六种共享载荷场景。额外检查同桶异槽、失效记录、时钟回拨及无关事务，三个不同期限的子进程对子须双方到达后才放行。控制使用实际协调门，恢复通知仍为替身，不能保证两个进程在同一瞬间执行。 [编译与依赖](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-release-clock-v2/result.json) · [共享控制](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-release-clock-v2/shared-control-result.json)

### 第二版的同进程与跨进程复核

同一候选 `f4ac13f7…` 以两种来宾位宽分别比较三个场景。普通和交错场景复用原二进制。第三个场景由同位宽的子进程打开同一命名映射、互斥锁与事件，父进程依次释放被测锁和无关锁。每轮核对两个不同且固定的来宾 PID、实际轮次、返回状态、所有权和可再次取得，最后等待子进程退出并核对退出码。未覆盖混合位宽和新旧写端混用。 [跨进程来宾](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-release-clock-v2/mutex-peer.c)

表内到期条件为调用前读数早于截止时间及释放起始读数、释放起始读数达到或超过期限。提前条件为释放结束读数严格早于期限。持锁对照和释放跨过期限的情况单列。比值表示取得锁的次数／符合该项条件的次数。

| 场景 | 到期后释放，参考取得 | 到期后释放，候选取得 | 提前完成释放，候选取得 | 候选跨界取得／超时 |
|---|---:|---:|---:|---:|
| 同进程普通 | 78／131 | 0／127 | 91／91 | 4／1 |
| 同进程交错 | 69／129 | 0／129 | 92／92 | 3／0 |
| 父子进程交错 | 79／131 | 0／131 | 76／76 | 8／9 |

三批各 512 次。候选共 768 次，符合上表到期条件的 **387 次均超时**，符合提前条件的 **259 次均取得**。96 次持锁对照均超时。25 次跨界中 15 次取得、10 次超时。另有 1 次普通 PE64 候选 `i=102`，释放完成读数在期限后 2.003 ms，调用前读数在期限后 6.755 ms，先后相距 4.752 ms，锁在来宾调用前已可用，该次立即取得。跨进程 PE32 候选 `i=103` 的调用前读数晚 15.133 ms，属持锁对照，结果为超时。所有返回状态保留，不能从来宾时间戳直接认定内核等待入口。[普通](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-release-clock-edges-readback-v2.json) · [交错](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-release-clock-interleave-readback-v2.json) · [跨进程](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-release-clock-peer-readback-v2.json)

第二版另完成 14 项同瓶功能与性能对照。两种位宽的 U/S 矩阵各过 114 项。12 个交接计时进程各有 4,096 项样本。2 秒有限等待的四对 p50 变化为 PE32 +0.20／+0.20 µs、PE64 +0.10／+0.50 µs。按每种角色的两次启动中位数，p50／p99 差为 PE32 +0.20／−0.50 µs、PE64 +0.30／+0.60 µs。无限各一对，PE32 +0.10／+2.00 µs、PE64 −1.20／−7.20 µs。**有限等待四对 p50 均变慢**，保留为独立试验，原参考与原 N 判定保持。 [性能复核](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-release-clock-readback-v2.json) · [可重放补丁](../../engine/patches/candidates/msync/mutex-release-clock.patch)

### 释放时钟的本地成本

从候选反汇编确认将序号清零使用 `xchgq`。以单线程、同一条记录做 36 个轮换正反序区块，每格 65,536 次。分开测量空循环、系统钟换算、原发布、替代发布及两种组合。替代发布用宽松清零后跟释放栅栏，仅作本地成本对照。Rosetta x86_64 下，系统钟换算和原发布合计减空循环的配对中位为 **26.91 ns**，换发布顺序的中位差为 **0.97 ns**。原生 arm64 下分别为 19.86 和 0.015 ns。该组没有跨核共享或内核等待，不用于从 Wine 交接延迟中直接相减。先量化实际线程间的通知与协调锁交接，再决定优化。 [本地成本及原始数据摘要](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-release-clock-v2/publication-cost-result.json)

### 同一次互斥锁交接的通知和重查

以 `95675140…` 和 `f4ac13f7…` 的源码分别增加同样的测量点，得到私有 `b5a4d886…` 和 `aa88ffef…`。在交流电、两套低电量设置关闭时，双位宽分别跑六轮。每轮预热 1,024 次、测量 32,768 次，来宾按每 8 轮取一次 QPC。每种模块和位宽各有一次关闭记录、两次开启记录，交换先后顺序。关闭记录仍保留相同诊断镜像的分支、计数和线程局部访问。 [构建输入](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/handoff-stages-v1/built/result.json) · [实际队列](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/mutex-handoff-stages-run-v1/order.json) · [原始结果](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/mutex-handoff-stages-run-v1/result.json)

12 次运行共 49,152 个原始来宾计时。8 次开启轮各有 1,024 对原生记录，在主线程和接收线程的 33,792 次操作中按每 32 个测量轮次抽取一次。全部按会话、线程、句柄、同步槽、轮次和两个 QPC 端点匹配，发送提交后的事务序号等于接收取得前的序号。开启轮里有 7 轮的抽取位置 p50 高于同轮其余 3,072 项，差值范围 −0.10 至 +0.90 µs。关闭轮对应位置差值为 −0.40 至 +0.30 µs。不能把全部差值视为打点成本，也不把这些结果代入正式门槛。

| 8,192 对中的接收路径 | 数量 | 来宾交接 p50 |
|---|---:|---:|
| 调用过原始等待 | 3,013 | 7.1 µs |
| 缓存就绪路径取得 | 2,290 | 4.8 µs |
| 轮询中发现变化 | 2,093 | 2.0 µs |
| 普通重查，其余未登记样本 | 550 | 2.2 µs |
| 迟登记后未进入原始等待 | 246 | 2.2 µs |

发送端 3,016 次实际调用原始通知，返回 0 共 2,639 次，−1 共 377 次，未记录 errno。3 次有通知而接收端没有原始等待记录。通知子集里参考／分槽的读钟区间 p50 为 0／83 ns，记录发布区间为 0／41 ns，通知调用括取均为 1,416 ns，来宾交接均为 7,100 ns。分槽镜像有 1,494 次发布。单次 0 ns 表示未跨观察时钟刻度。接收端调用过原始等待的 3,013 次中，返回标记有 355 次在发送方解锁 CAS 之前的标记前，2,649 次在 CAS 之后的标记后，9 次落在两标记间或与端点重合。返回至再入协调门前中位 125 ns，再入门括取中位 84 ns。没有足够证据将原无探针的 p50 退步归因于发布时间。

首次读回在估计协调门重叠上界时把发送方已取得锁的标记当成最早可能取得时刻。改为从调用取得锁之前起算，5,902 份普通重查逐一复算，69 条上界扩大，中位增量 42 ns。原始记录保留。CAS 后的标记是上界，3 条接收提交标记早于发送解锁后标记。原始等待与通知的括取不证明实际睡眠和唯一唤醒来源。 [原始读回](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/handoff-stages-v1/readback.json) · [修正的区间上界](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/handoff-stages-v1/readback-v2.json)

无原始通知的 5,176 项中，参考／分槽两侧从发送 QPC 起点到原生释放入口的观测差中位约为 873／857 ns，两者从原生入口至解锁前的中位都为 208 ns。缓存已就绪的 2,290 项中接收端观测到等待入口时，相对发端 QPC 已过约 3.94 µs。优先验证减少无提示释放的入口成本，保留有等待者的时钟和通知。起始 QPC 按 100 ns 刻度换算，独立分位数不能相加为端到端分位数。

### 分槽时钟和无提示快速释放的组合

在 `f4ac13f7…` 上叠加已验证的最终释放入口，得到无测量点的 `eeb2f8e4…`。两种补丁重放顺序得到的三个源码文件逐字节相同，导出和链接依赖核对一致。只在协调锁内确认当前线程为最后一层持有者、同步槽和 epoch 有效、没有单对象提示或多对象登记时进入快速释放。普通释放保留分槽时钟。失败回退可能增加取引用和进门次数，且尚未登记的轮询者仍可能缺失时间戳。回退到分槽版本，正式参考仍为 `95675140…`。 [编译和重放回执](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-clock-cached-release-v1/result.json)

同一份未登录的 msync 测试瓶在交流供电、低电量模式关闭下完成 32 次。两宽候选各过 114 项矩阵。另核零权限别名、递归、所有者与遗弃语义。8 次最终释放共 32,768 份计时，20 次交接共 81,920 份 QPC，自动事件两次另核来宾摘要。下表按相邻两轮配对，单位 ns，正数为组合较慢。直接对照是 `f4ac13f7…`，不能与上批相加推算相对 `95675140…` 的改善。

| 位宽与负载 | 对照 → 组合 p50 | 配对 Δp50 | 配对 Δp99 |
|---|---|---|---|
| PE32 最终释放 | 875 → 500，875 → 500 | −375，−375 | −1,291，−4,000 |
| PE64 最终释放 | 834 → 417，834 → 458 | −417，−376 | −458，−4,291 |
| PE32 有限交接 | 4,800 → 4,100，5,300 → 4,800 | −700，−500 | −3,600，+100 |
| PE64 有限交接 | 4,000 → 3,400，4,400 → 4,200 | −600，−200 | −1,400，−100 |
| PE32 无限交接 | 4,900 → 4,400 | −500 | +100 |
| PE64 无限交接 | 4,100 → 3,700 | −400 | −1,200 |
| PE64 手动事件 | 3,200 → 3,300，3,500 → 3,400 | +100，−100 | −1,300，−300 |
| PE64 信号量 | 3,800 → 4,200，3,300 → 3,400 | +400，+100 | +800，−1,300 |
| PE64 自动事件 | 2,800 → 3,300 | +500 | +1,500 |

另用同一对模块完成两宽、三种场景的 12 次测试，每次 128 项。调用前读数早于期限与释放起点，且释放起点已到期限时，组合在普通、交错、跨进程场景分别 131、129、132 次均超时。释放结束严格早于期限时分别 87、88、76 次均取得。另有 96 次持锁超时，29 次跨界中 22 次取得、7 次超时。对照侧分别 387 次到期超时、259 次提前取得、96 次持锁超时、25 次跨界中 23 次取得。PE64 普通对照序号 40 的调用前读数已晚于释放返回 87 µs，距期限仍有 1,903 µs，单列取得。两侧各 768 条。来宾括取不证明原生分支归属，尚未登记的轮询者和槽碰撞仍需单独验证。

两批共用一次宿主冒烟，另有 24 和 8 份分段退出回执。读回原始模块 inode 17557754、两瓶配置和空闲锁、wineserver 双路径及六份 PE，原私有 App 和 XPC 已退出。两批实测结果均经独立复算。[性能读回](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-clock-cached-release-v1/readback.json) · [期限读回](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-clock-cached-release-v1/edge-readback.json) · [独立补丁](../../engine/patches/candidates/msync/cached-final-mutex-release.patch)

`sync.o` 反汇编中，`_inproc_object_operation` 的原始入口用 `testl $0xfffffffd` 和一次条件跳转选取事件和信号量。组合改用范围比较、位测试和两次条件跳转。两种镜像的其他布局也有差异。少量配对无法说明这些判断导致了回退。拟保持共用分派的原始代码，仅把互斥锁快速释放移到单独入口，以相同分槽时钟为基线验证两宽功能、交接与期限边界。若无稳定收益，保留原参考。

### 独立的互斥锁释放入口

从组合 `eeb2f8e4…` 出发，直接比较把快速释放放在共用分派和单独入口的区别。与上一节设想相同，双方都保留同一分槽时钟，用已有共用快路径作直接对照以避免同时改变释放算法。实测前冻结 34 个位置，自动事件增加反向顺序。两宽各有一份候选矩阵，释放与有限等待在两种位宽都做正反配对，手动事件、信号量和自动事件仅在 PE64 正反配对，无限等待每种位宽各一对。该项只判断入口位置的净效果。

私有构建 `a737a2c8…` 只更换 `sync.o`。沿用组合的 `client-msync.o`，300 份导出及依赖核对一致。独立入口先看设备与 msync 状态，试探引用立即记入保护帧，复核关闭标记和对象类型。释放权限掩码按原实现为零。只有未提交的 `STATUS_PENDING` 可升级保护、放下试探引用并重新取得正式引用。成功时先退出保护再写回计数。新增代价是专用入口也需要维护引用和回退逻辑。撤回此层即恢复共用分派。

原始、共用和独立三种 `sync.o` 的 `_inproc_object_operation` 符号分别位于 0x73f0、0x73f0、0x7580。省去每行地址和工具注记，绝对分支目标仅保留符号及偏移后，原版与独立版反汇编输出一致。其他符号位置、重定位和翻译后执行行为未由此证明。 [重放和构建](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-dedicated-release-v1/result.json) · [机器码对照](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-dedicated-release-v1/dispatch-comparison.json)

构建前保留 20 GiB 加 640 MiB。先将五套已收尾的私有签名 App 构建目录中的 335 个 SDK 编译模块和 5 个 SDK 状态缓存定向回收。删除前后核对 45 份受保护文件，独立核对 680 行执行记录及每个目标。净增加 423,120,896 字节。原瓶、备份、签名产物与全部试验记录保留。 [逐项清单](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/closed-sdk-plan-v3.json) · [清理回执](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/closed-sdk-reclaim-v3/result.json)

交流电、低电量关闭，34 项完成。候选两宽各通过 114 项。以下对照为同一次试验中相邻的共用入口和独立入口，单位 ns，正值表示独立入口变慢。两次自动事件对照的原始 p50 分别为 3,000 → 3,400 和 3,600 → 2,900。单看差值中位会掩盖反向结果。

| 位宽与负载 | 配对 Δp50 | 配对 Δp99 |
|---|---|---|
| PE32 最终释放 | 0，0 | −250，−333 |
| PE64 最终释放 | −41，0 | −126，−208 |
| PE32 有限交接 | +200，+200 | +500，−100 |
| PE64 有限交接 | −400，−200 | −1,200，−300 |
| PE32 无限交接 | +100 | −1,100 |
| PE64 无限交接 | 0 | −500 |
| PE64 手动事件 | −200，+100 | −400，+2,500 |
| PE64 信号量 | −400，−100 | −900，−100 |
| PE64 自动事件 | +400，−700 | +5,600，−7,500 |

两对信号量同时改善，PE32 有限交接两对变慢，手动与自动事件各一对反向。不能将上一批信号量相对分槽的差值与本批抵消，也没有证据把信号量的变化归因于某一条新增判断。独立入口不进入正式 N，停止沿该入口做同类微调。 [性能原件](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/mutex-dedicated-release-pilot-v1/result.json) · [逐项复算](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-dedicated-release-v1/readback.json) · [单变量差异](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-dedicated-release-v1/dedicated-mutex-release.patch)

同一对镜像的三个场景另有 12 次来宾测试，合计 1,536 次。独立入口 389 次到期释放均超时，254 次提前释放均取得，96 次持锁均超时，29 次跨界中 22 次取得、7 次超时。共用入口分别为 388、245、96，39 次跨界中 31 次取得、8 次超时。两侧各 768 项，没有延后调用。只按调用前读数和释放起止时间分类，不能从来宾记录判定是否走过任一原生分支。性能与边界两批有 25 和 8 份实际退出记录，另共用一次冒烟。[两瓶终态复查](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-dedicated-release-v1/terminal-readback-v1.json) 另核原模块 inode、两瓶配置、服务端双路径、六处 PE、私有进程及空锁。 [原件](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/mutex-dedicated-release-edges-v1/result.json) · [边界复算](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-dedicated-release-v1/edge-readback.json)

### 私有临界区四线程在同组内的差异

本次只复算已封存的同进程双组和入口布局两批。16 个进程，每进程两组，每组四个线程，共 128 份线程计数。按工作窗内已核对的端点，分别以性能核或能效核上的指令差除以周期差，按四个线程的最大值减最小值得到组内极差。组 IPC 使用指令和除以周期和，下表进程均值再对同一进程两组的 IPC 作算术平均。分批、分角色计算，未改变原判定。

| 批次和角色 | 进程 | 性能核组内极差中位／最大 | 性能核进程均值范围 | 能效核组内极差最大 |
|---|---:|---:|---:|---:|
| 同进程双组，参考 | 8 | 0.00707／0.01141 | 4.4383–6.6128 | 0.03405 |
| 入口布局，参考 | 4 | 0.00788／0.01122 | 5.0119–6.2946 | 0.02922 |
| 入口布局，候选 | 4 | 0.00631／0.01313 | 5.5563–7.0468 | 0.02978 |

同组四个线程在采样段的性能核 IPC 接近，组间差异无法归因于单个线程的低 IPC。仍可能有个别线程拖长整轮。同进程第 2 轮第一组 IPC 极差仅 0.00861，但四线程的完整 QPC 工作窗最长与最短差 61.466 ms。两批实际覆盖分别 34.2%–55.9% 和 39.8%–62.4%。后续优先把各线程已完成的固定工作量与宿主计数对齐，分开检查执行时间、停调及每次取放的指令和周期，避免用局部样本外推整轮。 [复算结果](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/cs-worker-dispersion-v1.json)

### 四线程工作窗口的重叠

按每组 QPC 的最后一个开始时间至第一个结束时间取四个工作窗的交集。再用最后、倒数第二个结束时间的差表示只剩一个线程还在工作窗内的时间。总墙钟另含起跑、其余收尾和 join。这里的工作窗口包含被抢占和离开 CPU 的时间。

| 批次和角色 | 组数 | 交集占总墙钟最小／中位 | 仅余一个工作窗最长 |
|---|---:|---:|---:|
| 同进程双组，参考 | 16 | 97.67%／99.42% | 12.4091 ms |
| 入口布局，参考 | 8 | 98.73%／99.52% | 9.7045 ms |
| 入口布局，候选 | 8 | 98.73%／99.02% | 11.1220 ms |

同进程双组批次最慢和最快两组都来自 msync。墙钟相差 1,542.618 ms，四个工作窗的交集相差 1,529.5625 ms。仅最后一人结束较晚无法解释这个差距。结论仅限本批，原正式 N 六轮没有相同覆盖。下一步观测固定批量起止处的计数，避免据此推定慢在特定核心、翻译器或同步模式。 [逐组拆分及局部 CPU 计数](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/cs-common-window-v1.json)

### 固定操作数的临界区完整计数

在 `95675140…`、原 PE32／PE64 和两只固定模式的无账号瓶上完成交流电六轮。每个进程重新创建两组线程。每组四线程，每线程先热身 1,600 万次，再计 2.56 亿次取放。每组分母为 2,048,000,000 次单独的进入或退出。每轮 102 项检查。两组不按独立启动计数。该实验沿用原六轮的模式顺序，操作前后加等待，排除了其他基准，不能替代正式 N。

测试线程准备后主线程在开门前等 1,000 ms。四个线程完成全部批次后暂留，主线程读 QPC、写完成标记并等 800 ms 后放行退出。宿主在门前最后一个完整采样和完成标记后首个完整采样之间取差。起点和终点均按同轮首末校准的时钟范围判定，要求两端各有额外见证。比较的工作窗从最早一批开始至最后一批结束，排除两段额外等待。程序自身报告的 gate-to-join 包含第二段等候，保留作一致性检查。 [双组程序及核心反汇编](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/cs-fixed-work-v1/comparison.json) · [预定顺序](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-cs-fixed-ac-v1/order.json)

相比原双组，`bench_worker` 和 `bench_iteration` 反汇编各 257 和 506 行。两者各四处引用的常量向后移 48 字节，逐一比较的八份 8 字节内容相同。工作线程的内层计数和外层计数均保留。48 个不同线程共 486 次四线程读取，前后 96 段相邻停驻观察的指令和 CPU 计数增量均为零。外层仍包含起跑、检查、计时及进入停驻的成本，无法等同于纯临界区指令或单个 API 的耗时。

| 进程 | 模式 | 两组工作窗 ms | 外层指令／操作 | 外层周期／操作 | 四线程 CPU 合计 ns／操作 |
|---:|---|---|---|---|---|
| 1 | server | 2738.41／2613.99 | 78.21／78.18 | 14.50／14.41 | 4.580／4.581 |
| 2 | msync | 3003.32／3062.59 | 82.08／82.26 | 17.02／17.16 | 5.292／5.327 |
| 3 | msync | 3334.13／3364.17 | 86.52／86.54 | 19.26／19.29 | 5.885／5.894 |
| 4 | server | 2427.73／2418.45 | 78.06／78.12 | 13.98／13.85 | 4.299／4.216 |
| 5 | server | 3783.13／3775.58 | 94.61／94.61 | 21.88／21.86 | 6.698／6.685 |
| 6 | msync | 3747.59／3819.69 | 94.62／94.63 | 21.70／21.71 | 6.634／6.640 |

同一进程两组指令／操作的绝对差中位 0.024，最大 0.179。第 4、5 轮同为 server，平均约 78.09 和 94.61 条，CPU 合计从 4.258 到 6.691 ns／操作。第 5、6 轮模式相反，指令量接近。纯粹等待调度不足以解释完整计数的差异，也不能把高开销只归于 msync。各自的指令、周期、CPU 开销和工作窗极值未必同组。尚未证明翻译器、某个分支或核心落点是根因。[六轮原件](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-cs-fixed-ac-v1/result.json) · [按线程和时钟复核](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/cs-fixed-readback-v1.json)

### 临界区进入和退出的顺序布局

在上述整合参考中，无竞争且没有递归的 `RtlLeaveCriticalSection` 在计数减为零时向后跳至清除持有者和原子递减，在没有等待者时又跳回返回路径。复用早先进入端的两个预测提示，另给退出端递归和等待者判断加预测提示。PE32 和 PE64 的常见进入与退出均顺序执行，原子操作、递归、唤醒条件及出错路径保留。代价是少见路径可能变慢。该次仅评估两处布局的整体效果。对照为原始两份 PE，不可把差额单独归给退出一侧。撤回为 PE32 `4bc4aaf0…` 和 PE64 `31f626b2…`。

原始 PE 均逐字节重建，候选为 `95b8bd2b…`、`7c7da332…`，导出分别为 1,500、1,479。两宽、双模式的真实入口和出口均与各自预期的前 32 字节指纹相符，验证了 Kernel32 转发、零自旋及 4,000 次自旋的递归、异线程尝试失败、等候计数、转移与最终状态。不据此声称已在内核睡眠或验证了多等待者公平性。各组的同步矩阵均为 114 项通过。 [构建记录](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/cs-paired-layout-v1/result.json) · [双侧身份与竞争检查](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/cs-paired-layout-v1/cs-paired.c)

完整 16 次已收尾。后八次 PE64 计时采用上节程序，每个进程两组取平均。比较同一模式内顺序相反的两对。CPU 取四线程两类核心的合计值，外侧括取仍含极少量门和检查工作，不能只归给锁函数。共 614 次四线程采样，边缘 128 个相邻停驻区间均未观察到指令、周期或 CPU 时间增量。

| 模式 | 对照 → 候选序号 | 工作窗 ms | 变化 | 指令／操作 | CPU ns／操作 |
|---|---|---|---:|---|---|
| msync | 09 → 11 | 2578.70 → 2674.41 | +3.71% | 78.13 → 80.41 | 4.520 → 4.703 |
| msync | 16 → 14 | 2423.57 → 2710.44 | +11.84% | 78.00 → 80.17 | 4.309 → 4.767 |
| server | 12 → 10 | 4398.88 → 2733.00 | −37.87% | 106.73 → 80.13 | 7.767 → 4.769 |
| server | 13 → 15 | 3029.18 → 2755.12 | −9.05% | 82.22 → 80.29 | 5.240 → 4.755 |

四次候选均值较集中，两次 msync 对照都快于候选。四对合并中位数会掩盖方向差异。保留原参考，不将该候选送入正式 N。原 PE 六处、原生模块、两瓶设置和进程收尾已核。 [实机原件](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-cs-paired-layout-ac-v1/result.json) · [成对复核](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/cs-paired-layout-readback-v1.json)

### 无竞争进入和退出减少栈操作

前一版 PE64 即使走无竞争路径，进入和退出都调整栈指针。将自旋、竞争和递归分支放到独立的内部函数，保持锁计数与唤醒条件。非零自旋先尝试获取，再按原规则轮询。普通获取只递增一次，已有持有者时再分递归或等待。最后一次退出先清持有者，再原子减计数并按原条件通知。代价为低频分支多一个函数边界，未获取即退出时的调试函数名也会变化。保留原版 DLL 作回退。

首次构建仅用 `noinline`，两个 PE64 入口仍各需 40 字节栈空间，未提交实机。第二版让当前 MinGW GCC 通过 `noipa` 关闭三个内部函数的跨过程优化。实测前反汇编已确认 PE64 两个无竞争路径没有调整栈指针，低频路径改用尾跳转。该结果只覆盖当前编译器与配方，不假定其他工具链行为相同。PE32 `331ac56a…`、PE64 `40c24a7e…` 导出与原件一致。PE32 仍有 EBP 栈帧。忙等待成功后的机器码先写持有者再把递归数置为一，旧版先写递归数。这两次写入均在获得锁之后，不能宣称中间状态或回溯完全相同。负递归诊断标签从 `RtlLeaveCriticalSection` 变为 `leave_critical_section_nested`。用原参考直接对照，功能程序与固定计数程序均不改变。 [首次构建](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/cs-leaf-layout-v1/result.json) · [第二版及输入摘要](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/cs-leaf-layout-v2/result.json) · [试验补丁](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/cs-leaf-layout-v2/cs-leaf-layout.patch)

四次身份实测验证了转发、递归、另一线程进入和释放，PE32 的进入／退出指纹为 38876905／1107398169，PE64 为 3453026006／2578070864。四次同步矩阵各过 114 项。八次 PE64 计时有 16 组、64 个线程、541 次四线程采样，前后相邻的 128 个停驻区间均未观察到指令、周期或 CPU 增量。两组分别完成原定操作数，以下每次启动各取两组均值。

| 模式 | 对照 → 候选序号 | 工作窗 ms | 变化 | 指令／操作 | CPU ns／操作 |
|---|---|---|---:|---|---|
| msync | 09 → 11 | 2556.50 → 2584.12 | +1.08% | 78.09 → 82.98 | 4.480 → 4.562 |
| msync | 16 → 14 | 2547.74 → 2195.33 | −13.83% | 78.08 → 74.77 | 4.488 → 3.903 |
| server | 12 → 10 | 2552.10 → 2238.49 | −12.29% | 78.16 → 74.89 | 4.470 → 3.940 |
| server | 13 → 15 | 2464.60 → 2235.05 | −9.31% | 78.13 → 75.07 | 4.262 → 3.872 |

第一个 msync 配对的两组分别慢 1.035% 和 1.125%，对应的平均指令、周期、CPU 时间分别增加 6.25%、3.96%、1.82%。另外三对均更快。按已有布局试验进入正式六轮前的[筛选方法](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/run_cs_layout_n_v1.py)，四对启动均值及各自两组都需改善。两批均不晋级。这里是同模式更换 PE，不能用正式 N 对不同模式的 ±3% 容差去判这个 +1.08%。没有重跑原 N。三批 38 项均经独立复核和终态读回，原生槽 inode 17557754、服务端两条路径 inode 17557729、六处 PE、两瓶配置与空锁、私有 App 和 XPC 均已核对。 [原始对照](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-cs-leaf-layout-ac-v1/result.json) · [工作窗和计数复算](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/cs-leaf-layout-readback-v1.json)

### 缩小到工作窗口内的计数差范围

整段取差包含门前后的工作，故另按真实时钟校准把每个线程的首末批次夹在两组读数之间。对每个单调累计计数，完全位于工作窗内的首末样本差为下界，开门前最后读数到全部完成后首次读数之差为上界。两者都除以同一组总操作数，仅作为整段计数范围。比较两进程时，用试验下界减对照上界得到差值下界，反向端点给出上界。CPU 按原时基换算，仍受计数精度影响。这些是观测范围，不是置信区间。

| 固定操作数的进程对比 | 指令差／操作 | 周期差／操作 | CPU 差 ns／操作 |
|---|---:|---:|---:|
| 参考 msync，02 → 03 | +0.717 至 +9.045 | +1.375 至 +3.144 | +0.325 至 +0.886 |
| 参考 server，04 → 05 | +13.486 至 +21.115 | +7.247 至 +8.785 | +2.208 至 +2.699 |
| 减少栈操作 msync，09 → 11 | +1.790 至 +8.656 | +0.013 至 +1.231 | −0.098 至 +0.291 |
| 减少栈操作 msync，16 → 14 | −7.915 至 −0.478 | −2.585 至 −1.300 | −0.831 至 −0.419 |

同镜像相邻的 server 轮次与两对省栈 msync 轮次的指令差，即使取保守端点也不跨零。门外的额外工作不足以解释全部差值。09 → 11 的 CPU 差范围包含零，不能仅凭外层 1.82% 推断锁函数本身的 CPU 时间变长。 [三批逐组区间](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/cs-interior-bounds-v1.json)

原 PE64 程序的 `bench_iteration` 在进入临界区调用前通过跳转表选择负载，随后两次通过导入表调用取放。下一步使用同一进程、同一个来宾程序比较原有分派与专门调用取放的路径，交换次序，沿用相同的操作数、入口和宿主计数。该诊断用于区分夹具路径与实际同步成本，不替换正式程序，不能直接证明翻译器行为。

### 同一进程内绕过测试负载分派

单独的 PE64 诊断程序在每次迭代开头读取同一个选择标记。两条路径都执行一次条件判断。一侧经过原负载选择的读取、比较、寻址及间接跳转，另一侧直接转至相同的两次临界区调用。每组启动前设置标记，在全部线程退出后才切换。原 v4 不变。

反汇编与 PE 节表、导入表已独立核对。链接时表基址为 `0x14000b19c`，负载编号 7 对应第八项。该项及位于 `0x140001f46` 的条件分支都到达 `0x140001f70`，再经 `0x140001f74`、`0x140001f7e` 两处相同的导入调用完成进入和退出。先后顺序和模式在前四次交叉，后四次反序，每进程两组新线程。计时沿用上一节工作窗，门前后停驻不计入工作窗。 [源程序](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/cs-dispatch-v1/private-cs-dispatch.c) · [反汇编](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/cs-dispatch-v1/iteration.asm) · [顺序和输入](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-cs-dispatch-ac-v1/order.json)

八次交流电冷启动均完成 102 项检查。每次各两组、每组四线程，每线程 2.56 亿次取放，共 64 个线程、543 次四线程采样。128 段相邻停驻读数的 CPU 和指令增量均为零。两种模式各两次以跳转表开始、两次以直接分支开始。下表顺序按处理方式统一，变化率按直接分支相对表路径计算。

| 轮次 | 模式 | 首组 | 表 → 直接的工作窗 ms | 变化 | 表 → 直接的外层指令／操作 |
|---|---|---|---|---:|---|
| 1 | server | 表 | 2600.90 → 2381.18 | −8.45% | 83.15 → 71.99 |
| 2 | msync | 直接 | 2574.62 → 2318.03 | −9.97% | 83.15 → 72.23 |
| 3 | msync | 表 | 2499.80 → 2239.60 | −10.41% | 83.34 → 72.23 |
| 4 | server | 直接 | 2446.76 → 2159.34 | −11.75% | 83.20 → 72.02 |
| 5 | server | 直接 | 2474.85 → 2249.29 | −9.11% | 83.21 → 72.01 |
| 6 | msync | 表 | 2564.55 → 2128.61 | −17.00% | 83.19 → 72.06 |
| 7 | msync | 直接 | 2516.80 → 2209.12 | −12.23% | 82.96 → 72.05 |
| 8 | server | 表 | 3635.93 → 2145.73 | −40.99% | 99.54 → 71.99 |

按完整精度计算，工作窗变化率中位为 −11.08%，直接优先时 −10.86%，表优先时 −13.70%。分模式为 msync −11.32%、server −10.43%。八对外层指令差中位 11.14 条／操作，内外界法每对下界均为正。第八轮四线程走表路径各为 99.53–99.56 条，直接路径各为 71.97–72.00 条。该轮工作窗内指令差的保守范围为 22.68–31.86 条，第一至第七轮各自上界均未超过 16.21 条。该异常值得追查，不能只用常量分派开销解释。 [原始结果](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-cs-dispatch-ac-v1/result.json) · [独立读回](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/cs-dispatch-readback-v1.json)

正式 v4 的 SHA-256 仍为 `0ec427ff6067bad92fa065f54dec68e85f7d6849c241d9d09655ba2f27aa8cc9`。复核其第八个表项指向 RVA `0x1f60`，两处取放调用在 `0x1f64` 和 `0x1f6e`。诊断程序多了标记读取与分支，寄存器使用和布局也有差别。不能从这组数据断定 v4 正式差值由跳转表造成，也不能算成引擎加速。两瓶、原模块、私有宿主与锁已恢复。[正式与诊断程序的表项](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/cs-dispatch-v1/table-addresses.json)

接续保留同一进程和同一调用点，追加第三组重复首条路径，比较表／直接／表和直接／表／直接，确认高指令组能否随路径返回。保持同一整合参考和原正式工作量，分开记录冷启动差异。若高开销在直接路径也复现，转查两条路径共有的调用和线程执行成本。

### 同进程第三组返回首条路径

在双组诊断基础上只追加第三组，再次选择首组路径。循环反汇编去掉文件名后逐行一致。同一 PID 及出生时间、三组各四个新线程、相同预热与工作量和同一取放调用点。八次启动均完成 151 项检查，共 24 组、96 个不同的 TID 和 846 次四线程采样。192 个相邻停驻观察区间均未见 CPU 时间和指令增量。下表用同一路径首尾均值与中间组比较，变化率统一为直接路径相对表路径的工作时间差。首尾变化为第三组相对第一组。

| 轮次 | 模式 | 首尾路径 | 三组工作窗 ms | 外层指令／操作 | 直接相对表 | 首尾变化 |
|---|---|---|---|---|---:|---:|
| 1 | server | 表 | 2615／2307／2655 | 83.21／72.06／83.23 | −12.46% | +1.54% |
| 2 | msync | 直接 | 2672／2960／2684 | 76.02／87.39／76.30 | −9.54% | +0.46% |
| 3 | msync | 表 | 3034／2730／3102 | 87.36／76.08／87.34 | −11.01% | +2.21% |
| 4 | server | 直接 | 2148／2459／2156 | 72.10／83.20／72.09 | −12.49% | +0.37% |
| 5 | server | 直接 | 2185／2517／2175 | 71.92／83.21／71.95 | −13.39% | −0.49% |
| 6 | msync | 表 | 3063／2667／3043 | 87.27／76.07／87.24 | −12.63% | −0.66% |
| 7 | msync | 直接 | 2165／2463／2137 | 72.07／83.17／72.05 | −12.67% | −1.26% |
| 8 | server | 表 | 2541／2168／2476 | 82.99／72.09／83.07 | −13.57% | −2.58% |

直接相对表的工作窗中位变化为 −12.56%，直接先、表先分别为 −12.58%、−12.54%。16 次相邻比较中，表减直接的指令、周期与 CPU ns／操作的最小下界分别为 6.146、0.944 和 0.250。首尾同一路径外层指令差的绝对值最大 0.280 条，每对首尾指令差范围均包含零。首尾工作窗绝对变化中位 0.96%。上批单次表路径 99.54 条的高值没有复现。

第 2、3、6 轮两条路径都相对其余五轮高约 4 条。按每进程同路径取均值，用这三轮下界的最小值减其余五轮上界的最大值，表路径为 +0.448，直接路径为 +1.194。个别工作组的范围仍有重叠。该分组来自观察，三轮恰为 msync，但同模式第 7 轮较低，每模式固定一个瓶，无法区分模式、启动和瓶的影响。测到的路径差额不能扣减正式 v4。保留共有取放调用的归因问题，下一项使用原 U 的共享锁和其他同步负载独立验收。 [三组程序](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/cs-route-return-v1/private-cs-return.c) · [原始结果](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-cs-route-return-ac-v1/result.json) · [逐轮复核](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/cs-route-return-readback-v1.json)

### 整合参考的 U 双位宽预检及正式顺序

U 的临界区基准让所有线程更新一把零自旋锁保护的序列，含最终计数与校验字检查。它和 N 的每线程私有临界区是两个负载，不能互相替代。以 `95675140…`、`7b0cb109…` 和原两份 NTDLL PE 在独立实验环境中执行。Windows 仍未连接。

使用封存的 `ae2157e1…` 源文件核对原协议记录，当前工作树同名文件摘要不同。未重建或修改旧来宾。PE32 `d55065c2…`、PE64 `bdff826d…` 及验证器 `1acfb2dd…` 均按原件校验。原 U 的 10 份短测和 90 份性能历史日志经离线解析，15 格原始中位数及判定复现，未混入本次样本。 [原始协议](/Users/cervantes/Cider/out/sync-user-bench-20261024/performance-protocol-v1.json) · [输入清单](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/integrated-u-input-inventory-v1.json)

本轮沿用原 Win32 参数和工作量，将原瓶名按同步模式一一映射到现有两只无账号实验瓶，使用本实验室的签名应用和限定目标瓶的退出工具。每项由打包 CLI 提交，在会话核对瓶、引擎、加载器、同步环境、工作目录、参数和唯一标识。逐项确认实际启动前后交流电、低电量模式关闭、客户端 120 秒和时钟差 2 秒限值、工作计数、退出、原始日志摘要。相邻样本间确认应用、私有 Wine 和 XPC 已退出。未把原 N 的整队 440 秒限值移作 U 的整队限值。

预检在 msync 瓶按原顺序完成 10 次，每位宽各 5 种负载，2 线程、每线程每批 2,000 次、两批。每位宽 CS、SRW、CV、WaitOnAddress、InitOnce 分别通过 37、35、41、40、33 项检查，共 372 项。预检结束时原槽、配置、PE 和两瓶空锁已复查。首次读回中 `batches` 被阶段行数覆盖，误显示为 4。保留第一版并从同一批原件复核，第二版分别记录请求 2 批和 4 条预热／测量阶段行，其他字段逐项一致。 [短测原件](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-u-preflight-ac-v1/result.json) · [修正读回](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/u-integrated-preflight-readback-v2.json)

正式队列在两瓶上按原顺序执行 PE64 的 15 格，每格 2、4 或 8 线程中指定的一档，三个 server 和三个 msync 运行。每个运行 4 批，预热与测量共 8 条阶段记录。每批每线程 CS 和 SRW 各 2,000,000 次、CV 20,000 次、WaitOnAddress 40,000 次、InitOnce 64,000,000 次。取每批最早线程开始到最晚线程结束的 QPC 区间，四批相加后除以总完成的线程迭代数。每格各模式取三次中位数，按 msync／server − 1 计算偏差，绝对值须 ≤3%。不扣除基准开销，不剔除样本，不重试。 [正式顺序](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-u-performance-ac-v1/order.json) · [实际执行器](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/run_integrated_u_v2.py)

### 整合参考的 U 正式成绩

2026-12-12 23:45 至 12-13 00:02（新加坡时间）正式队列在 1,025.057 秒内完成 90 次独立启动，含 11,772 项检查、360 个预热和 360 个测量阶段、1,680 份测量线程工作窗。单次客户端最长 20.219 秒。全部 90 条 CLI、会话和原件摘要、运行标识、时钟与供电、每次私有退出及最终恢复均通过复核。15 格无中位数并列，**8 格在 ±3% 内，整套 U 不通过**。下表按两个模式各自三个整轮耗时的中位数计算，正值表示 msync 时间较长。判定用未舍入值。

| 负载 | 2 线程 | 4 线程 | 8 线程 |
|---|---:|---:|---:|
| 共享临界区 | −0.51% | **+7.24%** | **−3.94%** |
| SRW 读写锁 | −2.87% | +1.61% | **−4.32%** |
| 条件变量 | +0.70% | **−5.05%** | −0.50% |
| WaitOnAddress | −0.75% | −0.08% | +2.04% |
| InitOnce | **−17.64%** | **+10.98%** | **+4.74%** |

[90 项结果](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-u-performance-ac-v1/result.json) · [原始线程时间戳复算](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/u-integrated-performance-readback-v2.json) · [按批分解](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/u-worker-windows-v1.json)

对每个测量批，将最早开始到最晚结束分解为三项之和。每个线程分别计算结束减开始、开始减本批最早开始和本批最晚结束减该线程结束，再对线程取平均。这是同一个 QPC 区间的恒等式，不能当作执行 CPU 时间或调度归因。对比两侧中位轮，以下值是四批合计的 msync 减 server，单位 ms。中位轮不一定属于同一个相邻配对。

| 超限负载 | server → msync 序号 | 平均工作区间差 | 起点差变化 | 终点差变化 |
|---|---|---:|---:|---:|
| 2 线程 InitOnce | 25 → 26 | −160.044 | +0.004 | +0.359 |
| 4 线程 CS | 34 → 36 | +100.679 | +0.001 | −0.906 |
| 4 线程 CV | 47 → 44 | −84.998 | −0.005 | −0.125 |
| 4 线程 InitOnce | 59 → 57 | +95.291 | −0.001 | +4.558 |
| 8 线程 CS | 64 → 66 | −250.980 | −0.003 | +26.951 |
| 8 线程 SRW | 71 → 72 | −668.919 | −0.007 | +159.800 |
| 8 线程 InitOnce | 85 → 87 | −39.940 | +0.181 | +106.220 |

四线程 CS 两侧中位轮各 3,200 万次取放，持有者变化次数为 1,225,695 和 1,349,387。八线程两侧共各 6,400 万次，分别为 7,571,210、7,577,714 次变化。持有者变化次数与用时不必成比例，不能把差值简单除以变化次数推算切换耗时。

两线程 InitOnce 的三对相邻差依次 −17.64%、−6.23%、−1.39%，四线程为 +20.13%、−34.51%、−1.38%，八线程为 +3.59%、−38.14%、+26.07%。八线程第 87 轮的第二、四个测量批，主线程分别晚于倒数第二个完成的线程 120.949、167.606 ms。全部六轮共 24 个测量批中仅四批是主线程最后完成，不能泛化为主线程总是较慢。没有证据证明由某个同步模式、某条指令或某种核心造成差异。

原生槽已恢复至 `3c80363b…` 的原 inode 17557754，wineserver 两路径是同一 inode 17557729，六处 NTDLL PE、两瓶配置、空锁与私有宿主均已复查。`95675140…` 仅作为试验参考，未改默认引擎。完整 N、U、此组合自己的连续小时、整包与应用仍未验收。

### KernelBase 的 InitOnce 完成态与回退分离

2026-12-13 因正式 U 的三档 InitOnce 均超限，先验证能否降低高频已初始化调用本身的成本。整合参考的两份 KernelBase 已有一次 acquire 读取状态 2 后返回并按需回填上下文的逻辑。将未完成状态下调用 `RtlRunOnceExecuteOnce` 并转换结果的部分移至 `DECLSPEC_NOINLINE` 内部函数。没有改变状态掩码、内存读取方式、回调参数和布尔值转换。PE64 已完成路径不再申请并释放 40 字节栈区，未完成路径增加一次尾跳。PE32 快路径仍有栈帧且增加寄存器保存，这一轮只对 PE32 做功能验证。

以 `fe251f7b…` 为源码基准，重新编译并重链精确复现 PE32 `3d2ce62a…` 与 PE64 `05ecef78…`。候选分别为 `0dc0632a…` 和 `ba6d1920…`。对象的代码变化仅在包装器和新的回退函数，DLL 的 1,436／1,434 个导出名称和序号不变。`InitOnceExecuteOnce` 的相对地址未变，其他导出中有 77／31 个地址发生变化。不能把运行差额完全归因于栈操作。 [补丁](../../engine/patches/candidates/initonce/kernelbase-once-tail.patch) · [编译和重放](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/kernelbase-once-tail-v1/result.json)

候选构建输入的同路径负例发现摘要表键覆盖，编译前已加六个独立路径及设备和 inode 检查，重放与负例通过。原始生成记录保留。复审后另存的[构建检查](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/kernelbase-once-tail-v1/build_once_tail_v2.py)补齐两个目标架构的候选对象、标准错误记录等已有文件和失效链接拒绝，22 个路径负例通过，未重跑构建。

在相同两瓶和相同的 `95675140…` 上核对原件和候选的双位宽 Kernel32 转发与 KernelBase 函数入口前 32 字节。覆盖门控并发回调、发布的上下文、空输出指针、回调返回失败后重试、已完成回调不再调用及异步和同步边界。不能证明所有其他线程都进过内核等待，没有覆盖异常展开或并发失败接任。候选另有双位宽、双模式各 114 项矩阵。计时沿用正式 U 的 PE64 程序和参数，分 2、4、8 线程，msync 顺序为原／候／候／原，server 相反。每次四个测量批全部保留，按同线程数、同模式相邻两次启动配对。正式 U 判定不变。 [身份及语义程序](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/kernelbase-once-tail-v1/verify-kbtail.c) · [顺序](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-kb-tail-ab-v1/order.json)

36 次于 365.126 秒内完成。原件和候选分别在两瓶、两位宽核对过函数指纹与语义。PE32 原件／候选为 1084568053／3125303357，PE64 为 714750898／3601697977。24 次 PE64 计时共 96 个测量批，2,840 项检查。下表为四个测量批汇总的 ns／完成迭代，正值为候选更慢。

| 线程 | 模式 | 原 → 候序号 | 每次迭代 ns | 相对变化 |
|---:|---|---|---|---:|
| 2 | msync | 13 → 15 | 1.46598 → 1.85620 | +26.62% |
| 2 | msync | 20 → 18 | 1.63476 → 1.49857 | −8.33% |
| 2 | server | 16 → 14 | 1.63593 → 1.46534 | −10.43% |
| 2 | server | 17 → 19 | 1.78162 → 1.46571 | −17.73% |
| 4 | msync | 21 → 23 | 1.78741 → 0.88987 | −50.21% |
| 4 | msync | 28 → 26 | 1.13315 → 1.07001 | −5.57% |
| 4 | server | 24 → 22 | 0.88285 → 0.88657 | +0.42% |
| 4 | server | 25 → 27 | 1.76659 → 0.94359 | −46.59% |
| 8 | msync | 29 → 31 | 0.84637 → 0.82025 | −3.09% |
| 8 | msync | 36 → 34 | 0.86742 → 0.69808 | −19.52% |
| 8 | server | 32 → 30 | 1.01279 → 0.79597 | −21.41% |
| 8 | server | 33 → 35 | 0.72914 → 0.93916 | +28.80% |

12 对中 9 对用时下降，配对变化中位 −9.38%。第 21、25 轮原件的四个测量批都偏慢，每批每迭代分别为 1.710–2.004 和 1.713–1.890 ns。第 24 轮同一原件的四批为 0.872–0.896 ns。21 → 23 和 25 → 27 的四批工作窗合计差分别为 −919.082 和 −842.756 ms，平均线程工作区间合计差为 −921.341 和 −853.033 ms。两对显著降时都受原件所在进程慢档影响，无法据此确认候选的可重复收益。

反向样本中 13 → 15 和 33 → 35 分别多用 199.791、430.107 ms，平均线程区间贡献 +198.675、+317.646 ms。29 → 31 虽然总时间缩短 53.497 ms，平均线程区间合计却增加 193.711 ms，终点差缩小 247.280 ms。不能将每次用时下降都解释为线程执行更快。候选不采用。原 90 项正式 U 结论保留，不重跑同一队列。

120 份变更回执、六处 KernelBase 和六处 NTDLL 的原始字节及 inode、原生槽、两瓶配置和空锁、私有 XPC 与进程清单均已核对。 [全部原件](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-kb-tail-ab-v1/result.json) · [配对及终态](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/kernelbase-once-tail-readback-v1.json) · [四批 QPC 差值](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/kernelbase-once-tail-v1/qpc-deltas.json)

接续先比较同一 PE 上的四线程慢档与快档，保留原 InitOnce 回调、上下文校验和正式循环。用此前已验证的线程身份及工作窗内外计数办法，将四组测量批分别绑定到各自的线程代次。分别核对预热和正式批次的指令、周期与离开 CPU 的时间。计数诊断不能替代原 U，原 N、候选自己的连续小时、整包和应用验收仍待。

### 四线程预热的逐线程读数

补查正式 U 的 6 轮及候选对照的 8 轮四线程 InitOnce 原件，各自单列，不拼接计分。在候选对照中，仅比较原件的四个启动进程。每个进程 4 批，每批同一线程先预热 262,144 次，再测量 64,000,000 次。这里按单个线程自己的 QPC 时长除以该线程操作数，与 U 的整组吞吐分母不同。

| 原件序号 | 模式 | 16 条预热记录范围 ns／次 | 16 条测量记录范围 ns／次 |
|---:|---|---:|---:|
| 21 | msync | 6.429–9.583 | 6.770–8.014 |
| 24 | server | 2.721–4.351 | 3.422–3.586 |
| 25 | server | 6.236–7.451 | 6.781–7.558 |
| 28 | msync | 3.632–4.893 | 4.342–4.696 |

21 和 25 两进程的最小预热值已经高于 24 和 28 两进程的最大值，四批的所有工作线程都出现了这个差别。两种模式中都有快慢进程。该轮 36 次启动的后台监测均有写出页数增量，范围为 93–518，不能声称背景完全静止或归因于分页。下轮计数要覆盖预热开始之前，保留每批线程身份以及准备到开门间隔，避免把形成于预热的差别漏掉。 [各批原始时间重算](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/kernelbase-once-tail-v1/four-thread-warmups.json)

### 四线程 InitOnce 预热前后与连续执行

2026-12-13 在整合参考的两只固定模式瓶中各冷启动四次。每次用原 4 线程 x64 InitOnce 工作量，4 批各 262,144 次预热和 64,000,000 次测量，保留主线程，每批重建三个同伴。正式来宾程序不变。诊断程序的 `worker_interval` 和原版反汇编各 1,086 行，归一化后余一处分派表地址不同。两份 PE 的表项都将 InitOnce 导向函数偏移 0x408，循环及上下文检查一致。 [诊断源文件](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/initonce-phase-counts-v1/once-phases.c) · [循环比对](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/initonce-phase-counts-v1/loop.json)

另设协调线程，在四线程准备完毕与末次测量完成后分别停驻约 1,000 和 350 ms。每次启动两批在预热和测量之间也停驻约 350 ms，另两批连续执行，同一模式轮换中间两批和首末两批。宿主在停驻期间检查相邻的用户、系统、分核指令与周期读数保持一致。每次启动的 4 个线程名与宿主内核 ID、进程出生时间、加载器文件和两端校准均已核对。各有 13 个不同宿主线程 ID，共 104 个。首轮前置校准第一次的偏移范围宽 3,833 ns，超过 2,000 ns，原件保留，使用第二次校准。八轮的入选时钟合并范围为 167–250 ns。

32 批共 840 项检查、1,300 次四线程采样、80 个停驻点、885 对相邻稳定读数。表中为每进程同类两批的平均测量工作窗。括号内先按批将完全落入测量窗内的各线程 CPU 时间合计除以取差时间合计，再将同类两批的比值等权平均。停驻时间不计入来宾工作窗。

| 轮次 | 模式 | 连续 ms | 中间停驻 ms | 停驻相对连续 |
|---:|---|---:|---:|---:|
| 1 | server | 277.06（91.3%） | 273.49（90.9%） | −1.29% |
| 2 | msync | 390.12（91.2%） | 437.31（84.6%） | +12.10% |
| 3 | msync | 290.16（87.9%） | 276.92（91.5%） | −4.56% |
| 4 | server | 530.15（91.3%） | 539.30（91.1%） | +1.73% |
| 5 | server | 228.26（92.4%） | 228.91（92.4%） | +0.28% |
| 6 | msync | 278.70（90.3%） | 273.00（92.3%） | −2.04% |
| 7 | msync | 279.07（90.1%） | 277.45（90.5%） | −0.58% |
| 8 | server | 275.60（91.0%） | 280.65（91.7%） | +1.83% |

第 4、5 轮模式及停驻顺序均相同。用慢轮两批内界较小者减快轮两批外界较大者，统一以每批 256,000,000 次测量为分母。连续批每次测量至少多 36.250 条宿主指令、13.001 个周期和 3.874 ns 的线程 CPU 时间，中间停驻批分别至少多 36.193 条、12.977 个周期和 3.848 ns。连续批的外界还包含预热，已将合并计数换回同一测量分母。纯等待调度无法解释这两轮的全部差值。

第 2 轮首批 484.84 ms，后三批 389.53–390.70 ms。首批的测量内窗 CPU 占比 77.68%，其余约 91%，性能核 CPU 份额从首批 34.01% 到其余约 60%。该轮首末的指令范围重叠，不能把首批异常单独归于一次暂停或调度。128 个预热线程工作窗内没有完整采样，中间停驻的预热计数包含开门、末屏障与可能的自旋，只能作为上界。正式 U 的工作窗与本研究的宿主计数不能互相替代。 [原件](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-once-phases-ac-v1/result.json) · [计数复核](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/initonce-phase-counts-v1/readback.json) · [内外界](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/initonce-callsites-v1/outer-and-inner.json)

### 保持目标函数不变并轮换调用点

对照程序在同一 PE 放入两个独立编译的四线程 InitOnce 循环。RVA `0x1c00` 为 0 号，`0x1b00` 为 1 号。至末个跳转的 239 字节中，归一化 6 处相对位移后的指令相同，结尾填充不同。两次调用都在各自函数偏移 `0x4c` 处，共用 IAT `0xd450` 的 `KERNEL32.dll!InitOnceExecuteOnce` 和回调 `0x14c0`。每批创建工作线程前选择其一，记录实际偏移。每次启动四批覆盖两个调用点和两种停驻方式的各个组合。8 个进程、32 批、840 项检查、104 个宿主线程 ID、1,215 份四线程采样。 [程序与调用点](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/initonce-callsites-v1/once-sites.c) · [原始结果](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-once-callsites-ac-v1/result.json)

同进程同停驻方式按 1 号相对 0 号配对。16 对中 9 对较慢，中位 +0.79%，16 对的指令和周期差范围均包含零。前四次进程顺序 1／0／1／0，有 7 对较慢，中位 +3.55%。后四次为 0／1／0／1，仅 2 对较慢，中位 −1.66%。进程首批选择、测量批次奇偶和队列前后半段相互关联。分开按每一对实际的首批次计算，先跑 0 号和先跑 1 号分别为 +0.34%、+1.37%。第一版配对表的 `first` 记录进程首批，第二版把 `processFirst` 和 `pairFirst` 明确分列，原件保留。

跨进程则仍可在同模式、同调用点、同停驻条件下观察到明显的指令差。第 2 次对第 7 次的四种组合中，内界减外界最小仍为每次迭代 +6.66 条。第 5 次对第 4 次同样至少 +5.12 条。没有证据表明单独移动调用点即可消除启动间差异。 [按线程复核](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/initonce-callsites-v1/readback.json) · [实际配对次序及差值](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/initonce-callsites-v1/paired-deltas-v2.json)

### 同进程交叉比较两种完成态实现

在每次独立启动中用一个私有测试 DLL 提供两个入口。AB 排布的原件和候选分别在 RVA `0x1120`、`0x1220`，BA 排布交换二者。对比前次真实 KernelBase，原件 70 字节与候选 58 字节仅在回退调用的相对位移字段有差异。回退助手 23 字节也只差 IAT 位移。使用真实的 `ntdll.dll!RtlRunOnceExecuteOnce`，两个入口分别验证失败、重试、完成态读取和空输出。各批预初始化仍用已安装的系统入口。测量循环从同一条调用指令读函数指针，记录实际模块基址、入口偏移和前 28 字节指纹。正式程序会事先将 IAT 目标加载到寄存器，不能把本诊断等同于原正式循环。 [来宾程序](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/initonce-target-pair-v1/once-targets.c) · [两种入口对应字节](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/initonce-target-pair-v1/body-evidence.json)

| 轮次 | 模式 | 排布 | 进程首批 | 候选相对原件，连续 | 中间停驻 |
|---:|---|---|---|---:|---:|
| 1 | server | AB | 候选 | −44.73% | −43.54% |
| 2 | msync | BA | 候选 | −5.58% | +17.01% |
| 3 | msync | AB | 候选 | +23.34% | +20.06% |
| 4 | server | BA | 候选 | −1.79% | +1.57% |
| 5 | server | AB | 原件 | +2.54% | +1.36% |
| 6 | msync | BA | 原件 | −29.31% | −27.98% |
| 7 | msync | AB | 原件 | +20.99% | +19.64% |
| 8 | server | BA | 原件 | −2.58% | +2.12% |

候选仅 7/16 对较快，中位 +1.46%。连续组中位 −2.19%，中间停驻组 +1.85%。指令差范围严格小于零、大于零和包含零分别为 3、2、11 对，周期分别为 4、6、6 对。第 1 和第 5 轮同为 server、同为 AB，而结论反向。第 2 轮连续组时间缩短，周期差下界却为正，原件与候选的内部 CPU 占比分别为 74.50% 和 91.29%。不支持采用尾调用版本。

32 批实测基址均为 `0x6ffffd2b0000`。每个进程内实现与地址绑定，所有中间停驻对都是 `0x1120` 先跑，所有连续对均为 `0x1220` 先跑，不能把地址、顺序与中间停驻的影响完全拆开。该批 840 项检查，1,329 次四线程采样、943 对稳定相邻读数。三批合计 24 次独立启动均完成限定目标退出、原槽、六处 PE、原配置、空锁与宿主复查。旧的 KernelBase 不采用结论不变，结束当前完成态包装器试验。 [原始记录](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-once-targets-ac-v1/result.json) · [身份与计数](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/initonce-target-pair-v1/readback.json) · [按实际批次复算](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/initonce-target-pair-v1/paired-deltas-v2.json)

### 整合参考交流电两瓶的六格单对象交接

2026-12-13 对照 `95675140…`、原 NTDLL PE 和 `7b0cb109…`。先前短测使用电池或不同的服务端。此次原来宾程序固定在两只独立、无账号的隔离瓶，均以原始模式冷启动。第一遍沿用原六对顺序，第二遍倒序并对调每对的先后，第三遍按原对序左移两格。两种模式各先启动 9 对，每个单元内为 2 比 1。取每模式三次整轮 p50 的中位数，再以 server 除以 msync。各次配对也单独保留。原 v4 自动事件的握手和采样间隔不同，沿用原成绩，未并入此表。

每次运行双线程，1,024 轮预热，32,768 轮测量，每 8 轮记录 1 次。复算 36 次、147,456 个原始样本。分位数取排序后的第 2,048、4,056、4,092 项。发送时间戳在发布测量标志和发信号之前，接收时间戳在成功等待和取走标志之后。准备就绪标志不能证明对端已进入内核等待。整段 392.395 秒，客户端最长 12.613 秒，限定 65 秒，时钟偏差严格小于 0.5 秒。全部实际会话、语言、供电、线程退出、对象终态及冷启动收尾复核通过，36 份日志均无额外尾行。保留原有所有失败记录。[原定顺序](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-n-handoff-ac-v1/order.json) · [全部实测](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-n-handoff-ac-v1/result.json) · [独立分位数与恢复核对](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/n-handoff-ac-readback-v1.json)

| 对象 | p50 µs | 加速倍数 | p99 µs | p99.9 µs | 三对各自倍数 |
|---|---|---:|---|---|---|
| PE32 信号量 | 15.7 → 4.1 | 3.829 | 82.2 → 22.8 | 104.7 → 33.3 | 3.489／3.707／4.378 |
| PE32 手动事件 | 16.1 → 3.9 | 4.128 | 81.7 → 23.7 | 111.7 → 32.0 | 3.659／4.108／4.308 |
| PE32 互斥锁 | 14.9 → 4.2 | 3.548 | 80.3 → 23.9 | 149.5 → 38.9 | 3.548／4.024／3.381 |
| PE64 信号量 | 16.5 → 3.5 | 4.714 | 79.9 → 23.5 | 136.1 → 33.4 | 3.241／4.714／4.781 |
| PE64 手动事件 | 16.8 → 3.1 | 5.419 | 80.0 → 22.9 | 101.3 → 31.2 | 4.526／4.933／5.419 |
| PE64 互斥锁 | 14.4 → 3.8 | 3.789 | 80.4 → 23.8 | 100.6 → 32.2 | 3.886／3.690／3.789 |

各分位数均为三轮中位数，箭头从 server 指向 msync。仅 PE64 手动事件的汇总达到 5 倍，18 对里也仅 1 对达到 5 倍，尚无稳定达标证据。六格 p99 和 p99.9 均较低，但 PE64 手动事件三轮最大值中位从 128.5 变为 128.7 µs。信号量距本批各自 server 中位数的五分之一仍差 0.96／0.20 µs，优先验证已登记等待时的释放入口。

### 缓存信号量在单对象等待提示下的释放

原缓存释放已取得对象引用与协调锁，若观察到单等待提示，会放下锁和试探引用，在普通路径重新获取。候选保留原 epoch、对象类型、权限、计数上限和多等待判断。只有拿到干净协调锁且未见多等待时才走这条路径。发现单等待提示就先屏蔽取消，再沿用原提交、通知、迟到多等待复查和恢复。单等待登记增加必须持有协调锁，撤销则可并发减少。不同槽位共享提示桶或饱和值可能多做唤醒和掩码切换。若已有多等待、冷句柄或不符合资格，仍在提交前退回原路径。该方案省去部分重复工作，同时延长相关操作的短保护区。回退为整合参考 `95675140…`，只作独立试验。

[候选补丁](../../engine/patches/candidates/msync/semaphore-hinted-release.patch) 正向重放得到 `30edd8ad…`，反向恢复 `f99d7398…`。仅替换编译的 `client-msync.o` 和输出文件，保持 `sync.o`。候选 `980c8b97…` 与原参考的 300 个导出及 7 个装载项一致，未据此声称 ABI 行为完全等价。构建前核验 16 份输入与 6 个原生夹具输入。审查后[校验版本](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/semaphore-hinted-release-v1/link_semaphore_v2.py)另核独立数量与 inode，缺少一项的负例按预期拒绝，保留实际用过的构建器。[候选构建](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/semaphore-hinted-release-v1/result.json)

真实协调头及提取的帧、信号量释放、通知和恢复函数在 arm64 与 Rosetta x86_64 各以开启断言和 `NDEBUG` 执行。四份各 25 种条件，分别有、无预置延后取消，回收 50 个线程，922 项检查零失败。覆盖提示存在、饱和、桶冲突、发布后通知时撤销提示、超限、写入三份许可、无前值指针和迟到多等待。模拟首次 Mach 发送超时后恢复原事务，检查只增加一次许可，所有 payload 唤醒前均已屏蔽取消。使用宿主唤醒原语与显式替身，未覆盖真实进程死亡、最终引用关闭或所有控制信号。 [测试代码](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/semaphore-hinted-release-v1/proof/test.c) · [双架构回执](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/semaphore-hinted-release-v1/proof/result.json)

构建另一个签名测试宿主前，仅回收八个已结束实验的 `ModuleCache.noindex` 下的 4,008 个 Clang 模块缓存。核对 CPCH 文件头、唯一 inode、各自摘要、无占用和独占分配。8,016 条有序操作记录与清单一致，65 份受保护文件原字节和 inode 不变。实际可用量增加 439,861,248 字节，构建前具备 20 GiB 加 640 MiB 余量。 [清单](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/completed-pcm-plan-v3.json) · [收尾](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/completed-pcm-reclaim-v3/result.json)

### 缓存信号量释放的同模式与跨模式结果

2026-12-13 在同一个无账号 msync 瓶内比较 `95675140…` 与 `980c8b97…`。总共 34 次，14 次候选功能回归覆盖 PE32 和 PE64，每位宽的矩阵、WaitAll、生命周期分别完成 114、825、5,780 项检查，另有 32 个信号量阻塞场景、16 轮信号量释放契约和两种已就绪对象的各 4,096 个样本。该处不包含历史上出现 APC 失败的 server 队列。20 次性能测量中，16 次可复核原始 65,536 条 QPC，4 次自动事件各有 3,906 个样本的来宾摘要。核对 14 次模块转换、末次回收和冒烟，共 16 份退出围栏。不是每次 CLI 都重启宿主。本批的外层保护为 150 秒与 2 秒时钟差，不推定有与下一批相同的逐次时钟记录。

| 交接负载 | 原件 → 候选 p50 µs | 配对 p99 差 µs |
|---|---|---|
| PE32 信号量 | 3.5 → 3.5，3.7 → 3.4 | −0.7，−1.5 |
| PE64 信号量 | 3.3 → 3.2，3.3 → 2.9 | +1.9，−0.6 |
| PE32 手动事件 | 5.0 → 3.7 | −6.7 |
| PE64 手动事件 | 4.2 → 4.2 | −3.0 |
| PE32 互斥锁 | 4.6 → 4.9 | −1.8 |
| PE64 互斥锁 | 4.5 → 3.2 | −6.1 |
| PE64 自动事件 | 3.0 → 2.9，2.9 → 3.0 | +1.0，+0.5 |

PE64 信号量先跑候选的一对最大值从原件的 50.5 升到 118.5 µs。保留顺序将原始 4,096 点切成八个 512 点块，比较第 507 个有序值。候选相对原件的 p99 增量依次为 −1.4、+2.6、+4.8、+3.1、−0.9、+0.5、+3.2、+2.3 µs，八块中六块变慢。反序一对仅两块变慢。不能把变化只归于单一最大值，亦不支持稳定改善。 [完整同瓶结果](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/semaphore-hinted-release-pilot-v1/result.json) · [角色与回执复核](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/semaphore-hinted-release-v1/readback.json) · [按序分块](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/semaphore-hinted-release-v1/qpc-blocks.json)

另以同一候选、同一 `7b0cb109…` 服务端和两只固定模式的测试瓶执行 12 次交流电对照。新宿主只使用为其路径和标识绑定的双瓶收尾工具。通过两瓶身份、错误宿主、错误 inode、错误目标和错误参数的检查。两侧在本次整队内绑定同一份 `980c8b97…`。已核对模块安装意图、实际槽、签名应用、启动回执、TMPDIR 和退出目标。没有拿先前的 server 计时作分母。12 次共 49,152 条原始计时无额外尾行，耗时 131.207 秒，单次客户端最长 12.698 秒。

| 位宽 | p50 µs，server → msync | 加速倍数 | 各对倍数 | p99 µs | p99.9 µs |
|---|---|---:|---|---|---|
| PE32 | 16.7 → 3.9 | 4.282 | 2.783／3.949／4.579 | 81.8 → 24.8 | 113.4 → 39.6 |
| PE64 | 15.7 → 4.4 | 3.568 | 3.377／4.906／3.386 | 79.7 → 27.3 | 96.9 → 37.8 |

两个位宽均未达到 5 倍，不采用该候选。原生槽恢复至 inode 17557754，服务端两路径、六处 NTDLL PE、两瓶配置、空锁与私有应用均已复查。保持 `95675140…` 作参考，继续核对真实交接中原始唤醒次数、单等待提示和接收端轮询／登记的对应关系，特别是 PE64 尾部样本。用同轮时间戳区分回退前后及等待返回后的时间，不先假定重取引用是主要成本。 [两瓶原件](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/hinted-semaphore-two-bottle-ac-v1/result.json) · [分位数及终态](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/n-semaphore-hinted-readback-v1.json)

### 信号量交接与就绪通知的同轮边界

2026-12-13 完成两组交流电、低电量模式关闭的隔离测量。第一组给整合参考 `95675140…` 和已回退的提示候选 `980c8b97…` 加上相同的分段记录，得到 `48e64b76…` 和 `24a3a01e…`。第二组复用同一对原生模块和签名应用，只给接收线程在每 32 轮中的一轮加上紧邻 `SetEvent(ready)` 前后的两次 QPC，读完终点才保存。两组分别保留原始日志，均不代替无跟踪的跨模式对照。 [构建](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/semaphore-stages-v1/built/result.json) · [第一组](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/semaphore-handoff-stages-run-v1/result.json) · [第二组](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/semaphore-ready-join-run-v1/result.json)

每组两种位宽各 6 次启动。PE32 的跟踪顺序为参考、候选，中间插入候选、参考两次关闭原生标记的控制，最后跟踪候选、参考。PE64 对调角色。每次预热 1,024 次，再做 32,768 次交接，每 8 次取一个来宾样本。每组 49,152 个样本中有 8,192 对原生标记，全部匹配发收线程、句柄、槽、轮次、事务序号和来宾计时窗，相邻被选轮的事务号相差 256。固定步长采样可能与工作量的周期相关。每组 10 次切换和一次末次收尾，两组合用一份冒烟检查。第二组结束后，两个来宾程序恢复原 inode 19299387、19300256，原生槽恢复 17557754，服务端两处链接、两瓶配置、空锁、宿主和 XPC 已核。 [来宾复原](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/semaphore-ready-join-run-v1/guest-restoration.json)

#### 释放到接收的路径

第一组 2,670 次原始唤醒中，2,472 次返回 0，198 次返回 −1，未采 errno。2,667 对有原始等待调用，215 对的等待返回标记早于唤醒返回标记。另 3 对仅有唤醒调用，均在 PE32、返回 −1。不能用调用次数推断真正的入睡或成功唤回次数。第二组甚至出现一次等待返回比唤醒调用起点早 2,291 ns，见 PE32 第 2 次启动（候选）的第 21,472 轮，唤醒返回 −1。

下表是第一组调用原始等待的样本，各列独立取中位数，单位 ns。到唤醒起点从发端 QPC 桶左沿计，偏大至多 99 ns。最后放锁后的下限用等待返回时刻减去最终放锁 CAS 后的 G 标记，负值记零。重查列为原始等待返回至接收端确认能取得许可的时间。参考因单等待提示退出快速分支再走普通入口共 1,356 次，从首次放锁后的 G 到普通入口开始前的 E，中位数为 292 ns，不含第二次取锁。候选缩短该段的假设不足以解释尾部。

| 位宽与版本 | 原始等待数 | 来宾交接 | 到唤醒起点 | 唤醒调用 | 放锁后至等待返回下限 | 返回至重查取得 |
|---|---:|---:|---:|---:|---:|---:|
| PE32 参考 | 657 | 7,500 | 1,298 | 1,417 | 2,959 | 292 |
| PE32 提示 | 687 | 7,400 | 1,123 | 1,417 | 2,833 | 292 |
| PE64 参考 | 700 | 7,300 | 1,232 | 1,458 | 2,875 | 333 |
| PE64 提示 | 623 | 7,100 | 1,040 | 1,375 | 2,750 | 333 |

按每次启动的 1,024 对跟踪样本分别取第 461 到第 564 项的时间带，包含边界并列。第一组中位带 887 对中 625 对直接从已就绪缓存取得许可。每次从第 1,014 项起取 p99 含并列，第一组 PE64 尾部 39/44 调用过原始等待，第二组 28/44，逐次为 10、9、5、4 项。两次测量都能观察到长等待，但占比变化较大。 [分组一](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/semaphore-stages-v1/handoff-groups.json) · [分组二](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/semaphore-ready-join-v1/handoff-groups.json)

#### 接收端何时发完就绪通知

第二组按相同定义得到 888 对中位带样本，其中 654 对经缓存取得。Wine 的 QPC 与原生标记在此镜像共用 `mach_continuous_time`，本机时间基为 1/1，QPC 返回值为纳秒向下整除 100。每个读数视作宽 100 ns 的整数区间。取两个窗口较早的终点下沿，减较晚的起点上沿，负值截为零。该差值至少达到来宾交接耗时上界一半的，保守计入下表。G 是发端最后一次放锁后的标记。表中后两列有交集，合计 607 对同时满足。

| 缓存样本 | 项数 | 就绪调用括取至少覆盖交接一半 | 就绪后 QPC 桶下沿晚于 G |
|---|---:|---:|---:|
| PE32 参考 | 177 | 163 | 168 |
| PE32 提示 | 149 | 137 | 147 |
| PE64 参考 | 163 | 158 | 162 |
| PE64 提示 | 165 | 151 | 158 |
| 合计 | 654 | 609 | 635 |

就绪后 QPC 到原生等待入口 R 还包括读时钟返回、进入等待、获取缓存引用。按上表四行顺序，其逐项下限和上限分别取中位数得到 666–765、649–748、591–690、616–715 ns。两组全部跟踪样本中，缓存命中数由 2,424 变为 3,781，轮询观测到状态改变的次数从 1,948 变为 318。第二组关闭原生标记的控制也有新加的 QPC，无法校正扰动。括取窗口没有标识具体调度函数，不能把重叠时长当作可节省时间。保留已有调度提示，不重复略过成功唤醒后让出的失败试验。 [原始路径读回](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/semaphore-stages-v1/readback.json) · [就绪窗口读回](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/semaphore-ready-join-v1/readback.json) · [先前的调度提示反例](85-m1-acceptance-matrix-20261024.md#按实际唤醒返回值收窄调度提示的候选)

### 就绪路径归还缓存引用的初读

接收线程调用 `SetEvent` 后及从已就绪对象获取后都可能经过 `inproc_frame_leave`。从 `95675140…` 单独生成 [引用初读补丁](../../engine/patches/candidates/msync/ready-frame-refcount-load.patch)，SHA-256 为 `ad9e98a578a8fd6ac6a429c4acd1fb9f07ba292e0ce9e786f02c6967da5271da`。该补丁只用顺序一致的原子读取得引用计数初值。在进入时帧已经持有引用，初值不能单独决定非末次释放。真正减一仍要求旧计数大于 1 且 CAS 成功，最多尝试 8 次。读到末次引用或持续竞争就先屏蔽取消，再由原释放路径处理。成功后只移出帧的记账，不再解引用刚才的对象。保留事件调度、等待资格、通知、提交、恢复和超时规则。

期望减少短调用末尾的一次带锁操作，代价是竞争时预读可能过期，且编译布局也可能影响结果。先检查原生取消与引用测试、双宽 Wine 功能、同模式交接和无竞争获取。确认有稳定收益且未发现回退，再进入跨模式和原门槛。回退为原 `sync.c` 与 `95675140…`。未改变产品默认值。

从原编译参数只替换 `sync.c` 和 `sync.o`，链接只换目标文件及输出位置。新 `ntdll.so` 为 `844f698d65e0869b9cfbb67dbc1799abc6adb2a1491f9d8f323e994659c2ee40`，300 个外部定义和依赖未变。x86_64 反汇编中引用初读由 `lock cmpxchgl` 变为 `movl`，8 个展开的条件递减位置仍用带锁 CAS。 [构建回执](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/ready-frame-load-v1/result.json) · [成品反汇编](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/ready-frame-load-v1/candidate.asm)

从新源码逐字节提取帧函数，arm64、Rosetta x86_64 两侧各 28 个线程全部回收、1,448 项检查，包含 20 个取消返回。另在两架构各以普通模式和 `NDEBUG` 运行 14 个构造交错，分别 165 项检查。覆盖初读后另一引用消失、增加 0–8 次、末次释放、常规完整帧、进入内核前升级和回退升级。成功 CAS 后立即把对象页设为不可访问，检查帧内后续操作。pthread 取消为实测，控制回放、关闭和 CAS 前的竞争增减用替身，不能代表真实句柄并发复用。 [交错夹具](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/frame_load_interleavings_v1.c) · [精确帧夹具](/Users/cervantes/Cider/out/waitall-ready-fast/frame-fixture.c)

#### 本轮隔离构建的可重建文件

两次构建前各保留 20 GiB 加峰值余量。先回收已退出的 4 套私有构建中 272 个 SDK 缓存，净增 338,522,112 字节。再对已关闭的 17 套私有构建，仅回收 `source/App/.build/out/Intermediates.noindex` 中由 221 份 Swift 文件清单逐项对应的 2,227 个 arm64 中间目标，净增 425,967,616 字节。已核 4,454 条操作和 2,797 个保留项，源码、链接成品、签名应用及匹配的 dSYM 均保留。旧链接记录中的中间目标路径已失效，原包符号化使用保留的 dSYM。未清理历史快照、备份、用户瓶、游戏、存档或原始实验记录。 [SDK 清单](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/closed-sdk-plan-v4.json) · [SDK 收尾](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/closed-sdk-reclaim-v4/result.json) · [中间目标清单](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/closed-intermediate-plan-v1.json) · [中间目标收尾](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/closed-intermediate-reclaim-v1/result.json)

#### 就绪帧候选的同瓶 Wine 结果

同一无账号 `msync` 瓶内交流电实测 50 次。前 14 次为候选功能，PE32、PE64 各通过 U/S 矩阵 114 项、WaitAll 825 项、生命周期 64 轮 5,780 项、信号量阻塞场景 32 个和释放契约 16 轮，另有已就绪的信号量和互斥锁测试。这两次信号量功能运行不并入性能对照。后 36 次为九组四次对照，每组两对，首对和次对的角色顺序相反。只有角色改变时退出宿主，合计 28 次切换，另有末次回收和冒烟共 30 份退出记录。本组回执核对了目标瓶空锁、原生槽、两个服务端链接、宿主和 XPC。另在收尾后取得独占锁，核对两瓶配置、空锁及六处 PE，后续双瓶结果也有终态读回。 [预定顺序](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/ready-frame-load-pilot-v1/order.json) · [原始回执](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/ready-frame-load-pilot-v1/result.json) · [配对复算](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/ready-frame-load-v1/readback.json)

下表均为同对中候选减参考，单位 ns。负数代表耗时减少。信号量、手动事件、互斥锁交接各次有 4,096 条 QPC。自动事件各次使用原 3,906 项来宾摘要。已就绪信号量只计 `WaitForSingleObject(semaphore, 0)` 成功路径，每次 4,096 个 TSC 区间、9 个 QPC 锚点，检查 1 ns 每刻度的名义换算相容性，单独统计。

| 测项 | 位宽 | 两对 p50 差 | 两对 p99 差 |
|---|---|---:|---:|
| 信号量交接 | PE32 | −1,100／−400 | −900／−800 |
| 信号量交接 | PE64 | −100／+300 | −1,900／+600 |
| 手动事件交接 | PE32 | −600／−200 | −5,200／−500 |
| 手动事件交接 | PE64 | −800／+400 | −5,600／+600 |
| 互斥锁交接 | PE32 | +200／+400 | −1,100／+200 |
| 互斥锁交接 | PE64 | −200／+100 | −400／0 |
| 自动事件交接 | PE64 | +300／−200 | +900／+500 |
| 已就绪信号量获取 | PE32 | 0／0 | −333／−209 |
| 已就绪信号量获取 | PE64 | −41／−41 | −667／+167 |

PE64 已就绪信号量两对的 p50 均为 458 → 417 ns，按原始顺序每 512 个样本分块，16 次对应块比较也均少 41 ns，不能据此将 16 个块当作独立启动。PE32 两对均为 500 → 500 ns。PE64 互斥锁交接 p99.9 分别增加 60.7 和 4.3 µs。PE32 互斥锁交接 p50 和 PE64 自动事件 p99 分别连续两对增加，PE64 信号量交接方向相反。未证明稳定净收益，不采用 `844f698d…`，也不拿该候选与其它轮的 server 拼接。

这四次 PE64 就绪计时在 416–417 和 458–459 ns 附近聚集。落在 416–417 ns 的样本数按参考、候选、候选、参考的顺序分别为 831、3,247、3,335 和 1,052，每次共 4,096 个样本。中位数移到相邻的一组离散读数，不能由此断言每次调用固定省去 41 ns。

### 整合参考两瓶的多对象等待和消息契约

2026-12-13 用原 `95675140…`、`7b0cb109…` 及固定 server、msync 两瓶，补齐此前只在 `64547f41…` 上完成的两套 N 正确性。4 个 PE 与原始构建回执一致，源码依据 Git `c30c0504d554dfc0568883406acc3c77c5d22708` 中的 [等待宽度](../../tests/sync/sync-wait-widths.c) 和 [消息及超时](../../tests/sync/sync-nt-extra.c) 两个历史版本核对。当前树清理过注释，不改历史摘要。两瓶内各新增这四份测试程序，均使用独立会话。对比旧测，本次关闭统计、客户端限时 65 秒，消息套件首轮模式反转。复用原 PE 及原功能标准，不比较两个时期的耗时。

8 次均完成。两种位宽各以两种模式通过 WaitAny 2/8/64、WaitAll 2/8 的每次 214 项检查，包括最低就绪索引、手动事件保持、自动事件和许可消费、阻塞 WaitAll 不提前消费、对端发信和结束。WaitAll 允许整个成功区间，八次实测都返回 0。消息套件每次通过 18 项，核对消息载荷、自动事件消费、SignalObjectAndWait 往返、无等待者时 Pulse 后复位和超时返回。总计 856 + 72 = 928 项。未验证可靠 Pulse 交付、实际休眠、等待中关闭句柄的未定义行为或历史 APC 分歧。

每次只观察各期限一次，下表取四个组合的最小和最大 QPC 区间，单位 ms。均为 `STATUS_TIMEOUT`，只要求时钟非负，不作精度验收。

| 请求 | 0 ms | 1 ms | 15.6 ms | 100 ms |
|---|---:|---:|---:|---:|
| 四个观测范围 | 0.0117–0.0407 | 1.0273–1.1752 | 15.6241–16.2671 | 100.0204–101.1237 |

8 份实际 CLI 输出、nonce、会话及退出均已独立核对，序列用时 75.735 秒。两瓶之间重复出现相同的来宾 PID，不能单凭 PID 归并。已复核六处原 NTDLL PE、原生槽、两瓶配置、空锁、私有进程与 XPC。 [原件](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-n-contracts-ac-v1/result.json) · [读回](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/n-contracts-ac-readback-v1.json)

### 整合参考的 server 同步矩阵

固定 server 瓶原有八份 `sync-matrix` 会话中，六份来自三个 NTDLL PE 布局试验，两份来自 KernelBase 完成态候选。对整合参考只新增 PE32、PE64 各一次 server 正确性。各 30 个 U 检查、84 个 S 检查，新增 228 项全过。清单允许管道写立即完成或先 pending 再收到完成事件，按具体路径核对。本次两份均为立即完成。使用既有客户端和 PE，两瓶没有重建。

同一原生参考在先前 `integrated-object-validation-v1` 中已有两次 msync 结果，每个宽度 114 项。旧 msync 使用电池，本次 server 使用交流电。另核历史启动请求、来宾程序名、模式、原生模块、会话和检查清单，不重新执行，也不把两时期结果当作同轮性能比较。本阶段已复核原件、空锁和私有宿主退出。U 的正式 8/15 判定保留，S 的吞吐、尾延迟及混合负载性能仍未验收。 [原 msync 记录](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-object-validation-v1/result.json) · [新增 server 原件](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-server-matrix-ac-v1/result.json) · [独立读回](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/server-matrix-ac-readback-v1.json)

### 信号量交接中收端就绪事件的原生分段

2026-12-13 在固定无账号 msync 瓶内完成 12 次交流电实测。对照为 `95675140…`，独立的诊断模块 `37c2c171…` 在同一源码上标记接收端就绪自动事件的提交、原始唤醒、调度提示及帧清理。原来的 `78512770…` 仅能为手动事件和互斥锁负载开启标记。两份既有 `ready-set` 来宾程序保持原字节。每次预热 1,024 轮，测量 32,768 轮，每 8 轮抽取一轮，抽样轮对就绪自动事件调用带前值指针的 `NtSetEvent`，要求原值为 0。其余轮使用普通 Win32 入口。关闭原生标记仍保留来宾采样，均为诊断，不更新正式成绩。 [构建](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/semaphore-ready-split-v1/result.json) · [预定顺序](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/semaphore-ready-split-run-v1/order.json) · [原件](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/semaphore-ready-split-run-v1/result.json)

每种位宽首尾使用原模块。中间四次在同一诊断模块上，PE32 关闭、开启、开启、关闭，PE64 开启、关闭、关闭、开启。下表用每次完整 4,096 项 QPC 计时，单位 µs，均按原始运行顺序。

| 位宽 | p50 | p99 |
|---|---|---|
| PE32 | 3.5／4.3／4.1／4.7／4.1／3.9 | 22.3／24.4／23.5／25.0／23.1／23.1 |
| PE64 | 3.2／4.6／4.2／4.2／4.5／4.2 | 21.6／26.3／23.6／26.1／24.2／23.4 |

合计 49,152 个来宾计时，四次开启各有 4,096 个原生记录，全数为快速 setter，每条一次通知、无 Mach 消息或失败重试。就绪端 10,930 条未调用原始唤醒，4,611 条原始唤醒返回 0，843 条返回 −1，未取得 errno。位置、TID、单槽、调用嵌套、四个时钟锚点和跨轮顺序均核对。首尾参考有漂移，PE64 的两对开启相对关闭分别多 0.4、0.3 µs，不能按固定值扣除探针开销。

中位带按每次 QPC 第 1,844 至第 2,253 项含并列选取，尾部从第 4,056 项起含并列。另以发送端调用开始前至接收端等待返回后的 TSC 读数作为交接区间，发送起点晚于发送端 QPC，等待终点早于接收端 QPC。下表的时长为各自中位数，按名义 1 ns 每刻度报告。覆盖半程按单项重叠长度占该项 TSC 交接区间至少一半计。帧清理仅包围原生 `inproc_frame_leave`，不包括后续返回来宾。

| 开启轮 | 中位带 | 调度提示时长 ns | 提示与交接重叠 ns | 帧清理 ns | 提示覆盖半程 | p99 尾部提示覆盖半程 |
|---|---:|---:|---:|---:|---:|---:|
| PE32 第 3 次 | 433 | 3,791 | 1,166 | 125 | 143 | 8/41 |
| PE32 第 4 次 | 456 | 4,417 | 1,750 | 83 | 234 | 1/41 |
| PE64 第 2 次 | 447 | 3,833 | 1,958 | 83 | 244 | 4/42 |
| PE64 第 5 次 | 444 | 4,500 | 2,042 | 125 | 289 | 4/42 |

中位带 1,780 项中，就绪调用、调度提示、帧清理各自覆盖半程的为 1,208、910、1 项。p99 尾部 166 项分别为 22、17、0 项。原始唤醒和提交区间与上述 TSC 交接区间均无重叠，仍可能影响交接之前的调度。调度调用可能包含线程未运行的时间，不能将重叠当作可直接消除的 CPU 工作。原 `5b3dd060…` 按等待登记省去提示、`a2b0b355…` 按原始唤醒成功省去提示均已出现退步，保留原提示。 [原生读回](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/semaphore-ready-split-v1/readback.json) · [早期登记反例](85-m1-acceptance-matrix-20261024.md#调度提示按等待登记触发的候选)

把发送调用和就绪通知均已返回、等待尚未返回的部分单列，长度为 `max(0, wait_end − max(send_end, ready_end))`。按上述同一口径，原参考、关闭、开启三组中位带达到半程的分别为 108/1,772、161/1,829、152/1,780。p99 尾部为 84/164、101/164、103/166。三组该尾段时长中位数分别为 12,542、15,354、15,583.5 ns。该段仍包括等待返回、重查和可能的停调。 [区间复算](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/semaphore-ready-split-v1/boundaries.json)

另取前面两批具有原始等待标记的独立试验，不与本批逐项拼接。每批 8 次开启各从 1,024 项里的第 1,014 项起选 p99 尾部，各 88 项，其中 70、63 项调用过原始等待。取 QPC 保守内窗，将发端最终放锁之后的 G 标记作为截点，重叠至少达到 QPC 时长上界一半的才计入。G 后的所有部分合计过半有 42、35 项，其中仅原始等待尚未返回的阶段过半有 17、11 项，重新取得协调锁后的全部剩余阶段过半有 7、4 项。19、14 项原始等待早于 G 返回。G 不代表精确解锁时刻，获取协调锁后的部分还含帧清理和来宾返回。 [原始等待读回](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/post-release-windows-v1.json)

五次角色转换加末次回收与冒烟共七份退出记录。原生槽恢复 inode 17557754，双服务端路径、原 PE、两瓶配置与空锁、私有宿主和 XPC 已复核。构建前只从三套已结束的私有构建回收 1,639 个 SDK 与模块缓存，3,278 条操作与 32 个保留件均读回，净增 334,340,096 字节。系统 Metal 编译服务只在核对系统可执行文件路径并确认未打开实验目录文件时放行，保留其进程。 [缓存清单](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/closed-cache-plan-v5.json) · [收尾](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/closed-cache-reclaim-v5/result.json)

### 两个 Darwin 调度入口的原生筛选

本机 macOS 15.4 SDK 的 `mach/mach_traps.h` 提供 `swtch()`。Apple 公开的 XNU 12377.121.6 中，[swtch](https://github.com/apple-oss-distributions/xnu/blob/xnu-12377.121.6/osfmk/kern/syscall_subr.c#L101-L131) 和无指定目标、无等待参数的 [thread_switch](https://github.com/apple-oss-distributions/xnu/blob/xnu-12377.121.6/osfmk/kern/syscall_subr.c#L293-L319) 有相同的调度器判断及让出路径，返回前处理不同。仅将源码用作假设依据，不推断本机内核实现完全一致。预期较短入口或可降低调用成本，代价是依赖另一个系统符号和潜在的调度差异。比较时每次原有调度请求均保留，不按等待提示或唤醒返回值省略。候选仅在交接中位数、尾部和 CPU 改善一致时进入真实 Wine。

2026-12-13 在交流电、低电量模式关闭的 Rosetta x86_64 进程中，用整合参考同一份 `msync_coord.h` 的尝试入门、单项提交、提示登记及撤销、放锁，实际调用 Darwin 共享等待和唤醒，以两线程分别执行自动事件往返和带就绪信号的许可交接。对照为 `thread_switch(MACH_PORT_NULL, SWITCH_OPTION_NONE, 0)`，试验为 `swtch()`。这是原生简化模型，未模拟 Wine 句柄、epoch、取消帧和恢复，模型中的许可取值限定为 0 或 1。无进程间对照，不能推断真实游戏速度。

每种负载在同一进程按对照、试验、试验、对照、试验、对照、对照、试验执行，每批重新创建接收线程，预热 1,024 轮后测 32,768 轮，每 8 轮抽样。共 65,536 项计时，16 批内每个入口调用 675,840 次，正式进程开始时另各预调用一次。返回值不作实际切换依据。差值均为试验减对照，延迟单位 ns，进程 CPU 为整批（含预热、线程创建和回收）用户与系统时间之和。

| 负载 | 四对 p50 差 | 四对 p99 差 | 四对 CPU 差 µs |
|---|---|---|---|
| 自动事件 | +41／−42／+42／+41 | −41／−2,042／+625／−1,125 | +3,185／−1,752／+1,949／−2,863 |
| 许可交接 | +1／+42／0／0 | −917／−1,250／−584／+208 | +575／+6,834／+3,958／+4,275 |

许可交接的 p50 没有一对下降，CPU 四对都增加。两种负载 p99 各有三对下降，p99.9 差的中位数分别增加 541.5、478.5 ns。止于筛选，原引擎仍用原入口，未构建该替换的 Wine。 [原生程序](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/auto-yield-entry-v1/entry-pair.c) · [原数据](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/auto-yield-entry-v1/pairs.stdout) · [批次复算](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/auto-yield-entry-v1/result.json)

### 整合参考的八线程短压力预检

2026-12-13 在无账号 msync 瓶用整合参考 `95675140…` 与 `7b0cb109…` 服务端，复用摘要为 `7b77147c…` 的 PE64 WaitAll 程序，执行一次 `--duration 45 8`。交流电、两端 LPM0。来宾运行 45,014 ms，八线程均有进展，四条进度，78 项检查零失败。许可取得与成功释放各 14,838,674 次，超限 9,641,127 次，共尝试 24,479,801 次，初末许可各 1。该次 WaitAll 成功 1,245,990 次，WaitAny 取得自动事件 2,265,128 次。来宾报告的进程句柄差为零，只作观察。 [真实请求及收尾](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-duration-preflight-v1/result.json) · [独立复算](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/duration-preflight-readback-v1.json)

前四次观察仍是启动前的旧协调文件，均不纳入计数。随后 50 个有效快照共跨 50.086 秒，包含准备和退出阶段。新文件身份、服务端路径、PID 与进程出生时间一致。分配减释放等于当前在用节点，节点峰值 36，池外分配为 0。最后一份活体读数仍有 32 个在用节点。退出后在两瓶空锁且私有运行清单为空时，读取相同协调文件，累计分配和释放各 3,059,582 个，当前为零，池容量 524,288 已归还。已核 CLI、时钟、实际会话、原槽 inode、两处服务端入口、六处 PE 及宿主和 XPC。 [观察原件](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-duration-preflight-v1/01-x86_64-mixed-msync/observations.json) · [退出后读回](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/duration-preflight-terminal-v1.json)

另读同一文件的完整 65,536 个提示桶，空闲期间两次内容相同，桶 360 与 432 的值各为 1，其余为零。提示桶按槽号散列，用于保守决定是否唤醒，不能解释为对象引用或泵节点。当前证据不能确定是哪次等待留下它们。没有清零、重写或删除该文件。 [提示表](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/duration-preflight-terminal-hints-v1.json) · [保守提示设计](78-waitall-empty-wake-design-20261023.md)

本次只确认短压力负载、许可平衡与实际泵统计可取得。没有连续一小时结论。保持 N、U 性能失败和原 APC 反例，不以旧 F27 的小时结果代替当前候选。

### 线程运行时间与微秒采样扰动

2026-12-13 核对就绪分段的 12 份会话。原记录能绑定来宾接收端线程、调用与两端计时，没有同轮的宿主两个线程 CPU 起止计数或调度流。以前在另一版本、另一批自动事件上取得的局部调度记录不能替代本次信号量数据。为避免在微秒级计时内引入过多工作，先用自有原生进程比较时钟来源与读数开销。

沿用 [Darwin 线程 CPU 对照的已知限制](90-darwin-thread-cpu-source-20261024.md)。本轮通过动态符号取得 `thread_selfcounts`，按 [Apple 的 THSC_TIME_CPI 定义](https://github.com/apple-oss-distributions/xnu/blob/xnu-12377.121.6/bsd/sys/resource_private.h#L47-L84) 读取当前线程计数器，保留原始字段，只在诊断程序中使用。按 arm64、x86_64、x86_64、arm64 各起一个进程。每进程两个线程分别忙算和休眠约 100 ms，每线程以 pthread 和 Mach 的 64 位线程标识核对身份。对起止两次内核计数读取各用 `THREAD_BASIC_INFO` 先后夹取，内界为结束前读数减起点后读数，外界反向取两端。仅比较同一线程的用户加系统 CPU 差。

| 忙线程 | Mach 内外界 ms | 按 arm64 原生时基换算 ms | 线程时钟原读数 ms |
|---|---:|---:|---:|
| 原生第一轮 | 95.732–95.737 | 95.734958 | 95.735667 |
| Rosetta 第一轮 | 95.092–95.099 | 95.097417 | 2.282366 |
| Rosetta 第二轮 | 94.254–94.264 | 94.261000 | 2.262364 |
| 原生第二轮 | 95.126–95.133 | 95.129375 | 95.129625 |

本机原生时间基为 125/3，Rosetta 进程查询为 1/1。以原生程序实际取得的时间基解释 `thread_selfcounts` 的时间差，四个忙线程与四个睡眠线程全部落在未放宽的 Mach 内外界。Rosetta 两次使用其进程本地时间基均不符。另列的 `CLOCK_THREAD_CPUTIME_ID` 在第二次 Mach 读数之后取，只作近似参照。保留旧实验失败，未给 Wine 线程时钟套用修正系数。这是本机观测，不把 125/3 当作跨设备常数。

工作线程退出后各主线程连续读 8,192 对，共 32,768 对。两轮 Rosetta 单读外侧时长的 p50/p99 都为 209/375 ns，两次背靠背读数的 p50 均为 458 ns，p99 依次为 792、1,292 ns。计时包含读取前后的墙钟及包装，不能作为固定补偿量。 [原生夹具](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/thread-clock-brackets-v1/brackets.c) · [校准与读数成本](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/thread-clock-brackets-v1/result.json)

### 在交接内部读取计数的实际影响

保持上述许可交接原生模型、协调头和原调度入口。只在接收端每 32 轮中的一轮，分别在让出调用或等待许可外侧开启同线程计数，关闭时保留相同的墙钟读数位置。每批 32,768 个测量轮、4,096 个交接样本，其中 1,024 个处于选中位置。两处各四对，启闭顺序相反，合计 16 批。表中为各对开减关的交接 p50 差，单位 ns。其他位置与选中位置处于同一进程和工作量，不能假定完全不受影响。

| 读取位置 | 选中位置的交接 | 同批其他位置的交接 | 内层被测调用 |
|---|---|---|---|
| 自动事件让出前后 | +625／+666／+542／+501 | +250／+167／+125／−41 | 0／+1／+42／0 |
| 等待许可前后 | +376／+457／+542／+625 | +42／+125／+1／−41 | 0／0／0／0 |

八对的选中位置 p50 和 p99 都增加。8,192 个 CPU 差均落在外框内，其中 6,461 个超过内层调用时长，让出和等待两组分别为 2,936 和 3,525 个。计数差覆盖两次读取各自的一部分，不能从内层调用的墙钟直接减去该差来推断未运行时长。下一步改为在完整工作批前后绑定两端线程并取数，批内保持原信号交接和计时。以关闭计数的相同批结构及既有原负载对照，分别报告线程 CPU、窗口外界、计数覆盖和测量扰动。只能解释整批，不据此声称定位单次停调。 [程序](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/thread-clock-effect-v1/effect.c) · [原始时钟与四计数](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/thread-clock-effect-v1/pairs.stdout) · [配对读回](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/thread-clock-effect-v1/result.json)

### 信号量收发两端的整批外部计数

2026-12-13 在固定 msync 瓶、`95675140…`、`7b0cb109…` 和交流电下比较两种位宽。原程序保持不变。另编一对 PE，工作批开始前给收发线程命名，双方等待批次放行。批次结束后延迟退出，给宿主留下两个观察窗口。内部的每次交接没有新增读数。首版编译回执所附循环摘要截取不完整，另存含发送和接收完整循环的对照。原接收循环第 37–60 行对应新第 57–80 行，发送循环第 129–152 行对应新第 170–193 行，分别逐字相同。源文件布局、前后门控与生成的机器码仍可能影响结果。 [程序](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/semaphore-batch-v1/semaphore-batch.c) · [构建](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/semaphore-batch-v1/build.json) · [完整循环比对](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/semaphore-batch-v1/full-loops.json)

首版第一项 PE32 原程序通过。第 2 项带门控程序虽退出 0，启动审计 PID 为 55928，实际读取到两个工作线程的进程 PID 为 55961。旧控制器要求数值一致，因此没有获得末端时钟校准，拒收该项并退出。启动审计行从固定实验目录的追加日志核对，失败目录中没有单独的审计副本。事后已核对原生槽恢复，未计这次失败的性能结果。 [首版原回执](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-semaphore-batch-ac-v1/result.json)

第二版在新目录只执行第 2–12 项，不重复首项。隔离瓶同一时刻只提交一个请求。现场按审计文件增量核对唯一的程序、瓶、引擎及启动时刻，分别取得启动映像和批次内工作映像的 PID、出生时间、加载器物理身份与摘要。用会话随机标识、两个具名宿主线程、两端标记及两次相同的进程代次联合绑定。四次带门控的 PE32 都观察到两个不同的 PID，工作进程的两次 PPID 读数均为 1，不据此宣称直接父子关系。PE64 的四次均为同一 PID。八次共 16 个不同的内核线程标识。 [新控制器](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/run_semaphore_batch_v2.py) · [实测](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-semaphore-batch-ac-v2/result.json) · [两版读回](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/semaphore-batch-ac-readback-v2.json)

每次保留原 1,024 轮预热、32,768 轮测量及 4,096 个 QPC 样本。每个用例都单独核对应用与 Wine 退出。表中第 1 项为首版独立对照，其余来自第二版。所有开关比较只取第二版相邻的门控运行。关和开均有两端时钟校准、标记、线程枚举与请求绑定，开时额外在两端各取两份分性能层计数。第 4 项后置时钟第一次的偏移包络宽 4,333 ns，超过 2,000 ns，按预定规则只重取校准。所有采用的两端合并包络宽 167–1,708 ns。

| 次序 | 位宽 | 观察 | p50 µs | p99 µs | p99.9 µs | 工作窗 ms |
|---:|---|---|---:|---:|---:|---:|
| 1 | PE32 | 原程序 | 4.5 | 24.6 | 38.1 | — |
| 2 | PE32 | 关 | 4.0 | 24.1 | 32.4 | 549.233 |
| 3 | PE32 | 开 | 2.8 | 22.9 | 33.6 | 488.693 |
| 4 | PE32 | 开 | 3.6 | 22.9 | 35.1 | 550.885 |
| 5 | PE32 | 关 | 3.3 | 23.4 | 35.1 | 515.625 |
| 6 | PE32 | 原程序 | 4.6 | 24.3 | 33.6 | — |
| 7 | PE64 | 原程序 | 4.2 | 23.5 | 32.9 | — |
| 8 | PE64 | 开 | 2.8 | 24.0 | 90.0 | 511.791 |
| 9 | PE64 | 关 | 2.2 | 21.4 | 33.1 | 443.709 |
| 10 | PE64 | 关 | 3.8 | 25.7 | 44.1 | 529.200 |
| 11 | PE64 | 开 | 2.8 | 23.2 | 32.7 | 486.737 |
| 12 | PE64 | 原程序 | 3.2 | 22.6 | 31.2 | — |

开启减关闭的 p50 两对在 PE32 为 −1.2、+0.3 µs，在 PE64 为 +0.6、−1.0 µs。没有复现逐次双读全部变慢的情况，也不足以说明扰动为零。第 8 项 7 个至少 60 µs 的样本均集中于第 14,968–15,576 测量轮。第 15,064 轮为 9,587.7 µs，另有 104.1、130.0、185.9 µs，故第 5 大的 90.0 µs 不能单独归因于最大值。全数保留。两版共 13 次启动及收尾，合格 12 份计 49,152 项，不与失败项或不同引擎的计时拼接。

#### 计数窗口与变化

开启分层计数的四次运行中，每个工作线程的四个计数点均满足同一映像、同一线程、时间递增、分层计数非降。中间两点分别在开门前、完成后，前后各有一个外侧见证点。外侧两个空闲期的线程 CPU 差均为零。工作计数仍包含预热与门控，末端和工作边界之间不排除其它开销。换算以实际取得的原生时基 125/3 计，另核按 TID 查询的总 CPU。下表的顺序均为发送端／接收端。两线程可能同时执行，不能把两端 CPU 时间相加后与工作窗等同。

| 次序 | CPU ms | 指令数，百万 | 周期，百万 | 性能核 CPU 占比 |
|---:|---|---|---|---|
| 3 | 321.994／322.845 | 1,914.36／1,701.60 | 1,117.72／1,120.55 | 84.16%／84.08% |
| 4 | 347.063／349.439 | 2,038.16／1,827.73 | 1,216.25／1,223.85 | 86.70%／86.48% |
| 8 | 313.081／311.765 | 1,768.88／1,562.42 | 1,078.12／1,073.34 | 79.53%／79.46% |
| 11 | 314.425／312.076 | 1,792.78／1,580.46 | 1,083.05／1,075.95 | 80.20%／80.55% |

同样开启计数的 PE32 第 4 项比第 3 项慢 62.1913 ms。两端分别多执行 123,800,162 和 126,131,185 条指令，CPU 多 25.069 和 26.593 ms。PE64 第 8 项比第 11 项慢 25.0533 ms，两端 CPU 却少 1.344 和 0.311 ms。不能用同一指令成本解释两个方向，亦不能据此定位单次停调。原程序、本批工作程序和门控开关只作诊断。

### 单对象等待与受阻事件的轮询分组

原 `msync_wait_single` 每次暂停、读取及比较后都要递减计数并判断是否继续。对 PE32 的整批指令差提出一个可单独撤销的假设，减少这一循环本身的指令。没有证据将整批差额都归到轮询。首次只让 Clang 尝试展开四次，产物在中间仍有多处预算比较和跳转，止于对象检查。第二版明确分四次一组，余量不足四次继续原循环。每次仍有一次 `YieldProcessor` 和 acquire 读取，遇到变化立即返回 `STATUS_PENDING` 交给原协调器重查。原先 0／64／2,048 次上限、临近截止时的缩减规则、晚登记、通知和取消边界均不改。原始等待遇到 EINTR 或 EFAULT 后不重置预算。影响包括单等待以及 WaitAll 中走单项阻塞等待的合资格事件。代价是循环体变长，相同步数提前耗尽可能增加实际停驻次数。回退为 `95675140…`。只有双位宽功能、正反序、尾部及 CPU 均可接受才进入原跨模式与全量验收。

[独立补丁](../../engine/patches/candidates/msync/single-wait-poll-groups.patch) SHA-256 为 `d7f3c8869872dcfcc0cb33c50ca4d7c926fc8e62d33723aed42d7bcbb88f758c`。零偏移、零模糊正反重放，实际输入 `msync.c` 摘要 `5f2d1de1…`。单换 `client-msync.o` 后链接 `a75f8f364ec698d22179ba24f145e13c834c14a7896f0a6ccecc9b6ceaa1c9a8`，300 个外部定义及依赖一致。成品中主循环四次独立读取与判断后才递减四次额度，尾部独立处理剩余步数。 [第一次编译](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/single-poll-unroll-v1/compile-msync.json) · [第二版构建](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/single-poll-groups-v2/result.json) · [反汇编](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/single-poll-groups-v2/grouped.asm)

从原件和第二版各取等待函数，去掉原有注释、改为分开的非内联函数名。以替身控制每步变值位置、登记前后、超时、EINTR、EFAULT 及重试。arm64 与 Rosetta x86_64 分别开关断言运行，每份验证 32,516 对。包含 29,660 个初态或逐步变值位置和 2,856 个分支组合。两次 x86_64 构建字节相同，不能作为不同机器码证据。该层不证明真实并发、跨期限竞争或 APC 等价。 [夹具](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/single-poll-groups-v2/probe.c) · [四份结果](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/single-poll-groups-v2/native.json)

在 Rosetta 中另以实际 pause 指令和始终未就绪状态跑完 2,048 次，每次登记替身直接拒绝。八批各 16,384 个调用，每批另预热 256 次。按试验相对原件计算，四对指令数变化依次为 −25.12%、−24.09%、−24.76%、−24.41%，耗时变化 −40.02%、−17.12%、−32.39%、−30.32%。此处没有真实内核等待或对象转移，不能当作 Wine 的改善。 [批次及原始计数](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/single-poll-groups-v2/cost-result.json)

#### 复用私有构建的链接输入

全量构建预留 640 MiB 之外还需保留 20 GiB。当前用新的私有增量构建预留 192 MiB 加 20 GiB，保留先前签名应用和全部原始证据。先用同一提交 `344e259…` 上次构建的 27 个目标与原链接命令在新目录复现原 Cider，产物与原件的摘要均为 `79c125a5…`。然后只重编 CiderStore 的七份 Swift 源文件，用原来 26 个目标和新 CiderStore.o 在新目录链接。私有引擎策略仅把本轮诊断模块摘要替换为轮询候选，限定同一实验引擎、目录和服务端，不进入产品构建。

复核编译与链接命令、退出状态和最终签名。签名前后宿主的代码段 `__TEXT,__text` 摘要一致，CLI 和桥接程序与来源应用逐字节一致。原有 `.swiftmodule` 等传递输入没有逐项预先冻结，重编采用 Swift 整模块优化，不主张新旧可执行文件只相差一个常数。收益是减少私有构建空间与时间，代价是依赖已留存的 Release 模块和链接目标。如无法重现原件、依赖不符或签名异常，停用该路径，保留原宿主并按原全量流程构建。 [目标摘要与复现](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/private-link-replay-v1/inputs.json) · [增量链接](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/single-poll-groups-app-v2/packaging-inputs.json) · [私有应用验证](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/single-poll-groups-app-v2/app-validation.json)

#### 轮询分组的真实 Wine 结果

交流电、低电量模式关闭，同一无账号 msync 瓶。前 18 项验证候选功能，PE32 与 PE64 各通过矩阵 114 项、WaitAll 825 项、生命周期 5,780 项、对象数量覆盖 214 项以及消息等契约 18 项，合计 13,902 项。每个位宽还执行阻塞信号量、释放契约和已就绪信号量与互斥锁的验证。旧的 server APC 反例保持原判定。

预先声明的 54 项没有一次连续完成。第 29 项已结束，控制器为第 30 项写入请求意图，随后在创建输出文件和启动客户端前报告空间不足，退出并恢复原件。首段原回执 `passed=false` 保留，其中没有错误文本，空间原因依据运行终端输出。该意图没有标准输出、标准错误或匹配会话，后续未复用其随机标识。只从已关闭的就绪分段构建回收 569 个 SDK 和模块缓存，实测净增 139,948,032 字节。18 个保留件和增量链接所依赖的目标未改。 [首段顺序](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/single-poll-groups-pilot-v2/order.json) · [29 项与收尾](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/single-poll-groups-pilot-v2/result.json) · [缓存清单](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/closed-cache-plan-v6.json) · [回收结果](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/closed-cache-reclaim-v6/result.json)

在独立输出目录续做原第 30–54 项，已完成的 29 项未重跑。两段共有 54 个不同的实机请求与日志，29 次角色切换含第 30 项第一次提交前的切换，连同两次末尾回收和一次共用的冒烟检查共 32 份退出记录。两段均在每次切换时检查退出，相同角色的相邻请求可复用宿主。原生槽 inode 17557754、服务端两入口、两瓶配置、空锁、六处 PE、私有宿主与 XPC 均已核对。 [续段原件](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/single-poll-groups-remainder-v3/result.json) · [两段逐项读回](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/single-poll-groups-v2/readback-partitioned-v1.json)

表中为每对候选减参考，单位 ns。三类单对象交接每次 4,096 个 QPC，已就绪信号量每次 4,096 个 TSC，自动事件每次只有 3,906 个样本的汇总，无法逐条复算。第 29、30 项跨越中断，单独列出，不计连续反序结论。

| 测项 | 位宽 | p50 差 | p99 差 |
|---|---|---:|---:|
| 信号量交接 | PE32 | +600／+1,200 | +800／+1,500 |
| 信号量交接 | PE64 | +800／+800 | −2,400／−400 |
| 手动事件交接，27、28 | PE32 | +1,300 | +8,800 |
| 手动事件交接，29、30，跨中断 | PE32 | +1,100 | +1,500 |
| 手动事件交接 | PE64 | −500／+900 | −3,700／−1,000 |
| 互斥锁交接 | PE32 | +500／+700 | +100／+6,300 |
| 互斥锁交接 | PE64 | +600／+900 | +1,900／−2,800 |
| 自动事件交接 | PE64 | +300／+600 | +2,300／+4,000 |
| 已就绪信号量 | PE32 | 0／0 | −250／0 |
| 已就绪信号量 | PE64 | 0／0 | −166／+3,792 |

未跨中断的 13 对交接有 12 对 p50 增加、8 对 p99 增加。11 对有逐条 QPC 的交接按连续 512 项划块，在 88 个对应块中，77 个 p50 增加、10 个减少、1 个持平，信号量为 30/32 个增加。四对已就绪获取的 p50 都持平。第 28 项原始最大值为 18.5214 ms，保留在读数中。两段的系统 `pageoutDelta` 各次均大于零，合计分别 5,491 与 9,328，不能认定在无换页条件下运行，也不能把退步归给单一原因。不采用 `a75f8f36…`，不进入跨模式门槛和长压力测试。没有用本轮不同对象的延迟去填补正式 N 或 U。

### 轮询时长、实际等待调用和对象角色

为检查较短轮询是否可能增加实际等待调用，另作三批双线程原生对照。使用同一协调头、实际共享等待和唤醒，以及原 `thread_switch` 入口。以下调用计数均含预热，不是睡眠次数。模型以 64 位读数检查取值为 0 或 1 的槽，Wine 在此处读 32 位。模型遇 EINTR 或 EFAULT 会撤销登记、重新进入等待循环，Wine 在同次中断重试时不恢复轮询额度。这些数据不能确定真实 Wine 每次等待的路径。

1. 固定相同 2,048 步。16 批中两类工作量的八对原始等待调用数都增加。许可交接的四对总调用增量为 12,326／10,421／10,873／12,193，其中目标信号量等待增加 2,522／2,001／2,179／2,504 次。该负载四对 p50 及进程 CPU 都增加。 [按角色计数](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/poll-paired-notification-v1/result.json)
2. 仅在模型中加入先验估算的步数。用之前满额轮询的四对耗时比中位数 1.4571 乘 2,048，就近取四的倍数得到 2,984。原实现 2,048、分组 2,048、分组 2,984 三种条件按全部六种顺序执行。18 批后单线程无就绪校准的每次完整轮询中位时长为 1,118.727、599.617、847.590 ns，未达到等时。相对原实现，两种分组的目标等待调用增量中位数分别为 2,278 和 1,042 次，后者六对 p50 两平四升，进程 CPU 六对均增加。未把这个步数用于 Wine。 [预定条件](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/poll-matched-window-v1/plan.json) · [三种条件](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/poll-matched-window-v1/result.json)
3. 固定 2,048 步，把分组仅用于目标信号量、仅用于三个辅助自动事件、两类都用和完全不用，以四种平衡顺序执行 16 批。与完全不用相比，单改信号量的 p50 差为 0／−167／0／0 ns，单改辅助事件为 +41／−125／+84／0 ns，同时改变为 +167／+958／+167／+167 ns。同时改变的四组 p99、进程 CPU 和总等待调用都上升。仅凭共同改变的结果无法把 Wine 退步归因于目标信号量自身。 [四种条件](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/poll-role-factorial-v1/result.json)

下一步保留原计时、原上限和两种引擎源码。在同条件的隔离诊断中按线程及目标／辅助事件分别记录登记、实际等待调用、重试和提前观察到状态改变的次数，先复核关闭与开启记录的差距。只在批外汇总，不在每轮引入时钟系统调用。若角色证据不支持，则停止沿用该假设。

### 信号量与辅助自动事件的 Wine 路径计数

2026-12-13 在固定的无账号 msync 瓶、交流电和 LPM0 下实测。分别从 `95675140…` 和未采用的四次分组版本 `a75f8f36…` 产生两个同标记的诊断模块 `0ce0e314…` 和 `43e69433…`，服务端仍为 `7b0cb109…`。初版有五处混合声明警告，保留初版产物，调整声明位置后两份均无编译警告。测试与所有统计绑定到第二版摘要。PE32、PE64 各做 8 次，每个宽度按四次一组调换模块和开关的次序。每次运行含 1,024 轮预热与 32,768 轮计时，每 8 个计时轮抽取一个样本。两段来宾循环与原程序逐字节相同。 [构建输入与产物](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/semaphore-role-counts-v1/built-v2/result.json) · [来宾](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/semaphore-role-counts-v1/role-ping.c) · [顺序](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/semaphore-role-counts-run-v1/order.json)

仅诊断程序的精确路径、参数、标志与随机标识都满足时启用。两线程各在循环前后调用一次带空参数的 `NtSetEvent`，保留原生无效句柄路径，来宾检查返回负状态。标记关闭时同样保留来宾调用。计数使用线程本地存储，不逐轮读时钟。每个线程按首次等待顺序关联两个不同的句柄，各自完成后汇总。收端先等开始事件，随后等目标信号量。发端先等就绪事件，再等完成事件。独立读回用随机标识、线程 ID、来宾句柄和原生槽绑定，未按日志行先后推断线程。

关闭的八次均无计数行，开启的八次共 32 行。各角色每次 33,792 项成功等待，合计 1,081,344 项。进入普通等待路径 644,039 次，其中单对象等待 helper 共 517,548 次。未进入此函数的普通路径也可能直接取得对象。此次进入函数时均有 2,048 步上限。首读即发生变化 761 次，轮询观察到变化 86,906 次，发布及撤销提示各 429,881 次。登记时已就绪 8,513 次，登记后最后一次复查发现变化 113 次，调用原始等待 421,255 次，中断、错误地址重试与其他异常计数均为 0。读回同时限制中断后回到顶部才观察到变化的次数，不能超过重试次数或首读变化次数。调用数不表示实际睡眠次数。 [计数器](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/semaphore-role-counts-v1/role-clean.h) · [16 份实机结果](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/semaphore-role-counts-run-v1/result.json) · [独立读回](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/semaphore-role-counts-v1/readback-v2.json)

下表按四个组块，逐项给出分组版减参考版的差。P50 的两列为来宾计时差，单位 ns。后四列只对开启计数的记录比较原始等待调用次数，包含预热。

| 位宽和组别 | 关闭 p50 | 开启 p50 | 收端等开始 | 发端等就绪 | 收端等信号量 | 发端等完成 |
|---|---:|---:|---:|---:|---:|---:|
| PE32 第一组 | +800 | +1,500 | +4,888 | +2,750 | +3,220 | +5,334 |
| PE32 第二组 | +400 | +800 | +1,069 | +1,538 | +1,388 | +2,783 |
| PE64 第一组 | +700 | +500 | +1,030 | +1,165 | +1,024 | +3,161 |
| PE64 第二组 | +400 | +500 | +1,057 | +1,073 | +1,248 | +3,239 |

四对各角色都观察到轮询命中减少、发布提示和原始等待调用增加。总增量 35,967，目标信号量占 6,880，三个辅助事件合计 29,087。辅助事件的总等待机会是目标的三倍，不能单按占比决定优化方向。按每个角色各 135,168 次机会比较，发端等完成的累计增量 14,517，四组单独看也最大。发端等完成可以与收端等目标的时间重叠，不能把四个角色延迟相加或认定等完成直接延迟了收端。

开启减关闭的 p50 差在参考版为 +500、−300、−100、−100 ns，分组版为 +1,200、+100、−300、0 ns。第一组 PE32 分组版 p99 增加 7.7 µs，16 次系统 `pageoutDelta` 均非零。共核 65,536 条原始 QPC。开关关闭仍运行诊断二进制，开启数据不能推算未标记引擎的真实频率。保留不采用分组版的决定。共 10 次角色切换，连同末次退出与冒烟共有 12 份收尾。原生槽恢复到 `3c80363b…` 原 inode 17557754，两个服务端入口、六处 PE、两瓶空锁、配置和私有宿主均核对。

构建前核对 2026-11-29 的独立 setter-trace-v3 实验。其原回执仍为失败，另有匹配摘要的定域收尾证据。当前前缀设备与 inode 未变，旧临时服务端目录已不存在，未重新创建。核对签名、进程、XPC 和互斥后，仅从该构建移除 1,276 份可重建 SDK 与模块缓存，净增 335,994,880 字节。逐条复核 2,552 条移除记录与 24 个保留文件，未改历史证据或用户数据。 [旧实验恢复](/Users/cervantes/Cider/out/waitall-mac-setter-trace-20261129-v3/trace/cleanup-recovery.json) · [本轮清单](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/closed-cache-plan-v7.json) · [回收记录](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/closed-cache-reclaim-v7/result.json)

### 提示登记前后的原生对照

验证一种不增加轮询次数的方案。仅对模型中的自动事件，把原来的登记前 2,048 步拆为登记前 1,536 和登记后 512。目标信号量的步数和位置不改。使用 32 位载荷读取，中断或错误地址重试时不重装轮询额度。16 批合计 65,536 个抽样时长，实际重试为零。两种负载的八对 p50 差都为零。许可交接的四对 p99 分别减少 1,500、250、417、1,208 ns，但整批进程 CPU 分别增加 2,362、1,814、3,941、2,483 µs，原始等待调用总计分别多 420、330、202、163 次。两种负载 `ENOENT` 唤醒返回数均增加。止于原生筛选，不改 Wine 的登记顺序。 [程序](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/auto-event-publish-split-v1/poll.c) · [对照](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/auto-event-publish-split-v1/result.json)

### 自动事件缓存路径的短观察候选

2026-12-13 单测另一处路径。原参考 `95675140…` 在非警觉的单个普通事件等待中，可以用已有缓存引用和映射，先进入短事务尝试获取。与先前的 [未置位直接回退](85-m1-acceptance-matrix-20261024.md#未置位事件提前回退) 不同，本次即使预读为零也仍尝试原协调锁。对于原上限 512 次、已取得映射、未置位的自动重置事件，在发布事务标记并通过 fork 检查后，最多借 256 次尝试做 pause 加状态预读。另有一次入口 signaled 读。每次实际观察都扣减剩余取锁额度，随后仍由原路径在干净的锁内检查 epoch、类型和状态，按原事务取得并消耗信号。未命中可进入原普通等待。此改动不改变普通等待的 2,048 步上限、通知或让出。

资格要求等待参数为空，或传入至少 1 ms 的相对时长。零超时、较短相对时长和正绝对目标禁用该段。参数不等于实际剩余时间。原实现取锁无竞争时可能一次即返回，本次可能额外花费观察时间，也可能缩短实际可用的锁竞争期。普通路径的相对期限还要在快速尝试后才建立。收益假设是自动事件恰好要置位时可省去帧升级及普通等待开销。需核对功能、到期竞争、尾部、CPU 和原性能门槛。回退为原参考。

[候选补丁](../../engine/patches/candidates/msync/auto-event-ready-budget.patch) 摘要 `17542d186817dcee13d38b0e1814df4fdb11411d7ac42c8889d6e81080903948`。三个文件正反向零偏移、零模糊重放，同时重编调用方和实现，实际链接 `f43438dfc1611e23d1832a95a61dacd62e7c3345ff27061bc62746390d4c52c0`，300 个导出和依赖相同。复核三参数调用方及短事务内真实代码。两种架构分别开启与关闭断言，提取函数每份验证 287 项，其中 257 个观察边界，包含第 256 步变值及耗尽时仍未变值。线程退休、竞争与中途变值为替身构造，不证明真实信号处理、并发关闭或超时精度。 [构建](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/auto-event-ready-budget-v1/built/result.json) · [夹具](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/auto-event-ready-budget-v1/probe.c)

初版独立资格表达式测试的编译器把全部常量检查折叠成返回成功，保留作静态限定。改用运行时 argv、不可内联入口和逐项输出，两架构各 2,008 项，含 −11,000 至 −9,001 连续区间、空参数及正负极值。各 1,005 项允许、1,003 项排除，输出字节相同。另有每架构五项非法输入逐条退出回执。 [新资格回执](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/auto-event-ready-budget-v1/eligibility-live.json) · [无效输入](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/auto-event-ready-budget-v1/eligibility-negative-raw-v1.json)

#### 缓存短观察的同瓶实测

采用同一固定无账号 msync 瓶，50 次均完成。前 18 项为候选功能，包括两种位宽的 U/S 矩阵、WaitAll、生命周期、阻塞与释放契约、已就绪获取和附加 N 契约。接着按两位宽、两个版本各执行一次到期夹具，1 ms 相对与绝对竞争共 192 次，68 次取得，124 次超时，均核对恰好消费一次。8 ms 无信号等待的实际时长相对为 8.0625–8.1972 ms、绝对为 8.9689–9.3899 ms。零超时与预先置位检查通过。记录不含真实发信时刻，另用下节独立试验补足。

后 28 次按正反序配成 14 对。表中每对候选减参考，单位 ns，负值表示耗时下降。共 98,304 条逐项 QPC 及四份自动事件各 3,906 样本的摘要。共 24 次角色切换，另有末次回收和冒烟。 [顺序](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/auto-event-ready-budget-run-v1/order.json) · [实际回执](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/auto-event-ready-budget-run-v1/result.json) · [独立读回](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/auto-event-ready-budget-v1/built/readback.json)

| 工作量 | 位宽 | p50 差 | p99 差 | p99.9 差 |
|---|---|---:|---:|---:|
| 信号量 | PE32 | −100／0 | −500／−1,000 | −2,600／+5,300 |
| 信号量 | PE64 | +600／−400 | +6,800／+500 | +63,200／+1,800 |
| 手动事件 | PE32 | −300／−1,100 | +200／−8,100 | −300／−34,700 |
| 手动事件 | PE64 | −200／−400 | −200／+300 | −4,800／+2,300 |
| 互斥锁 | PE32 | −300／−500 | +600／−1,100 | +4,500／−7,700 |
| 互斥锁 | PE64 | 0／−600 | −300／−700 | −3,900／+6,300 |
| 自动事件 | PE64 | +300／0 | +3,300／+600 | +10,100／+900 |

p50 九对减少、三对持平、两对增加，p99 七对增加，p99.9 八对增加。第 27 项 PE64 信号量候选最慢一次 199.8 µs。50 份背景记录的 `pageoutDelta` 均非零，合计 9,543。不能据当前结果归因于单一机制。目标自动事件两对的 p99、p99.9 同向增加，PE64 信号量也有明显退步。不采用该候选，未做其正式双瓶性能复评。原生槽已恢复至 `3c80363b…`，继续使用 `95675140…` 作实验参考。

### 自动事件相对阈值与绝对期限的竞争

复用上述两模块的签名应用另测四次 msync，再以相同测试 PE 在固定 server 瓶、原参考上补两次。每次 256 个样本，四组各 64 次，按 −50、−10、−2.5、0、+2.5、+10、+25、+50 µs 的预定发信偏移各 8 次。原始时间记录包括等待前、发信前后与等待返回后的系统时钟及其 QPC 括取。成功后要求无剩余信号，超时后要求零等待恰好取到一次，再读必须为空。各模式和版本分别独立保留。 [来宾](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/auto-event-ready-budget-v1/edge-clock-v1/edge-wait.c) · [msync 原件](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/auto-event-ready-edge-v1/result.json) · [msync 复算](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/auto-event-ready-budget-v1/edge-clock-v1/readback-v1.json) · [server 原件](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-edge-server-v1/result.json) · [server 复算](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/integrated-edge-server-readback-v1.json)

每格 128 次，两种位宽合计。每格先列取得次数，再列其中发信前读数严格超过比较目标的次数。相对等待比较等待调用之前的最后一个 QPC 加请求时长，绝对等待比较系统时钟与实际传入的绝对目标。

| 等待 | server 原参考 | msync 原参考 | msync 短观察 |
|---|---:|---:|---:|
| 相对 0.9999 ms | 117／70 | 119／73 | 113／66 |
| 相对 1.0000 ms | 116／68 | 117／70 | 119／73 |
| 相对 1.0001 ms | 112／65 | 122／74 | 118／71 |
| 绝对 1.0000 ms | 116／71 | 119／73 | 118／71 |

1,536 次均符合单次消费检查，未观察到返回超时时读数早于对应比较目标。相对目标基于调用外时间戳，早于实际等待建立。绝对目标由系统时钟计算，不能用对端的 QPC 排程代替。即使目标为绝对等待，辅助自动事件仍有相对等待。三组都存在发信前系统时间已超过绝对目标而仍取得的样本，不能归为本候选独有。没有内核实际进入、超时提交、竞争胜出时间或 Windows 参照，不判逾期语义或同因。

server 补测前仅回收三套已收尾增量构建中的 111 个 SDK 编译器缓存，净增 92,753,920 字节。保留链接成员、模块、签名应用、两次原始失败和恢复记录。检查 222 条操作、51 个保留文件、两个瓶、原生槽与 XPC。 [清单](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/closed-cache-plan-v8.json) · [收尾](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/closed-cache-reclaim-v8/result.json)

### 整合参考的双向 IOCP 软件投递

2026-12-13 使用 `95675140…`，两个无账号固定瓶，按瓶配置使用 server 或 msync。按 [S 组](17-wine-baseline-and-sync.md) 补并发软件投递。首版在 PE32 server 第一项未能唯一识别服务进程，停机后无合格样本，原槽已恢复。停止清单中的服务名包含 `lib/wine/../../bin/wineserver`，首版直接比较 `ps` 的路径字符串，未保留当时的 `ps` 回显，无法判定匹配数。第二版改读限定瓶清单，同时验证规范化和解析后的路径、进程实际映像、用户、inode、链接和启动代次。实时检查整表，回执仅保存匹配的服务行。两版 PE 相同，首版不参加统计。 [首次退出](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-iocp-batch-ac-v1/result.json) · [构建](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/iocp-batch-v2/build.json) · [控制器](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/run_iocp_batch_v2.py) · [固定顺序](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-iocp-batch-ac-v2/order.json)

[负载](../../tests/sync/sync-iocp-bench.c) 每两线程使用一对专用完成端口，每方向并发上限为 1，预热 256 次，之后往返 4,096 次。每次核对序号、键和令牌，最后检查线程退出及空端口。保存请求投递前、对端取出后、答复投递前、原端取出后的四个 QPC 时间。单包延迟合并两个方向，包含 API 和调度开销，使用最近秩。吞吐量按最早工作线程开始到最晚结束计算。批前后以外部工具读取线程与进程 CPU。计数窗口包围更宽的开门至全部完成区间，包含门控及间隙，各项采样有先后。工作进程已经包含工作线程，不能相加。服务端覆盖整个 wineserver，未拆出泵线程。

[本机校准](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/iocp-batch-v2/calibrate.c) 在计算及休眠前后用 `getrusage` 括取 [7 组读数](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/iocp-batch-v2/cpu.log)。进程 `proc_pid_rusage` 与 `proc_taskinfo` 的 user、system 合计按每 tick 125/3 ns 换算后都落在原始观测窗内。线程分核计数另与线程总时间核对。进程上下文切换取自 `pti_csw`。除在线解析外，[单独读回](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/audit_iocp_batch_v3.py) 从每次投递的原始记录重算时延、吞吐和 CPU，核对身份及时间范围。

24 项按正序再全逆序运行，均为交流电且低电量模式关闭。共 112 个工作线程、56 对、458,752 个计时包。每格依次列 server／msync。延迟单位 µs，吞吐为千包每秒，CPU 为按计时包数摊分的 user + system µs。表格按实际分组先后排列。 [实测与各方向延迟](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-iocp-batch-ac-v2/result.json) · [读回与分线程及进程计数](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/iocp-batch-ac-readback-v3.json)

| 位宽 | 线程 | 顺序 | p50 | p99 | p99.9 | 吞吐 | 工作进程 CPU | 服务 CPU |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| PE32 | 2 | 正 | 26.2／29.3 | 67.0／67.4 | 132.7／83.0 | 33.0／31.1 | 27.3／29.0 | 18.3／19.9 |
| PE64 | 2 | 正 | 24.5／29.3 | 59.5／70.5 | 72.4／98.5 | 35.5／30.9 | 25.8／28.3 | 17.7／20.0 |
| PE32 | 4 | 正 | 33.3／32.7 | 93.4／75.9 | 549.0／106.1 | 49.2／55.7 | 29.8／29.7 | 14.6／14.3 |
| PE64 | 4 | 正 | 33.0／32.5 | 76.0／74.3 | 95.1／90.3 | 55.3／56.2 | 29.8／30.1 | 14.3／14.4 |
| PE32 | 8 | 正 | 46.3／47.5 | 100.8／149.8 | 136.9／1800.9 | 81.0／62.6 | 34.0／32.6 | 11.8／12.0 |
| PE64 | 8 | 正 | 46.8／48.3 | 97.7／100.6 | 133.6／136.8 | 80.7／78.2 | 33.0／33.4 | 11.9／12.3 |
| PE64 | 8 | 反 | 48.6／48.2 | 104.1／97.9 | 137.8／140.6 | 77.6／78.9 | 33.7／33.4 | 12.4／12.2 |
| PE32 | 8 | 反 | 48.7／48.1 | 108.4／103.4 | 145.2／159.2 | 76.3／78.5 | 34.5／34.5 | 12.3／12.2 |
| PE64 | 4 | 反 | 32.4／32.5 | 73.8／74.4 | 92.5／94.8 | 56.4／56.6 | 29.9／29.4 | 14.3／14.3 |
| PE32 | 4 | 反 | 33.7／34.6 | 76.7／76.7 | 97.9／95.8 | 54.3／53.1 | 31.2／31.4 | 14.5／15.0 |
| PE64 | 2 | 反 | 24.3／25.1 | 62.0／61.8 | 77.0／76.8 | 35.5／34.7 | 25.8／26.2 | 17.6／18.1 |
| PE32 | 2 | 反 | 25.8／25.8 | 63.3／61.9 | 79.9／77.1 | 34.2／34.1 | 26.9／27.0 | 18.2／18.3 |

msync 的 p50 在 12 对中 4 降、1 平、7 升，吞吐 5 升、7 降。PE64 双线程两对 p50 都上升。PE32 正序八线程的吞吐低 22.70%，反序高约 2.9%。八线程两宽的 p99.9 在两个顺序上都更高，幅度相差很大。保留所有配对，没有另行扣除慢包。此处没有独立的 IOCP 通过阈值，不能套用 N 组单对象 5 倍。

对全部日志事后用单向投递耗时 ≥1 ms 标记长包。把每一包的起止 QPC 作为半开区间，按时间端点累计同时处于长包的通道数。仅第 1、6、10、16 项命中，分别 1、8、62、6 包。第 10 项的 62 包分布在四对线程中，按对分别为 15、17、15、15 个。合并交叠后共 13 段、94.9959 ms，其中四对同时处于长包的时间为 91.5594 ms。该轮慢包集中在开工后 376.0935–494.2660 ms。反序同模式没有达到 1 ms 的包。可见多个通道同时变慢，缺少窗内调度、服务端调用和内存压力时间线，不能指定原因。

两端共 96 次进程取数，各用 2.542–25.750 µs。48 组进程前后差的 user、system 分别用两种接口核对，差额均为零。采样与门控的前侧间隔约 1.30–1.63 s，后侧 0.13–0.53 s。相邻批外两读之间，各工作线程记录的 CPU 增量为零，整个工作进程比工作线程之和多 0.475–1.731 ms。每包平均上下文切换，工作进程 4.53–4.69 次、服务进程 0.10–2.49 次。这些读数只能按整批解释。

[当时解析器](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/iocp-batch-v2/iocp_bench_validation_frozen.py) 的原摘要为 `f9840253…`，允许相邻时间戳相等。独立复核发现整条通道时钟冻结也能满足非降顺序。[现解析器](../../tests/sync/iocp_bench_validation.py) 要求每个方向都有正耗时的包，保留零散同刻样本。加入[逐方向故障测试](../../tests/sync/test_iocp_bench_validation.py)后，24 份原始日志复算一致，56 对中没有同刻完成的包。原始顺序、哈希及判定不变。

本机源码的 `kernelbase/sync.c` 调用 `NtSetIoCompletion` 和 `NtRemoveIoCompletion`，`ntdll/unix/sync.c` 发起服务请求，队列未就绪才通过 `server_wait_for_object` 等待并取回完成记录。不能据此认定慢包都进入等待。软件投递不覆盖共享同一端口、实际重叠管道 I/O、混合等待或能耗。原槽 inode 17557754、服务进程的两个链接、六处 PE、配置、空锁和私有进程已复核。独占已释放。

### 整合参考的重叠管道读写与三对象等待

2026-12-13 原参考 `95675140…`、原服务端 `7b0cb109…`、同两只固定无账号瓶，按上节线程数、位宽、两模式及全逆序另测真实命名管道。24 项共 330.010 秒，交流电且低电量模式关闭。专用签名宿主由 CLI 提交，进程、六处 PE、配置、原槽及空锁已复核。没有沿用 IOCP 耗时。 [首批源码](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/pipe-batch-v1/measured/sync-pipe-bench.c) · [首批构建](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/pipe-batch-v1/build.json) · [顺序](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-pipe-batch-ac-v1/order.json) · [原始结果](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-pipe-batch-ac-v1/result.json) · [单独复算](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/pipe-batch-ac-readback-v2.json)

每对线程拥有两根单向消息管道，读写两端都用 `FILE_FLAG_OVERLAPPED`。请求发送前，对端已挂起读请求，本端已挂起答复读。对端在回复前先挂起下一次请求读，最后一次除外。64 字节消息逐字核对来源与序号，收尾核对剩余字节为零。112 个工作线程共 487,424 次读，全部返回挂起，写全部立即完成。计时部分 458,752 包，预热不计入。没有写挂起、取消或管道背压的性能结论。

每次接收用 `WaitForMultipleObjects` 等任一对象，依次放入自动事件、自动复位计时器、读完成事件。前两者在计时段内静默，要求返回索引 2，计时段外各测两次索引 0、1 和复位。没有让三者在测量中同时竞争。单向时延从 `WriteFile` 前至对端等待返回，早于校验内容。往返时延还包含中间的校验与下一次预挂读。吞吐沿用工作线程的实际跨度，CPU 为更宽的批外采样。每格先列 server 再列 msync，耗时和每包 CPU 单位 µs，吞吐为千包每秒。

| 位宽 | 线程 | 顺序 | p50 | p99 | p99.9 | 吞吐 | 工作进程 CPU | 服务 CPU |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| PE32 | 2 | 正 | 48.6／78.7 | 96.1／134.7 | 121.5／161.3 | 11.4／10.1 | 58.8／66.4 | 47.6／62.0 |
| PE64 | 2 | 正 | 52.9／78.4 | 124.1／209.2 | 209.0／2324.4 | 10.5／9.0 | 60.5／65.4 | 51.0／62.6 |
| PE32 | 4 | 正 | 68.7／111.9 | 165.7／195.8 | 547.4／248.1 | 15.4／13.8 | 71.9／82.7 | 42.3／58.4 |
| PE64 | 4 | 正 | 64.2／116.0 | 121.6／197.8 | 156.1／295.1 | 17.3／13.4 | 68.2／85.1 | 39.8／60.5 |
| PE32 | 8 | 正 | 112.0／170.4 | 256.5／343.5 | 416.7／509.5 | 17.5／16.1 | 91.6／100.3 | 41.1／56.0 |
| PE64 | 8 | 正 | 100.0／167.5 | 211.6／328.4 | 278.0／456.6 | 20.8／16.4 | 85.5／97.6 | 37.1／55.4 |
| PE64 | 8 | 反 | 100.0／173.4 | 214.4／378.3 | 287.3／879.8 | 20.7／15.4 | 85.7／98.9 | 37.1／57.2 |
| PE32 | 8 | 反 | 102.0／176.5 | 233.2／325.0 | 417.3／409.3 | 19.9／15.7 | 88.5／103.3 | 37.9／57.5 |
| PE64 | 4 | 反 | 63.1／110.9 | 121.1／184.6 | 155.6／222.9 | 17.6／14.1 | 66.6／81.7 | 39.1／58.1 |
| PE32 | 4 | 反 | 64.6／111.4 | 119.4／194.4 | 148.3／290.4 | 17.1／13.9 | 70.4／83.0 | 39.9／58.3 |
| PE64 | 2 | 反 | 48.7／78.0 | 104.9／140.2 | 283.5／178.1 | 11.0／10.2 | 57.4／65.2 | 48.2／62.2 |
| PE32 | 2 | 反 | 53.5／78.1 | 95.8／136.0 | 123.3／174.2 | 10.8／10.2 | 62.8／65.4 | 50.6／61.8 |

12 对中 msync 的 p50 全升，增量 24.6–74.5 µs，相对增加 46.0%–80.7%。p99 全升，p99.9 有九对升，吞吐全部降低 5.50%–25.90%。每包工作进程 CPU 增加 4.09%–24.83%，服务进程 CPU 增加 22.29%–54.43%。这限于该等待方式和管道负载，不能换算为游戏帧率。

沿用单包 ≥1 ms 的事后统计，共 96 个长包，server 39 个、msync 57 个。两种模式各有三项出现两条以上通道重叠。八线程第 9、10、14 项存在四对同时处于长包的区间，分别合计 0.9303、0.8811、11.8974 ms，覆盖两种模式。第 3 项只有一对线程，共 19 个长包，覆盖 64.207 ms。整机批外计数合计 280 次 pageout，428 次 swapout 全部在第 15 项，不能定位单包原因。所有样本均保留。

[宿主进程读数](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/pipe-batch-v1/process-v3.c) 另存服务端完整 TID 集合和系统内存活动。逐轮核对两端集合、同瓶清单和各线程 CPU 差。两种接口的进程 user 与 system 各自相符。服务线程时间直接按 ns 读取，合计与进程时间之差绝对值不超过 1.084 µs。server 各轮有两个服务线程，msync 有三个。按内核 ID 排序，msync 第三个线程每包 CPU 约 10.973–11.755 µs，缺少同轮角色标识，不能仅凭排序认定为 Mach 泵。按计时包数平摊，工作进程与工作线程之和的 CPU 差额在 server 为 0.017–0.157 µs，在 msync 为 3.972–5.804 µs。两次采样窗口有差，暂不归到特定线程。

[当时解析器](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/pipe-batch-v1/measured/paired_bench_validation.py) 在确认首个请求不早于发端开始后，还需检查该请求不早于收端开始。已在[单独读回](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/audit_pipe_batch_v2.py)加入此约束。[当前校验器](../../tests/sync/paired_bench_validation.py) 仅对管道应用这个前置条件，IOCP 允许先入队。已用原有 24 份 IOCP 与这批 24 份管道日志复核全部字段。首批 C 失败标签误写为 IOCP，后续改为 pipe。首批二进制和原始摘要不变。

### 同一管道程序的单句柄与三句柄对照

2026-12-13 两宽各使用同一份 [PE 对应源码](../../tests/sync/sync-pipe-bench.c)。保留命名管道、数据、计时点、时限、普通事件及计时器的前后校验。单句柄对照使用 `--completion-only`，预热和测量时把同一个 `WaitForMultipleObjects` 调用的范围从三个对象改为仅读完成事件，返回索引改为 0。比较两端规模 2 和 8 个线程。每个模式、位宽及线程数各四次，按 3、1、1、3 或 1、3、3、1 排列。32 项均为独立冷启动，438.014 秒，交流电且低电量模式关闭。160 个工作线程，655,360 个计时包。含预热的 696,320 次读全部挂起，写挂起数为零。 [构建](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/pipe-width-v1/build.json) · [完整顺序](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-pipe-width-ac-v1/order.json) · [原始数据](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-pipe-width-ac-v1/result.json) · [逐项复算](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/pipe-width-ac-readback-v2.json)

表格按相邻两次配对。顺序列表示实际先后，各数值固定列为单句柄／三句柄，单位与上表一致。两段队列各自统计。

| 位宽 | 线程 | 模式 | 顺序 | p50 | p99 | p99.9 | 吞吐 | 工作进程 CPU | 服务 CPU |
|---|---:|---|---|---:|---:|---:|---:|---:|---:|
| PE32 | 2 | server | 3→1 | 48.0／48.7 | 91.9／94.0 | 114.3／114.9 | 11.6／11.4 | 58.1／58.2 | 46.7／47.5 |
| PE32 | 2 | server | 1→3 | 47.9／47.5 | 96.2／96.0 | 136.4／133.2 | 11.5／11.6 | 58.2／57.9 | 47.4／47.2 |
| PE32 | 2 | msync | 1→3 | 86.5／84.3 | 215.2／140.0 | 406.1／173.6 | 8.6／9.6 | 69.2／71.6 | 62.7／65.3 |
| PE32 | 2 | msync | 3→1 | 72.9／78.2 | 126.5／135.2 | 162.4／158.6 | 10.8／10.2 | 59.5／65.7 | 54.0／62.0 |
| PE64 | 2 | msync | 3→1 | 73.7／83.4 | 127.3／138.6 | 155.6／170.3 | 10.8／9.7 | 58.9／69.5 | 54.2／64.9 |
| PE64 | 2 | msync | 1→3 | 73.1／79.1 | 127.4／139.2 | 154.0／167.4 | 10.8／10.2 | 58.2／65.3 | 53.8／62.6 |
| PE64 | 2 | server | 1→3 | 48.0／50.1 | 91.3／101.8 | 113.6／153.7 | 11.7／11.2 | 56.8／58.9 | 47.2／49.1 |
| PE64 | 2 | server | 3→1 | 69.2／48.8 | 128.3／92.6 | 151.1／116.1 | 8.6／11.5 | 72.5／57.4 | 59.9／48.0 |
| PE64 | 8 | server | 1→3 | 101.5／99.6 | 224.8／213.5 | 290.0／293.9 | 20.3／20.8 | 85.3／84.4 | 37.4／36.8 |
| PE64 | 8 | server | 3→1 | 100.1／120.0 | 216.3／315.1 | 289.7／1368.1 | 20.6／16.2 | 86.0／90.9 | 37.1／44.3 |
| PE64 | 8 | msync | 3→1 | 154.5／176.6 | 294.9／333.6 | 364.8／425.3 | 17.8／15.7 | 87.6／100.7 | 45.8／57.6 |
| PE64 | 8 | msync | 1→3 | 158.4／165.0 | 303.8／316.5 | 385.6／402.6 | 17.4／16.7 | 89.8／96.4 | 47.0／54.5 |
| PE32 | 8 | msync | 1→3 | 154.6／168.5 | 299.2／362.4 | 398.0／989.2 | 17.8／15.9 | 88.9／98.5 | 45.7／55.5 |
| PE32 | 8 | msync | 3→1 | 156.8／166.8 | 305.4／314.3 | 398.4／486.3 | 17.5／16.5 | 90.8／100.1 | 46.5／55.1 |
| PE32 | 8 | server | 3→1 | 105.4／101.1 | 228.1／215.3 | 295.7／286.0 | 19.5／20.4 | 89.7／89.5 | 38.7／37.5 |
| PE32 | 8 | server | 1→3 | 116.0／104.7 | 300.6／234.1 | 751.3／310.8 | 17.2／19.4 | 90.3／89.5 | 42.0／38.6 |

从单句柄到三句柄，msync 8 对中 7 对 p50、p99 增加且吞吐降低，工作进程与服务进程的每包 CPU 8 对均增加，分别为 +3.50%–18.00% 和 +4.18%–25.66%。server 模式 p50 三升五降。按内核 ID 排序，msync 服务端第三线程的每包 CPU 从 3.785–4.227 µs 增至 11.031–11.708 µs。同模式两种宽度的工作进程与工作线程之间仍存在每包约 3.79–5.76 µs 的差额。整机 pageout 差合计 568 次，swapout 增量为零。含高耗时的第 16、19、31 项均保留。

仅等读完成事件时，两线程 msync 各轮 p50 为 72.9–86.5 µs，server 为 47.9–69.2 µs。八线程分别为 154.5–158.4 和 100.1–116.0 µs。两模式时段不同，只按范围描述。减少等待对象能降低部分成本，仍需解释单句柄差距。

[首批](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/audit_pipe_batch_v2.py) 和 [宽度对照](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/audit_pipe_width_v2.py) 的独立复算现对每个四元组同时检查两端界限。首版独立脚本误将收端结束上界放在 `append` 后的短路表达式中，在线校验器始终单独检查了该上界。新增首个请求早于对端、最后回复晚于对端的反例，首批两次读回逐字节一致。另用现行解析器检查 24 份 IOCP、24 份三句柄、32 份宽度对照，所有原始指标一致。两个实验组的模块、锁与私有进程均已收尾，未调整默认配方。

#### 待验证的异步读完成路径

本机源树中，`server/named_pipe.c` 以 `async_request_complete` 完成消息读取，`server/async.c` 的非直接完成路径可能向指定线程排入 `APC_ASYNC_IO`，在客户端回报结果时置位完成事件。`server/thread.c` 的 `queue_apc` 在系统 APC 队列为空且目标不处于可中断的服务端等待或挂起状态时会请求 `SIGUSR1`。整合参考的 `msync_wait_multiple` 包含 Mach 登记和撤销，单对象也有自己的等待路径。当前证据未记录这些分支的实际次数。下一步对同负载做短的独立计数，分别按线程核对读请求、挂起、系统 APC、信号发送、回调与事件置位。先用代价受控的私有诊断，不改信号行为，不把插桩结果计入性能成绩。

### 管道实测后的构建缓存

2026-12-13 仅清理已收尾的 `semaphore-fast-release-app-v1/source/Tools/CiderBridge/.build/out` 中 108 份 Clang 模块缓存、37 份预编译 SDK 模块和 1 份 SDK 状态缓存。核对 292 条操作和 22 个保留件。相邻卷读数净增 58,953,728 字节，原签名应用、源文件、链接输入、原始回执及两瓶均保留。完成时高于 20 GiB 约 195 MiB，下一批仍需复查峰值空间。 [范围](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/closed-cache-plan-v9.json) · [回执](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/closed-cache-reclaim-v9/result.json)

### 管道挂起读的系统 APC 与完成事件

2026-12-13 使用参考 `95675140…` 和原服务端 `7b0cb109…`。两种位宽和模式、1 或 3 个等待句柄各一次，双线程。为缩短跟踪范围，私有来宾在启动之后让同一 PE 的短子进程请求 Wine 服务端跟踪，父进程恢复原环境值。服务端的日志级别持续到这次私有进程退出。每次 4 轮预热、16 轮正常写、16 轮在写前增加 `Sleep(3)`，每轮两个方向各一包。不把这些耗时用于性能判断。 [来宾](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/pipe-apc-trace-v1/guest.c) · [首项](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-pipe-apc-trace-1-1-v1/result.json) · [余七项](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-pipe-apc-trace-2-8-v1/result.json) · [逐包链路](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/pipe-apc-readback-v1.json) · [事件槽复算](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/pipe-apc-internal-events-v1.json)

首项原计数搜索了 `read_file(`，实际请求名为 `read( async=`。原 `readTags=0` 保留，首份日志复算全局有 96 个读标签。8 份全局记录包括无关请求，不能直接按字符串出现次数算工作负载。逐包先绑定同一会话内的线程名、TID、读写句柄、事件和 IOSB，按顺序关联本次异步请求、对端写入、内核 APC、取回结果及同 cookie、APC 句柄的回报。比较双向完整 64 字节，含来源与序号。异步请求标识及 OVERLAPPED 都可能复用。

| 原模式 | 已核挂起读 | 写请求与回复间的目标线程通知 | 目标异步回调 | 回报后的服务端 select |
|---|---:|---|---:|---|
| server | 288 | 288 次等待唤醒，值为 256 | 288 | 按等待宽度返回索引 2 或 0 |
| msync | 288 | 288 次发送 SIGUSR1 | 288 | 288 次空等待零时限返回 TIMEOUT |

每行含预热 32、正常写 128、延后写 128。全部取回 64 字节，回报状态为 0，来宾读取均成功。msync 的 TIMEOUT 属于带上下文的零时限调用完成后的服务端返回。工作线程读取管道没有超时。通过 `get_inproc_sync_fd` 把读完成事件映射到共享槽；在读请求内看到重置，在回报区间看到同槽置位。事件行自身没有 TID，只按映射和严格夹在请求及回复之间的位置解释。能确认两种模式走了不同通知路径，无法单凭该跟踪判断每次信号的性能代价。

### 新建线程上下文时初始化完成状态

[非默认补丁](../../engine/patches/candidates/msync/context-ready-on-create.patch) SHA-256 为 `c8c3f4e7c748ac92afe7e3e34ddfe720c5ebae1af7a968146df3faa216e108b6`。在服务端 `select` 处理带上下文请求时，若 msync 已启用且当前线程没有已挂的上下文，直接以置位状态创建这个新内部同步对象。省去随后一次单独置位和协调提交。普通挂起入口仍创建未置位对象，既有上下文仍在信息复制、状态更新之后按原路径通知。没有改动信号发送、APC 递交及数据校验。适用范围包括其他带上下文的 select。

正确性依赖这次新建期间没有合法等待者，且当前上下文和寄存器的访问受服务端串行分派约束。初值先写入，不能用该写入证明后续寄存器数据对并发读者可见。若出现新的可观察入口、挂起或恢复分歧，撤回这一改动。验收时需要继续保留实际信号、异步回报及读完成事件，核对尾延迟、CPU 和正式性能门槛。

从原 `thread.c` 零偏移正反重放，复用 46 个链接成员中的其余 45 个。重新编译的原对象仅 `__TEXT,__eh_frame` 区段有差异，规范化展开信息一致。重链参考的机器代码段与原件一致，整文件不同。后续把签名重链参考 `5c18dce8…` 和候选 `bb3734cf…` 单独配对，原始 `7b0cb109…` 的数据继续单列。私有签名宿主只扩展固定测试引擎的精确组件对，用户配方及默认引擎未改。 [构建](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/context-ready-on-create-v1/built/result.json) · [私有绑定](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/context-ready-app-v1/server-binding.json) · [清理工具验证](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/context-ready-stop-v1/result.json)

首版模型错误地把复制掩码写入目标上下文的 flags。真实 Wine 的 `copy_context` 只复制该掩码选中的字段。保留首版记录，改用原复制函数、九个协议标志及真实系统屏蔽位，另测已有非零修改位的保留与扣除。原件和候选在 arm64、x86_64 及启用或关闭断言下各 114 项，共 912 项。字段为缩小模型，不证明寄存器布局与真实线程回收。 [修正模型](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/context-ready-on-create-v1/model-v2.c) · [修正读回](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/context-ready-on-create-v1/model-v2/result.json)

[真实线程程序](../../tests/sync/sync-thread-context.c) 在两种位宽、两种模式和两份服务端各运行一次。每次依次创建两个线程，逐次核对挂起计数、读取控制及整数寄存器、同值写回、再次读取、嵌套恢复后仍暂停。第一个线程恢复后自行退出，第二个在最后一次挂起时终止。8 次共 256 轮，包含 248 次外层恢复及继续执行，退出状态全部符合预期。覆盖所比较寄存器的同值往返，未验证主动改变执行位置、FPU、向量或调试寄存器。 [首两项](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/context-ready-functions-1-2-v1/result.json) · [余六项](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/context-ready-functions-3-8-v1/result.json)

两份签名服务端再用同一管道短跟踪程序，msync 两宽、单句柄及三句柄各一次，共 8 次。各自 288 次挂起读、SIGUSR1 发送、上下文选择、64 字节取回和回报全部保留。初次带上下文的 select 请求和回复之间，参考 288 次均有一条置位和一条重置，候选 288 次只有重置。回报区间的两条置位都在，含实际读完成槽。此为区间内日志差异，不把匿名槽标记当作上下文对象类型或资格的直接证明。 [配对跟踪](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/context-ready-trace-1-8-v1/result.json)

#### 上下文初始化的无跟踪性能对照

重用原有管道 PE，在固定 msync 瓶内只换签名服务端。分别取 2 和 8 个线程，PE32 与 PE64 各按两种先后顺序运行。每项一对工作线程或四对，三对象等任一。按原计划 16 项顺序，合计 327,680 个计时包。第 10、14 项均在提交 CLI 之前触发 20 GiB 加 128 MiB 的单项空间检查，分别差 2,760,704 及 2,011,136 字节。两次均走完整复原，后续只补余项，分 9、4、3 项保留。原始前两段队列的失败状态不变。顺序文件内的 `server` 是试验前原件，逐次实际选择绑定在 `server.pin` 及两个暂存文件的 inode 与摘要。性能观察器另检查运行进程身份。 [原定顺序](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/context-ready-performance-1-16-v1/order.json) · [第一段](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/context-ready-performance-1-16-v1/result.json) · [第二段](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/context-ready-performance-10-16-v1/result.json) · [第三段](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/context-ready-performance-14-16-v1/result.json) · [独立读回](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/context-ready-readback-v1.json)

表中序号和各项指标均为重链参考／候选，耗时及每包 CPU 单位 µs，吞吐千包每秒。CPU 仍是批外窗口，工作进程数值包括工作线程。

| 位宽 | 线程 | 项目序号 | p50 | p99 | p99.9 | 吞吐 | 工作进程 CPU | 服务 CPU |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| PE32 | 2 | 1／2 | 78.1／76.4 | 137.5／142.2 | 176.1／250.8 | 10.2／10.3 | 65.8／65.4 | 61.6／59.7 |
| PE32 | 2 | 4／3 | 101.1／91.8 | 165.2／238.4 | 203.5／565.9 | 8.1／8.3 | 78.3／78.9 | 72.3／70.9 |
| PE64 | 2 | 6／5 | 78.3／76.9 | 139.9／147.5 | 183.6／223.5 | 10.2／10.3 | 64.9／64.9 | 62.2／60.7 |
| PE64 | 2 | 7／8 | 78.3／83.9 | 133.7／145.1 | 171.7／201.6 | 10.3／9.6 | 64.7／70.9 | 61.6／64.7 |
| PE64 | 8 | 9／10 跨段 | 166.5／166.0 | 312.8／325.3 | 403.3／419.5 | 16.6／16.4 | 97.9／97.6 | 55.0／54.7 |
| PE64 | 8 | 12／11 | 171.7／163.3 | 326.0／317.5 | 417.5／405.7 | 16.1／16.7 | 99.1／96.4 | 56.4／53.7 |
| PE32 | 8 | 14／13 跨段 | 168.4／163.4 | 322.9／316.8 | 415.1／436.7 | 16.3／16.7 | 99.9／98.6 | 55.8／53.9 |
| PE32 | 8 | 15／16 | 168.1／162.8 | 331.9／316.4 | 473.7／410.9 | 16.2／16.8 | 99.4／98.1 | 55.6／53.4 |

未跨中断的六对中，候选 p50 五降一升，吞吐五升一降，服务端每包 CPU 五降一升，工作进程每包 CPU 三升三降。双线程的四对 p99、p99.9 均升，p99 最多增加 73.2 µs，p99.9 最多增加 362.4 µs。PE64 第 7／8 项的吞吐降低 6.47%。八线程未跨段的两对各只有一个先后顺序。保留跨段的两对及所有高耗时样本。观察期间系统 pageout 计数各轮均增加，没有 swapout 增量。不能把全部变化归因于一次内部置位。**不采用** `bb3734cf…`，未作为新参考，不进入配方或正式 N 复测。

继续读原八份跟踪的写侧。对每次工作线程写请求，在其成功回复取出等待句柄，再按该线程下一次请求的单句柄和返回状态核对。576 次均观察到等待并成功返回，msync 的 288 次在这段等待中各有一次内部置位。`server/async.c` 的 `async_satisfied` 处理直接结果、选择等待状态和关闭等待句柄，客户端 `server_write_file` 在调用 `wait_async` 前处理同步 IOSB。不能把写成功后的等待当作可省略的空调用。msync 的 288 次写操作都能将该置位落到写事件对应的映射槽，且服务器接到写请求时先重置同槽。[逐次写入、等待与完成槽](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/pipe-write-order-v1.json) · [校验器](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/audit_pipe_write_order_v1.py)

复查 [实际服务端编译命令](/Users/cervantes/Cider/out/waitall-late-park/build-result.json) 的头文件搜索顺序。[`msync_coord_commit_one`](/Users/cervantes/Cider/out/waitall-late-park/include/wine/msync_coord.h) 在协调状态和槽有效性检查后，针对无需通知且载荷相同的单项更新已经直接返回。没有再加同值跳过分支。写结果等待有发布及回收职责，不试跳过。暂时保留原实现，继续 S 组其他对象的性能验收。

#### 本次隔离构建和空间收尾

两个固定无账号瓶的配置均未改动。签名 App 最终校验、专用清理工具的两瓶和错误输入测试通过。原槽 inode 17557754、服务端双路径 inode 17557729、六处 PE、两个空锁、私有 XPC 和进程已复核。T3 额度不足时，独占通知和释放记录均写入协作会话，未得到对方回复。提交前核对会话无活动、无排队，检查私有瓶及宿主空闲，实际运行保持文件独占锁。

| 构建范围 | 可重建文件数 | 相邻卷读数净增，字节 | 核验 |
|---|---:|---:|---|
| 前两套旧应用逐文件 Swift 目标 | 262 | 49,942,528 | [清单](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/closed-intermediate-plan-v2.json) · [结果](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/closed-intermediate-reclaim-v2/result.json) |
| 已编译宿主和清理工具的 Clang 模块缓存 | 163 | 165,421,056 | [清单](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/closed-cache-plan-v10.json) · [结果](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/closed-cache-reclaim-v10/result.json) |
| 旧互斥锁诊断应用逐文件 Swift 目标 | 131 | 24,928,256 | [清单](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/closed-intermediate-plan-v3.json) · [结果](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/closed-intermediate-reclaim-v3/result.json) |
| 旧 WaitAll 查重应用逐文件 Swift 目标 | 131 | 24,985,600 | [清单](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/closed-intermediate-plan-v4.json) · [结果](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/closed-intermediate-reclaim-v4/result.json) |

逐文件目标均能回指原源码及文件清单，已保存的 Release 链接成员和签名成品仍在。旧构建若需要从逐文件目标重新链接，需重编这些目标。后两套的原失败记录、诊断源码、补丁、原二进制和恢复凭证均留存。没有删除瓶、快照、备份、游戏或存档。

### 计时器实测前的空间与旧实验区

2026-12-13 上一批结束后确认参考模块和服务端、两瓶锁、私有宿主及 XPC 均已复原。本轮先从顶层旧实验宿主的 `source/{App,Tools/ciderctl,Tools/CiderBridge}/.build/out` 回收 605 个 Clang 缓存、100 个 SDK PCM 和三个 SDK 状态缓存。逐项核过 1,416 条操作、56 个保留件和应用签名。前后可用空间净增 211,632,128 字节。 [清单](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/closed-cache-plan-v11.json) · [回执](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/closed-cache-reclaim-v11/result.json)

本机从 06:03 后至 09:05 左右缺少工作记录，不能据此认定合盖、休眠或某个进程造成。恢复后编译先被空间检查拒绝，没有启动 Wine。卷余量一度低于 20 GiB。未改动保存的跟踪模型、原始录制、快照或备份。

只对 `out/waitall-mac-single-auto-spin-20261130-v1` 已关闭的三个无账号测试前缀内的可重建系统模块做 APFS 写时复制。依据各自精确引擎，逐件核对 PE 类型、哈希、私有分配、单链接、所属目录、权限和扩展属性，排除核心跟踪模块、Steam 及用户文件。先在新路径由引擎原件建立独立克隆，保留各目标原有的创建和修改时间，再交换、读回、复核来源及原件身份。每瓶 64 位 140 项、32 位 139 项。三瓶共 837 个目标，38 个保留件，3,348 条步骤均核对，无临时交换文件。原路径和字节保留，文件编号及状态变更时间改变，未承诺访问时间和父目录时间不变。后续改写各自分配空间，不共享可变文件身份。终态目标独占数据字节为 0，卷读数净增 3,083,624,448 字节。 [范围](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/single-auto-module-scope-v3.json) · [复核](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/single-auto-module-sharing-v3/result.json)

### 原参考的计时器和事件混合等待

[实测程序](../../tests/sync/sync-timer-bench.c) 在每个工作线程里交替设置一个自动复位的同步计时器和一个手动复位的通知计时器。每次设定相对 1 ms、周期为零，再等待任一对象。普通自动事件为索引 0，计时器为索引 1，热身和计时中只有计时器应返回。前后验证初始状态、到期、立即再读、事件最低索引及取消到期后的保持行为。每线程热身 64 次、测量 2,048 次，起始类型按工作线程奇偶交错。没有在计时循环中额外置位普通事件。

两宽、两种瓶模式、2／4／8 个线程，正序和全逆序共 24 项。固定 `95675140…` 与 `7b0cb109…`，每项冷启动，交流电且低电量模式关闭。377.060 秒，112 个工作线程、229,376 次测量，两个计时器类型各 114,688 次。 [构建](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/timer-batch-v1/build.json) · [预定顺序](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-timer-batch-ac-v1/order.json) · [原始结果](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-timer-batch-ac-v1/result.json) · [解析器](../../tests/sync/timer_bench_validation.py) · [独立复算](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/timer-batch-ac-readback-v1.json)

用 a、b 表示 SetWaitableTimer 调用前后，用 c、d 表示等待调用前后。按 10 MHz QPC 记录每次四个读数。表中设定为 b−a 的 p50，偏差为 d−a−1 ms，更换起点的 d−b−1 ms 及 d−c 在读回另列。各数值依次为 server／msync，时长及每次等待 CPU 均用 µs，吞吐为千次每秒。吞吐按最早工作线程开始到最晚结束计算，进程 CPU 的窗口更宽且包含门控。服务端以自身的单调时钟记时，来宾名义基准不表示内核的精确到期或唤醒时刻。

| 位宽 | 线程 | 顺序 | 设定 | 偏差 p50 | 偏差 p99 | 偏差 p99.9 | 吞吐 | 工作进程 CPU | 服务 CPU |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| PE32 | 2 | 正 | 23.0／25.0 | 167.7／191.7 | 1420.5／913.9 | 3798.9／3903.6 | 1.7／1.6 | 33.2／44.0 | 24.1／35.7 |
| PE64 | 2 | 正 | 24.4／24.8 | 171.7／193.4 | 1076.8／4044.7 | 4515.9／84907.0 | 1.7／1.3 | 32.7／41.5 | 26.5／37.3 |
| PE32 | 4 | 正 | 26.9／32.6 | 168.3／197.2 | 900.9／1226.0 | 3316.5／4122.8 | 3.3／3.2 | 26.6／36.3 | 15.9／26.3 |
| PE64 | 4 | 正 | 26.9／30.1 | 167.2／192.3 | 488.5／633.3 | 3911.8／2070.5 | 3.4／3.3 | 24.5／32.5 | 15.9／24.5 |
| PE32 | 8 | 正 | 40.0／51.3 | 176.6／218.3 | 822.2／1758.4 | 3206.9／4538.9 | 6.6／6.2 | 23.9／31.4 | 13.3／20.4 |
| PE64 | 8 | 正 | 35.1／49.2 | 172.3／212.0 | 1254.4／960.1 | 3871.5／3787.4 | 6.6／6.4 | 22.2／29.3 | 13.1／20.2 |
| PE64 | 8 | 反 | 34.3／51.3 | 170.6／217.5 | 1326.6／1450.9 | 4385.9／3277.4 | 6.6／6.3 | 21.9／29.6 | 13.0／20.6 |
| PE32 | 8 | 反 | 35.6／50.7 | 169.5／212.3 | 665.7／1524.2 | 7835.3／4770.8 | 6.7／6.3 | 23.2／31.1 | 12.6／20.3 |
| PE64 | 4 | 反 | 26.6／29.0 | 167.6／190.4 | 1442.4／521.4 | 7163.9／1868.8 | 3.3／3.3 | 24.8／31.9 | 16.3／23.8 |
| PE32 | 4 | 反 | 28.0／30.9 | 171.4／193.5 | 596.6／739.0 | 4614.5／3303.5 | 3.3／3.3 | 27.1／34.4 | 16.6／24.4 |
| PE64 | 2 | 反 | 21.1／23.1 | 163.1／187.0 | 545.2／613.9 | 5224.9／3404.0 | 1.7／1.7 | 29.3／40.2 | 22.1／34.7 |
| PE32 | 2 | 反 | 22.0／24.1 | 285.6／190.1 | 820.1／1055.9 | 5129.0／3038.3 | 1.5／1.6 | 31.8／42.6 | 22.5／34.8 |

msync 的偏差 p50 在 12 对中 11 对升高，p99 九对升高，p99.9 四对升高。吞吐十对降低，工作进程和服务进程的每次 CPU 均 12 对升高，幅度分别为 27.03%–37.26% 和 40.74%–65.48%。工作线程的 224 个相邻批外 CPU 差值全为 0。服务端按线程累计的 CPU 与进程读数相差不超过 1.125 µs。线程序号本身不能证明泵的身份。此次不含能耗。

没有 d 早于 a+1 ms 的样本。若换成 b+1 ms，server 和 msync 各有 1,217 和 968 次比此基准早，不能据此认定提前触发。共 509 次在 c 时已达到 a+1 ms。第 3 项 PE64 双线程 msync 的最大名义偏差 174.8975 ms，设定 82.8660 ms、两次调用之间 0.0016 ms、等待 93.0299 ms，合计再减 1 ms。整机 swapout 增量仅第 1、3 项，分别 11,500、15,696。第 24 项 PE32 双线程 server 的中位偏差 285.6 µs 是全组最高，反序对照如实保留。不能由个别尾部、批外换页或次序波动解释整组因果。

### 同步计时器重新设定后的旧信号

2026-12-13。按照 [Microsoft 的可等待计时器说明](https://learn.microsoft.com/en-us/windows/win32/sync/waitable-timer-objects)，新设定将计时器置为未触发。自动复位的同步计时器在一次成功等待后清除可等待状态，手动复位的通知计时器保持置位。[取消调用](https://learn.microsoft.com/en-us/windows/win32/api/synchapi/nf-synchapi-cancelwaitabletimer)在这组未指定 APC 的测试中停止将来触发并保留现有置位状态。这组预期来自公开文档。本轮未使用 Windows 实机。

[来宾状态探针](../../tests/sync/sync-timer-state.c) 每次用新计时器和一个不触发的普通事件，进行六种状态转换。每种复位类型各 12 轮，逐轮轮换顺序。先用 `NtQueryTimer` 确认到期，必要时先消费一次，再重新设为 60 秒。观察窗覆盖重新设定、第一次状态查询、两次零等待、取消及最后一次等待，所有重设条目中的剩余时间均大于整个观察窗。同步计时器的旧信号能否再次被取走，按 WaitAny 的实际索引判断。查询字段和等待结果分别列账。 [四次原参考](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-timer-state-1-4-v1/result.json) · [独立读取](../../tests/sync/timer_state_validation.py) · [协议反例](../../tests/sync/test_timer_state_validation.py)

原服务端 `7b0cb109…` 搭配 `95675140…`，PE32／PE64 和 server／msync 各一次，未消费的自动计时器在重新设定后 96／96 次立即取到旧信号，第二次均超时。在已消费后重设的 48 条中，实际等待全部超时，状态查询仍为 1。代码里 `server/timer.c` 的 set_timer 对手动类型重置内部对象。自动类型原来没有这个步骤，且 `timer->signaled` 记录曾经触发，自动消费改变的是内部同步对象。由此可以区分重新设定遗漏重置、消费后查询与实际等待不一致这两件事。

[候选补丁](../../engine/patches/candidates/msync/server-timer-rearm.patch) 的 SHA-256 为 `d3c12b6cd51768d5153404ccf2f02de06d81bd6a2e0f742e6d8b591acca223b8`。保持手动类型对周期参数的原处理。在重设时，手动类型或记录有旧信号的计时器复位标志并重置内部对象。未改变独立取消、回调排队及等待者消费。收益是防止旧信号误唤醒。已消费但标志仍为 1 的自动计时器也可能多进一次重置路径，需检验负载成本。回退路径为原服务端。暂未把候选纳入产品配方。

原始 `timer.c` 重编的非调试段一致。复用 46 个链接输入中的 45 个，签名重链参考 `a5618ce0…` 的 `__TEXT,__text` 和原件相同，整文件不同。候选为 `3e2af537…`。绑定原生模块和这两份服务端的私有签名宿主仅作用于固定实验区。 [构建与模型初版](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/timer-rearm-v1/built/result.json) · [宿主](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/timer-rearm-app-v1/server-binding.json) · [定向停止工具](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/timer-rearm-stop-v1/result.json)

初版模型误用 7 代替 APC_USER，测试替身也用同一常数。保留初版，改用实际协议枚举并独立断言 APC_USER 为 1。补入旧周期节点仍存在而信号已被消费的组合。原件和候选、arm64 和 x86_64、断言开关共 8 组，每组 288 项。原件每组 64 项仍带旧信号，候选为零。原宿主构建绑定初版，修订是独立复核。模型只覆盖设置与取消路径的分支及引用操作，未真实递交 APC 或运行周期回调。 [修订代码](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/timer-rearm-v1/model-v2.c) · [修订回执](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/timer-rearm-v1/verified-model-v2/result.json)

两宽、两模式、两份签名服务端共 8 次。第 4 项创建工作目录及提交 CLI 之前因空间不足退出，差 1,142,784 字节。已从原件恢复后只补 4–8 项。[首三次](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/timer-rearm-functions-1-8-v1/result.json) · [余五次](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/timer-rearm-functions-4-8-v1/result.json)

| 转换 | 重链参考 | 候选 |
|---|---|---|
| 新建，直接设 60 秒 | 两类均未立即触发 | 同左 |
| 一次到期，普通等待 | 自动成功一次，手动保持 | 同左 |
| 到期后取消，再等待 | 保留已有信号 | 同左 |
| 一次到期未消费，重新设定 | 自动 48／48 次取到旧信号，手动为零 | 两类均为零 |
| 到期先消费，再重新设定 | 两类等待均超时，自动查询仍为 1 | 两类均超时，查询为 0 |
| 请求周期并等到首次到期，未消费便重新设定 | 自动 48／48 次取到旧信号，手动为零 | 两类均为零 |

最小重设余量为 599,992,897 个 100 ns 单位。最后一行只核首次到期后重设。Wine 把手动类型的周期设为零，不能据此推断周期续发行为。候选中未重新设定的自动计时器，第一次成功等待后仍有 96 组查询为 1、第二次等待超时，取消后同样存在。状态查询未解决，不得将重设修复外推至全部计时器 API。

#### 重设测试的空间与验证边界

封存私有应用和停止工具后，清理本次构建使用的 100 个临时 PCM，共 200 条操作和 40 个保留件，实测净增 98,377,728 字节。没有删除编译输入或签名应用。 [清单](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/closed-cache-plan-v12.json) · [收尾](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/closed-cache-reclaim-v12/result.json)

性能队列的第 22 项完成后，第 23 项在创建工作目录和发出 CLI 之前被拒绝，实际空间距单项 20 GiB 加 128 MiB 门槛差 4,894,720 字节。已确认原模块及两个服务端路径、两瓶配置、空锁和 XPC 恢复。沿用同一旧实验区的三只测试前缀，在 512 KiB 至不足 1 MiB 的另 657 个逐字节相同 DLL 上做写时复制，和前一范围无交集。每瓶覆盖 110 个 PE64 和 109 个 PE32，2,628 条操作逐项核实，无多余临时文件，38 个保留件均匹配。用原始路径保留每个独立文件及内容、权限、扩展属性、创建和修改时间，文件编号及状态变更时间改变。卷读数净增 480,755,712 字节。 [范围](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/single-auto-module-scope-v4.json) · [回执](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/single-auto-module-sharing-v4/result.json)

[实测队列](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/timer-rearm-performance-1-48-v1/order.json) 仅从第 23 项接续。第 21／22 项和第 23／24 项分属两个完整配对，时间中断没有穿过相邻配对。按整个队列的时间顺序描述正反序，不把跨段运行当作连续环境。

#### 重新设定候选的性能回归

2026-12-13 签名重链参考 `a5618ce0…` 和候选 `3e2af537…` 在双位宽、两种模式、2／4／8 工作线程下配对。复用相同的 1 ms 单次计时器与事件混合等待 PE。48 项按 22 + 26 完成，第二半程相对第一半程完全倒序。共 224 个工作线程、458,752 次计时等待。每项都核对所选服务端、工作与服务进程、线程 ID、时钟、实际瓶模式和最终退出。首段的空间拒绝按原状态留存。 [第一段](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/timer-rearm-performance-1-48-v1/result.json) · [第二段](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/timer-rearm-performance-23-48-v1/result.json) · [状态及性能复算](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/timer-rearm-readback-v2.json) · [复算代码](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/audit_timer_rearm_v2.py)

项目序号为参考／候选。各分位是合并自动与手动类型后的名义偏差，表中列出候选减参考，单位 µs。吞吐和进程 CPU 为相对参考的百分比变化，工作进程包含所有工作线程。两种复位类型各自的分布及调用两端的基准均独立保留。

| 位宽 | 线程 | 模式 | 序号 | p50 差 | p99 差 | p99.9 差 | 吞吐 | 工作进程 CPU | 服务 CPU |
|---|---:|---|---|---:|---:|---:|---:|---:|---:|
| PE32 | 2 | server | 1／2 | -3.4 | -385.2 | -1877.1 | +2.18% | -3.76% | -6.65% |
| PE32 | 2 | msync | 4／3 | +2.4 | -207.2 | -1431.3 | +0.34% | +1.15% | +2.00% |
| PE64 | 2 | msync | 5／6 | +0.7 | +347.8 | +3099.6 | -0.69% | +3.12% | +5.65% |
| PE64 | 2 | server | 8／7 | +1.1 | +47.3 | +230.1 | -0.10% | +0.77% | +1.61% |
| PE32 | 4 | msync | 9／10 | -86.9 | +1349.2 | +36409.0 | -4.57% | +1.49% | +0.90% |
| PE32 | 4 | server | 12／11 | -0.1 | +1101.4 | +3061.3 | -5.08% | +5.54% | +7.74% |
| PE64 | 4 | server | 13／14 | +0.8 | -309.0 | -98.0 | +0.79% | +0.23% | +1.51% |
| PE64 | 4 | msync | 16／15 | -1.4 | +303.3 | +1412.1 | -0.43% | -0.72% | +1.32% |
| PE32 | 8 | server | 17／18 | -4.3 | -817.3 | -933.3 | +2.46% | -2.36% | -3.58% |
| PE32 | 8 | msync | 20／19 | +0.5 | +832.8 | +1892.6 | -2.89% | +1.91% | +4.37% |
| PE64 | 8 | msync | 21／22 | -6.3 | -531.1 | -3751.2 | +2.98% | -2.31% | -0.32% |
| PE64 | 8 | server | 24／23 | +0.8 | -182.0 | -991.0 | +0.44% | -0.31% | -0.55% |
| PE64 | 8 | server | 25／26 | -6.2 | -73.2 | +1197.9 | +0.49% | -1.63% | -4.16% |
| PE64 | 8 | msync | 28／27 | -2.4 | -2.1 | -296.5 | +0.04% | +0.64% | +3.05% |
| PE32 | 8 | msync | 29／30 | +6.0 | +317.9 | -364.0 | -1.31% | +1.88% | +4.61% |
| PE32 | 8 | server | 32／31 | +5.1 | +542.2 | +2932.3 | -2.47% | +2.47% | +3.78% |
| PE64 | 4 | msync | 33／34 | +0.6 | -6.6 | +1390.0 | -0.11% | +0.94% | +2.27% |
| PE64 | 4 | server | 36／35 | -3.8 | -696.7 | -4870.6 | +3.17% | -1.86% | -4.62% |
| PE32 | 4 | server | 37／38 | +7.4 | -14.3 | -3600.3 | +0.01% | +3.63% | +4.66% |
| PE32 | 4 | msync | 40／39 | -12.3 | -334.2 | -1743.8 | +2.75% | -7.28% | -8.78% |
| PE64 | 2 | server | 41／42 | -2.4 | -209.0 | -1803.6 | +0.97% | -3.12% | -5.85% |
| PE64 | 2 | msync | 44／43 | +0.8 | +9.8 | +863.9 | -0.64% | -3.41% | -2.20% |
| PE32 | 2 | msync | 45／46 | -3.2 | -240.2 | -51.8 | +0.82% | -3.66% | -1.62% |
| PE32 | 2 | server | 48／47 | -1.9 | -178.3 | +1379.6 | +0.68% | -2.64% | -3.21% |

24 对 p50 下降 13、上升 11，p99 下降 15、上升 9，p99.9 下降 13、上升 11。吞吐上升 14、下降 10，配对变化中位数 +0.19%。每次工作进程 CPU 各有 12 对增减，服务端 CPU 13 对上升。server 模式的配对吞吐变化中位数 +0.59%，msync 为 −0.27%。初始设定前读数加 1 ms 的名义基准下没有更早的等待返回。448 个批外短区间内工作线程 CPU 增量均为 0，服务端各线程之和与进程读数差额绝对值最多 2.250 µs。

PE32 八线程 msync 的两对分别为 20／19、29／30。候选 p99 增加 832.8／317.9 µs，吞吐降低 2.89%／1.31%，工作进程和服务端每次 CPU 都增加。两类交替测量，手动类型的 p99 同样增加 832.4／340.4 µs，不能把退步单独归因于自动类型重置。PE64 双线程 msync 两序的合并分位数也均升高，但 44／43 的自动单组 p99 降低 3.5 µs。每格每序仅一对，不把同向变动认作稳定效应。

第 9／10 项对应 PE32、四线程、msync。参考和候选的 p99.9 名义偏差分别为 4.5415／40.9505 ms，第 10 项有 12,972 次整机 swapout 增量。反向配对第 40／39 项的 p99.9 差为 −1.7438 ms。两段合计 2,528 次 pageout、27,692 次 swapout，全部保留，不能从批外压力读数作单一因果判断。**确认重设后的旧信号问题已在候选中修复，仍无稳定性能收益结论。** 保留为非默认正确性候选。未完成的消费后状态查询、正式 N 和 U、S 的其他对象和能耗不能由这 24 对成绩替代。

校验器现要求无重设且到期后的两类 Wine 记录剩余时间为 0，并拒绝负值或未来时间。12 份状态日志全部按现行校验器重读。原件、签名参考、候选的 576 条状态观察中，等待错误数分别为 96、96、0。查询结果与随后的等待不一致次数分别为 528、528、192。一条观察包含三次查询和对应等待。两瓶原配置、原生槽 inode 17557754、服务端两个链接 inode 17557729、六处 PE、空锁与 XPC 均已复核。T3 独占通知和释放消息均已写入并读回，会话无活动或排队，额度不足仍无法回复。

### 计时器消费后的非消费式查询

2026-12-13。将 [当前状态补丁](../../engine/patches/candidates/msync/server-timer-current-state.patch) 叠在 [重新设定补丁](../../engine/patches/candidates/msync/server-timer-rearm.patch) 之后。新补丁 SHA-256 为 `19666d453c0fb56133e989e6832b12463c1e4bef6741672516e6f3673c6abdad`。上版在等待已经消费自动信号后，查询仍读取计时器上的旧标志。现在只改 macOS 服务端的 get_timer_info。查询保持原访问检查和计时器引用。普通服务端直接读取内部事件的 signaled 值，msync 在取得映射后进入协调区，读取实际槽的当前低位，再退出。查询不调用等待或提交新的消费。取得协调锁的过程仍可能帮助先前的事务完成恢复或通知。此改动没有改变设置和取消的旧状态返回值，不能推断那两处也已同步。

对照原件直接复用上次签名的 `3e2af537…`，候选 `294016cb…`。固定原生模块 `95675140…`、两瓶、原 PE。四文件补丁正反重放，46 个链接成员中重编 timer、inproc_sync、msync 三个，其余复用。三个重编基线的非调试段及重定位符合参考。候选依赖账本确认三个源文件均读取候选 msync.h，msync 继续使用 late-park 协调头。私有签名宿主和定向停止工具绑定本次路径。 [构建](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/timer-current-v1/built/result.json) · [私有宿主](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/timer-current-app-v1/server-binding.json) · [停止工具](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/timer-current-stop-v1/result.json)

初版提取模型以简化类型值和高位测试读取。另以真实枚举值 5／6 和高位 0xdeadbeef 重测，加入类型保持检查。两种架构，断言开关各一次，每次 768 读，其中 512 次进出模拟门。调用边界前后改变测试槽，验证门内读取、原值保留、映射和退出次数。模型不证明真实崩溃恢复。 [修正模型](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/timer-current-v1/model-v2/result.json)

[原状态程序的四轮新候选](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/timer-current-functions-1-4-v1/result.json) 在双模式和两种位宽下完成 576 个状态转换、1,728 次查询与随后等待的配对。沿用已封存的同一上版二进制与相同来宾程序的四轮对照。查询差异由 192 次降至 0，重设后误唤醒仍为 0／96。288 次重设的最小剩余时间减去检查窗后仍有 599,995,606 个 100 ns 单位。

[跨线程测试](../../tests/sync/sync-timer-query.c) 对照两份签名服务端，在查询线程持有仅查询句柄、等待线程持有仅同步句柄的条件下，每种复位类型做 64 轮。查询权限不足的句柄被拒绝 16 次。合计 1,024 轮完成，两种类型的预先查询均未消费信号。等待线程确认消费后，候选自动类型的查询为真 0／256，参考为 256／256，随后调用取消时保持同一差异。手动类型两版合计 512 轮均仍置位。放行到确认间的那次查询只按可见状态报告，不能证明调用必然重叠。在这段窗口内候选自动类型有 56／256 次读到置位。 [跨线程实测](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/timer-current-concurrency-1-8-v1/result.json)

#### 全部查询读取同步对象的成本

[查询负载](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/timer-current-v1/perf/query-bench.c) 每个工作线程持有四个私有计时器，分别为自动和手动复位，且各有未设定和已到期一只。每个工作线程预热 64 次，依次放行 2、4、8 个工作线程。每个阶段每个参与线程发起 1,024 次查询，记录调用前后的 QPC 差。收尾时检查未触发对象仍不可取得、已触发对象仍能取得，以及自动类型只允许成功一次。各阶段统计的业务跨度按工作线程最早进入至最晚结束。前序线程会在后续阶段继续参与，不把三段当作独立冷启动的扩展性测试。此负载没有与查询并发的状态变化。

两组各有 16 次冷启动，每个位宽与模式组合各四次，覆盖两种先后顺序。每组 229,376 次测量查询，两组合计 458,752 次。CPU 计数包围整个 2→4→8 线程序列，含门控，按每次启动的 14,336 个查询归一化。以下两表的序号按参考／候选列出，耗时为候选减参考，单位 µs，每个线程数列为 p50 差／p99 差。后三个吞吐列按同阶段计算，CPU 列为整批工作进程／服务进程各自每查询的相对变化。

第一组重设版 `3e2af537…` 对照全量查询版 `294016cb…`。 [原件](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/timer-current-performance-1-16-v1/result.json) · [独立复算](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/timer-current-readback-v1.json)

| 模式 | 位宽 | 序号 | 2 线程 | 4 线程 | 8 线程 | 吞吐 2 | 吞吐 4 | 吞吐 8 | CPU |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| server | PE32 | 1／2 | +0.1／+0.3 | +1.5／-0.2 | +0.1／-2.8 | +0.41% | -6.94% | +0.12% | +1.65%／+1.39% |
| server | PE32 | 4／3 | -3.6／-23.5 | -0.5／-1.8 | +2.1／+11.1 | +27.58% | +4.27% | -12.53% | -1.24%／+4.54% |
| msync | PE64 | 6／5 | +1.5／+6.4 | +0.0／+3.4 | +2.1／+5.6 | -9.22% | +1.53% | -10.43% | -3.69%／+11.34% |
| msync | PE64 | 7／8 | +0.3／+6.0 | -1.3／-5.0 | +2.5／-4.1 | -1.91% | +9.66% | -9.27% | -0.99%／+12.11% |
| msync | PE32 | 9／10 | +1.5／+4.5 | -0.8／+2.4 | +2.5／+4.0 | -7.63% | -0.46% | -8.09% | -3.94%／+9.88% |
| msync | PE32 | 12／11 | +1.6／+3.9 | -0.8／+14.0 | +2.0／+0.8 | -7.01% | -4.35% | -6.46% | -4.58%／+11.00% |
| server | PE64 | 14／13 | +0.4／-13.8 | +0.3／-3.6 | +2.0／+16.2 | -0.49% | +2.19% | -14.00% | +2.33%／+7.12% |
| server | PE64 | 15／16 | +2.7／+9.7 | +0.2／+4.4 | -1.6／-1.6 | -13.01% | -3.81% | +6.71% | -2.82%／-2.60% |

msync 八线程的四对 p50 分别增加 2.1、2.5、2.5、2.0 µs，吞吐下降 6.46%–10.43%。整批服务端每次 CPU 增加 9.88%–12.11%，工作进程反而减少 0.99%–4.58%。保留为正确性对照。上一批不调用查询的计时器等待数据不能替代这组测量。

### 仅在自动计时器可能已消费时读取实际值

[条件查询补丁](../../engine/patches/candidates/msync/server-timer-consumption-check.patch) 在上版查询补丁之后应用，摘要 `ceb1150f805976fea55f95975e5998d86d6b6cc7513b41c7f8275e9589bfb1fe`。候选 `4076b643…` 对手动计时器和旧标志为零的计时器，直接返回服务端值。只有已触发过的自动计时器再查同步对象。依赖前一项重设修复。创建及重新设定时两边均清零，到期由服务端设置，手动等待不会消费，自动等待只可能把已触发改成未触发。若以后引入绕开服务端的独立置位或清除路径，需要收回这个判断。

只重编 timer.o。保留上版三个文件的源和链接记录，重新核对两份 msync.h 均为 `cc8a2988…`，在执行前固定其摘要。arm64 和 x86_64分别启用和关闭断言，对原件和候选的提取函数各作 640 次检查。五种构造状态、两种访问结果、每种重复 64 次。成功取得对象的 320 次中，进入同步状态读取的次数从 320 降到 128，不能据此推算应用中的比例。 [构建](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/timer-consumed-v1/built/result.json) · [私有宿主](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/timer-consumed-app-v1/server-binding.json)

沿用相同来宾程序。候选四份状态记录的 576 次转换、1,728 对查询与等待均一致，重设后旧信号 0／96，最小重设观察余量 599,762,432 个 100 ns 单位。另四次并发测试共 512 轮。自动类型在工作线程消费确认前有 40／256 次查询为真，确认后和随后取消后均为 0／256，手动类型三个时点均为 256／256。八次仅同步权限句柄的查询均被拒绝。复用上版已封存的功能和并发结果，未重复启动相同参考用例。[状态](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/timer-consumed-functions-1-4-v1/result.json) · [并发](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/timer-consumed-concurrency-1-4-v1/result.json) · [校验器](../../tests/sync/timer_state_validation.py) · [反例](../../tests/sync/test_timer_state_validation.py)

第二组查询对照把 `294016cb…` 与 `4076b643…` 放在同一私有签名宿主中运行。复用第一组的两个来宾二进制和观测程序，仍为 16 项、229,376 次计时查询。此次比较两种正确性候选，不与第一组跨段拼接。 [队列](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/timer-consumed-performance-1-16-v1/order.json) · [实测](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/timer-consumed-performance-1-16-v1/result.json) · [独立复算](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/timer-consumed-readback-v1.json)

| 模式 | 位宽 | 序号 | 2 线程 | 4 线程 | 8 线程 | 吞吐 2 | 吞吐 4 | 吞吐 8 | CPU |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| server | PE32 | 1／2 | +1.0／-12.8 | +0.3／+5.2 | +0.8／-3.1 | -3.00% | -5.79% | -3.21% | +4.69%／+3.47% |
| server | PE32 | 4／3 | -0.7／+4.2 | +1.8／+1.6 | +1.7／+9.9 | +2.95% | -7.89% | -8.35% | +4.55%／+6.62% |
| msync | PE64 | 6／5 | -1.6／+0.4 | -1.2／-2.7 | -3.2／-7.9 | +8.31% | +8.13% | +14.39% | -1.35%／-13.26% |
| msync | PE64 | 7／8 | -2.8／-1.4 | +0.2／+3.7 | -1.5／+10.7 | +14.37% | -4.22% | +1.11% | -0.66%／-2.79% |
| msync | PE32 | 9／10 | -0.3／-0.2 | +0.2／-0.3 | -2.6／+0.1 | +1.87% | -0.97% | +10.41% | -1.16%／-7.84% |
| msync | PE32 | 12／11 | -0.2／+15.5 | +1.0／+5.4 | -3.4／-3.5 | -4.71% | -8.34% | +12.85% | -1.32%／-7.84% |
| server | PE64 | 14／13 | -2.4／+54.3 | +1.2／+24.2 | +0.1／+2.5 | -40.81% | -12.09% | -2.55% | -3.85%／-1.05% |
| server | PE64 | 15／16 | -1.5／-139.3 | -0.6／-3.4 | +2.4／+0.7 | +44.00% | +7.16% | -10.03% | +4.84%／+1.93% |

在 msync 八线程查询中，候选 p50 四对降低 1.5–3.4 µs，吞吐增加 1.11%–14.39%，配对变化中位数 +11.63%。整批服务进程每查询 CPU 降低 2.79%–13.26%。同四对的八线程 p99.9 三升一降，最高增加 31.0 µs。两种模式的四线程吞吐均三降一升。server 八线程的四对吞吐均降低 2.55%–10.03%，p50 均升高，server 双线程 PE64 两对吞吐方向相反，变化 −40.81%／+44.00%。两组各 256 个短空闲区间工作线程 CPU 增量均为 0，整机 pageout 增量分别为 122、172，swapout 增量均为零。不能将两个不同时间批次的变化连乘或推算游戏帧率。

**保留正确性候选，不切换默认服务端。** 条件查询只在部分负载受益，有尾延迟和另一模式的反向结果。下一步继续线程、进程句柄及混合等待验收，后续按独立工作负载判断是否值得进一步分流。历史用户 APC 分歧、N 和 U 失败、连续一小时、整包、图形媒体与应用验收均不能由本组替代。

仅回收第一组已完成构建中的 37 份宿主和 63 份停止工具编译模块缓存。200 条操作与 44 个保留件均复核，净增 98,361,344 字节。签名程序、链接成员、两瓶、原始证据仍保留。 [清单](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/closed-cache-plan-v13.json) · [回执](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/closed-cache-reclaim-v13/result.json) 两组原生槽 inode 17557754、两个服务端链接 inode 17557729、两瓶配置及空锁、六处 PE、私有进程和 XPC 均已复核。两轮协调和释放消息均写入，T3 额度不足未回复，无活动或排队。

### 线程及进程句柄与事件混合等待

2026-12-13，固定 `95675140…` 和原服务端 `7b0cb109…`，交流电、低电量模式关闭，在两只无账号隔离瓶中按位宽和对象配对并整序反转，共 16 次冷启动，48 个阶段。每次保持八个工作线程，依次激活前 2、4、8 个等待者。避免另外 32 次启动，代价是组内顺序固定，后段可复用先前的进程状态。各阶段不能视作独立冷启动，也不能据此单独判断线程数的影响。全部 16 次会话为 `WINEDEBUG=-all`，有独立请求、启动记录、会话、退出回执和两端时钟。实测归档中的 [来宾程序源](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/handle-batch-v1/recorded-source/sync-handle-bench.c) 为 `b9301fe3…`。[构建](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/handle-batch-v1/build.json) · [队列](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-handle-batch-ac-v1/order.json) · [实测](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-handle-batch-ac-v1/result.json) · [逐项复算](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/handle-batch-ac-readback-v1.json) · [历史源与分层复核](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/handle-history-v1.json)

线程目标预热 8 次，每阶段 512 次。进程目标预热 1 次，每阶段 16 次。子进程在暂停状态下加入本轮专用 Job 再恢复。等待集合的第一项是各自的自动事件，第二项为同一线程或进程。放行前检查两者均未就绪，放行后要求第二项返回，再确认事件没有被误消费，事件置位后优先返回第一项，下一次仍返回第二项。逐轮比对目标身份、共享内存代次、退出码和全部等待者返回，最后确认所有工作线程退出。计时共 12,288 次线程退出和 384 次进程退出，对应 57,344 和 1,792 次等待。每次线程测试的 1,536 个目标只有 455 或 458 个不同的线程号，不能按线程号去重或跨轮合并。

表中序号为 server／msync，差值为 msync 减 server，单位 µs。三列等待者分别列出从目标退出前读时至等待返回的 p50／p99／p99.9，最近秩，保留全部数据。吞吐为每阶段首次调用创建到最后一次关闭的等待返回数每秒，列 2／4／8 三组变化率。CPU 为整次三阶段每等待一次的工作线程合计／工作进程／服务进程变化，窗口比计时阶段略宽。工作进程包含等待线程，进程目标的子进程 CPU 没有计入。不能把同一批 CPU 分给单个阶段。

| 目标 | 位宽 | 序号 | 2 个等待者 | 4 个等待者 | 8 个等待者 | 吞吐变化 | CPU 变化 |
|---|---|---:|---:|---:|---:|---:|---:|
| 线程 | PE64 | 1／2 | -20.4／-337.4／-1752.8 | -1.9／-159.6／-574.4 | -10.8／-1341.6／-12717.4 | +102.04%／+92.80%／+185.78% | -49.53%／-39.75%／-57.34% |
| 进程 | PE64 | 4／3 | +65.0／+106.4／+106.4 | +93.0／+787.9／+787.9 | +75.6／+47.0／+57.1 | -2.36%／-16.41%／-8.99% | -19.05%／+14.99%／+12.66% |
| 进程 | PE32 | 5／6 | +48.3／-16.5／-16.5 | +124.3／+967.7／+967.7 | +77.4／+122.5／+127.9 | +0.66%／-19.59%／-3.45% | -17.04%／+7.04%／+11.08% |
| 线程 | PE32 | 8／7 | +1.6／-229.6／-2224.3 | +9.2／+15.2／-141.1 | +13.0／+344.5／+396.0 | +40.64%／+36.51%／+50.20% | -41.52%／-27.77%／-46.26% |
| 线程 | PE32 | 9／10 | +10.2／+42.7／+101.9 | +15.7／+129.9／+267.6 | -0.4／-425.2／-1445.3 | +17.61%／+25.11%／+100.99% | -40.70%／-27.15%／-48.39% |
| 进程 | PE32 | 12／11 | +55.2／-264.9／-264.9 | +37.7／+21.6／+21.6 | +96.4／+36.3／+69.0 | +0.82%／-2.19%／-10.01% | -20.17%／-2.21%／+6.79% |
| 进程 | PE64 | 13／14 | +3.4／+163.2／+163.2 | +51.5／+242.3／+242.3 | +32.9／+26.7／+29.2 | +16.87%／-3.89%／-1.31% | -22.36%／-7.40%／-0.77% |
| 线程 | PE64 | 16／15 | +8.5／+70.4／+710.5 | +13.2／+45.1／+82.3 | +15.2／+40.2／+139.9 | +22.28%／+34.25%／+51.98% | -44.00%／-29.28%／-46.26% |

线程组各阶段吞吐提高 17.61%–185.78%，但上述时延 p50 有八对升高、四对降低，p99.9 各六对。第一轮有 2,608 次整机 swapout 增量，其余轮为零。全批 pageout 共 579 次。这些计数与目标进程无一一对应关系。全部 128 个宿主等待线程的 256 个短空闲区间 CPU 增量皆为零，服务线程时间之和与服务进程时间的差绝对值小于 0.959 µs。上下文切换及线程、进程的原始计数在逐项复算中保留，计数不含独立能耗读数。

进程组的 p50 增加 3.4–124.3 µs，p99 与 p99.9 分别十升两降。每阶段只有 16 个退出目标，32／64／128 个等待样本，p99.9 等于该阶段最大值。等待同一目标的返回共享同一次退出，不能视为独立的进程样本。按 server／msync 分别累加各阶段第一次创建至最后一次关闭的时长，分母分别为 10,321.7784 ms 和 10,848.6784 ms。从调用创建到目标记录入口的时间占 97.88% 和 98.05%，其中创建接口占 45.31% 和 45.45%。原字段 `resumeToEntry` 从创建返回开始，含加入 Job、恢复和启动。新解析器将它改称 `createdToEntry`。退出前读时到末个返回只占约 0.93% 和 1.03%。末次返回后至 `joined` 包括事件优先级与重复等待、完成确认、退出码及代次核查。进程组 `close` 包含初始线程、Job 和进程句柄的关闭。各阶段之和逐目标与总时长相符，阶段间的空隙另计。

**计时边界**。目标的 `leaving` 在发布代次和真正退出之前，主线程 `release` 在调用放行事件之前。工作线程先发就绪信号再读等待起点。10,257 次起点大于或等于放行读数，2,618 次大于或等于目标离开读数，含分别 142 与 29 次相等。有 60 个目标的全部起点都不早于离开读数。即使较早读取起点，也不能证明已在内核阻塞。额外只看起点早于放行的记录，进程 p50 从十二对升高变为十一升一降。PE64 第 13／14 项双等待者从 +3.4 变为 −10.3 µs，样本仅 18／20。保留全量结果，不能据此归因给唤醒或单独的退出清理。

[回收计划](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/closed-cache-plan-v14.json) 与 [回执](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/closed-cache-reclaim-v14/result.json) 只涉及上次已完成的私有计时器构建，共清理 37 个可重建编译模块。核对 74 条操作和 40 个保留件，文件系统可用空间净增 30,806,016 字节。句柄队列已恢复原始模块和两个服务端链接，核对两瓶空锁、配置、六处 PE、私有宿主、Wine 和 XPC。交接消息已经写入，T3 无额度，未收到回复。后续压力队列另取独占。

### 以已完成的对照定位同步性能差距

逐一核对三批 [正式 N 六轮](#整合参考的独立两瓶-n)、[单对象交接 36 轮](#整合参考交流电两瓶的六格单对象交接)和 [U 组 90 轮](#整合参考的-u-正式成绩)的结果哈希和 132 份互异原始日志，保留各自的测量程序。逐格计算两种模式三个读数各自的中位数、原定三对，以及三个读数和另一模式三个读数任意组合的九个比值。后者只用于判断结果对取值的敏感性，有重复用到同一读数的情况，不能把它当成九次独立实验，不改变验收标准或选择最优配对。[复算](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/nu-sensitivity-v1.json)

| 两线程交接 | server 中位 µs | msync 中位 µs | 达 5 倍的 msync 最大读数 µs | 还需缩短 µs | 九个比值范围 |
|---|---:|---:|---:|---:|---:|
| v4 PE64 自动事件 | 14.6 | 2.9 | 2.9 | 0 | 5.034–5.250 |
| PE32 信号量 | 15.7 | 4.1 | 3.1 | 1.0 | 3.378–4.378 |
| PE64 信号量 | 16.5 | 3.5 | 3.3 | 0.2 | 2.833–5.469 |
| PE32 手动事件 | 16.1 | 3.9 | 3.2 | 0.7 | 3.455–4.541 |
| PE64 手动事件 | 16.8 | 3.1 | 3.3 | 0 | 3.895–5.733 |
| PE32 互斥锁 | 14.9 | 4.2 | 2.9 | 1.3 | 3.381–4.024 |
| PE64 互斥锁 | 14.4 | 3.8 | 2.8 | 1.0 | 3.238–4.429 |

上表固定相应 server 中位，按来宾 100 ns 的读数粒度向下取整到仍满足 5 倍的最大值。原 v4 自动事件的测量程序不同，私有临界区对照仍失败。PE32 三种交接与 PE64 互斥锁在既有读数内任意组合均不足 5 倍。两个位宽的互斥锁各需要至少 1.0 µs 的改进。先定位两侧共同的长区间，保留曾经不利的独立释放入口、延长轮询和调度提示实验，不在同一队列上反复取样。

U 的四、八线程共享临界区与八线程 InitOnce，九种组合中各零种落入 ±3%，但三对相邻差都有正有负。四线程共享临界区为 +5.96%、+7.63%、−8.62%，八线程为 −8.22%、+12.53%、−3.17%。不能由此断定某模式一定较慢。正式 U 仍为 8／15。后续优先用相同进程内的重复批和逐线程记录区分批内离散、起停不同步及跨启动开销。

### 原参考的八线程连续一小时

2026-12-13 10:46 至 11:46（新加坡）在固定的无账号 msync 瓶中，以 `95675140dc5aebcb3a1ecee4d7512ed2124b6e9614ec0fd7b622342500462784`、`7b0cb109f923ab38c8e41d814fc72c36db1ef2364445043ba9fac9f79cf6f565` 及原 PE 执行一次 `waitall-x86_64.exe --duration 3600 8`。原 45 秒预检和其他模块的任何运行均未计入。**当前组合的连续小时、许可守恒与泵节点回收通过**。这是独立的耐久性门槛，N、U、S 全套及应用验收仍未完成。[队列](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-duration-hour-v1/order.json) · [原始结果](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-duration-hour-v1/result.json) · [现场读数](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-duration-hour-v1/01-x86_64-mixed-msync/observations.json) · [独立读回](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/integrated-hour-readback-v1.json) · [退出提示表](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/integrated-hour-hints-v1.bin)

来宾持续 3,600.016 秒，353 条进度，八线程共 6,654,435,843 轮，78 项检查全部通过。CLI 包括启动及退出共 3,610.265 秒，宿主相邻时钟读数最大间隔 355.091 ms，墙钟与活动时间差未触及原 0.5 秒界限。开工、收尾和批内 79 次供电记录均为交流电、低电量模式关闭。由用户会话私有签名宿主启动，保留会话元数据、产物哈希、实际返回路径和冷退出凭据。

| 复核项目 | 实测 |
|---|---:|
| 信号量取得与成功归还 | 各 1,159,607,363 |
| 满额拒绝／归还尝试 | 758,280,930／1,917,888,293 |
| 信号量初始、末尾、抽查峰值 | 1、1、1 |
| WaitAll 成功 | 98,712,073 |
| WaitAny 零等待／1 ms | 703,257,253／703,288,043 |
| WaitAny 的 1 ms 超时 | 294 |
| 泵节点分配／回收 | 各 238,626,249 |
| 泵节点峰值／退出后在用／备用分配 | 36／0／0 |

4,692 次轮询中，前六次仅见旧协调文件，随后 4,686 次均能确认新文件及同一服务进程代次。首末有效读数跨度 3,605.033 秒，最大间隔 852.711 ms，39 份阶段记录与原始读数逐份相符。前 3,600 秒的 4,679 个有效读数按十分钟分六段，各段在用节点中位数均为 32，峰值均达到 36，FD 无缺失，各段中位数均为 289。第一段含启动，范围 23–295。后五段 FD 均为 289，物理内存占用字段均为 19,178,840 字节。余下七个读数保留。最后活体读数在用 32，退出后两次读取一致，在用归零，池中可用 524,288 个。另有提示桶 167、359、430 各为一，提示桶数和泵节点数分开记录。没有清零或改写统计文件。

**证据限制**。[来宾记录](../../tests/sync/waitall.c)的句柄数 0 → 0 不构成无泄漏证明。当前 [KernelBase](/Users/cervantes/Cider/out/engine-r-v1/msync-source/dlls/kernelbase/process.c) 调用 [NTDLL 的 ProcessHandleCount](/Users/cervantes/Cider/out/engine-r-v1/msync-source/dlls/ntdll/unix/process.c)，该实现将输出写零。对实际镜像也核到了对应占位提示字符串。另一路系统进程信息来自 [服务端的句柄表容量](/Users/cervantes/Cider/out/engine-r-v1/msync-source/server/handle.c)，也不能当作在用数。本轮只确认上述同步负载的泵资源、许可和抽样范围内的服务进程状态。

### 独立确认服务端泵线程

小时运行中有 234 份服务进程和线程计数，首末跨度约 3,585.756 秒，短于来宾时长。三条服务线程首末 CPU 增量分别为 0.960907、0、808.357560 秒。客户端结束后无法再读取同代进程的身份和计数，[角色记录](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-duration-hour-v1/01-x86_64-mixed-msync/role.json) 保留失败。未按内核编号、排序或占用推断角色。进程的原始 user 和 system 以本机 125／3 时间基换算，线程接口按 ns 记录。进程与线程的读数窗口有先后，不能把两种读数直接相加。

新开一次 35 秒八线程混合压力诊断，在负载中途对同一私有 wineserver 取 1 秒栈样本。用进程出生时间、内核启动计数、私有清单、已固定的服务端文件及 UUID、线程集合和函数地址逐项交叉确认。92 个采样点中有 91 个显示该线程处于 `mach_message_pump`，其余一个无法解析。采样控制器只保存原件并留待审计，角色由独立复核确认。不能跨进程映射回小时运行。[原始结果](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-pump-role-v1/result.json) · [栈记录](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-pump-role-v1/01-x86_64-mixed-msync/role.sample) · [计数与身份](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-pump-role-v1/01-x86_64-mixed-msync/role.json) · [复算](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/integrated-pump-role-readback-v1.json)

该次服务端计数跨度约 40.075 秒，包含启动、采样和退出前的处理，超过来宾工作时长。泵线程用户态 1.735664 秒、系统态 5.587040 秒，合计 7.322704 秒，占单核时间约 18.27%，占服务进程 7.587599 秒 CPU 的 96.51%。服务进程切换 1,770,135 次，全部线程时间之和与服务进程相差 1 µs。未将栈样本比例直接当成 CPU 比例。采样有扰动，这个结果只用于角色归属，不代替独立负载的能耗或性能对照。该轮另有 78 项检查通过，泵节点分配和回收各 2,166,241 个，峰值 36，退出在用 0。

两次运行各自核对原始槽 inode 17557754、服务端两入口 inode 17557729、六个 PE、两瓶配置和空锁、私有宿主、进程与 XPC 退出。T3 资源协调与释放消息均可读回，额度不足无回复，未见活跃或排队请求。

### 等待入口仅在需要时读取系统时间

原参考 `msync_wait_objs` 在超时分类前调用 `NtQuerySystemTime`，反汇编可见 `0x24472` 的调用早于空指针检查。只有负的相对时限需要用该值换算截止时间。无限、空指针和正的绝对时限不需要该换算，零超时在未取得时直接返回。小时原件中有 2,034,122,656 次零超时 WaitAll 和 703,257,253 次零超时 WaitAny。它们是来宾调用数，未实测每次进程内部调用路径。原单对象交接热循环用 2 秒相对等待，不能预期该处省去入口时钟。

[独立补丁](../../engine/patches/candidates/msync/wait-relative-clock.patch) 保留原相对期限算式、协调、提交、提示、超时重查和重试路径。候选 `40c2dcd866b81246b0b3f1e6d39e1b582b63f929dbeeb3a9791bf42101f99875` 仅重编 `client-msync.o`，原始链接其余输入和 300 个导出符号核对一致。目标代码先按符号位分流，再在负值分支调用。只要需要，后续重查仍然读时钟。[构建及测试](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/wait-clock-v2/built/result.json) · [反汇编](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/wait-clock-v2/built/wait.asm)

第一版提取测试因未用的内部变量触发编译错误，改为外部声明，保持编译告警要求。第二版提取完整等待函数、真实对象类型、单对象提示条件和剩余时间函数，其余控制、等待和提交用模型替身。arm64 与 x86_64 上分别开启和关闭断言，各 13,104 个构造场景一致。每组入口时钟调用由 7,956 降为 2,448，重查时钟均为 5,508 次。覆盖零、无时限、期限前后、负相对、重复句柄、APC 和原路重试，未覆盖有符号减法溢出、真实并发、系统时间调整和内核等待。**仅通过模型与构建**，不能换算真实收益，未纳入默认配方。

句柄负载的子进程加入 Job 失败时，旧测试未检查终止和等待结果。新[夹具](../../tests/sync/sync-handle-bench.c)逐项核对终止、等待、退出和关闭。双位宽重新编译通过，提取函数在 arm64 与 x86_64 的 [九个模拟场景](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/handle-failure-v1/check.c) 均命中预期失败分支，测试程序捕获后正常退出。原先 16 项没有触发该分支，实测源及原解析器另存，新[解析器](../../tests/sync/handle_bench_validation.py)读回同批原件，入口字段改名后全部结果一致。

### 互斥锁交接与接收端就绪通知

2026-12-13 先复用[原有放锁与重查的日志](#同一次互斥锁交接的通知和重查)，重新匹配 8,192 对标记。[放锁后区间](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-after-unlock-v1.json) 采用原 QPC 的 100 ns 粒度。发送端 G 位于最后的放锁 CAS 之后。接收端 R 在已固定缓存引用并判定类型和权限之后、进入快速尝试函数之前，普通路径有对应的记录入口。R 不能当成来宾调用 WaitForSingleObject 的时刻。每一次开启记录的 1,024 个位置分别排序，第 461 到 564 项之间含边界相等的读数为中位带，第 1,014 项起含相等读数为尾部。取交接起点上沿到终点下沿的保守区间，重叠长度至少为交接时长上界的一半才记为过半。

旧诊断参考的 PE32 和 PE64 中位带，G 到 R 的区间过半分别为 120／222 和 103／216，均来自缓存就绪取得。为区分就绪通知尚未返回和其后再次进入 Wine 的时间，复用同一签名宿主和同一对诊断镜像 `b5a4d886…`、`aa88ffef…`。只在接收端每 32 轮中的一个选中位置紧邻 `SetEvent(ready)` 增加两次 QPC，实际取得目标且读完接收时间后才保存。本次没有更改同步引擎。每宽各六次，含两次关闭原生记录的对照。共 49,152 个来宾计时，8,192 对原生记录按轮次、随机标识、句柄、槽、收发线程与时钟全数匹配。全部发送和取得的事务编号相同。[新夹具](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-ready-join-v1/handoff-stages.c) · [预定队列](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/mutex-ready-join-run-v1/order.json) · [实测](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/mutex-ready-join-run-v1/result.json) · [复算](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-ready-join-v1/readback.json)

下表均为中位带。通知重叠是就绪调用前后的两个读数之间与交接窗口重叠过半的项数。G 后通知再限于 G 之后。通知后至 R 同时限于 G 之后。各列可重叠，不能相加。

| 诊断版本 | 位宽 | 样本 | 通知重叠 | G 至 R | G 后通知 | 通知后至 R | G 后原始等待 |
|---|---|---:|---:|---:|---:|---:|---:|
| 参考 | PE32 | 226 | 158 | 138 | 29 | 1 | 0 |
| 参考 | PE64 | 211 | 161 | 144 | 31 | 0 | 0 |
| 分槽时钟 | PE32 | 223 | 152 | 131 | 13 | 0 | 0 |
| 分槽时钟 | PE64 | 227 | 155 | 120 | 17 | 2 | 0 |

参考中位带中就绪通知覆盖半程的共 319／437，G 到 R 过半的共 282／437，后者均从缓存取得。G 后的单独通知区段过半仅 60 项，通知返回后到 R 的部分仅 1 项。参考尾部 45 项中 31 项调用过原始等待，G 后原始等待覆盖半程 8 项，通知本身覆盖半程 7 项。分槽版尾部的 44 项中有 19 项调用过原始等待，G 后原始等待过半 11 项。中位带与尾部需要分开定位。原生打点开启的八次，选中位置与同轮其余位置的 p50 差为 −0.1 至 +1.1 µs。固定轮次、记录本身和停调均可能影响读数。阈值计数不能给出可省的 CPU 成本，也不能用这批结果代替正式 N。

下一步在互斥锁本身的接收端，将就绪事件的提交、通知、调度调用和退出清理分开。保留现有让出条件和协调顺序。不能将信号量交接的分段数据直接套用到互斥锁，也不重复已回退的延长轮询。对两位宽、关闭打点及尾部复验后再选择单一改动。

[原程序恢复](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/mutex-ready-join-run-v1/guest-restoration.json) 核对两个测试来宾 inode 19222900、19223993。10 次角色切换、最后收尾以及沿用原宿主冒烟共 12 份退出凭据。原生槽、两处服务端链接、六处 PE、配置、两瓶空锁、私有进程与 XPC 均已核对。T3 独占与释放记录可读回，额度不足无回复。

清理回执记录的操作前可用空间为 21,623,545,856 字节，比原 20 GiB 保留线高约 141.82 MiB。核实已经结束并恢复的信号量双瓶队列、私有签名宿主与独占锁，仅清除其专用停止工具编译时的 63 个可重建 PCM。按文件逐一复查 126 条操作和 34 个保留件，净回收 66,646,016 字节。未删除程序、源码、链接对象、原始日志、瓶、快照或历史备份。后续实验开始前须再查当时的空间与预计峰值。[清单](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/closed-cache-plan-v15.json) · [回执](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/closed-cache-reclaim-v15/result.json)

### 互斥锁接收端就绪通知内部计时

2026-12-13，在[旧版单宽互斥锁记录](85-m1-acceptance-matrix-20261024.md#整合候选收端就绪调用的原生分段)及[信号量分段](#信号量交接中收端就绪事件的原生分段)基础上，用固定双宽来宾测互斥锁交接。原件是 `95675140…`，私有诊断模块 `a9308438c2d4bbcef5199605e53c8e9b536104db64fc2597a95aa61760a8450b` 保持同步逻辑及调度条件。计时代码与先前信号量的分段相同，选择器限于目标来宾的 mutex 和 on 参数。重用验证过的编译、链接输入和签名宿主构建方式。另核两个关闭记录的原模块控制、两次诊断模块关、两次诊断模块开，每宽各六项。PE32 中间四项为关、开、开、关，PE64 对调为开、关、关、开。抽样轮用带旧状态的 NtSetEvent，其他轮走原 Win32 入口。不能以这组诊断替代正式交接倍数。[构建](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-ready-split-v1/result.json) · [原顺序](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/mutex-ready-split-run-v1/order.json)

第一段第 4 次在提交前因剩余空间达不到 20 GiB 加 128 MiB 而停止。原始结果保留未通过。前三项的真实会话、返回路径和定向收尾均通过读回。第 4 项只有意图记录，没有标准输出、错误文件或相同随机标识的会话。核原始槽、私有进程和 XPC 恢复后，从第 4 项续余下九项，完整保留原顺序，使用新的运行标识。第 3、4 项是相同诊断条件的两次独立启动，分段单列。第 4 项没有重放旧请求。两段均核对了私有退出、两瓶配置及空锁、原服务端双链接、六处 PE 与原生槽 inode 17557754。两段不重复计算一次共用冒烟，共九份定向退出。T3 协调和释放记录均在，额度不足无回复。[首段](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/mutex-ready-split-run-v1/result.json) · [首段核读](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-ready-split-v1/readback-first3.json) · [续段](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/mutex-ready-split-rest-v2/result.json) · [续段核读](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-ready-split-v1/readback-rest9.json)

两段共 49,152 次来宾计时。闭合每次 1,024 轮预热后的 32,768 轮交接，每 8 轮抽一项。四次开启记录各 4,096 项均通过接收端线程、槽、时钟、序号与成功状态核验，均走缓存就绪事件入口。用 QPC 排序的第 1,844 到 2,253 项及边界相等项构成中位带。尾部从第 4,056 项起含相等项。按同一轮 TSC 的发送起点到等待返回区间判断重叠。下表每格为该区间内占比至少一半的样本数。末列是发端释放和收端就绪通知均返回后到等待返回的部分。就绪通知包含调度调用，各列不能求和。

| 位宽与序号 | 中位带样本 | 通知 | 调度调用 | 均返回后 | 尾部样本 | 通知 | 调度调用 | 均返回后 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| PE32 第 3 项，首段 | 431 | 222 | 187 | 48 | 41 | 9 | 6 | 23 |
| PE32 第 4 项，续段 | 440 | 322 | 173 | 19 | 41 | 6 | 5 | 24 |
| PE64 第 2 项，续段 | 433 | 302 | 250 | 28 | 42 | 8 | 5 | 23 |
| PE64 第 5 项，续段 | 459 | 281 | 268 | 61 | 41 | 4 | 3 | 17 |

开启诊断的中位带 1,763 项中，调度调用覆盖至少一半的有 878 项，其中 8 项恰好一半，帧清理达到一半的有 2 项。尾部 165 项中，调度调用覆盖至少一半的有 19 项，双方都返回后的区段达到一半的有 87 项。全部 16,384 个原生样本中，提交和原始唤醒与同轮交接可见区间的重叠均为零，不能由此排除其对早期调度的影响。调用过原始唤醒 5,339 次，返回 0 共 4,476 次，返回 −1 共 863 次。不能将调用数解释为唤醒数。按与封存数据相同的最近秩取调度调用时长 p50。中位带分别为 3,334、4,042、4,250、4,167 ns，尾部分别为 750、708、833、583 ns。这些时间包含可能的停调。原模块控制、诊断关与诊断开中，双方调用均返回后仍占至少一半交接时间的尾部样本分别为 89／164、93／167、87／165。保留调度逻辑，下一步用逐线程及同轮收发计数区分工作时间和等待返回后的重查成本。没有证据把整个墙钟差归因于让出调用，不重做按提示或按唤醒结果省略调度的失败尝试。

空间恢复只清除私有诊断宿主的 37 个编译缓存和旧 `waitall-mac-setter-trace-20261129-v2` 失败构建的 37 个 SDK 编译缓存。各核对 74 条操作及 33／67 个保留件，可用空间分别净增 30,867,456 和 30,244,864 字节。旧构建目录只含构建材料，仍保留链接失败记录、源码和对象文件。没有删除任何瓶快照和历史备份。[本轮清单](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/closed-cache-plan-v16.json) · [回执](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/closed-cache-reclaim-v16/result.json) · [旧构建清单](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/closed-cache-plan-v17.json) · [回执](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/closed-cache-reclaim-v17/result.json)

### 互斥锁交接两端的批外计数

2026-12-13 在原参考 `95675140…` 和原服务端 `7b0cb109…` 的无账号 msync 瓶中完成 12 次互斥锁交接实测。复用 [支持三种对象的测试程序](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/semaphore-batch-v1/semaphore-batch.c) 和已校准的线程观测工具，逐次核对真实参数、日志对象均为 mutex。每宽先后各有两次原程序、两次门控但关闭外部计数、两次门控并读取计数。门控程序的收发循环源代码与原程序逐字节相同，两个 PE 文件不相同。每次预热 1,024 轮，再测 32,768 轮、每 8 轮取样。12 轮共 49,152 项 QPC，4 对只比较相邻且启闭顺序相反的门控运行。[预定顺序](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-mutex-batch-ac-v1/order.json) · [实测](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-mutex-batch-ac-v1/result.json) · [独立复算](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-batch-ac-readback-v1.json)

| 位宽 | 开／关序号 | 开减关 p50 µs | p99 µs | p99.9 µs | 整批时长变化 ms |
|---|---|---:|---:|---:|---:|
| PE32 | 3／2 | −0.4 | −4.0 | −27.5 | −110.847 |
| PE32 | 4／5 | +1.8 | +5.6 | +21.4 | +193.263 |
| PE64 | 8／9 | 0 | +0.3 | +3.3 | −16.237 |
| PE64 | 11／10 | +0.4 | +1.0 | +1.6 | +55.658 |

所有门控运行的会话、启动及工作进程代次、加载器、具名宿主线程和两端计数窗口均读回。PE32 四次的两侧 PID 不同，PE64 相同。校准偏移包络宽度为 167–209 ns。开启轮共八条工作线程在 16 个批外短间隙的 CPU 增量均为 0。下表每格为发送／接收。CPU、指令与周期分母为包含预热的 33,792 次，E 核占比为该侧线程效率核时间占其全部 CPU 时间的比例。

| 开启序号 | 整批墙钟 ms | 每轮 CPU µs | 每轮指令 | 每轮周期 | E 核占比 % |
|---|---:|---:|---:|---:|---:|
| 3 | 624.018 | 11.996／12.261 | 74,327／68,080 | 42,053／42,976 | 12.29／12.34 |
| 4 | 819.866 | 14.497／14.797 | 78,870／74,335 | 49,338／50,476 | 25.24／24.34 |
| 8 | 569.248 | 10.995／11.198 | 67,868／61,550 | 38,402／39,107 | 14.02／14.08 |
| 11 | 624.889 | 11.198／11.435 | 68,445／62,049 | 39,029／39,859 | 14.85／14.83 |

两端都包含辅助事件、准备、门控和完整循环。第 4 项相较第 3 项两端 CPU 及 E 核占比均较高，顺序对照方向不一。不能从抽样交接时长减去整批摊销 CPU 计算单次停调，也不能推断计数或核心类型是耗时变化的原因。本批不改变正式 N 判定。已核原生槽、双服务端链接、六处 PE、两瓶配置和空锁、宿主、Wine 与 XPC。实际可用空间在开工时满足原 20 GiB 加 192 MiB 要求。此前只从已退出的旧 Swift 探针清理 68 份可重建 PCM，核对 136 条操作与 83 个保留件，净增 61,005,824 字节。旧审核输入和结果保留。[清理清单](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/closed-cache-plan-v18.json) · [清理凭据](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/closed-cache-reclaim-v18/result.json)

### 互斥锁放锁后等待返回与再次取得协调锁

[分段复算](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-recheck-v1.json) 复用两批各 8,192 对原生计时，分别来自[原放锁与重查实验](#同一次互斥锁交接的通知和重查)和[接收端加两处读时的实验](#互斥锁交接与接收端就绪通知)。仅比较同一启动、同一轮次、同一事务号。仍按各次 1,024 项里第 1,014 项起及阈值并列取尾部。对调用过底层等待的样本，用 QPC 起点上沿和发送端释放后 G 的较晚值，至 QPC 终点下沿为窗口，逐项裁切并核对八段总和。W 至 K 是底层对象等待的调用区间。K 至 U 包括底层返回和撤销提示。U 至 E 是重试前动作。E 至 A 是重新进入协调器的调用区间，含线程准入、取得协调锁及可能的恢复。A 至 C 是取得后到提交前。C 至 F 包括提交及放锁，F 后仍有栈帧清理和来宾返回。若有 W 之前的时间则单列。

| 记录与版本 | 尾部总数 | 曾调用底层等待 | W 至 K 最长 | E 至 A 最长 | 其中 E 不晚于 G | W 至 K 占至少一半 | E 至 A 占至少一半 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 原记录，诊断参考 | 45 | 33 | 18 | 9 | 8 | 8 | 4 |
| 原记录，分槽时钟 | 44 | 34 | 15 | 8 | 7 | 8 | 1 |
| 加就绪读时，诊断参考 | 45 | 31 | 16 | 12 | 10 | 8 | 3 |
| 加就绪读时，分槽时钟 | 44 | 19 | 12 | 3 | 3 | 11 | 0 |

最长按裁切后的区段比较，占比按完整来宾交接时长上界计算。字段 BeforeG 含相等读数。E 不晚于 G 只说明观察窗口重叠。不能据此判断实际锁竞争、是否进入内核或取得锁后执行了多少工作。

### 互斥锁重新取锁中的底层协调等待

2026-12-13 对上批的 E 至 A 细分。沿用整合参考 `95675140…` 的普通交接作为原程序对照，在前一版诊断源码上只标记协调器的慢路径。仅重编诊断模块的 `reference.o`，复用原诊断 `sync.o`、两份原来宾和其他链接输入。诊断模块为 `dc28d3cc2906d5b0d3cc1bd5618d57f918e56f7fad01d2d8e7a254f50afe90e4`。四组 arm64 与 x86_64、启用和关闭断言的提取模型各通过 27 项，覆盖竞争、重试、超时、序号回绕和唤醒记录。模型中的等待、唤醒、恢复由替身驱动。真实值由单独 Wine 运行取得。[构建](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-gate-stages-v1/built/result.json) · [顺序](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/mutex-gate-stages-run-v1/order.json) · [结果](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/mutex-gate-stages-run-v1/result.json) · [按次复算](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-gate-stages-v1/built/readback.json)

保留原 512 步协调锁尝试、对象的 2,048 步预算和通知顺序。达到尝试上限、发布协调等待提示后，如果 owner 已清零记 I。仍有 owner 时，T 与 Z 记录对协调唤醒序号执行底层等待的调用与返回。G 在解除所有权的 CAS 后。N 与 X 括取推进唤醒序号后对该地址的唤醒调用。T 带入等待所用序号，N 标记递增前的值。按同一轮次、同一事务、同一侧内的先后和两侧序号关联。对象本身的等待 W 至 K 用另一地址，不能与 T 至 Z 混计。

两位宽共 12 次、49,152 个来宾 QPC 样本。每宽两次原程序、两次诊断关和两次诊断开。诊断关仍含来宾测点和原生分支。开启的四次各选 1,024 个位置，共 4,096 对匹配。下表“再次等待”仅限走过底层对象等待后，最后一次 E 至 A 之间有 T 与 Z 的样本。“协调区间最长”沿用上节分段并按 G 后截取。尾部仍取选中位置第 1,014 项起，含并列。

| 位宽 | 样本范围 | 总数 | 走过对象等待 | 再次等待 | 与发送端序号相同 | 协调区间最长 | 其中再次等待 |
|---|---|---:|---:|---:|---:|---:|---:|
| PE32 | 全部 | 2,048 | 745 | 57 | 55 | 38 | 33 |
| PE64 | 全部 | 2,048 | 747 | 35 | 35 | 27 | 25 |
| PE32 | 中位带 | 225 | 61 | 6 | 6 | 3 | 3 |
| PE64 | 中位带 | 216 | 73 | 24 | 24 | 16 | 16 |
| PE32 | 尾部 | 23 | 19 | 6 | 5 | 7 | 6 |
| PE64 | 尾部 | 22 | 17 | 2 | 2 | 2 | 2 |

接收端总计 105 次协调等待调用，其中 92 次属于上述重查。全部 92 次返回 0，有 90 次与发送端 N 的序号相同。88 次 T 早于 G，两次相等。90 次 T 均早于 N，Z 均晚于 N，其中 62 次 Z 早于 X、2 次相同、26 次较晚。X 返回 0 共 23 次，返回 −1 共 67 次。其余两次分别为 PE32 第 3 项第 3,424 轮和第 4 项第 24,704 轮，T 都在 G 之后且发端没有对应的 N 与 X。没有同轮调用返回后的 errno 记录。时间重叠、相同序号及 Z 的成功返回都不能确证实际入睡或由某个调用唤醒。

这 92 个样本中，T 至 Z 在 G 后均覆盖至少一半的裁切后 E 至 A 区间，但只在 4 个样本中覆盖至少一半的完整来宾交接。该子组交接时长中位 3.8 µs，其余 1,400 个走过对象等待的样本为 7.2 µs。两组进入等待和释放的先后有差，不能据此认定增加一次等待可提速。PE64 首次开启时选中位置和未选中位置 p50 为 4.6 和 3.4 µs，打点及固定抽样位置的影响保留。没有延长协调锁或对象的轮询，也没有移动通知顺序。七份退出凭据含一次冒烟。原生槽、双服务端、两瓶配置与空锁、六处 PE、私有进程和 XPC 均已复核。两批协调与释放消息都可读回，T3 无额度未回复。

构建前只对已关闭的 `single-auto-spin` 实验区三只无账号测试前缀的 256 KiB 至不足 512 KiB 系统 DLL 使用 APFS 写时复制。与前两次范围无交集。每瓶 73 个 PE64、59 个 PE32，共 396 个目标，按各自引擎逐件核对字节、类型、路径、权限、扩展属性及创建和修改时间，原路径下仍为独立单链接文件。文件编号和状态变更时间改变。1,584 条记录、38 个保留件、无暂存文件及目标独占数据为零均复核。卷净增 142,299,136 字节。未动用户瓶、快照、备份和原始实验日志。[计划](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/single-auto-module-scope-v5.json) · [回执](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/single-auto-module-sharing-v5/result.json)

### 唤醒调用直接返回错误码的原生筛选

本组发送端的互斥对象原始通知有 1,495 次，返回 0 和 −1 各 1,314、181 次。原程序不检查返回码。为判断是否值得继续改动，在本机 Rosetta x86_64 的双线程模型中，只对载荷地址的唤醒比较通常的返回方式和 `ULF_NO_ERRNO`。保留共享标志、唤醒全部等待者的标志、通知条件、协调器唤醒路径与调度调用。初始化时对无人等待的地址分别确认返回 −1 并设置 ENOENT、直接返回 −ENOENT 并保留既有 errno。计时循环在常规模式只核对返回 0 或 −1，没有逐次读取 errno。不能把所有 −1 解释为 ENOENT。记录中的 caught 没有单独的计数点，不能由它判断发布后的重查命中。协调器自身对唤醒序号的调用不变。[原生模型](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-wake-errno-v1/poll.c) · [预设条件](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-wake-errno-v1/plan.json) · [实测](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-wake-errno-v1/pairs.stdout) · [结果](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/mutex-wake-errno-v1/result.json)

采用原协调头、共享映射、独立所有权租约与真实等待和唤醒。互斥锁循环中先由发送端取得所有权，经过开始和就绪握手后释放，由接收端取得再释放，最后发出完成事件。对照负载为自动事件交接。每批预热 1,024 次，测量 32,768 次，实际每 8 轮计时一次。16 批共 65,536 个时长。没有模拟完整 Wine 的句柄缓存、取消、APC、跨进程死亡和恢复。CPU 为包含预热、创建、退出与握手的整批进程时间。下表为直接返回减常规返回，每个负载的四对依次为常规先、试验先、试验先、常规先。

| 负载 | p50 差 ns | p99 差 ns | p99.9 差 ns | CPU 差 µs |
|---|---|---|---|---|
| 互斥锁 | −41／+42／0／0 | −250／−1,333／−250／+791 | −6,042／−4,083／+2,291／−2,833 | +2,241／−4,998／−3,303／+4,600 |
| 自动事件 | +42／0／+41／−41 | +708／−709／−458／+375 | +5,209／−1,708／+5,750／+333 | +4,465／+3,242／+4,003／+622 |

互斥锁的 p50 没有一致改善，尾部与 CPU 均有反向结果，自动事件四对 CPU 均增加。未达到预先声明的筛选条件，停止此方向，不修改生产模块。

### 入口时钟候选的双位宽功能实测

2026-12-13 在原参考 `95675140…`、入口时钟候选 `40c2dcd8…` 与服务端原件 `7b0cb109…` 上做隔离验证。只在私有签名宿主中允许这两个原生模块，核对 27 个链接成员、七份 CiderStore 源文件、命令、签名和实际代码段。复用此前合格的 26 个链接成员及打包 CLI 和桥接服务。测试范围为同一只无账号 msync 瓶，服务端模式未走改动的函数。原生模块按阶段切换，未修改瓶的同步模式。

[22 项实测](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/wait-clock-functions-v1/result.json)及[独立复核](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/wait-clock-v2/built/functions-readback.json)。20 项候选，2 项原参考。候选两位宽共通过矩阵 228 项、WaitAll 1,650 项、生命周期 11,560 项，宽度与额外 NT 检查 428 和 36 项。另过 64 个阻塞信号量场景、32 轮释放、已就绪信号量和互斥锁各 8,192 个采样。保留既有独立 APC 分歧。最后四项为自动事件相对／绝对时限竞争，按 PE32 候选、PE32 原件、PE64 原件、PE64 候选顺序，各有 24 次相对和 24 次绝对试验。四次收到信号的次数分别为 8／9、8／9、10／8、10／10。此处验证单次获取与终态，不能仅凭信号比例判断精度和调度因果。

新增[NT 多对象等待测试](../../tests/sync/sync-wait-clock.c)直接传入零、负相对、正绝对、最大正值和空指针时限。每个程序对 WaitAll、WaitAny 分别核对七次未就绪超时与六次就绪获取。检查部分就绪时不丢失信号量许可、已就绪对象在零或已过期限时仍能取得、延后置位、索引、消费和回收。原参考与候选的 PE32、PE64 共四次，56 次超时与 48 次获取全部符合预期，32 个辅助线程完成并回收。48 个非零超时区间均非零，未见 QPC 读数短于所请求的 1、15.6 或 100 ms。绝对期限在读取起点前构造，未单独记录当时的系统时钟基准。辅助线程也可能在等待真正就绪之前先获调度，不能由固定延后时间证明某次已经阻塞。 [构建](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/clock-guest-v1/build.json) · [实测](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/wait-clock-contract-v1/result.json) · [逐项核验](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/clock-guest-v1/contract-readback.json)

### 入口时钟候选的多对象轮询

[预定队列](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/wait-clock-performance-v1/order.json) · [16 轮记录](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/wait-clock-performance-v1/result.json) · [复算](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/clock-guest-v1/performance-readback.json)。两位宽各四对，相邻两轮为原件和候选，前后顺序平衡。重复顺序为 PE32 ABBA、PE64 BAAB、PE64 ABBA、PE32 BAAB，其中 A 为原件。每次先预热，再按 2、4、8 个工作线程分三阶段执行。每个线程使用独立对象。每阶段依次测五种零等待、负相对时限、未来绝对时限和空时限。后三种都在 WaitAny 的两个对象中命中末项。每个线程每种情况 1,024 次，保留全部 1,835,008 个调用时长，不扣除读时开销。以最早工作开始至最晚工作结束作为该项吞吐分母，按共同区间最小结束减最大开始复核并发。

下表为候选相对原件的吞吐变化率，取四个相邻配对变化率的中位数。五列依次为两个对象均空的 WaitAny、两对象仅信号量就绪的 WaitAll、八对象末项就绪的 WaitAny、八个手动事件都就绪的 WaitAll、64 个事件全部为空的 WaitAny。CPU 列是整阶段活跃工作线程的每次操作成本变化，包含全部八种情况与阶段控制，不按单项分配。

| 位宽 | 线程 | Any 2 | All 2 | Any 8 | All 8 | Any 64 | CPU |
|---|---:|---:|---:|---:|---:|---:|---:|
| PE32 | 2 | +1.06% | +19.57% | −8.63% | −3.68% | −8.10% | +4.14% |
| PE32 | 4 | +10.40% | +10.67% | −2.70% | −6.55% | +1.44% | −4.85% |
| PE64 | 2 | −2.14% | +0.22% | −6.89% | −4.31% | +1.90% | −1.10% |
| PE64 | 4 | −19.89% | +10.48% | +1.28% | +2.29% | −2.29% | −1.16% |

按预定条件，每个线程数及位宽下五个零等待项目中至少四项吞吐提升才继续考虑，且另核尾部与 CPU。两、四线程各有 2、3 项提升。改用每侧吞吐中位数之比复算，依表顺序分别有 2、2、0、2 项提升。PE32 四线程的五项 p99.9 配对差中位均升高，幅度为 6.95–26.5 µs。PE32 双线程相对时限命中末项的吞吐配对变化中位为 −18.24%，PE64 为 −0.28%。相对时限仍读时钟，没有稳定改善。**本批未达到吞吐筛选要求。**

八线程 128 项中有 35 项八个工作区间没有共同交集，分别为 Any 2 空 15、All 2 部分就绪 8、Any 8 末项 6、All 8 全部就绪 2、两对象相对及绝对期限各 2。记录完整保留，不把其余 93 项挑出来作通过依据。两、四线程共 256 项均有共同区间。工作区间重叠也不能证明各线程在同一时刻都占用 CPU。分阶段通过完整随机标识、实际会话、启动映像和工作进程代次、八个带标识的原生线程与 QPC 时间窗核验。各次时钟校准包络宽 167–875 ns。工作线程相邻批外短间隙的 CPU 增量均为零，未参加该阶段的线程也未见 CPU 增量。阶段合计整机 pageout 增量 873、swapout 为 0。没有把整机活动归因到来宾。

### 八线程共同起跑的独立复验

对首批未形成共同工作窗口的八线程重复做独立诊断。使用相同引擎、同一私有签名宿主与相同位宽和角色顺序。每种情况均等八个线程报告到达后，通过一个新的手动事件放行。每个线程把循环加长至 16,384 次，仍对每次调用前后读时并检查结果，只保存每第八个差值。吞吐按全部调用计算，分位数按保存的抽样计算。每次每项为 131,072 次调用、16,384 个样本，每次合计 1,048,576 次调用。16 次共有 **16,777,216 次调用、2,097,152 个样本**。原复算文件的 sampleCount 记录调用总数。[覆盖复核](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/wait-clock-coverage-v1.json) 分开记录调用数与计时样本数，并对本组 128 个工作窗口逐一要求共同交集为正。实验改变起跑、持续时长和保存频率，数据与上一组八线程结果分别保留，不跨组配对。[来宾与解析器差异](../../tests/sync/sync-wait-clock-wide.patch) · [原件](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/clock-wide-v1/sync-clock-wide.c) · [预定顺序](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/wait-clock-wide-v1/order.json) · [实测](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/wait-clock-wide-v1/result.json) · [复算](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/clock-wide-v1/performance-readback.json)

128 项均有八个线程共同的工作窗口，最短 33.9163 ms。下表是与上节同口径的配对变化率中位数。CPU 按整批八种情况的全部调用平摊。绝对时限和空时限均测已就绪的对象。

| 位宽 | Any 2 空 | All 2 部分 | Any 8 末项 | All 8 就绪 | Any 64 空 | 相对 | 绝对 | 空时限 | 工作线程 CPU |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| PE32 | −1.95% | +2.68% | +1.42% | +4.19% | +4.74% | +0.53% | −1.24% | −2.21% | +0.58% |
| PE64 | +2.58% | +0.64% | −0.86% | −25.61% | −2.88% | −1.23% | +4.55% | −5.73% | −6.36% |

PE32 五个零等待项目有四项提升，PE64 两项。各侧吞吐中位数相除作敏感性复核，方向计数相同。判断基于预先记录的吞吐条件，两种汇总方式单独看均未通过双位宽要求。PE64 八个手动事件全部就绪的 WaitAll，候选的 p50 四对变化为 −0.2、−0.5、0、−0.1 µs，但吞吐四对分别下降 11.02%、19.70%、31.51%、35.97%，p99.9 分别增 212.6、66.1、38.3、126.1 µs。不能以 p50 较低判断整体变快。整机 pageout 增量 657，swapout 增量只在 PE32 第 14 项出现 524 次，均保留。256 个批外短间隙的线程 CPU 增量全为零。

**不采用入口时钟候选。** 保留原件、候选和两个位宽的实验记录。PE64 的长尾变化出现在八对象全部就绪的同一负载，现有窗口无法区分协调器等待、准备、提交和宿主调度对各次操作的贡献。原互斥锁与待查 U 组不由此结果加分。

四个队列合计 58 次启动。功能和直接调用检查各有三次角色切换，两个性能队列各十二次。加上每个队列收尾和一次共用冒烟，合计 35 份独立的定向退出回执。核原始槽 inode 17557754、服务端两链接 inode 17557729、六处 PE、两个隔离瓶配置及空锁、私有宿主与 XPC 无遗留。T3 协调和释放记录可读回，对方无额度未答复。没有更改默认引擎和用户瓶。

构建前对已完成的 single-auto-spin 无账号测试环境做空间整理。仅处理 128 KiB 至不足 256 KiB 的可重建系统 DLL，三个测试前缀各 152 个 PE64 和 124 个 PE32 文件，共 828 项。与此前 1,890 个目标无交集。使用逐件比对过的引擎副本做 APFS 写时复制，路径、文件字节、权限、创建与修改时间和扩展属性均核对，文件编号与状态变更时间改变。共核对 3,312 步、38 个保留件和无临时项，卷净增 145,211,392 字节。未动用户数据、历史快照、备份与原始日志。 [清单](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/single-auto-module-scope-v6.json) · [回执](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/single-auto-module-sharing-v6/result.json)

### 共享临界区与八线程初始化的工作窗口

复用[正式 U 的 90 份原日志](#整合参考的-u-正式成绩)中两侧三次测量任意组合均不落在 ±3% 内的三项。核对其 18 份实际会话、每次四个测量批、480 个工作线程区间、操作计数及来宾汇总。没有启动新 Wine 队列。对各批用五个时间点相减，得到互不重叠的四段。依次为最早到最晚开始、最晚开始到最早结束、最早结束到倒数第二个结束、倒数第二个结束到最后结束。四段和严格等于原计时包络。所有批次有正的共同工作窗口，未观测到窗内各线程实际何时在核上执行。 [复算记录](/Users/cervantes/Cider/out/r-v1-server-waitall-apc-20261212/u-measured-overlap-v1.json) · [工作线程及计数](../../tests/sync/sync-user-bench.c)

保持原来按每模式三次整轮用时取中位数的判定。下表各值为该中位轮四批合计的 msync 减 server，单位 ms。序号为 server／msync。末段只有一条线程工作区间还没结束。

| 项目 | 序号 | 起点错开 | 全员窗口 | 部分已结束 | 最后一人 | 总差 |
|---|---:|---:|---:|---:|---:|---:|
| 四线程共享临界区 | 34／36 | +0.0054 | +105.1816 | −5.3998 | −0.0129 | +99.7743 |
| 八线程共享临界区 | 64／66 | −0.0188 | −230.8359 | +11.8420 | −5.0197 | −224.0324 |
| 八线程 InitOnce | 85／87 | +1.4467 | +57.1558 | −229.1488 | +237.0071 | +66.4608 |

四、八线程共享临界区的六对相邻启动中，耗时差与持有者变化次数的差方向均相同。按四线程三对、八线程三对的顺序，耗时差分别为 +81.4064、+105.1711、−139.3340、−484.6787、+711.7621、−178.5021 ms，持有者变化次数差为 +81,819、+116,571、−79,041、−1,295,269、+1,120,006、−76,438。计数器只在获取锁后的当前工作线程不同于上一个持有者时增加，不能解释为内核上下文切换，也不能用差值相除得到单次成本。按各侧中位轮比较时，八线程反而多 6,504 次持有者变化而耗时缩短。相邻配对与中位轮的结果都保留。

每项 24 个批次的总离差平方和按模式均值差、同模式内的不同启动及同一启动内的不同批次拆分。三项的份额依次为 0.43%／47.22%／52.35%、0.04%／71.38%／28.58%、4.21%／70.31%／25.48%。这是对现有样本的描述。每个模式只有三次独立启动，均值分解不代替原中位数门槛，也不支持等价判定。正式 U 仍是 8／15。

下一步在两种瓶模式中保持原迭代顺序和相同的锁操作，先给共享临界区绑定同批宿主线程的 CPU 时间、指令、周期及进程上下文切换。关注锁的持有者变化与线程计数的共同变化，做观测开关与反序对照。八线程 InitOnce 分开看全员区间和最后一条工作区间。不得把不同时间窗的 CPU 数据摊到单个交接。

### 共享临界区和初始化计数

保留原热循环，另加[批外观察](../../tests/sync/sync-user-observation.patch)。临界区四、八线程和初始化八线程共 24 次，观察开关与逆序都保留。第 18 次来宾检查全部完成，但第四批宿主 CPU 读取晚于边界，全窗余量为 −63.489 ms，该次排除。后续只补原顺序的 19 至 24，未重跑第 18 次或旧队列。

两段共保留 23 次、92 批、608 个线程窗口，576 个批外静止检查的 CPU 差为零。计数开关有 11 个完整配对。计数读取的 CPU 包含工作循环后等待屏障等部分，不能据此把工作量或自旋开销全部归给热循环。完整 U 尚未通过。本地复核文件为 `out/r-v1-server-waitall-apc-20261212/u-counters-ac-readback-v1.json`。
