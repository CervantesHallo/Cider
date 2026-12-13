# R v1：原生调度跟踪录制与标记校准

2026-11-27，承接 [171](171-r-v1-wake-release-boundaries-20261127.md)。只针对自有 arm64 夹具的唯一 PID 提交两次有界 System Trace 录制，随后检查原始录制路线。未启动 Wine、改引擎或提升采用门槛。System Trace 原件可能含同机其他进程的调度元数据，只保留在本机；分析与报告只绑定自有夹具。

夹具在同一进程内核对两个工作线程的 pthread 和 Mach 内核 ID。接收方做有界休眠，忙线程做 200 ms 已知 CPU 工作。每个阶段以 `CLOCK_UPTIME_RAW` 两次读数夹住匹配的 `os_signpost`，记录真实线程 CPU 计数。录制器附加后发出专用启动通知，控制器收到并核对自有进程仍存活，才允许两线程开始。自有通知、正常回执、错误／缺失令牌、录制器早退、取消、空间和超时边界均做过聚焦检查；源策略、语法、arm64 编译和独立复查已通过。

## 首轮：录制已开始，停止及保存未完成

5 秒限制正常触发，录制器进入停止；之后的 13 秒等待到期，最终录制器退出 1，未收到结束令牌的夹具由控制器回收（−15）。两条线程在录制器进程仍存活时交回了工作标记，但原运行没有完整保存。留下的 `trace-data.atrc` 为 3,722,078,512 字节（SHA-256 `0cebf2c0194c936ca299c5fbf3d23872f89c35ce361bcc4dffe4aa3a41fd5cac`）。保留所有失败和原始字节，不判保存阻塞的原因。[原回执](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/native-record-v1/result.json)

`ktrace trace -R` 能离线读取该附件。全段首次读出触及时间限额；另一次按用户态控制的末端构造截止，顺序解到相对 1,431,743,041 ns，共 6,456,041 条，未见时间回退或 `TRACE_LOST_EVENTS`，主动停止并回收读取进程。相同读者的绝对 Mach 和相对纳秒输出，12 个开头事件配对后，按 125/3 时间基准得到相对原点两相邻整数观察值 1062099026180666–1062099026180667 ns。等待线程的切出至变为可运行相隔 81.004375 ms；变为可运行至下次切入记录相隔 6.084 µs，至 `MACH_DISPATCH` 记录为 6.792 µs。只确认已读前缀中的候选转换，不追认完整录制、全 CPU 无丢失或调度验收。[前缀回执](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/native-record-v1/through-markers-v2.json) · [定域调度记录](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/native-record-v1/owned-scheduler-v2.ndjson)

## 第二轮：保存与精确线程、时钟核对通过

独立第二轮复用完全相同的夹具，录制上限缩至 2 秒。两条工作回执均完整且录制器仍存活时便发出结束令牌，不再让夹具等待录制器保存；保存另有 48 秒上限，采样检查录制器 RSS 和磁盘余量。录制器因**目标正常退出**而结束，未用满 2 秒。夹具和录制器均退出 0，完成保存，实测入场空间大于 8 GiB 预算加 20 GiB 保留量。保存阶段直接录制器 PID 的采样 RSS 峰值为 1,319,168 KiB，不代表其他进程或采样间峰值。首次失败与第二轮有多项方法差异，不据此确定首轮停止原因。[第二轮回执](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/native-record-v2/result.json)

四个导出标记匹配 PID 91697 与两个内核线程 ID 15985687、15985688，各自只出现一次。用四个用户态包围区间约束同一次录制的相对时钟，交集为 `[1062959227035708, 1062959227037500]` ns，宽 1,792 ns，不代表调度分辨率。等待方 15985687 的状态表列出：

| 状态 | 跟踪相对起点 | 记录区间／证据 |
|---|---:|---|
| `Blocked` | 1,537,974,250 ns | 84,263,916 ns |
| `Runnable` | 1,622,238,166 ns | 12,125 ns |
| `Running` | 1,622,250,291 ns | 在 CPU 6 恢复 |

[四个标记](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/native-record-v2/signposts-v1.xml) · [线程状态](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/native-record-v2/thread-state-window-v2.xml)。

逐 CPU 窄窗视图与 CPU 6 恢复相符，但 CPU 0 只返回 `No Data`，不能据此证明该核心有完整覆盖。`RunIssues` 唯一一行 `Data stream: Time Mapping` 位于零时刻，既不能证明有丢失，也不能排除。试过大表联合导出并因时限拒绝；保留部分结果，改用标记、线程状态和各 CPU 的窄视图，未重录。完整保存后未找到首轮那样的 `.atrc` 附件，不能把首轮前缀没有看到损失标记当成第二轮证明。

## 接续与不变条件

原生录制、精确线程标记和三种状态的模型导出已通过。按 [171](171-r-v1-wake-release-boundaries-20261127.md#下一轮取证边界)，还须对同一录制的关键区间取得完整 CPU 覆盖及丢事件的可判定证据。

本机 `trace record` 支持按 PID 的 `custom` 方案；试验只加 scheduling 与 clock，不加日志层。首次命令的事件大小缺少单位，退出 71；校正 `256mb` 后的另一次提交仍退出 71，明确报需 root。两次均没有启动通知、夹具启动令牌或原始录制，进程回收通过；保留各自已执行源码和回执。不提权、不改变权限、不重试该路线。[参数拒绝](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/native-raw-record-v1/recorder.stderr) · [权限拒绝](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/native-raw-record-v2/recorder.stderr)

[Apple 的 Xcode 26 说明](https://developer.apple.com/documentation/xcode-release-notes/xcode-26-release-notes)记录了 Instruments「General → Attach Supporting files」，可以在保存的 `.trace` 中附带底层 Apple Trace。未改动该设置；待用户启用，再用同一原生控制核对本机 Xcode 27.2 的 CLI 是否实际保留附件，并在同轮同时核对标记、全 CPU 关键范围及明确的损失信号。原生门槛通过前，不在 Wine 启动诊断，不用旧批次取代此次资格。`yield`、正式 M1 和默认选用仍不变。

Apple 参考：[Instruments 如何区分 blocked、runnable、running](https://developer.apple.com/videos/play/wwdc2026/268/)；实际 CLI 行为以本机 Xcode 27.2 附带手册及以上原始回执为准。

## 启用附件前的离线准备

用首轮保留的 `.atrc` 验证逐 CPU 的离线读法。首试未到关键窗便超过 1,000 万行预算，保留失败。复核以 1,500 万行为上限，读到窗后 1 ms 边界外，共消费 12,656,367 行。等候线程从 `MACH_MKRUNNABLE` 到 CPU 4 的 `MACH_STKHANDOFF` 相隔 6,084 ns，到 `MACH_DISPATCH` 相隔 6,792 ns。八个 CPU 在窗前后各 1 ms 内均有事件，CPU 0–3 在关键窗内无事件。已读前缀未出现 `TRACE_LOST_EVENTS`、`TRACE_RETROGRADE_EVENTS` 或 `TRACE_PAST_EVENTS`。这些是首轮前缀的证据，完整覆盖与丢失判定仍须来自保存成功的同轮录制。[逐 CPU 读回](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/native-record-v1/raw-cpu-window-v2.json)

已为启用附带支持文件后的录制准备独立输出，复用第二轮的目标身份、2 秒上限和 28 GiB 入场条件。夹具握手、错误令牌对照与源策略已复验。两次 Instruments 界面连接均超时，待用户在「Settings → General」启用或确认该开关。现场空闲约 136 GiB，本日尚未提交新的录制或启动诊断 Wine。[录制入口](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/record_attachment_control.py) · [Apple 设置说明](https://developer.apple.com/documentation/Xcode-Release-Notes/xcode-26-release-notes?changes=la_5__7_1)

## 用户启用附件后的实际复测

2026-11-28 用户确认接通电源并开启 Attach Supporting files。先用原 2 秒 CLI 路线复测，夹具和录制器均返回 0，`control.trace` 保存成功，附件清点为空。随后在 Instruments 界面选择 System Trace 的 Attach 模式，选择独有原生夹具 PID 96646，经明确看到录制状态后放行原有等待和忙线程。夹具返回 0，窗口显示约 8 秒并完成建模。建模过程中 Instrument 进程以只读描述符打开同轮的 `Trace1.run/Attachments/trace-data.atrc`，实际大小 5,030,554,312 字节。建模结束，该路径和描述符均不再存在。保存面板已定位目标目录，Save 按钮仍不可用。保留 Instruments 中的 Run 1，私有临时目录副本导出报缺模板。[CLI 复测](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/native-record-attachment-v1/attachments.json) · [GUI 夹具回执](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/native-gui-control-v1/fixture-result.json) · [临时附件观察](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/native-gui-control-v1/gui-raw-observation.json)

另用冻结的 CLI 控制加上限定 PID、只读描述符和路径身份的附件观察器。夹具和录制器通过，观察器未取得可保留的文件。下一次用已证能产生 `.atrc` 的 GUI 路线，在建模期间保留与同一录制对应的原始字节。当前无完整原始文件可用于本轮全 CPU 覆盖与丢失判定，未启动 Wine 调度诊断。[CLI 观察回执](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/native-record-retain-v1/retention.json)

GUI 保留器已接入按精确 Instruments PID 监听的 `clonefile`，只在实际录制门放行后监听，并拒绝替换现存文件。第二个独立文档中，夹具 PID 99354 报就绪，桌面工具能读取文档但从目标选择器返回 `noWindowsAvailable`。CoreGraphics 对同一 Instruments PID 的 8 个窗口均报告离屏。没有开始录制、放行夹具或打开附件监听，夹具在期限后由控制器回收。需先让 `Untitled2` 在当前桌面可见，再提交已准备的新录制。本次没有新增调度覆盖证据。[录制门与回收](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/native-gui-control-v2/fixture-result.json)

## 2026-11-29 同轮模型与原始附件读回

从访达打开已运行的 Instruments，恢复 `Untitled2` 目标选择器。只附加自有夹具 PID 9602，看到 Recording 后放行。夹具退出 0。建模期间，对 Instruments 的只读附件做 APFS 克隆，源身份稳定，保留件大小 5,295,203,440 字节，SHA-256 为 `aed1d8c08d1f37adff6384bac68d16449fdeccacbd5da2ae70ae24a5653ae232`。建模后的 `fixture-modeled.trace` 也实际保存，`xctrace` 从独立保存件导出目标退出状态、四个标记和线程状态。模型记录的目标 PID、两条内核线程及标记包围区间相符。模型到 `CLOCK_UPTIME_RAW` 的偏移交集宽 1,250 ns。[录制回执](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/native-gui-control-v3/retention.json) · [模型与时钟读回](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/native-gui-control-v3/model-and-clock-readback.json)

等待线程 `16630285` 的模型给出阻塞 82.638 ms、就绪 1.333 µs，随后在 CPU 5 运行。另在忙线程 `16630286` 的工作窗内，原始记录同模型一致，CPU 6 的 `MACH_SCHED` 切出到 CPU 7 的 `MACH_STKHANDOFF` 相隔 152.042 µs，之后 1.125 µs 记录该线程的 `MACH_DISPATCH`。8 个 CPU 的区间均被前后 dispatch 包围，相邻切换的前任和后任可接续。CPU 0 与 4 的相邻切换跨过整窗，其余 CPU 的窗内切换链也连续。区间内无该忙线程再次上 CPU 的记录。[逐 CPU 接续](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/native-gui-control-v3/busy-window-dispatch-continuity.txt) · [有界原始读回](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/native-gui-control-v3/absolute-window-readback.json)

原始附件内的 KDEBUG 配置确认允许回卷，调度及 trace-info 两个事件子类都启用。完整保留件上的 trace-info 解码正常退出，40 项全是写入起止标记，没有报告缓冲回卷丢失、过期或回退。首遍统计对十六进制字段位宽的拒绝及修正读回均保留。结合已知阻塞和运行正例、忙线程抢占、逐 CPU 连续性和同轮时钟，独立复审认可 [171 的原生方法准入](171-r-v1-wake-release-boundaries-20261127.md#下一轮取证边界)。结论范围是该关键区间和录制器可报告的异常，下一项按原计划在独立无账号 Wine 瓶验证发送、接收线程。原始跟踪保留在本机。[配置读回](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/native-gui-control-v3/raw-recorder-config.json) · [完整附件异常通道](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/native-gui-control-v3/whole-trace-info-counts-v2.txt) · [XNU 缓冲区丢失标记逻辑](https://github.com/apple-oss-distributions/xnu/blob/xnu-12377.121.6/bsd/kern/kdebug.c#L2339-L2393)

## 2026-11-29 Wine 发收线程同轮取证

复用冻结的 `yield=keep` 诊断引擎及原 1,024 轮预热、32,768 轮测量、4,096 个样本。仅在测量前增加发收双方命名就绪和有界放行。独立无账号瓶的 1,855 个输入中，1,853 项与原对照一致，两份注册表以当前准确摘要冻结，与旧实际对照的字段差异限于字体和 HID／WINEBUS。现有四个瓶的配置和前缀身份在运行前复核。Instruments 从独立文档附加 Wine 宿主 PID 15139，夹具放行前两次读到发送和接收内核线程 ID `16660767`／`16661021`。等待 CLI 退出 0，实际会话、原生与来宾的 4,096 个样本、末次来宾线程身份和发起审计匹配。首次私有 App／XPC 终态检查拒绝，后续两次观测确认 App 与 XPC 已退出，Wine 清点为空，瓶 server 锁可取得。原失败和补充终态并存。[实际运行回执](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/wine-dual-scheduler-pilot-v1/actual-v1/terminal.json) · [终态复核](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/wine-dual-scheduler-pilot-v1/actual-v1/terminal-readback-v2.json)

保留同一轮 8,431,818,328 字节原始附件，SHA-256 为 `eb499c254ae0ba4e16fa493566d9d7803961c31f1f55a8b7cd81cc0c9380155f`。完整 trace-info 正常解码并报告两处 `TRACE_LOST_EVENTS`。按各类来宾最长交接选样，有原生等待记录的第 25,160 轮可读回。该局部位于一次正常的 trace 写入起止之间，八个 CPU 的前后切换链可接续，CPU 5 的相邻切换跨过关键窗。接收线程 `MACH_BLOCK` 到发送线程将其置为 runnable 相隔 62.750 µs，随后到第一次切入为 49.375 µs，到 dispatch 确认是 50.375 µs。发送线程在来宾 `ReleaseSemaphore` 的两端时钟边界内被切出、切入三次。它在调用后另有完整阻塞与恢复，`MACH_BLOCK` 到接收线程将其置为 runnable 为 63.042 µs，再到切入为 11.083 µs。该轮的两个线程由原始调度记录中的发起进程和内核线程 ID 交叉验证。[选样与时钟](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/wine-dual-scheduler-pilot-v1/actual-v1/selected-rounds-v1.json) · [接收方与逐 CPU 证据](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/wine-dual-scheduler-pilot-v1/actual-v1/round-25160-readback-v1.json) · [发送方状态](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/wine-dual-scheduler-pilot-v1/actual-v1/round-25160-sender-boundaries-v1.json)

无原生等待记录的最长来宾第 16,192 轮为 320.100 µs，原始切片没有调度行，保留为不可判定。第 25,160 轮只解释其自身，整轮调度证据仍不完整，原 M1 和 `yield` 结论不变。Wine GUI 模型已保存，`xctrace` 首试在保存尚未结束时拒绝，之后两个导出同时建立索引，快速耗尽卷余量。退出后只回收了本次两个导出临时索引，核对其无活进程、打开文件、跟踪文件或符号链接，原始附件、建模文件和 Wine 日志身份稳定。实际可用从约 7.73 GiB 恢复到约 53.36 GiB。后续应使用有界原始切片，完整模型导出单独核算存储峰值。[丢失标记时刻](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/wine-dual-scheduler-pilot-v1/actual-v1/whole-trace-info-timing.txt) · [临时索引回收](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/wine-dual-scheduler-pilot-v1/actual-v1/current-export-scratch-terminal.json)

在第 25,160 轮所在的 trace 写入区间内筛到 448 个无原生等待记录且两端留有切片余量的样本。其来宾交接最慢是第 24,616 轮的 130.800 µs。该轮接收者的 `sched_yield` 调用标记跨 80.792 µs，其中从 CPU 3 的 dispatch 切出确认到 CPU 1 的 dispatch 切入确认跨 72.750 µs。八 CPU 的局部切换链接续，区间内未见该接收者的 `MACH_BLOCK`。这条局部样本提供了离 CPU 的直接证据；整轮最长样本第 16,192 轮仍不可分类，是否修改 `yield` 仍须符合配对收益与正确性门槛。[按写入区间补充选样](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/wine-dual-scheduler-pilot-v1/actual-v1/secondary-no-wait-selection-v1.json) · [第 24,616 轮读回](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/wine-dual-scheduler-pilot-v1/actual-v1/round-24616-readback-v1.json)

## 2026-11-29 精简仪表的原生对照

在新空白 Instruments 文档只加入 Thread Activity 和 Points of Interest，采用 Deferred 模式，界面设 12 秒停止。附加准确的原生 PID 26624，录制可见后才放行相同原生夹具，两个线程及退出均通过。实际保留件跨度 12.515 秒，文件 7,776,151,264 字节。从原始头部读回回卷及 `0x0140`／`0x0702` 均启用，原生完整 System Trace 的 789 个子类降至 522，移除 267 个并无新增。整件 Trace Info 有 29 对写入起止，未见已识别的丢失、回退或过期标记。等待线程阻塞标记到就绪隔 81.185 ms，就绪到 CPU 5 切入 6.542 µs。八个 CPU 的局部 dispatch 链接续。两条目标线程的发起行均绑定该 PID。独立复核通过，范围限于该原生局部窗口。[原始配置](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/native-gui-narrow-v1/raw-config-comparison.json) · [同轮调度读回](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/native-gui-narrow-v1/narrow-readback-v2.json)

两次原生记录各裁剪约 212 ms 原始窗，完整配置有 1,936,059 行，精简配置 1,910,810 行。精简配置前三类 `0x0140`、`0x0109`、`0x040c` 合计占 86.17%。精简仪表保留了需要的调度证据，现有两个不同时段的记录未显示可用于降低磁盘预算的吞吐下降。文件保留大小与建模的峰值分开记录。此次只读小范围原始切片，没有运行模型导出或 Wine。实际卷空闲由入场约 52 GiB 降至建模后复查约 24 GiB，变化含同卷其他写入。后续先验证有界录制窗口的资源上限及关键帧覆盖，再进 Wine；按实际峰值加 20 GiB 重核准入。[完整裁剪事件分布](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/native-gui-control-v3/event-subclass-buckets-v1.json) · [精简裁剪事件分布](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/native-gui-narrow-v1/event-subclass-buckets-v1.json)

## 2026-11-29 已保留 Wine 写入区间的分布

以第 25,160 轮所在的单一原始写入区间为边界，裁剪约 413 ms 并对区间两端各留 2 ms。两条实际目标线程以会话、启动审计、两次宿主绑定及原始事件 PID 对齐。对每个样本独立要求八个 CPU 的前后 dispatch 可接续。有等待记录的分支进一步要求一次成功的原生等待、成功的原生唤醒，以及唯一的接收方阻塞和由实际发送方发出的 runnable 事件，随后匹配切出、就绪和切入的顺序。无等待记录的分支只计落入 `sched_yield` 边界内的完整切出至切入区间。两条既知样本与原始单点读回匹配。[全部局部分类及拒绝原因](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/wine-dual-scheduler-pilot-v1/actual-v1/writer-span-census-v2.json)

原 4,096 项包含 1,926 项无原生等待记录和 2,170 项有记录。选入该区间的 476 项无等待记录中有 474 项可分类，其中 154 项的可证实离 CPU 时长已占 `sched_yield` 至少一半。来宾交接至少 50 µs 的已分类项为 40 项，其中 33 项满足这个离 CPU 下界。233 项没有完整调度对，所证实的下界为零。488 项有原生等待记录中有 364 项可分类，其中 runnable 至首次 dispatch 的中位数 4.958 µs、p99 36.667 µs。124 项拒绝包含 89 项未满足成功唤醒条件、32 项边界顺序不符及 3 项 CPU 接续不足。首次 dispatch 到原生等待返回是墙钟区间，可能包含随后切出。首版和将唤醒成功条件显式纳入后的分类样本及实测时长一致。

这是原附件两处丢事件之间一个局部区间的条件分布，不能外推到完整 4,096 项或作为去掉 `yield` 的收益。优先保证下一轮窄窗能覆盖可比的长尾，再用既定门槛验证单变量性能与正确性。本次没有启动 Wine 或录制。两个已保存模型窗口关闭后，Instruments 仍持有索引，关闭没有释放可测的磁盘容量。保留两个保存件和原始附件，重录继续按实际峰值加 20 GiB 判断。

终态复查另发现早先全附件查询 `ktrace -F` 仍有一个挂起的只读进程。核对用户、父 PID 和命令参数后只结束该读者，父管道也退出。原始附件、Instruments 及旧试用 Steam 会话保留。

## 2026-11-29 四线程 InitOnce 完成策略对照

使用同一冻结 F27 及两只原隔离瓶，固定每线程 6,400 万次已初始化的 InitOnce 调用。新夹具用同一 PE 接收两种完成策略。北京时间 02:25 起按预先固定的顺序执行，每格一次，接入交流电，四轮的开始及终态供电均通过检查。个别线程记录末次 QPC 后，`block` 路径直接发完成事件并等待放行，`spin` 路径先以原 U 夹具同样的 `YieldProcessor` 等待四条线程结束计时，再发完成事件。两条路径共用截止时钟，实际反汇编确认 PAUSE 位于末次 QPC 之后。[预声明顺序](/Users/cervantes/Cider/out/r-v1-u-cpu-attribution-20261128/post-qpc-plan-v1.json) · [执行顺序](/Users/cervantes/Cider/out/r-v1-u-cpu-attribution-20261128/post-qpc-run-v1.jsonl)

| 执行顺序 | 同步模式 | 完成策略 | QPC 包络（ms） | 四线程 CPU 合计（ms） |
| --- | --- | --- | ---: | ---: |
| 1 | server | block | 932.479 | 2,816.723 |
| 2 | msync | spin | 1,035.999 | 3,658.848 |
| 3 | server | spin | 866.108 | 3,103.513 |
| 4 | msync | block | 798.952 | 2,483.512 |

包络为四条线程最早 QPC 起点至最晚 QPC 终点。CPU 合计为四条宿主线程的 user 与 system 计数差，包含门交接和完成自旋。已结束计时的线程可能影响仍在计时的线程。实际启动回执、会话、同步环境、PE 摘要、来宾动作计数、宿主线程绑定及两次终态空清点均复算，独立复核一致。原隔离 App 和 XPC 仍保持待命。[原始计数读回](/Users/cervantes/Cider/out/r-v1-u-cpu-attribution-20261128/post-qpc-actual-readback-v1.json)

本批 msync 相对 server 在 block 下墙钟、CPU 合计分别下降 14.3%、11.8%，在 spin 下分别上升 19.6%、17.9%。单次观察中的方向反转表明后续须把完成策略纳入调度对照。核心驻留、频率、轮次顺序及同期主机负载仍未控制。完整 M1 继续沿实际线程级调度取证，保留原 U 组 ±3% 归因门槛。

## 2026-11-29 早期 Instruments 原始跟踪补救

早期原生夹具 PID 96646 的文档 `Untitled` 仍在 Instruments。原附件路径已失效。进程另持有一份 5,030,554,312 字节的 `.ktrace` 临时文件，已通过原生 APFS 写时复制保全。原件与克隆分别流式计算完整 SHA-256，均为 `7a3ce224920b44fd1d0bab350917fa59e53c8acda5e9e5374250a6d28d9019ad`，源 inode 和时戳在读回前后稳定。克隆后的目录仅新增 4 KiB 私有文件数据。临时文件与已失效附件的 inode 不同，后者原始字节已无法比较。[回收记录](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/native-v1-spool-retention-20261129/artifact.json)

按原生进程与绝对时间筛选后，55,291 条局部记录中读到历史夹具的两个内核线程 ID `16557549` 和 `16557550`，八个 CPU 均见调度事件。两个线程、PID 及工作时间窗一致，独立复核确认保全件含该次实际执行。此读回仍使用了 PID 过滤，只对所读局部记录判断丢失。原始跟踪保全与 GUI 模型保存分开记录，两个未保存文档仍在，未回收在用索引。[同轮读回](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/native-v1-spool-retention-20261129/raw-fixture-readback-v1.json)

## 2026-11-29 第二个 Wine 写入区间

同一份 8.43 GB Wine 原始跟踪在首个已检测丢失标记之前还有一对完整的写入起止，覆盖约 397.46 ms。原始扫描触发输出上界后保留该失败，改用 10 段带重叠的短切片。每段解码后按不重叠的绝对时间接合，实际首末写入标记匹配，两个来宾角色仍绑定同一 PID 和宿主内核线程。单段最高 70,233,192 字节，最低实测可用 21,586,862,080 字节，超过 20 GiB 保留量。短切片在退出后回收，原始跟踪、10 段回执和分类结果保留。[切片回执](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/wine-dual-scheduler-pilot-v1/actual-v1/earlier-writer-span-chunks-v2/slices.ndjson) · [新增区间读回](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/wine-dual-scheduler-pilot-v1/actual-v1/earlier-writer-span-chunks-v2/result.json)

952 个落在区间内的样本中，492 个无已记录原生等待的样本和 332 个等待样本可分类。另有 96 个因唤醒未报告成功排除，32 个因调度边界顺序排除。新增区间与既有 838 项无重叠，合计可分类 1,662／4,096 项。两个区间合计 70 项无已记录原生等待且交接至少 50 µs，其中 60 项在 `sched_yield` 内可证实至少一半时间离 CPU。696 个成功匹配等待路径的样本中，runnable 至 dispatch 的 p50 为 4.792 µs、p99 为 29.042 µs。两段均来自同一次运行，跟踪全局的两个丢失报告和 2,434 项未分类状态保留。后续用额外覆盖验证该长尾，再据原性能和正确性门槛决定是否优化 `yield`。[既有区间读回](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/wine-dual-scheduler-pilot-v1/actual-v1/writer-span-census-v2.json)

## 2026-11-29 四线程 InitOnce 的 P 核与 E 核累计时间

使用宿主的 XNU Recount 逐线程接口读取 CPU 时间、指令和周期，按同机 `hw.perflevelN.name` 对应快慢核类别。本机 arm64 采样器已对原生和 Rosetta 子进程实测。空闲前后 CPU 时间增量为零，忙段正计数与相邻 `proc_threadinfo` 相符。错误进程代次和线程 ID 均被拒绝。此私有接口只用于本机诊断，采样绑定实际 PID、出生时间、加载器和四个内核线程 ID。[Apple XNU ABI](https://github.com/apple-oss-distributions/xnu/blob/main/bsd/sys/proc_info_private.h#L180-L208) · [校准回执](/Users/cervantes/Cider/out/r-v1-u-cpu-attribution-20261128/thread-perflevels-calibration-v1.json)

固定相同 PE、两个原 LatePark 瓶和每线程 6,400 万次已初始化 InitOnce。按上一批相反顺序各执行一次。外部计数在放行前和完成标记后获取，分级 CPU 累计和另一组宿主计数均复算。四轮实际 CLI、供电、会话、隔离进程两次空清点通过。[预声明顺序](/Users/cervantes/Cider/out/r-v1-u-cpu-attribution-20261128/post-qpc-perflevels-plan-v1.json) · [分级计数和终态](/Users/cervantes/Cider/out/r-v1-u-cpu-attribution-20261128/post-qpc-perflevels-readback-v1.json)

| 顺序 | 同步模式 | 完成策略 | QPC 包络（ms） | P 核 CPU（ms） | E 核 CPU（ms） |
| --- | --- | --- | ---: | ---: | ---: |
| 1 | msync | block | 516.835 | 1,211.232 | 462.539 |
| 2 | server | spin | 534.489 | 1,391.722 | 530.092 |
| 3 | msync | spin | 530.277 | 1,355.246 | 539.797 |
| 4 | server | block | 612.386 | 1,455.909 | 530.344 |

本批四格的 P 核 CPU 占比为 71.5% 至 73.3%。msync 相对 server 在 block 下墙钟缩短 15.6%，在 spin 下缩短 0.8%，此前 spin 下延长 19.6% 的方向未复现。分级计数包含完成自旋与门交接，反映累计类别时间，无法定位单核心迁移或单独划定 QPC 内部的开销。下一步使用同轮调度边界复核差异，保持原 U 批次的 ±3% 和完整 M1 门槛。

## 2026-11-29 QPC 与外部分级计数的边界

实际 LatePark PE 导入、两瓶 `kernel32.dll`／`kernelbase.dll`／`ntdll.dll` 摘要与 x86-64 Unix `ntdll.so` 反汇编一致。来宾 QPC 通过该路径取得 Rosetta 的 `mach_continuous_time`，转换为 10 MHz。回溯使用前次 Wine 实验后和当前 Rosetta 探针的同一次开机代次。两批观测给出宽 291 ns 的同机偏移区间，另计 QPC 量化后每个端点宽 390 ns。四轮 16 对来宾起止均落在记录的外部闸门和对应内核线程的计数采样之间。首个正式读取因新一批时钟偏移不稳定拒绝，复核保持同一 2 µs 条件并保留第二次实际原始回执。此回溯依赖同次开机内休眠偏移的单调性，后续录制仍需在同一运行前后采新鲜校准。[回溯证据](/Users/cervantes/Cider/out/r-v1-u-cpu-attribution-20261128/post-qpc-time-projection-v1.json)

四轮中，先结束线程到末个线程 QPC 结束的最大墙钟间隔约 100–133 ms。外部 `proc_pidinfo` 只返回目标线程已经累计入账的资源。原生和 Rosetta 定时忙段，以及两种架构固定 8,000 万次无中途时钟调用的循环，都未观察到大于预置 1 ms 的相邻采样过量入账。采样间隔内及较小的迟报仍不能排除，现有 P／E 累计量也不能分配给特定循环或自旋。固定循环首试触及 100 条采样上限，修正容量并保持同一时间上限后两种架构通过。后续保留真实调度转换以及每条线程的 QPC 结束边界。[XNU 远程线程累计路径](https://github.com/apple-oss-distributions/xnu/blob/main/osfmk/kern/recount.c#L1173-L1188) · [固定循环读回](/Users/cervantes/Cider/out/r-v1-u-cpu-attribution-20261128/thread-perflevels-fixed-loop-freshness-v1.json)

## 2026-11-29 命令行原始跟踪保全与阶段读回

先用已保存的原生跟踪复验阶段判读。约 152.042 µs 的抢占窗开头，判读保留了 CPU 6 上一次驻留至 `MACH_DISPATCH` 的末尾 1,750 ns，窗内未见该线程重新切入。把判读扩至完整忙段，P 核驻留约 127.515–127.614 ms，E 核驻留约 41.431–41.440 ms。夹具独立读取的线程 CPU 累计为 164.924 ms。调度区间由切入至下一次切出累加，和线程 CPU 累计采用不同边界与记账口径。[历史原生记录复验](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/dispatch-phase-native-readback-v1.json)

新一轮命令行 `xctrace` 以实际开始通知放行同一原生夹具 PID 22117，两个内核线程完成，夹具退出 0。配置录制上限为 2 秒。以此前三次同类命令行录制的最大观测下降 3,333,529,600 字节加 128 MiB 入场，实测初始空闲 24,988,135,424 字节。此次建模时监测到空闲低于 20 GiB，控制器停止新录制器，进程退出 `-9`，模型未完成。起止可用容量相差 4,887,318,528 字节，含同卷同期写入，已经超过入场估计。完整建模路线需要按此次更大的下降值重估，当前证据不能给出其峰值上限。[录制实测](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/native-cli-spool-v1/result.json) · [容量监测](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/native-cli-spool-v1/spool-retention.json)

新录制器在建模期间曾以只读 FD 27 持有原始临时跟踪。录制器停止后，同一 inode 仍由共享服务持有，源文件身份及大小在完整读回前后稳定。APFS 克隆与源文件完整 SHA-256 均为 `49f77420a0e9ca9e5991fefdeb1c7dd0a46894f8eecb6b1fde71989673687c03`，长 1,331,437,472 字节。初步按 PID 筛选读回两个线程。随后以无 PID 过滤方式读回调度和已知丢事件标记，等待、忙段及其合并窗均通过八个 CPU 前后切换接续检查。在这三个判定窗内未见已识别的丢失、回退或过期标记。忙线程 P 核调度驻留约 181.706–181.728 ms，E 核约 5.341 ms，独立线程 CPU 累计为 184.686 ms。该结果覆盖本轮两个原生夹具线程及其工作窗。四线程 Wine 同轮 QPC 取证仍待执行。[原始跟踪克隆](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/native-cli-spool-v1/raw-copy-after-stop.json) · [全 CPU 读回](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/native-cli-spool-v1/raw-full-dispatch-readback-v1.json)

只清除已退出的新 CLI 专用目录中冻结清单内的 132 个可重建索引文件，实测净回收 3,539,648,512 字节，终态可用约 22.01 GiB。终态独立核对原始跟踪、克隆、未完成模型及其他保留项。后续应在短录制结束后优先保全稳定的原始跟踪，再结束所拥有的 CLI 建模进程，以单独测量这条路径的空间消耗。任何容量保护或监测失败都保留为未通过，原始件可继续离线判读。待实际峰值和 20 GiB 储备满足后，再对接同轮四线程 Wine／QPC。两份既有未保存 Instruments 文档仍保留。[临时索引清理回执](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/native-cli-spool-v1/index-retirement-v1/result.json)

原始跟踪优先的控制器已通过源规则、系统 Python 3.9 语法和独立复审。以自有短进程持有描述符，使用 `lsof` 的实际输出验证只读描述符定位、APFS 克隆、源和克隆的完整摘要及只结束本轮持有者。另验证已有路径、读写描述符和低水位拒绝。该入口等待短录制结束，见只读且稳定的临时跟踪即克隆，然后结束本轮 CLI 并对固定源描述符验摘要，无需等建模完成。采用上轮建模早期观测下降 1,962,434,560 字节加 512 MiB 的暂估。旧采样没有同时记录 FD 或各阶段峰值，仍待原生实测。预检门槛为 23,974,141,952 字节，包含 20 GiB 储备。实测约 23.65 GB 可用，预检拒绝，未录制或启动 Wine。两份大的派生 XML 与现有压缩路径产生的 provenance 不匹配，保留原件，没有重试替换。[执行入口](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/record_raw_first_native_v1.py)

## 2026-11-29 原始跟踪优先的实机验证

沿用已审查的 APFS 透明压缩方法，只处理四棵构建输出 `dlls`／`libs` 内可压缩的 `.o` 与 `.a`。冻结 1,500 个新候选，完成 1,459 个即达到容量目标。文件留在原路径，逻辑字节、权限、所有者、创建和修改时间、ACL 与扩展属性通过读回，inode 和 ctime 的变化留在账本。实际净回收 471,937,024 字节，结束时可用 24,121,159,680 字节。独立复核全部终态身份与 4,377 条执行记录，并在四棵树分别抽样重算摘要。未修改源代码、原始跟踪、瓶子和历史快照。[压缩回执](/Users/cervantes/Cider/out/hyp-space-20261114/build-object-apfs-compression-v2/result.json)

入场后执行一次 2 秒上限的原生夹具录制。实际开始通知放行 PID 55184，原生两线程完成，夹具正常退出。新录制器 PID 55185 通过 FD 27 持有只读临时跟踪。控制器先克隆 1,044,407,944 字节，再按计划结束本轮录制器并核对固定源和克隆的完整 SHA-256，均为 `16a859dc35a58df1fd75beb40888cff66767e539cdeeb4d73e66f985b2023072`。此次在模型保存前完成保全，录制器按计划退出 `-9`，模型未完成。最低采样空闲为 23,061,352,448 字节，较入场下降 1,059,581,952 字节，保留 20 GiB。两条工作窗及约 200.074 ms 合并窗均通过无 PID 过滤的八 CPU 切换接续检查，窗内未见已知损失标记。已独立复核该原生工作区间和终态。[录制回执](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/native-cli-raw-first-v1/result.json) · [全 CPU 读回](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/native-cli-raw-first-v1/raw-first-full-dispatch.json)

两次原生 CLI 保全件的写入标记跨度为 1.290 和 1.730 秒，相应原始字节为 1.04 和 1.33 GB。此前 GUI 的 Wine 附件为 8.43 GB，Trace Info 首末跨度约 13.313 秒，含两个丢失报告。四线程历史同条件包络最长 1.036 秒。原生原始字节与标记跨度之比最高约 0.81 GB/s，非工作跨度最长约 1.530 秒。据此估算固定 6,400 万次的四线程负载需要 2.08 GB 原始跟踪。计入沿用的 512 MiB 录制余量、128 MiB Wine 执行预算与 20 GiB 储备，当前暂估门槛为 24,222,944,282 字节，实测还差约 1.15 GB。实际吞吐可能受其他进程和轮次影响，原生 1.06 GB 降幅不能代替 Wine 峰值。先按实际容量复核，后续只附加已就绪的隔离 Wine 进程，分别保全四线程起止和完成策略，维持完整 M1 的原判定。本轮未启动 Wine。[写入跨度](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/raw-capture-trace-info-spans-v1.json) · [四线程容量暂估](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/four-thread-raw-capacity-v1.json)

## 2026-11-29 四线程 Wine 原始录制接入

在既有隔离 LatePark 入口接入原始跟踪优先录制。首轮固定 `msync`／`block` 与原 6,400 万次 InitOnce 夹具。录制前从真实启动审计核对实际加载器与隔离瓶，绑定宿主 PID、出生时刻和四个内核线程 ID。实际附加前再次核对身份及磁盘，收到录制通知后再清点同一组线程才放行。四线程结束计时后保留约 75 ms 调度尾部，再只向本轮 `xctrace` 发送停止请求。保全只读原始跟踪后结束录制器，固定源与克隆同摘要才记录成功。Rosetta 时钟在同一轮前后各采一次，并以宿主放行和完成标记约束四个来宾 QPC 起止。[录制入口](/Users/cervantes/Cider/out/r-v1-u-cpu-attribution-20261128/run_post_qpc_trace_v1.py)

读回以四条线程最早开始至最晚结束作为八 CPU 接续检查窗，再分别求每条线程的循环内驻留及其 QPC 结束至最后一条线程结束之间的驻留下界和上界。相同 QPC tick 保留可能的上界。由调度切换得到的驻留与外部线程 CPU 计数分别保存，后者含附加与收尾的等候区间。历史实际 CLI、会话和 Wine 结束记录通过读回，四个历史 QPC 区间复算一致。受控独立进程复验了 Darwin 通知、仅本轮进程停止和克隆校验，附加前及放行前的错误身份均被拒绝。已通过源规则、语法检查与独立复审。这些是接线和读回验证，正式判定仍须实际 Wine 原始跟踪。[阶段读回](/Users/cervantes/Cider/out/r-v1-u-cpu-attribution-20261128/read_post_qpc_trace_v1.py)

## 2026-11-29 四线程 Wine 同轮调度实测

仅清理项目和私有编译测试中可重建的 9,888 个 PCM、SDK stat、编译中间对象和索引记录。文件类型、原身份和 SHA-256 逐件复验，独立核对 19,776 条操作记录及实际缺席。净释放 1,202,368,512 字节，结束时可用 24,250,540,032 字节。其后复测满足四线程入场。构建产品、引擎、原始测试数据、瓶子和存档均保留。[清理回执](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/project-build-cache-retirement-v1/result.json)

隔离 F27 `msync`／`block` 瓶实际运行固定夹具，四条线程各完成 6,400 万次 InitOnce。启动审计、PID 58915 及出生时间、四个内核线程 ID、来宾完成标记及终态空清点均匹配。CLI 退出 0，前后均为交流电。新 `xctrace` 从其只读 FD 28 克隆 2,324,882,144 字节，源与克隆完整 SHA-256 为 `d9bba51b0b198e053e7b2cacc14609926c7258420e9c68789d1b721f65ab0e27`。只结束本轮录制器，按计划退出 `-9`，已保留原始跟踪，未等模型完成。实际附加至最低采样空闲下降 2,338,963,456 字节，最低空闲为 21,892,960,256 字节，保留 20 GiB。[来宾终态](/Users/cervantes/Cider/out/r-v1-u-cpu-attribution-20261128/post-qpc-trace-v1-msync-block/result.json) · [录制回执](/Users/cervantes/Cider/out/r-v1-u-cpu-attribution-20261128/post-qpc-trace-v1-msync-block/scheduler/capture.json)

首版全子类读回触发通用行数或行长上限，保留该次离线失败。新版只读 `MACH_DISPATCH` 和三类已知丢失、回退、过期标记，使用实际原生裁剪验证兼容，并在旧 Wine 原件中读回两个已知丢失标记，时戳与原清单完全相同。实际 Wine 的四条 QPC 起止端点各宽 308 ns，均在实际闸门之间。约 1,021.909 ms 的合并窗通过八 CPU 前后切换接续核对，窗内未见已知丢失标记。循环内四线程调度驻留合计 P 核约 2,175.184–2,175.187 ms，E 核约 1,179.976 ms。最早结束至最后结束相隔约 156.906 ms，任一线程在自己 QPC 结束至最后结束的驻留上界为 82.958 µs。外部线程累计 CPU 合计为 3,319.526 ms，使用独立记账口径。[调度读回](/Users/cervantes/Cider/out/r-v1-u-cpu-attribution-20261128/post-qpc-trace-v1-msync-block/phase-scheduler-readback.json) · [数值汇总](/Users/cervantes/Cider/out/r-v1-u-cpu-attribution-20261128/post-qpc-trace-v1-msync-block/phase-scheduler-summary.json)

独立复核通过。当前通过的是 `msync`／`block` 一格的调度取证。后续先做同负载 `server`／`block` 配对，再核完成策略的影响。本轮保全后可用约 21.90 GB，后续录制需重新核对相同储备及 Wine 实际占用。原 U 组判定、完整 M1 和候选采用仍按各自门槛验收。

## 2026-11-29 工作窗内逐核拆分与 server 配对准备

从保全的 `msync`／`block` 原始跟踪再次按八个 CPU 读回切换，起止括取和 P／E 调度驻留下界与前次结果逐项一致。以下计算只取每条 QPC 循环的确定内区间，未驻留区间按已验证的切换序列取补集。[逐核读回](/Users/cervantes/Cider/out/r-v1-u-cpu-attribution-20261128/post-qpc-trace-v1-msync-block/loop-occupancy-by-core-v1.json)

| 工作线程 | QPC 内区间（ms） | 未驻留时间合计（ms） | 最长单段（ms） |
| --- | ---: | ---: | ---: |
| `once-0` | 1,008.977 | 103.840 | 0.359 |
| `once-1` | 1,021.834 | 106.999 | 0.446 |
| `once-2` | 864.981 | 104.250 | 0.465 |
| `once-3` | 876.191 | 101.733 | 1.116 |

本轮最慢的 `once-1` 与最快的 `once-2` 的 QPC 内区间相差 156.853 ms，未驻留时间相差 2.749 ms，调度驻留时间相差约 154.104 ms。只有 `once-3` 有一段可证实的未驻留区间达到 1 ms。这些区间只说明调度驻留，当前证据未区分阻塞、抢占及具体原因，也未测每核频率或指令退休。配对时应比较循环内驻留、未驻留及每核分布，并保留不同轮次的负载条件。

对两只隔离瓶实际的 `kernel32.dll`、`kernelbase.dll` 和 `ntdll.dll` 重算摘要，逐项等于对应的 F27 安装件。实际夹具从 `KERNEL32.dll` 导入 `InitOnceExecuteOnce`，经过转发、`kernelbase` 导入表和 `ntdll`。`RtlRunOnceBeginInitialize.part.0` 在已初始化状态 2 读取上下文并返回成功。`RtlRunOnceExecuteOnce` 接到该返回值走直接退出分支，初始化中的 `ZwWaitForKeyedEvent` 在另一条状态分支。两模式冻结字节中的已初始化路径一致。这是实际 PE 字节的静态证据，模式对宿主调度和吞吐的影响仍须实际配对。[二进制路径与摘要](/Users/cervantes/Cider/out/r-v1-u-cpu-attribution-20261128/f27-initonce-completed-path-v1.json)

`server`／`block` 入口复用原 6,400 万次夹具和录制控制器，单独绑定 `server` 隔离瓶及输出目录。历史实际 `server` 的 CLI、会话和来宾完成日志通过同一验证，配对读回拒绝用已完成的 `msync` 回执充当 `server`。可用约 21.92 GB，较原 24.22 GB 暂估门槛仍差约 2.31 GB，当前没有启动本次配对。下一项继续正式的 `server`／`block` 同轮实测，完整 M1 和默认采用判定保持。[配对入口](/Users/cervantes/Cider/out/r-v1-u-cpu-attribution-20261128/run_server_block_trace.py) · [配对读回](/Users/cervantes/Cider/out/r-v1-u-cpu-attribution-20261128/read_server_block_trace.py)

## 2026-11-29 msync 循环切出时的线程状态

按公开 XNU 的 `MACH_DISPATCH` 参数解释旧线程 ID、切出原因和状态。本机 Darwin 25.6.0 保留的原生对照中，等待线程获得一对完整的现场标记。`MACH_BLOCK` 后切出时状态为 `0x1`，随后收到 `MACH_MKRUNNABLE` 并切入，完整离 CPU 区间为 82.639 ms。同轮忙线程有 8,890 个完整间隔，切出时均为 `0x4`。该对照核实本机记录的状态字段方向，公开代码与本机内核的版本边界仍保留。[XNU 调度记录](https://github.com/apple-oss-distributions/xnu/blob/main/osfmk/kern/sched_prim.c#L3299-L3355) · [线程状态位](https://github.com/apple-oss-distributions/xnu/blob/main/osfmk/kern/thread.h#L479-L492) · [原生对照读回](/Users/cervantes/Cider/out/r-v1-u-cpu-attribution-20261128/native-switchout-control-v1.json)

在已通过八 CPU 接续和已知丢失标记核对的 Wine `msync`／`block` 跟踪中，用同一目标内核线程、CPU 和时戳把切出记录绑定到完整间隔。四线程 QPC 循环确定内区间共有 77,899 段完整离 CPU 间隔，逐线程时长与上一节的未驻留时间核对一致，合计 416.822 ms。所有这些切出状态为 `0x4`，原因都带公开 XNU 定义的抢占位 `AST_PREEMPT`。没有对应的阻塞与重新就绪配对。证据限定在实际切出时刻和本次可覆盖区间，后续继续用相同方法比较 `server`／`block` 和完成自旋对照。全线程时长之和分开于单轮墙钟。没有新启动 Wine 或更改引擎。[切出原因位](https://github.com/apple-oss-distributions/xnu/blob/main/osfmk/kern/ast.h#L99-L128) · [Wine 实际分布](/Users/cervantes/Cider/out/r-v1-u-cpu-attribution-20261128/post-qpc-trace-v1-msync-block/loop-switchout-state-v1.json)

录制容量复查仍约 21.92 GB。最新 2.32 GB 跟踪的两份项目路径在 APFS 上没有私有数据块，共享服务仍持有同批原始临时文件。单独压缩项目两份路径不会释放仍被源文件持有的数据，还会占用暂存空间。本轮仅做只读核对，保留两份未保存的 Instruments 文档及所有原始数据。`server` 配对与完整 M1 待后续实机。

## 2026-11-29 四线程完成策略的同轮调度对照

用户授权清理后，`server`／`block` 首次入场在开录前失败。一批 Rosetta 时钟的偏移界宽 3,208 ns，超过原 2,000 ns 判据。隔离夹具已启动并绑定四条线程，工作闸门未放行，`xctrace` 未启动。指定瓶停止、CLI 回收及进程双空通过。旧失败回执的 server 锁检查字段保留原值，后续入场另行实读锁为空闲。新控制器对每个端点最多保留三批，只有单批精度拒绝才重采，整轮偏移上限及前后对齐判定保持。实际四格的八个端点均首批通过。[首次失败](/Users/cervantes/Cider/out/r-v1-u-cpu-attribution-20261128/post-qpc-trace-v1-server-block/scheduler/capture.json) · [首次回收](/Users/cervantes/Cider/out/r-v1-u-cpu-attribution-20261128/post-qpc-trace-v1-server-block/cleanup.json)

先完成 `server`／`block`，再预先固定 `msync`／`block`、`msync`／`spin`、`server`／`spin` 三次的顺序。四格沿用同一 F27、原隔离瓶、同一 PE 和每线程 6,400 万次已初始化 InitOnce。实际启动审计、四条内核线程、CLI 退出 0、前后交流供电及八 CPU 切换接续均通过。最后两只指定瓶的 server 锁均为空闲。保全原始跟踪共 6,309,074,152 字节，四格各只保留原始记录，建模进程均按计划中断。后续三格前后在宿主机分别抽样，读到 CPU 空闲 70.29% 和 72.44%，为录制外的瞬态观察。[后续三格顺序](/Users/cervantes/Cider/out/r-v1-u-cpu-attribution-20261128/post-qpc-trace-v2-completion-order.json) · [四格完整回执](/Users/cervantes/Cider/out/r-v1-u-cpu-attribution-20261128/post-qpc-trace-v2-four-cell-summary.json)

| 模式及完成策略 | QPC 包络（ms） | 循环内四线程 P 核驻留（ms） | E 核驻留（ms） | 各自结束至最晚结束的累计驻留（ms） |
| --- | ---: | ---: | ---: | ---: |
| `server`／`block` | 778.377 | 1,336.622 | 991.677 | 0.275 |
| `msync`／`block` | 823.484 | 1,635.232 | 1,021.601 | 0.149 |
| `msync`／`spin` | 602.406 | 1,222.623 | 640.536 | 312.845 |
| `server`／`spin` | 779.243 | 1,434.399 | 956.668 | 412.271 |

最后一列为四线程各自末次 QPC 至同轮最晚末次 QPC 的调度驻留之和，包含完成策略区间的运行。该量在阻塞组低于 0.28 ms，在自旋组为 313–412 ms。此批 `msync` 相对 `server` 的 QPC 包络，阻塞组长 5.80%，自旋组短 22.69%。阻塞组 `msync` 的循环内四线程未驻留时间较 `server` 少约 166.15 ms，调度驻留多约 328.53 ms。`server`／`block` 与 `msync`／`spin` 的循环内分别有 1 段和 4 段符合已观测的真实等待配对。两格其余已分类完整间隔及另两格均为切出时仍可运行。每格一次只用于定位完成策略与宿主调度的影响范围。录制开销、每核频率和试次间负载仍需控制，现有差值不用于正式 U 组 ±3% 或候选采用。[状态及相位判读入口](/Users/cervantes/Cider/out/r-v1-u-cpu-attribution-20261128/read_qpc_trace_v2.py)

## 2026-11-29 同负载无录制反序对照

按预先固定的反序在同一 F27 和两只原隔离瓶再做一次 `server`／`spin`、`msync`／`spin`、`msync`／`block`、`server`／`block`。沿用四线程同 PE 和每条 6,400 万次 InitOnce，去掉 System Trace，保留来宾 QPC 和外部线程前后 CPU 采样。四次 CLI 均退出 0，逐次绑定 CLI 回执、会话、两道来宾标记及四线程真实完成数，均为交流电，终态进程清点和两只瓶的 server 锁空闲。没有新原始系统跟踪。[预声明反序](/Users/cervantes/Cider/out/r-v1-u-cpu-attribution-20261128/post-qpc-completion-untraced-v2-order.json) · [实际读回](/Users/cervantes/Cider/out/r-v1-u-cpu-attribution-20261128/post-qpc-completion-untraced-v2-summary.json)

| 执行顺序 | 模式及完成策略 | QPC 包络（ms） | 外部四线程 CPU 合计（ms） |
| ---: | --- | ---: | ---: |
| 1 | `server`／`spin` | 571.462 | 2,056.959 |
| 2 | `msync`／`spin` | 635.000 | 2,190.990 |
| 3 | `msync`／`block` | 487.350 | 1,626.252 |
| 4 | `server`／`block` | 605.136 | 1,999.364 |

本批 `msync` 相对 `server` 的墙钟在阻塞组短 19.46%，在自旋组长 11.12%。两组的差值方向均与前一批带录制的结果相反。本轮同时改变了录制与顺序，试次时段和宿主负载也未固定，差异无法单独归因于 System Trace。下一步在同一无录制条件下以成对交错的顺序、记录分级驻留和宿主负载核对可重复性，再按原 U 门槛评估。原 U 组 8／15 越界记录、完整 M1 和候选采用条件保留。

## 2026-11-29 无录制交错配对与分级计数

冻结四个相邻配对，每种完成策略各做两对，模式顺序正反各一次。八次实际运行使用同一 F27、同一 PE 和两只已核对的隔离瓶，四线程各完成 6,400 万次已初始化 InitOnce。全部 CLI 退出 0，首末交流电、实际会话和来宾标记均核对，最终两个 server 锁均为空闲。无 System Trace；使用已校验的逐线程分级计数，读取放行前与完成后累计量。宿主 Mach CPU tick 另取放行前后的包围窗和启动前／退出后的 250 ms 近邻窗，全机工作窗含夹具负载。[固定顺序](/Users/cervantes/Cider/out/r-v1-u-cpu-attribution-20261128/post-qpc-interleaved-v1-order.json) · [八轮读回](/Users/cervantes/Cider/out/r-v1-u-cpu-attribution-20261128/post-qpc-interleaved-v1-summary.json)

| 配对 | 完成策略 | 模式顺序 | `msync` 相对 `server` 的 QPC 包络变化 | 外部 CPU 合计变化 |
| ---: | --- | --- | ---: | ---: |
| 1 | `block` | `server` → `msync` | −0.27% | −0.52% |
| 2 | `spin` | `msync` → `server` | +0.04% | −0.08% |
| 3 | `block` | `msync` → `server` | +45.36% | +45.93% |
| 4 | `spin` | `server` → `msync` | +1.15% | +0.75% |

第三对的 `msync` 四线程均变慢，QPC 包络为 724.212 对 498.229 ms，同批第一对的 `msync` 为 502.529 ms。慢轮与其同对 `server` 的 P 核 CPU 时间占比分别为 72.70% 与 72.51%，工作包围窗全机忙比例为 62.80% 与 62.11%。外部累计中，慢轮 P 核指令多 7.66%，每条指令的周期多 35.89%。E 核指令多 45.35%，每条指令的周期差约 −0.30%。两类核的计数周期与各自 CPU 时间之比相近。此处是线程前后门之间的累计量，包含交接与完成策略开销，不能定位到具体 InitOnce 指令区间或直接量出硬件频率。两对自旋的墙钟差都在本诊断的 1.16% 以内，本轮阻塞慢轮单独保留。[慢轮逐线程拆分](/Users/cervantes/Cider/out/r-v1-u-cpu-attribution-20261128/post-qpc-interleaved-v1-block-anomaly.json)

此次把后续调查缩到阻塞慢轮的额外指令与 P 核周期成本。先保留 6,400 万次工作量及无录制条件，在不停止工作线程的情况下增加循环区段与宿主计数的对应，确认慢轮差异出现在哪个工作区段。正式 U ±3% 与完整 M1 按原门槛验收。

## 2026-11-29 慢轮分段定位与反序对照

用独立新 PE 在同一 F27 和两只隔离瓶中测试阻塞完成策略。每条线程保持 6,400 万次已初始化 InitOnce，分作四段，每段 1,600 万次，中间只读三个额外 QPC。分段记录由来宾主线程在四条线程完成计时后单独写出，工作线程中途不等待或写文件。首批先跑仅记时的 `server`、`msync`，再反向跑宿主采样的 `msync`、`server`。第二批将四格顺序完全反转，保持同一 PE、原隔离路径、交流供电和无 System Trace。两批的来宾分段原文件、首尾 QPC、四线程身份与次数、CLI 及会话均按原件复算，退出后两只瓶的 server 锁均为空闲。[首批顺序](/Users/cervantes/Cider/out/r-v1-u-cpu-attribution-20261128/post-qpc-segmented-v1-order.json) · [反序顺序](/Users/cervantes/Cider/out/r-v1-u-cpu-attribution-20261128/post-qpc-segmented-reverse-v1-order.json)

| 批次 | 观察方式 | `server` QPC 包络（ms） | `msync` QPC 包络（ms） | `msync` 相对耗时 |
| --- | --- | ---: | ---: | ---: |
| 第一批 | 仅记时 | 504.241 | 498.990 | −1.04% |
| 第一批 | 宿主逐线程采样 | 514.063 | 739.059 | +43.77% |
| 反序批 | 仅记时 | 500.330 | 504.486 | +0.83% |
| 反序批 | 宿主逐线程采样 | 767.500 | 600.891 | −21.71% |

首批有采样时，`msync` 四条线程从第一段起均变慢。按同一角色对应四段，全部 16 个墙钟段长增加 35.53%–61.28%。反序批的慢侧换成 `server`，同一角色对照的 16 段均显示该方向。宿主读数只取同一线程、同一段的确定内区间里完整包围住的相邻两次读数，越过段边界及收尾的样本排除。两批有采样的慢侧在各段可配对 P 核计数片段中，每条指令的计数周期均较高。首批末段只匹配两条线程，反序批每段均匹配四条。两段之间的采样未覆盖全部工作时间，记录的周期比值仅描述所读片段。[首批逐段结果](/Users/cervantes/Cider/out/r-v1-u-cpu-attribution-20261128/post-qpc-segmented-v1-summary.json) · [反序逐段结果](/Users/cervantes/Cider/out/r-v1-u-cpu-attribution-20261128/post-qpc-segmented-reverse-v1-summary.json)

现有采样入口以 40 ms 为名义间隔，每次读数都启动一个短命 arm64 采样进程。仅记时两对接近持平，两批采样对较慢的均为先运行的一侧。两批时段与顺序同时变化，仍需区分先后效应和采样影响。反序首轮第一批时钟校准宽 5,542 ns，按原 2,000 ns 判据拒绝，保留原件并用第二批校准通过。下一项对比单次启动、循环中复用同一进程的宿主计数器与仅记时控制，区分采样进程启动负载和工作线程表现，保留真实异常。完整 M1 和正式 U ±3% 条件保持。

## 2026-11-29 常驻采样与仅记时交错实测

复用已有 arm64 采样器的线程读数，常驻版在每轮放行前启动一个直接子进程。每次请求仍核对目标 PID、出生、加载器和四条线程，响应按同一 `CLOCK_UPTIME_RAW` 请求窗绑定，结束后只回收本轮采样器。原生四线程夹具通过实际重复读数、错误 PID 代次和无效 TID 对照。八个 Wine 格子沿用同一 PE、两只隔离瓶、阻塞完成和每线程四段各 1,600 万次。仅记时和常驻采样各有两对，对内模式顺序正反各一。实际会话、原瓶分段文件和 PE 摘要、QPC 端点、供电和退出均已复核，两只 server 锁均空闲。四个常驻采样进程共返回 46 份新读数，实查均已退出。请求往返中位数约 131 µs，最大约 180.4 µs。工作线程仍持续运行。保留的计数差只覆盖同一线程同一段内两次读取之间的局部区间。[预声明](/Users/cervantes/Cider/out/r-v1-u-cpu-attribution-20261128/post-qpc-resident-v1-order.json) · [八轮原始读回](/Users/cervantes/Cider/out/r-v1-u-cpu-attribution-20261128/post-qpc-resident-v1-summary.json)

| 配对 | 测量方式 | 模式顺序 | `server` QPC 包络（ms） | `msync` QPC 包络（ms） | `msync` 相对耗时 |
| ---: | --- | --- | ---: | ---: | ---: |
| 1 | 仅记时 | `server` → `msync` | 504.205 | 728.531 | +44.49% |
| 2 | 常驻采样 | `msync` → `server` | 507.066 | 508.625 | +0.31% |
| 3 | 仅记时 | `msync` → `server` | 727.140 | 896.847 | +23.34% |
| 4 | 常驻采样 | `server` → `msync` | 608.100 | 503.413 | −17.22% |

慢轮在仅记时条件也复现，且两类同步瓶都实际出现约 727 ms 以上的包络。常驻方案移除了工作窗内反复启动子进程，仍有内核读取、管道往返和控制器轮询。两类样本覆盖的时段不同，继续保留真实慢轮与顺序差异。已复查原 U 组 `once` 的四线程单元为每线程每批 6,400 万次、每轮四批，热身复用同一组工作线程，主线程参与计量。下一项沿用该工作量和热身，用同一夹具对照末端完成屏障，工作期间不采样，保持原 U ±3% 与完整 M1 门槛。[相邻配对和请求耗时](/Users/cervantes/Cider/out/r-v1-u-cpu-attribution-20261128/post-qpc-resident-v1-comparison.json) · [原 U 组固定队列](/Users/cervantes/Cider/out/sync-user-bench-20261024/performance-protocol-v1.json)

## 2026-11-29 原 U 负载的完成屏障对照

用独立诊断 PE 保留原 U 组四线程 `once` 负载。每个 Wine 进程完成四批热身和四批测量，线程 0 由主线程承担，每批热身后的工作线程复用。每线程热身 262,144 次，每线程每个测量批 6,400 万次。相同 PE 在 QPC 结束后选择原自旋屏障或阻塞屏障，其余原计数与判定沿用，每个阶段使用独立事件并在工作线程退出后关闭。四个相邻配对中每种策略正序、反序各一次，八轮每进程均通过原 validator 的 105 项检查，CLI 退出 0，交流电与两只私有瓶的终态空闲均复验。没有宿主计数采样和 System Trace。[顺序](/Users/cervantes/Cider/out/sync-user-bench-finish-20261129/order.json) · [实际逐批读回](/Users/cervantes/Cider/out/sync-user-bench-finish-20261129/comparison.json)

| 配对 | 完成策略 | 模式顺序 | `msync` 相对 `server` 的耗时变化 |
| ---: | --- | --- | ---: |
| 1 | 自旋 | `server` → `msync` | +53.31% |
| 2 | 阻塞 | `msync` → `server` | +20.13% |
| 3 | 自旋 | `msync` → `server` | −34.84% |
| 4 | 阻塞 | `server` → `msync` | +28.22% |

每进程四个测量批的极差为其均值的 0.88%–3.19%，八个进程的四批均值横跨 423.75–656.32 ms。同一相邻配对的四个逐批差方向一致。当前观测表明主要差异出现在进程之间，仍有宿主时段、负载与启动状态无法分离。保持原 U ±3% 和完整 M1 判定。

## 2026-11-29 同一 Wine 进程内交替完成屏障

用另一份独立诊断 PE 在同一进程内交替自旋和阻塞，每种同步模式各做两轮，分别从自旋和阻塞开始。每轮仍为原 U 四批热身和四批测量，四线程每测量批各执行 6,400 万次。仅在已完成线程退出和事件关闭之后切换下一批的策略，保存热身和测量各自的策略标记。四轮原日志、实际会话、预声明顺序和逐批计数复验通过，CLI 均退出 0，两只隔离瓶的 server 锁实查空闲。运行期间不用宿主采样或 System Trace。[预声明](/Users/cervantes/Cider/out/sync-user-bench-finish-20261129/mixed-order.json) · [逐批结果](/Users/cervantes/Cider/out/sync-user-bench-finish-20261129/mixed-comparison.json)

| 进程 | 同步模式 | 首批策略 | 自旋两批均值（ms） | 阻塞两批均值（ms） | 同进程阻塞相对自旋 |
| ---: | --- | --- | ---: | ---: | ---: |
| 1 | `server` | 自旋 | 425.039 | 423.485 | −0.37% |
| 2 | `msync` | 阻塞 | 426.041 | 422.844 | −0.75% |
| 3 | `msync` | 自旋 | 682.766 | 653.585 | −4.27% |
| 4 | `server` | 阻塞 | 422.198 | 431.254 | +2.14% |

同一进程切策略没有重现跨进程的几十个百分点差异。同步模式相同的第 2 与第 3 个独立进程，四批均值分别约 424.442 ms 与 668.176 ms。下一步在同一 Wine 进程、同一组工作线程中对照独立的纯计算负载与 InitOnce，查看慢档是连带影响本地计算还是集中在 InitOnce 路径。进程启动和不同时段的宿主条件仍需取证，原正式 U 与完整 M1 判定保持。

## 2026-11-29 同进程整数对照与 InitOnce 快路径候选

八轮使用同一诊断 PE、独立原 F27 `server`／`msync` 瓶及原 U 四批热身和四批测量。每批同一四线程分别执行纯寄存器整数乘加与原 InitOnce 工作。两个区间各执行每线程 6,400 万次，按两种顺序配对并对调模式先后。32 组两种负载的 QPC 包络均严格分离，最小间隔 15.4 µs，四条整数序列的结果由独立算法复算一致。原 validator、CLI 退出 0、来宾会话、工作计数及双瓶终态均经过独立复核。各进程四批平均耗时，整数循环为 90.679–92.808 ms，InitOnce 为 424.646–798.855 ms。当前差异集中在 InitOnce 负载及其执行条件上，仍需区分路径与宿主因素。整数参考为较短的不同指令负载。未用宿主逐线程采样或 System Trace。[八轮与逐批原始读回](/Users/cervantes/Cider/out/sync-user-bench-finish-20261129/compute-comparison.json)

据实装 PE 的快路径指令，在隔离候选中只改 `RtlRunOnceExecuteOnce`。入口 acquire 读到状态 2 后沿用原掩码和可选上下文回填，直接返回 `STATUS_SUCCESS`，省去一次内部初始化调用。状态 0、1、3 保留原路径，代价是这些分支多一次 acquire 读取，并有少量代码增长。按冻结 Makefile 的准确对象命令，在私有输出目录重编 i386 和 x86_64 基线 `sync.o`，两份与 F27 原件 SHA-256 相同。两份候选对象的 `.text` 差异均限于该函数，双位宽反汇编确认完成态跳过原内部调用，回调及等待分支保留。[候选补丁](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/initonce-completed-fast-path.patch) · [对象复现](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/object-build.json)

两种位宽的基线 `ntdll.dll` 已私下复链到实际安装的 F27 摘要。替换单个候选 `sync.o` 后均完成链接，i386 原 1,500 项和 x86_64 原 1,479 项导出名称、序号及转发保持一致。候选尚待隔离安装和实际性能。验收先复核首次初始化、并发等待、失败后重试及已完成时的可选上下文，再同冻结 F27 比较真实双位宽运行与性能。回退使用原 F27 DLL 或已封存的原引擎，通过前候选保持非默认。正式 U 和完整 M1 判定保持。[双位宽链接回执](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/linked-dlls.json)

## 2026-11-29 InitOnce 候选隔离安装与回归

在新私有 Cider 数据根经常规入口安装两个非默认引擎 `cider-lab-initonce-baseline-20261129-x86_64` 和 `cider-lab-initonce-candidate-20261129-x86_64`。按 F27 的 5,220 项清单核对两套安装，候选的 PE32 和 PE32+ `ntdll.dll` 分别为 `4bc4aaf03454e5fed65042d9fe8acd83bfa413d6917ebdfd6974141b48a3bf42` 和 `31f626b2b2973e25a4f559ec7d8e58c72c3e237148fc2f37955a7f394a0d0916`。两个空瓶固定到各自引擎。实测 `wineboot` 会话均为 `msync`，瓶内两份 PE 与引擎匹配。首轮目录名触发旧清点工具的范围检查，在提交命令前退出。换用规范私有根后基线瓶创建成功，回执读取时因配置省略默认同步字段而报错。之后用原创建回执、配置和实际 `wineboot` 会话恢复该轮读回，只新建候选瓶。历史失败记录均保留。[首轮回执](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/private-lab/provision/result.json) · [隔离安装记录](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/provision/result.json) · [双瓶确认](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/provision-v3/result.json)

两套引擎、两种位宽的四个聚焦实测均退出 0，覆盖首次初始化、并发调用所得上下文、失败后重试、完成态空上下文及异步边界。用例验证四个并发调用者读到正确上下文，实际进入内核等待的线程数未取样。原 U/S 矩阵也在四个组合中全部通过，每轮 114 项，原始会话、PE 摘要和完整检查清单均复算通过。实验 App 已退出，私有 XPC 已注销，两只实验瓶及运行记录均保留。[聚焦检查](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/correctness-v1/result.json) · [U/S 矩阵](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/matrix-v1/result.json) · [定域收尾](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/terminal-cleanup.json)

四对使用原 U 组冻结 PE、四线程四批和热身设置，每批每线程 6,400 万次，32 位沿用同样工作量作为扩展。两侧均用 `msync`，固定交流供电与关闭低电量模式，无宿主采样或 System Trace。两种位宽均在两次配对中交换先后顺序，八轮全部计入。表中为四批汇总后的每线程每次迭代耗时。[预声明顺序](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/performance-once-v1/order.json) · [八轮回执](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/performance-once-v1/result.json) · [配对结果](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/performance-once-v1/comparison.json)

| 配对 | 位宽 | 顺序 | F27（ns） | 候选（ns） | 候选相对耗时 |
| ---: | --- | --- | ---: | ---: | ---: |
| 1 | 32 位 | F27 → 候选 | 2.646210 | 2.207931 | −16.56% |
| 2 | 64 位 | 候选 → F27 | 1.689706 | 1.303582 | −22.85% |
| 3 | 32 位 | 候选 → F27 | 2.611391 | 2.190587 | −16.11% |
| 4 | 64 位 | F27 → 候选 | 2.749521 | 1.270476 | −53.79% |

四对均观测到耗时下降。第 4 对的 F27 落在此前观测到的慢档，保留该轮但不把 53.79% 视为稳定收益。此处两侧同为 `msync`，只比较该 PE 改动对 InitOnce 的影响。原 U 组 `server`／`msync` 的 90 轮结论仍是 8/15 单元超出 ±3%，完整 M1 尚未通过。下一步用原 U 组的 CS、SRW、CV、WaitOnAddress 做同同步模式的候选回归对照，再按原门槛闭合正式归因与整体验收。候选保持非默认，回退使用原 F27 引擎。

## 2026-11-29 原 U 其余四项的候选对照

以两只已核验的 `msync` 私有瓶运行原 x86_64 U 工作量，四线程四批及原热身。CS 与 SRW 每线程每批 200 万次，CV 为 2 万次，WaitOnAddress 为 4 万次。四项各两对，第二轮对每项反转 F27 与候选的先后。16 个真实会话全部退出 0，冻结夹具、参数、64 个测量批及包络均由原始日志读回复核。收尾确认私有 App、XPC 和两只瓶的 Wine 进程均已退出，两只 wineserver 锁空闲。[预声明](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/performance-u-controls-v1/order.json) · [16 轮终态](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/performance-u-controls-v1/result.json)

| 原语 | 首对候选相对耗时 | 反序对候选相对耗时 |
| --- | ---: | ---: |
| CS | −2.05% | +2.29% |
| SRW | +0.04% | −2.74% |
| CV | −0.39% | +0.35% |
| WaitOnAddress | +3.40% | +1.58% |

CS、SRW 和 CV 的六对差异均在 3% 内。WaitOnAddress 两对同向偏慢，其中一对超过 3%，两对尚不足以确认回归。后续先固定四线程原负载，增加 F27 对 F27 的重复基线并与 F27 对候选的相邻反序测量交错，保留逐批 QPC 和实际 wait/wake 调用计数。等到有基线自身的波动范围后再判断候选影响，并按原 `server`／`msync` 协议继续正式 U 和完整 M1。候选保持非默认。

## 2026-11-29 WaitOnAddress 同轮基线复测

固定原 x86_64 PE、四线程、四批以及每线程每批 40,000 次迭代，交流供电且低电量模式关闭。九对分三组，每组包含 F27 连跑、F27 后候选、候选后 F27，轮换三类对照的组内位置。两侧均为 `msync`。18 个真实会话全部正常退出，按原验证器读回 72 个测量批。每轮有 640,000 次 wake 调用，实际 wait 调用为 565,617–585,673 次，测量批没有超时返回。QPC 包络、退出、会话参数、实际加载器和 DLL 摘要均复核通过。私有 App 与 XPC 收尾成功，两只 wineserver 锁为空闲。[预声明](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/performance-waitonaddress-pairs-v1/order.json) · [18 轮回执](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/performance-waitonaddress-pairs-v1/result.json)

| 配对顺序 | 耗时变化 |
| --- | --- |
| F27 → F27，第二轮相对第一轮 | +0.15%、−1.31%、+1.27% |
| F27 → 候选，候选相对 F27 | −0.50%、+2.35%、−1.24% |
| 候选 → F27，候选相对 F27 | −1.23%、−0.57%、+0.71% |

候选六对的耗时变化中位数为 −0.54%，本次未重现上一批两对同向变慢；上一批 +3.40% 与 +1.58% 均保留。三对 F27 的观测波动不是长期上界。对两份完整摘要匹配的 x86_64 DLL，从导出 RVA 与 `.pdata` 读取函数区间。两侧 `RtlWaitOnAddress` 均为 RVA `0x3e6b0`、632 字节，`RtlWakeAddressSingle` 均为 RVA `0x3eb00`、275 字节，两函数的机器码分别逐字节相同。此比对覆盖两段函数体，尚不能确认微小耗时差的来源或证明统计等效。下一步固定同一候选 PE，在独立 `server` 和 `msync` 瓶接续原 U 测量条件。历史 8/15 越界、正式 U 门槛及完整 M1 状态保持。

## 2026-11-29 同候选的 server 瓶和 U 组队列

用常规入口创建第三只独立无账号瓶，固定到与已有候选 `msync` 瓶相同的引擎。首次 `wineboot` 使用默认 `msync`。确认私有 Wine 已退出且 server 锁空闲后，只在新瓶配置加入 `settings.sync=server`，保留初始配置原字节。随后两种位宽通过真实会话核对 `WINEMSYNC=0`、同候选加载器及相同两份 PE，U/S 矩阵各 114 项、零失败。既有两个瓶的配置和 DLL 摘要复核一致，三瓶锁空闲，私有 App 和 XPC 已退出。[新瓶及双位宽回执](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/candidate-server-v1/result.json)

固定原 U 的 90 轮顺序、同一 x64 测试 PE、2／4／8 线程、五种原语、每轮四批及每模式每格三个样本。两种模式使用同候选的两份 PE 和同一 native 载荷，只有瓶和同步模式依照原队列映射。保留原冻结驱动器、校验器、三次整轮指标的中位数和 ±3% 门槛，预声明保留全部样本。当前完成输入和队列核对，90 轮候选性能实测待运行。已保全的 F27 实测仍记录 8/15 越界。[90 轮预声明](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/candidate-u-attribution-v1/order.json)

## 2026-11-29 候选正式 U 组 90 轮实测

90 轮按原顺序全部执行，逐轮沿用冻结 runner、实际会话编号绑定和原时钟中断检查。每次都核对交流供电、低电量模式关闭、已钉住的候选两份 PE、相同 native 载荷以及来宾实际 `WINEMSYNC`。共 360 个测量批和 11,772 项通过检查。逐批 QPC 从工作线程原端点重算，结果和收据一致。两模式全部各 45 轮，私有 App 与 XPC 正常退出，两只瓶的 wineserver 锁均为空闲。原始 90 轮无重试或事后排除。[预声明](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/candidate-u-attribution-v1/order.json) · [90 轮和终态](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/candidate-u-attribution-v1/result.json)

下表为每模式三次整轮中位数的相对耗时，正值表示 `msync` 更慢。15 格有 11 格在 ±3% 内，**候选的正式 U 归因未通过**。F27 历史队列仍保留 8/15 格越界，两批采样时间与运行条件不同，不能用通过格数变化给候选归因。

| 原语 | 2 线程 | 4 线程 | 8 线程 |
| --- | ---: | ---: | ---: |
| CS | +0.13% | −0.94% | +0.77% |
| SRW | −0.12% | +0.10% | **−3.72%** |
| CV | −0.46% | −0.37% | +0.46% |
| WaitOnAddress | **+3.65%** | +0.99% | −0.50% |
| InitOnce | +1.11% | **−26.12%** | **+18.85%** |

4 线程 InitOnce 中，两次较慢的 `server` 会话在四个批次都约 440–448 ms，同模式第三次约 322–330 ms，与三次 `msync` 范围重合。两个慢轮的四条线程都变慢，每个批次的包络与最长工作线程耗时相差至多 0.5 µs。2 线程 InitOnce 中位差仅 +1.11%，两模式却各有一轮约 453–459 ms，其余约 246–255 ms。8 线程同样可在两模式见到慢轮，且有些进程的批次跨快慢区间。单个中位数不足以定位慢档，首要复查 4 和 8 线程的实际核心驻留与同进程整数对照。

2 线程 WaitOnAddress 三个相邻配对分别 +3.76%、−1.84%、+0.97%，各轮 320,000 次 wake，实际 wait 调用为 228,775–246,711 次。实际 x64 native `ntdll.so` 中，两条线程 ID alert 路径都可见 Darwin `os_sync` 和兼容 `__ulock` 调用，保持同一 native 摘要。该静态证据只覆盖这些入口，不能判定实测差异来自等待次数、宿主调度或间接路径。8 线程 SRW 三个相邻配对为 +1.99%、−5.49%、−3.72%。这两格保留，按原门槛后续处理。先从既有原始数据定位 InitOnce 的慢档，复用同进程计算对照方法到精确候选。候选非默认，完整 M1 和 Steam／游戏验收保持原顺序。

## 2026-11-29 候选同进程整数对照

固定本次正式 U 的两只同候选隔离瓶，复用先前 F27 的整数对照 PE、阻塞完成策略和八轮顺序。每轮四批热身及四批测量，每批由同一组四线程分别完成每线程 6,400 万次纯整数操作及 InitOnce。两种负载互换先后，模式在各负载顺序中也作正反配对。32 组 QPC 区间均未重叠，最小间隔 24.7 µs。原整数结果、工作计数、来宾实际模式和日志摘要复算通过。八轮 CLI 均退出 0，两瓶锁空闲，实验 App 和 XPC 回收。[预声明](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/candidate-initonce-compute-v1/order.json) · [八轮结果](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/candidate-initonce-compute-v1/result.json)

| 整数段位置 | 模式顺序 | 整数段的 `msync` 相对耗时 | InitOnce 的 `msync` 相对耗时 |
| --- | --- | ---: | ---: |
| 在 InitOnce 前 | `server` → `msync` | −15.36% | −8.58% |
| 在 InitOnce 后 | `msync` → `server` | −0.70% | −45.32% |
| 在 InitOnce 前 | `msync` → `server` | −12.80% | +59.49% |
| 在 InitOnce 后 | `server` → `msync` | −5.82% | −42.98% |

按四批均值，整数段为 90.41–113.58 ms，InitOnce 为 326.00–833.45 ms。第二对的两个整数均值接近，InitOnce 的均值差超过 370 ms。第三对两负载的方向相反。单一整进程变慢无法解释这些对照；负载依赖的宿主调度、线程驻留、频率或执行路径仍待同轮区分。下一步从实际候选四线程快慢轮取得逐线程 CPU 和核心驻留区间，同时保留原整数参照，先定位差异再选择优化。此次诊断保持正式 U 11/15 和完整 M1 未通过的结论。

## 2026-11-29 候选快慢档的逐线程核心计数

复用原四线程分段夹具及常驻采样器，在两只固定同候选的私有瓶实际运行八轮。每只线程在同一进程先后完成 6,400 万次整数乘加和四段各 1,600 万次 InitOnce。整组第一段全部结束后才释放第二段。整数在前、在后各四轮，两种顺序均有两轮只记录时间、两轮常驻采样。每轮仅一组测量，用于定位。八个 CLI 均退出 0，实际会话、进程出生、四个内核线程和原始 QPC 均复核。阶段最小间隔 6.4 µs，联合时钟校准宽 167–1,126 ns。四个常驻进程共完成 112 次请求，均正常退出。两瓶锁空闲，私有 App 和 XPC 已回收。[预声明](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/candidate-initonce-residency-v1/order.json) · [八轮及逐线程读数](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/candidate-initonce-residency-v1/result.json)

| 常驻采样轮 | 整数（ms） | InitOnce（ms） | InitOnce 的 P 核 CPU 份额 | P 核每条指令周期 |
| --- | ---: | ---: | ---: | ---: |
| 整数在前，`msync` | 95.80 | 433.18 | 68.0% | 0.1576 |
| 整数在前，`server` | 93.10 | 513.88 | 70.6% | 0.1898 |
| 整数在后，`server` | 90.85 | 322.49 | 70.2% | 0.1273 |
| 整数在后，`msync` | 93.58 | 411.82 | 69.1% | 0.1563 |

两对常驻采样中，InitOnce 较慢一侧的 P 核份额相对同对另一侧分别高约 2.6 个百分点、低约 1.1 个百分点。已读到的每 CPU tick 指令数分别由约 962 降至 798、由约 1,190 降至 969。相应的周期计数／CPU tick 约为 151.5，整数段的 P 核每条指令周期保持在 0.9730–0.9768。仅纳入头尾都落在同一线程同一段内的相邻读数。InitOnce 合格读数间隔覆盖四线程工作窗合计的 75.14%–84.51%。这是计数所覆盖的部分工作窗，仍可能有计数更新滞后，不足以恢复全程调度或实际频率。在两种阶段顺序中，较慢侧分别为 `server` 和 `msync`。接续用固定次数的完整计量区间复查候选热路径中的指令吞吐。

独立审查发现旧控制器允许请求至 256 次，采样二进制实际限 64 次。本轮各采样轮为 29、33、22、28 次，均未触及。实跑控制器原字节已留存。后续入口在 64 次后保留来宾完整阶段，若到达下一请求时刻就标记计数覆盖提前结束，边界用例已通过。正式 U 仍为 11/15，完整 M1 尚未通过。[实跑控制器](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/candidate-initonce-residency-v1/executed-controller.py)

## 2026-11-29 候选固定工作量的整段计数

在相同候选的两只隔离瓶按两种负载顺序、两种模式正反序运行八轮。每轮同四条线程各做 6,400 万次整数乘加与 6,400 万次 InitOnce。四条线程结束首段后停在内部事件，宿主确认计数稳定再通过私有标记放行下一段。三个停驻点均以相邻三次签名一致判定。24 个停驻点均在前三次达到判据，实际采样 72 次。入选读数包住各工作线程的整个 QPC 窗，P/E 分级计数换算与该线程的累计 user/system CPU 最大相差 958.33 ns。计数包含工段进出时的事件唤醒与停驻开销。独立复核了来宾整数计算、四段 InitOnce 次数及实际模式，八轮都正常退出，两个实验瓶锁空闲，App 和 XPC 回收。[八轮与原始计数](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/candidate-initonce-full-interval-v1/result.json)

整数墙钟为 87.53–92.19 ms，InitOnce 为 376.11–720.38 ms。五轮较快的 InitOnce 合计约每次调用 127.28–127.50 条计数指令，两轮约 135.81–135.83，最慢一轮约 160.59。按预声明配对，最慢一侧比同对快侧墙钟长约 90.67%，四线程合计 CPU 为 2,571.75 对 1,349.06 ms，P/E 合计指令为 411.12 对 325.99 亿，P 核 CPU 份额为 71.16% 对 70.95%。完整工作量核对确认慢档同时涉及更多宿主指令和更低的单位 CPU 时间指令数。当前证据仍不能定位指令差异来自哪段宿主实现或直接推出瞬时频率。原 U 和完整 M1 判定保持。

## 2026-11-29 KernelBase 完成态快路径候选

当前 Win32 `InitOnceExecuteOnce` 包装器在每次调用上都跨模块调用 `RtlRunOnceExecuteOnce`，随后把 NT 状态转成布尔值。为减少固定热路径工作，增加单变量候选，在 KernelBase 入口以 acquire 读取确认完成态 2，按原掩码回填可选上下文并直接返回 `TRUE`。状态 0／1／3 仍委托原 NTDLL 入口，代价是这些状态多一次 acquire 读取，包装器也依赖同一内部标签编码。该候选以已做过运行回归的 NTDLL 候选为基线，保持其两个 PE 和 native 载荷。先验真实语义，然后按同模式比较固定工作量、指令数和耗时。回退使用原 KernelBase 或现有 NTDLL 单独候选。

i386 和 x86_64 基线对象、DLL 均重建到 F27 的原摘要。候选对象的机器码差异限于 `InitOnceExecuteOnce`，两种位宽的导出名称、序号及转发均维持。双位宽反汇编和独立审查确认完成态早退，其他状态调用原入口。此处首轮为私有构建，生产配方仍不引用该候选。[补丁](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/kernelbase-fastpath-v1/kernelbase-initonce-fastpath.patch) · [双位宽构建回执](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/kernelbase-fastpath-v1/result.json)

### 隔离安装和双位宽语义

经标准 `engine install` 安装叠加候选，逐项读回 5,220 个成员。与 NTDLL 单独候选相比，仅 manifest 和两份 KernelBase PE 不同。新空瓶固定到该非默认引擎，实际 `msync` 会话及瓶内双位宽 DLL 与安装件摘要一致。两种位宽的专项语义测试均通过，原同步矩阵各 114 项、零失败。三只既有私有瓶配置保持，临时 App 和 XPC 回收。两份已核补丁单独保存在项目候选目录，保持独立回退。[安装及实机记录](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/kernelbase-pack-v1/result.json) · [可复现补丁](../../engine/patches/candidates/initonce)

### 电池供电的原 InitOnce 工作量

交流供电预检发现本机已经切到电池，在提交来宾前退出。按既有电池协议独立声明八轮，两侧均为 `msync`、Battery Power、LPM0，逐轮保存前后读数及 wall/monotonic 检查。沿用原双位宽 PE、四线程四批与原热身，双位宽各两次配对并反转先后。8 个真实会话、32 个测量批、两端供电及固定候选 DLL 摘要均经独立复核，终态两瓶锁空闲，私有 App 和 XPC 已退出。[电池队列](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/kernelbase-performance-battery-v1/order.json) · [原始回执和配对](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/kernelbase-performance-battery-v1/result.json)

| 位宽 | 顺序 | NTDLL 候选（ns） | 加 KernelBase（ns） | 增量候选耗时变化 |
| --- | --- | ---: | ---: | ---: |
| 32 位 | NTDLL → 加 KernelBase | 2.167636 | 1.493404 | −31.10% |
| 64 位 | 加 KernelBase → NTDLL | 1.738125 | 0.848591 | −51.18% |
| 32 位 | 加 KernelBase → NTDLL | 2.165244 | 1.499766 | −30.73% |
| 64 位 | NTDLL → 加 KernelBase | 2.373688 | 0.839312 | −64.64% |

两种位宽的四个配对均观测到增量收益。64 位第二次 NTDLL 基线较慢，保留该轮并以独立整段计数和交流电同模式配对接续，当前样本不足以确认慢档消除。后续先核两个版本各自的固定工作量和非目标同步原语，再拓展到正式 U、稳定性与应用回归。此次电池数据不改变原 U 的 11/15，也不提升完整 M1 或采用状态。

### 两个候选的固定工作量整段计数

两只固定引擎的私有瓶均在 Battery Power／LPM0、`msync` 下，以相同 PE 和四线程各 6,400 万次分别测整数和 InitOnce。复用三个停驻点，每个点确认相邻计数稳定，再放行下一段。实际 72 次请求和 16 个完整工作区间均复验。首轮 NTDLL 已完成，第二轮因新瓶缺少 `CiderTests` 目录在提交前退出。补齐该测试目录后从第二轮接续，首轮及失败原件保留。首对的两轮间隔 68.95 秒，其余约 16 毫秒。八个实际来宾会话均退出 0，终态仅私有运行环境已回收。[首次回执](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/kernelbase-full-battery-v1/result.json) · [续跑与完整配对](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/kernelbase-full-continue-battery-v1/result.json)

| 整数段位置 | 两候选顺序 | InitOnce 墙钟 | P/E 累计指令 | 四线程 CPU |
| --- | --- | ---: | ---: | ---: |
| 在前 | NTDLL → 加 KernelBase | −40.12% | −36.57% | −41.40% |
| 在后 | 加 KernelBase → NTDLL | −58.15% | −43.55% | −59.00% |
| 在前 | 加 KernelBase → NTDLL | −31.07% | −32.57% | −30.62% |
| 在后 | NTDLL → 加 KernelBase | −25.61% | −26.07% | −17.62% |

变化为叠加 KernelBase 相对 NTDLL 候选。同批整数对照墙钟变化 −1.13% 至 +1.23%，累计指令变化 −0.78% 至 +0.08%。在固定工作量下，叠加候选的 InitOnce 成本下降同时体现在墙钟、CPU 时间和宿主指令数，三组没有中断的配对也均同向。计数包住完整 QPC 区间，并包括阶段门唤醒与停驻，不能当作函数单次精确指令清单或正式 U／M1。

### 同模式非目标同步对照

沿用原 x64 U 的六格负载，含原先越界的两线程 WaitOnAddress 和八线程 SRW。两只私有瓶同为 `msync` 和 Battery Power／LPM0，每格两对、第二对交换顺序。24 个真实 CLI 均退出 0，96 个测量批的 QPC、原始会话、逐轮前后供电与已钉住的两类 DLL 经独立复核。表中为叠加 KernelBase 相对 NTDLL 候选的耗时变化。[预声明与原始回执](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/kernelbase-controls-battery-v1/result.json)

| 原语 | 首对 | 反序对 |
| --- | ---: | ---: |
| 四线程 CS | −2.67% | +7.97% |
| 四线程 SRW | −3.51% | −2.82% |
| 四线程 CV | +2.90% | +0.19% |
| 四线程 WaitOnAddress | −1.04% | +2.46% |
| 八线程 SRW | +0.98% | +4.36% |
| 两线程 WaitOnAddress | +0.26% | −0.99% |

两次正向越过 3%，分别为四线程 CS 和八线程 SRW。两份 x64 KernelBase 的 CS／SRW 导出仍转发至相同 NTDLL 导出，两侧 NTDLL 的 PE 完整摘要一致。上述配对保留，样本不足以确定候选回归的因果或证明等效。两线程 WaitOnAddress 这批两对均在 3% 内，原来不同同步模式的超限仍保留。该批收尾只回收私有 App 和 XPC，原 U 的门槛继续用于正式队列。

### 叠加候选的双模式准备

常规入口新增专用空瓶并固定到同一非默认 KernelBase 叠加候选。确认首次 `wineboot` 及 wineserver 已结束后，初始配置仅加入 `settings.sync=server`。双位宽原矩阵各通过 114 项，实际两份会话为 `WINEMSYNC=0`，瓶内两份 NTDLL 和两份 KernelBase 都与现有 `msync` 候选瓶匹配。四只既有瓶的配置保留，五只实验瓶的锁空闲、私有 App 和 XPC 已回收。[新瓶及 228 项检查](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/kernelbase-server-v1/result.json)

已绑定两模式的候选 PE、原 x64 夹具和冻结 runner。预声明沿用原 U 的 90 轮次序、五种原语、2／4／8 线程、各格每模式三次及 ±3% 判定，本轮独立用 Battery Power／LPM0。前批 90 份原始文件摘要已逐件核对并列入保护。该队列尚未执行，旧 U 11/15 和完整 M1 尚未通过。[预声明](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/kernelbase-u-attribution-battery-v1/order.json)

### 叠加候选的正式 U 电池批次

正式队列按原次序完成 90 轮，实测 360 个测量批和 11,772 项检查均通过执行校验。两模式各 45 轮，逐轮前后为 Battery Power／LPM0，原冻结 runner 无时钟间断。新 90 份原始回执与旧 90 份路径互异，实际总数为 180，旧逐件摘要保持。两个新候选瓶锁空闲，私有 App 和 XPC 已回收。下表为每格每模式三次中位数，正值表示 `msync` 更慢。[预声明](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/kernelbase-u-attribution-battery-v1/order.json) · [90 轮原始回执索引及汇总](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/kernelbase-u-attribution-battery-v1/result.json)

| 原语 | 2 线程 | 4 线程 | 8 线程 |
| --- | ---: | ---: | ---: |
| CS | +0.43% | **+8.80%** | +1.13% |
| SRW | +0.14% | −0.19% | **−20.67%** |
| CV | −1.18% | −0.04% | −0.42% |
| WaitOnAddress | **+6.85%** | −0.52% | −0.29% |
| InitOnce | **−6.83%** | −0.10% | **+55.44%** |

**10/15 格在 ±3% 内，叠加候选正式 U 归因未通过。** 四线程 InitOnce 在本批两模式接近，八线程诊断仍需取证。八线程 InitOnce 三对相邻样本差分别为 +33.64%、−2.59%、+55.44%，两次较慢的 `msync` 批次连较快的工作线程也变慢。八线程 SRW 三对为 −19.91%、−23.64%、+1.83%，一个 `msync` 进程各批包络从 715 到 2,954 ms。四线程 CS 两个慢进程的四批同时抬升，不是单个尾批。两线程 WaitOnAddress 各轮 320,000 次 wake，wait 调用在 234,263–250,543 间，三对为 +4.55%、+6.85%、−1.38%。两线程 InitOnce 三对分别 +3.61%、−13.64%、−10.01%。保留原样本。

旧 NTDLL-only 的 11/15 记录来自独立交流电批次，两批保持各自结论。下一轮将同一候选的两个无账号私有瓶交叉切换 `server`／`msync`，验证偏差随同步模式还是随瓶及运行状态，使用已失配的五格且保留原工作量、正反序、原配置及还原验证。该诊断用于选定下一处修正，旧正式 U 和完整 M1 门槛保持，候选继续非默认。

40 轮交叉队列已冻结。四个区块依次用原分配、交换、交换、原分配，每区块五格各两轮。同一瓶分配下每格两次对比的模式顺序相反。冻结时两现有瓶配置字节匹配原摘要，尚未交换或启动交叉队列。[交叉顺序与配置摘要](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/kernelbase-crossover-battery-v1/order.json)

### 正式 U 超限五格的同步模式交叉结果

40 轮按冻结顺序完成，每个区块切换前确认两个实验瓶及其 App、XPC 空闲。两瓶固定同一 KernelBase 叠加候选，交换时唯一配置语义变化是瓶级同步模式。实际会话均确认声明模式、Battery Power／LPM0 和原 x64 夹具，160 个测量批的原始 QPC 与 validator 已复算。最后原配置逐字节及权限恢复，两瓶锁空闲，私有 App／XPC 回收。此前两批 180 份原始记录摘要保持，连同 40 份新回执共 220 份互不重叠。[全部会话、配对和恢复终态](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/kernelbase-crossover-battery-v1/result.json)

| 工作量 | 原分配一 | 交换一 | 交换二 | 原分配二 |
| --- | ---: | ---: | ---: | ---: |
| 两线程 WaitOnAddress | −0.95% | +0.95% | +1.16% | +1.78% |
| 两线程 InitOnce | −17.99% | −42.38% | +0.69% | +0.48% |
| 四线程 CS | +7.18% | −0.47% | +1.46% | −1.17% |
| 八线程 SRW | −8.96% | −1.76% | −2.40% | +9.32% |
| 八线程 InitOnce | −19.52% | −21.40% | +7.59% | +9.56% |

表中为各区块 `msync` 相对 `server` 的耗时差。两线程 WaitOnAddress 四对均在 ±3% 内。八线程 InitOnce 在相同交换分配下由 −21.40% 变成 +7.59%，八线程 SRW 在相同原分配下也变号。两线程 InitOnce 的两个早区块中，较慢的 `server` 分别来自不同瓶。第二个早区块的两个工作线程均变慢，四批包络 355–375 ms，同一配置的下一区块为 175–181 ms。以上说明固定瓶或固定模式不足以单独描述所有配对，具体的运行状态因素仍待同轮取证。下一项把已经验证过的完整阶段计数扩到两线程和八线程，比较慢档的指令量、CPU 时间及核心份额。交叉只作诊断，电池正式 U 10/15 和完整 M1 尚未通过。

### 两线程和八线程完整阶段计数

为两种并发宽度各编译独立来宾、宿主线程绑定工具和常驻读取器，保留原 64,000,000 次整数与 InitOnce 工作量、四段布局及阶段门。第一次用 Xcode clang 编译宿主工具时缺 SDK 路径。补上同一 Xcode 的 SDK 后只继续未生成的成员，已成功的 2 线程 PE 保留。八轮覆盖两模式及两种阶段顺序，实际 24 个停驻点和 72 次请求，双阶段完整 QPC、真实来宾和宿主 TID、计算 oracle、DLL 及会话均复核。分级 CPU 与累计线程 CPU 最大相差 833.33 ns。电池条件前后保持，两个锁空闲，私有 App 与 XPC 已收尾，220 份前序原始回执保持。[六件构建记录](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/gated-widths-v1/build.json) · [八轮原始结果](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/kernelbase-interval-widths-battery-v1/result.json)

| InitOnce 负载 | 墙钟 | P/E 累计指令 | 工作者 CPU |
| --- | ---: | ---: | ---: |
| 两线程，整数在前 | −3.47% | −0.09% | −2.33% |
| 八线程，整数在前 | −9.36% | −8.68% | −10.95% |
| 两线程，整数在后 | +29.90% | +9.61% | +30.00% |
| 八线程，整数在后 | +8.77% | −0.28% | −0.42% |

表中为 `msync` 相对 `server` 的同宽配对。八线程整数在后的一对，墙钟 409.927→445.866 ms，累计指令 438.588→437.346 亿，累计 CPU 2,362.94→2,353.09 ms，P 核 CPU 份额 43.16%→42.45%。这组墙钟差没有对应的累计工作量或累计 CPU 增长。两线程整数在后的一对两项均增。不同配对的证据指向多个可测因素，当前仍需完整同轮调度来归因抢占、驻留或频率。保留原 U 10/15，不从诊断推出 M1 通过。同步推进精确候选自己的 N 组原 5 倍及 CS ±3% 门槛，旧 F27 记录保留。

### 叠加候选的单事件 N 门槛

从 Git 原提交恢复实际 F27 验收使用的 runner 原字节，复用冻结 v4 PE、四线程、250,000 次往返、六轮模式顺序和原后台读取。每轮唤醒及 RTT 各 3,906 个样本，私有 CS 每线程 1,600 万次热身及 2.56 亿次测量。单轮超时固定 150 秒，旧入口按整批时间动态缩短；实际已接纳轮次均正常退出，原计时及门槛不变。电池批次六个 CLI 均退出 0，第六轮后置供电校验拒绝，失败后的独立观察确认已接交流电，切换时刻未知。五轮接纳和一轮拒绝的原始文件全部保留，该批不计算正式中位数。随后按相同原参数单独预声明六轮交流电批次。[电池拒绝回执](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/kernelbase-n-gate-battery-v1/power-rejection-readback.json) · [电池批次终态](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/kernelbase-n-gate-battery-v1/result.json)

| 独立 AC／LPM0 | `server` 三轮中位数 | `msync` 三轮中位数 | 原判定 |
| --- | ---: | ---: | --- |
| 单事件唤醒 p50 | 11,700 ns | 4,100 ns | 2.8537 倍，低于 5 倍 |
| 私有 CS | 1.136 ns/op | 1.278 ns/op | +12.50%，超出 ±3% |
| 同轮 RTT p50 | 24,600 ns | 8,600 ns | 辅助观察 |

交流电批次六轮运行全部通过执行校验，两项正式性能门槛均未通过。六次会话、实际模式、双 DLL、逐轮供电和 226 份已存原始回执摘要经复算，终态仅回收私有 App 和 XPC，两个瓶锁均空闲。旧 F27 的交流电 5.0 倍记录保持。两次结果相隔不同运行时段，尚不能把差异归于候选变化；下一步在当前同一 Host、App 与供电下引入精确 F27 两模式的配对，区分环境差异和候选差异。正式 U、当前 N 单事件门槛及完整 M1 未通过。[交流电 6 轮与判定](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/kernelbase-n-gate-ac-v1/result.json)

同一私有 App 已通过常规入口建立新的 F27 参考 `server` 瓶。确认首次 `wineboot` 与 wineserver 结束后，该瓶配置的唯一语义变化是加入 `settings.sync=server`。实际 x64 会话确认 `WINEMSYNC=0`，原矩阵 114 项通过，瓶内双位宽 NTDLL 与 KernelBase 均匹配 F27。五只既有瓶配置保持，私有 App、XPC 回收。现有 F27 `msync` 瓶与新参考瓶、叠加候选的两只瓶共同绑定至同一交流电诊断队列。两种同步模式内各有 F27 和候选的正反序，沿用 v4 原夹具与参数。队列尚未执行，保护已存的 232 份原始回执。[F27 实机回执](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/f27-reference-server-v1/result.json) · [四组合队列](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/f27-kernelbase-n-control-ac-v1/order.json)

### F27 与叠加候选的当期同宿主对照

原 v4 夹具、原 runner、同一 App、交流电及 LPM0 下完成八轮。每种模式按正反序各比较两次。八个实际 CLI、来宾模式和双位宽两类 PE 全经复核。旧 232 份摘要逐件保持，连同新八份共 240 份独立原始回执。四只相关实验瓶锁均空闲，私有 App 和 XPC 回收。[八轮和配对](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/f27-kernelbase-n-control-ac-v1/result.json)

| 模式 | F27 唤醒 p50（ns） | 叠加候选唤醒 p50（ns） | 两对私有 CS 增量 |
| --- | --- | --- | --- |
| `server` | 11,600／11,400 | 11,500／11,500 | +22.20%／+9.75% |
| `msync` | 3,900／3,900 | 4,000／3,900 | −0.64%／−1.27% |

同模式唤醒 p50 的四对差均小于 3%，当期两引擎各自的描述性加速约 2.95 倍和 2.91 倍。F27 也在同一宿主出现低于历史 5.0 倍的读数。目前的唤醒差距不能只归于叠加的 PE。CS 在两个 `server` 对照偏慢，`msync` 接近，需保留并继续验证。每格两次的诊断保持独立，原 N 六轮失败与 F27 首批 5.0 倍记录均保留。下一项沿用原双线程自动事件的工作量，对齐发端 `SetEvent`、收端 `WaitForSingleObject` 与原 arm/disarm 的 QPC，先定位时间再改实现。

### 原自动事件发送与等待的调用边界

从原 v4 夹具对应源码派生独立 PE，保留两个自动重置事件、热身、两线程握手、250,000 次每线程、每 64 次抽样与原 arm/disarm。新 PE 只执行 pingpong，两种参数分别运行原计时或增加发送与等待两端的 QPC。两只候选隔离瓶在 AC／LPM0 下按正反序完成八轮。四个采样轮各 3,906 项，15,624 行原边界能复算原唤醒 p50／p95／p99。来宾退出、供电、实载会话和两瓶锁均复核，旧 240 份正式及诊断 runner 回执未改。[预声明](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/kernelbase-auto-event-boundaries-ac-v1/order.json) · [八轮边界统计](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/kernelbase-auto-event-boundaries-ac-v1/result.json)

| 模式 | 仅计时唤醒 p50（µs） | 带边界唤醒 p50（µs） | 带边界 `SetEvent` p50（µs） |
| --- | --- | --- | --- |
| `server` | 11.4／11.6 | 12.5／12.8 | 11.6／11.8 |
| `msync` | 3.8／4.0 | 4.9／5.0 | 3.1／3.1 |

额外 QPC 改变了测量结果，表中两类保持独立。两个 `msync` 采样轮有 1,898／1,917 项的 Wait 后标记不晚于 Set 后标记。其余 2,008／1,989 项中，Set 后标记到 Wait 后标记的条件 p50 为 1.7／1.7 µs。Wait 前标记早于 Set 前只证明两个标记的顺序。调用可能重叠，阶段分位数不能相加。这一批将下一次取证定位到实际 `NtSetEvent` 内的对象路径、协调器进入、提交／通知和 yield。实际安装的 native 二进制中，这些对应到 `NtSetEvent`、`msync_try_set_event_obj`、`msync_set_event_obj` 与 `msync_coord_commit`，还须取得原自动事件各路径的命中和分段时长，保留原先全跳过 ready yield 的未采用结论。正式 N 和 U 判定保持。

### 自动事件的实际 native 发送路径

在同一叠加候选中先跑四轮调用形式对照。采样点可选原 Win32 `SetEvent` 或带有效旧状态指针的 `NtSetEvent`，未采样点继续走 Win32。两模式的原形式／带指针形式唤醒 p50 分别是 `msync` 5.0／4.9 µs、`server` 12.5／12.6 µs。两次带指针来宾各验证 3,906 次旧状态 0，输出实测发端 TID。[调用形式对照](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/kernelbase-native-setter-form-ac-v1/result.json)

从冻结 F27 源码构建诊断 `ntdll.so`，保留原返回值和协调器、提交、通知、yield 行为，只在确认 nonce 和完整来宾参数后为带旧状态指针的发端调用计时。第一次未带上冻结 `msync.h` 导致编译失败，旧回执保留后用原头文件完成重建。旧私有 App 按组件检查拒绝首次 Wine 启动。两次增量构建分别遇到已清理的 SDK 缓存和 GUI 对象，随后在另一私有根从原提交正常构建签名 App，仅为固定物理安装路径、精确 native 哈希及加载器链增加非默认诊断绑定。新瓶的启动锁在首轮提交前缺失，明确初始化后通过实际安装、建瓶和运行。产品 App 与配方不引用诊断引擎。[首次拒绝](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/kernelbase-native-setter-trace-ac-v1/create.stderr) · [native 构建](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/n-native-setter-v1/trace-build-v3/result.json) · [独立 App 摘要](/Users/cervantes/Cider/out/waitall-mac-setter-trace-20261129-v3/app-validation.json)

同一诊断引擎下按关／开／开／关完成四轮，唤醒 p50 为 5.0／5.5／5.4／5.0 µs。两次跟踪各匹配 3,906 条事件槽位、实际发端 TID、样本序列及对应来宾记录。合计 7,812 项中 7,811 项走快速 setter，1 项普通 setter。以下为快速路径的两个运行分别所得结果。[四轮原始摘要](/Users/cervantes/Cider/out/waitall-mac-setter-trace-20261129-v3/trace/result.json)

| 区间 | 两次 p50 | 两次 p99 |
| --- | --- | --- |
| 取协调器 | 42／42 ns | 125／125 ns |
| commit（含通知和完成该次提交的操作） | 875／875 ns | 2,500／2,250 ns |
| 同槽通知回调 | 791／791 ns | 2,292／2,125 ns |
| yield 前后 | 958／917 ns | 81,792／82,042 ns |
| native `NtSetEvent` 范围 | 2,625／2,625 ns | 83,667／83,750 ns |

两个快速路径各有一次同槽通知回调／样本，未报告失败；这计的是回调，未区分跳过或进入 ulock／Mach 调用。commit 与通知区间嵌套，分位数不能相加。按同轮序号连接 native 与来宾边界，两轮的 native 发送 p99 尾部共 80 项，全部在发送返回前已出现收端 Wait 后置标记，且 yield 占各次 native 发送至少一半。端到端唤醒 p99 尾部共 81 项，与前述 80 项没有重叠，全部在发送返回后才出现收端标记，yield 均未占各次唤醒时长一半。该连接比较各自时钟中的时长和来宾标记顺序。下一项将取证移到发送返回后的实际接收等待、唤醒与调度区间，保留现有 yield 行为。标记开销和旧正式 5 倍门槛保持各自证据范围。[同样本尾部读回](/Users/cervantes/Cider/out/waitall-mac-setter-trace-20261129-v3/trace/tail-join-readback.json)

四轮来宾均退出 0。原收尾助手要求旧私有 bundle ID 前缀，拒绝关闭本次新私有诊断 App，因此实跑终态原样保留。复核准确签名路径、UID、PID、生期和 XPC 参数后，只向该 App 发 SIGTERM，再注销它的绑定 bridge。独立空进程清点与 wineserver 锁均恢复，现有六只瓶配置保持。正式 U 10/15、正式 N 两门和完整 M1 未通过。[定域收尾回执](/Users/cervantes/Cider/out/waitall-mac-setter-trace-20261129-v3/trace/cleanup-recovery.json)

### 从收端追溯上一轮发送

发收两端使用同一诊断 App 和同事件槽。四轮按关／开／开／关，采样点收端显式非 alertable 的原生等待使用比原 10 秒长 100 ns 的标记超时，其余旧调用保持。两轮各取得 3,906 组原生记录与来宾对应标记，实际 ulock 等待与唤醒调用逐项同序出现 2,234／2,222 次，未见 Mach send。两轮端到端 p99 边界分别 80.3／80.7 µs，每轮尾部各 40 项。80 项中 79 项在发端原生函数返回标记前尚未到达收端原生等待入口标记。另一项收端已先返回。ulock 调用括取本身无法给出内核停驻或调度原因。[双端实测](/Users/cervantes/Cider/out/waitall-mac-dual-event-20261129-v1/trace/result.json)

随后按原每 64 轮规则记录收端前一次 `SetEvent` 的两个来宾 QPC。两个阶段采样的端到端 p99 各 40 项，其中 39／40、40／40 的上一轮接收方 Set 括取跨过发端返回标记。首批第二轮来宾正常退出，日志 1,157,891 字节超出原 1 MiB 解析限制。扩大至有界 2 MiB 并离线核该日志，只续跑第三和第四轮，原接纳／失败记录保持。第二轮原后置交流读数未写入，已知该检查在解析报错前完成。[原批次](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/kernelbase-peer-event-boundaries-ac-v1/result.json) · [合并读回](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/kernelbase-peer-event-boundaries-continue-ac-v1/result.json)

在相同双端诊断 App 的另一私有瓶进一步标记接收线程前次 `NtSetEvent`，两份 native 记录现在是同 TID、不同的两个交替事件槽。首轮因继承不同 TID 的解析条件被拒绝，实测来宾退出 0，原件保持。按本次同 TID 合同离线核该控制，只续跑第二至第四轮。两轮开启原生采样各有 3,906 个完整组，端到端 p99 尾部各 40 项。80 个配对样本中，前轮 yield 计时均至少为本轮唤醒计时的一半，比较的是时长，未估计重叠比例。尾部前轮 yield 的 p50 约 84.2／84.7 µs。尾部对应的前次 Set 有 30／28 次真实 ulock wake 调用，其中 21／17 次返回 0，余下返回 −1，未从返回值推断 errno 或实际接收调度。Mach send 为 0。两控制轮唤醒 p50 均为 5.2 µs，两启用轮为 5.4 µs。两只私有测试瓶的锁均空闲，App 与 XPC 已退出，六只既有瓶配置保持。[原始失败](/Users/cervantes/Cider/out/waitall-mac-dual-event-20261129-v1/peer-native/result.json) · [四个同 TID 对照](/Users/cervantes/Cider/out/waitall-mac-dual-event-20261129-v1/peer-native-continue/result.json)

### 条件化快速自动事件调度提示

先验证一个单变量候选。快速 setter 内已取得原协调器后，只有原 0→1 自动事件条件成立且既有共享等待提示桶为空才执行原 yield。桶非零只用于调度提示，可能来自碰撞或尚未真正阻塞的登记，不能当作某个线程已被唤醒。原对象状态、发布、通知、Mach 和同步恢复仍由原路径完成。原慢路径和其它对象保持。代价是条件处多一次共享原子读取，可能改变调度公平性及延迟，须通过实机双位宽功能、原 N 5 倍及 CS ±3% 才考虑放入候选配方。回退为同轮原提示版本。

使用同一 SDK 和编译／链接输入重建两份原生库，导出与链接依赖一致。重建基线摘要与历史 F27 不同，配对只用本轮基线。经独立签名 A/B App 正常安装并首次初始化两只专用 `msync` 瓶。两套引擎各自读回 5,220 个载荷成员，只有 manifest 和 native `ntdll.so` 内容不同。两套引擎的 i686 和 x86_64 矩阵各 114 项通过，共 456 项零失败。[同编译构建](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/fast-event-yield-registered-v1/result.json) · [签名](/Users/cervantes/Cider/out/waitall-mac-event-yield-20261129-v1/app-validation.json) · [安装回执](/Users/cervantes/Cider/out/waitall-mac-event-yield-20261129-v1/paired-setup/result.json)

在交流电、关闭低电量模式下，以原双线程自动事件纯计时夹具执行基线／候选／候选／基线四轮。每轮两个线程各完成 250,000 次握手，唤醒分位数各基于 3,906 项。以下按两对基线与候选对照列出，单位 µs。[短试与收尾](/Users/cervantes/Cider/out/waitall-mac-event-yield-20261129-v1/paired-pilot/result.json)

| 配对 | p50 基线 → 候选 | p95 基线 → 候选 | p99 基线 → 候选 |
| --- | --- | --- | --- |
| 正序 | 3.8 → 5.4 | 14.6 → 9.4 | 71.8 → 18.7 |
| 反序 | 3.8 → 5.4 | 15.3 → 9.4 | 71.3 → 18.5 |

两对的中位数均增加 42.1%，p99 均下降约 74%。候选不采用，保留原 yield 行为及非默认试验回执。独立审查复核四次矩阵、四份原始计时、供电端点以及 App、Bridge、XPC 与两只瓶的收尾。此轮只比较 `msync`，没有私有 CS 控制或 `server` 结果，沿用正式 N 的 2.8537 倍／CS +12.50% 和 U 10/15 判定，完整 M1 仍待通过。

### 按接收路径复核唤醒中位数

离线用同轮索引连接双端跟踪时的两个各 3,906 项原始记录，分位数用最近秩。快速接收的两组分别有 1,412／1,444 项，`msync_try_wait_ready_event` 在有界协调器尝试后完成，未记录 ulock Wait。两组原生 Wait p50 均为 0.25 µs，端到端唤醒 p50 均为 5.4 µs。进入普通接收并实际调用一次 ulock 的两组有 2,234／2,222 项，占 57.2%／56.9%，端到端 p50 为 5.8／5.6 µs。进入普通接收却未调用 ulock 的两组有 260／240 项，端到端 p50 均为 2.7 µs。各组包含计时开销，路径已由运行时序决定，组间差不能当作去掉一次 ulock 的收益。[双端原始记录索引](/Users/cervantes/Cider/out/waitall-mac-dual-event-20261129-v1/trace/result.json)

一次 ulock Wait 组中，原生 Wait 入口至 ulock 入口的 p50 两次均为 0.583 µs，ulock 返回标记至原生 Wait 退出的 p50 两次均为 0.625 µs。用同一 `CLOCK_UPTIME_RAW` 比较发端 ulock wake 和收端 ulock Wait 的用户态返回标记。发端返回 0 的两组有 1,418／1,372 项，收端标记减发端标记的 p50 均为 1.833 µs。发端返回 −1 的两组有 816／850 项，p50 均为 −0.291 µs。这两组中，收端标记严格早于发端标记的有 784／810 项，另各 7 项同刻度。区间内可含内核返回、运行调度和用户态取标记。从包络不能判为实际在核停驻或已可运行，亦不能从 −1 指定 errno。[Wait 前后分段](/Users/cervantes/Cider/out/waitall-mac-dual-event-20261129-v1/trace/post-ulock-readback-v1.json) · [区分早于与同刻度的读回](/Users/cervantes/Cider/out/waitall-mac-dual-event-20261129-v1/trace/wake-to-return-readback-v2.json)

F23 已验证普通事件有界预读，F25 已验证有界 owner 重试，F27 已有最多 64 次的登记前预读。两端返回分布优先用于把 `wake` 返回至收端返回的时间匹配到宿主线程切换。先保留原 yield、自旋预算和等待登记。后续若有关联录制，须用精确宿主线程 ID 和同一时钟或有界投影，并满足全 CPU 覆盖及无丢失的原条件。不能从调用括取假定线程在该段等待调度。[F23 性能](/Users/cervantes/Cider/docs/research/78-waitall-empty-wake-design-20261023.md) · [F25 性能](/Users/cervantes/Cider/docs/research/80-waitall-bounded-owner-retry-20261024.md) · [F27 路径](/Users/cervantes/Cider/docs/research/83-waitall-late-payload-park-20261024.md)

下一轮夹具沿用原事件、热身、计时和工作量，在热身后为两个来宾线程命名并等待录制门。x64 PE 已通过源码策略与编译，控制门仍须先用实际 CLI 验证。拟用一次 5 秒录制，先选发端返回 0 且来宾时长处于本轮第 45 至 55 百分位的同槽单次等待；保留不可判定样本。准备时物理可用约 66.3 GiB，录制入场按预计 12 GiB 峰值另加 20 GiB 保留量重新检查。此次只完成准备，没有新的 Wine 调度录制。[夹具与预声明](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/n-dual-event-scheduler-v1/preparation.json)

### 自动事件同轮调度录制与原始文件保全

首次通过常规入口建立专用瓶。夹具在热身后报告了真实来宾线程，控制器把进程清单里的同瓶 `pending` PID 误判为外来进程，在放行前退出。原始拒绝与 CLI1 保留，瓶初始化和配置不重做。修正规则后在同瓶使用新令牌，要求待处理 PID 也有同瓶的所有权记录，再以原生进程出生时间、加载器、两条线程名和放行前两次内核 ID 读回确认目标。来宾终态线程角色与就绪记录一致，CLI0，原来宾采样 3,906 项全部有效。2,223 项具有同索引的两端 ulock，另有 1 项只有收端记录，保留其缺配对状态。无录制对照的唤醒 p50／p99 为 6.5／78.3 µs。独立复核确认两次 App、XPC 和瓶锁收尾。[首次拒绝](/Users/cervantes/Cider/out/waitall-mac-dual-event-20261129-v1/scheduler-dry-gate-v1/result.json) · [无录制实机](/Users/cervantes/Cider/out/waitall-mac-dual-event-20261129-v1/scheduler-dry-gate-continue-v1/result.json)

随后仅附加同一私有瓶的新 Wine 进程，确认录制通知后放行。来宾实际完成原工作量和 3,906 项采样，CLI 退出 0。5 秒录制到时停止，录制器退出 1，原保存和只读来源监视均未通过，失败回执原样保留。核对同卷留下的 5,519,241,216 字节原始文件，APFS 克隆后的 SHA-256 与稳定来源一致。完整 trace-info 离线读出 18 个写入开始、16 个结束及两处 `TRACE_LOST_EVENTS`。来宾工作约 5.52 秒，最后闭合写入窗在放行后约 4.64 秒结束。该轮记录有丢失并早于来宾结束，后续判读须逐窗确认。[失败及清理](/Users/cervantes/Cider/out/waitall-mac-dual-event-20261129-v1/scheduler-capture-v1/result.json) · [原件保全](/Users/cervantes/Cider/out/waitall-mac-dual-event-20261129-v1/scheduler-capture-v1/scheduler/recovered-copy-v1.json)

同轮匹配由完整离线读取中的 PID 28892、两个宿主 TID 17905581／17905582 和来宾实际工作窗交叉确认。首次离线读取到 300 万行上限，保留拒绝；续用只保留锚点 ±2 ms 数据的有界读取，逐核复核该窗连续的 dispatch 记录。未重录。录制前 Rosetta 时钟与约 287 秒后的同启动代次回读取得 333 ns 的 QPC 偏移范围，后读也确认 arm64 的 125/3 时间基准。调度比较直接使用同轴的原生 uptime 标记和绝对 Mach 刻度，独立的 QPC 只用于分位选择。[事后时钟读回](/Users/cervantes/Cider/out/waitall-mac-dual-event-20261129-v1/scheduler-capture-v1/scheduler/late-clock-readback-v1.json) · [锚点和证据](/Users/cervantes/Cider/out/waitall-mac-dual-event-20261129-v1/scheduler-capture-v1/raw-readback-v2/result.json)

本轮带录制的唤醒 p50／p99 为 11.6／71.7 µs。在预声明的第 45–55 百分位范围内，同槽、两端各一次 ulock、wake 返回 0 等条件留下 207 个候选。193 个缺连续的八核记录，3 个超出可用写入段，2 个缺唯一后续调度标记，9 个分布在 6 个闭合写入窗内并可分类。每个通过样本都读到收端 `MACH_BLOCK`、发端在 wake 括取内发出的收端 `MACH_MKRUNNABLE`，以及收端稍后的唯一 `MACH_DISPATCH`。最近秩 p50 分别为就绪标记至调度标记 4.208 µs、wake 用户态返回标记至调度标记 2.834 µs、调度标记至 Wait 用户态返回标记 1.416 µs。此处没有验证收端切出时的 `TH_WAIT` 状态，9 个样本只说明这些已覆盖交接里的阶段顺序与时长。下一步复用保留的原始文件区分 CPU 两侧证据不足与切换链中断，再决定下一项可归因的优化。保留原 N、U 和完整 M1 门槛。[局部调度读回](/Users/cervantes/Cider/out/waitall-mac-dual-event-20261129-v1/scheduler-capture-v1/raw-readback-v2/result.json)

检查这 193 项后发现，±2 ms 保留窗里 184 项至少有一核缺前界，181 项至少有一核缺后界。两侧均可见的 CPU 上未观察到接续断裂。去除固定读回距离后，以紧凑定长数组逐核取严格最近的前后 dispatch，仍要求所有前后界和中间切换位于同一闭合写入窗且该窗没有已知丢失标记。解出 1,939,157 条 dispatch，读回进程实测最大 RSS 约 82 MiB。保留原 9 项的全部匹配标记，另取得 30 项。50 个调用包络落在闭合写入窗中，其中 39 项通过、8 项的全核前后界跨出写入窗、3 项缺唯一后续调度标记。其余 157 项的调用包络在窗外。被排除的记录保持，禁止以跨窗证据替代。[原距离排除明细](/Users/cervantes/Cider/out/waitall-mac-dual-event-20261129-v1/scheduler-capture-v1/dispatch-chain-exclusions-v1/result.json) · [最近前后界读回](/Users/cervantes/Cider/out/waitall-mac-dual-event-20261129-v1/scheduler-capture-v1/nearest-dispatch-readback-v1/result.json) · [读回资源统计](/Users/cervantes/Cider/out/waitall-mac-dual-event-20261129-v1/scheduler-capture-v1/nearest-dispatch-readback-v1/process-resource-observation.json)

39 项覆盖 11 个闭合写入窗。每项的接收方调度标记均晚于发端 wake 的用户态返回标记。就绪至调度、wake 返回标记至调度、调度至 wait 返回标记的最近秩 p50 分别为 4.375／3.000／1.374 µs。样本限于本轮中位附近、成功的双端单次 ulock 和通过覆盖核验的交接，不能换算全体唤醒收益。当前优先复核这一调度段在更低采集开销下能否重现，才据此选择优化；正式性能判定仍使用原 N、U 队列及其门槛，完整 M1 未通过。

本机 xctrace 27.2 的 `--show-recording-options` 能识别单独的 Thread Activity，未知名称对照被拒绝。下次复用已知原生阻塞和运行正例，先查该配置的原始输出、八核覆盖、丢失与资源占用，再与当前同负载 Wine 记录比较。当前只核对了 CLI 选项。 [本机选项读回](/Users/cervantes/Cider/out/waitall-mac-dual-event-20261129-v1/scheduler-capture-v1/thread-activity-cli-options.json)

### 单独 Thread Activity 的实机对照

在同一 arm64 原生夹具按原 2 秒上限附加，实际配置为 Blank + Thread Activity。通过只读文件描述符克隆 173,903,384 字节原始跟踪，源与副本摘要相同。夹具退出 0，保全后按计划结束本轮录制器。完整工作窗约 200 ms，八核切换接续且窗内未见已知丢失标记。收端阻塞至就绪 88.024 ms、就绪至调度 7.333 µs。早先同夹具的 System Trace 原始件为 1,044,407,944 字节。这两份原生原件体积相差约 83.35%，属于两轮观测。[原生实机及全核读回](/Users/cervantes/Cider/out/r-v1-system-trace-20261127/native-cli-thread-activity-v1/thread-activity-readback.json)

Wine 对照沿用同一隔离瓶、双端 PE、`msync`、每线程 1,024 次热身和 250,000 次工作量，录制上限保持 5 秒。Wine CLI 退出 0，录制器因保全监视最后一次 `lsof` 超时后的收尾而退出 1。原失败回执保持，后续克隆稳定的 4,090,155,952 字节原始件，按同轮 PID、两个宿主 TID 和工作时间核准。源与副本同摘要。相对完整模板轮的 5,519,241,216 字节，原始件体积少 25.89%。事后同启动代次的 x86 时钟复核距前置约 58.8 秒，偏移范围宽 209 ns，arm64 时间基准仍为 125/3。[运行及收尾](/Users/cervantes/Cider/out/waitall-mac-dual-event-20261129-v1/scheduler-thread-activity-v1/result.json) · [同轮读回](/Users/cervantes/Cider/out/waitall-mac-dual-event-20261129-v1/scheduler-thread-activity-v1/raw-readback-v1/result.json)

| 实测条件 | 同一来宾工作量墙钟 | 唤醒 p50／p99（µs） | 合格局部的就绪至调度 p50（µs） |
| --- | --- | --- | --- |
| 无录制 | 3.680 s | 6.5／78.3 | 待调度证据 |
| System Trace | 5.519 s | 11.6／71.7 | 4.375（39 项） |
| Thread Activity | 3.900 s | 7.3／71.5 | 1.667（75 项） |

三轮各有 3,906 个来宾样本。Thread Activity 的发端返回 0 等单次 ulock 条件筛到 230 项，75 项在 9 个闭合段通过逐核接续，另 79 项超出有效段、76 项缺连续切换链。原始 trace-info 有 12 个写入开始、10 个结束、3 处已知丢失，含与最后一段终点同刻度的一处，按闭区间排除。75 项的 wake 返回标记至调度、调度至 Wait 返回标记的 p50 分别为 0.501／1.167 µs。两种录制的局部样本及宿主条件不同，这一对运行用来检验取证成本及阶段时序，不归因模板的精确性能收益。两次保存失败及所有已排除样本均保留。[局部标记及分位](/Users/cervantes/Cider/out/waitall-mac-dual-event-20261129-v1/scheduler-thread-activity-v1/raw-readback-v1/result.json)

### 单自动事件的前置读预算候选

旧双端诊断约 57% 的收端样本进入实际 ulock。先测试一个单变量候选，在非 alertable 单个自动重置事件的原有资格分支，把一次原生 helper 内的登记前只读预算从 64 改为 128。单元素 WaitAll 包含在此范围。手动事件和多对象 WaitAll 仍为 64，零超时及 alertable 路径按原逻辑。读取仍在 owner 外，命中后仍由原 owner 下的获取路径重查，原登记、超时核算、通知、yield 和 `EINTR`／`EFAULT` 的同次重试预算沿用。外层重新竞争可再次进入 helper，128 是一次 helper 的迭代上限。

预期收益是更多状态变化可在进入 ulock 前被观察，从而缩短一部分交接。代价是额外 CPU 轮询，可能改变绝对／相对短超时附近的竞争时序和尾延迟。须以无录制的同负载正反序 A/B 先判断收益，并分两位宽核零超时、无信号到期、预先置位和到期附近竞争。进入正式验证仍须满足原 N 5 倍、CS ±3% 及 U 等门槛，回退为本轮 64 次基线。候选原生 SHA `ca58831c…`，复用之前精确重建的 `1d57fe0d…` 基线，同编译链接输入，300 个导出和链接依赖相同。独立签名 App 已构建并校验两套私有引擎的物理准入，候选非默认。[候选构建](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/auto-event-spin-budget-v1/result.json) · [独立 App](/Users/cervantes/Cider/out/waitall-mac-auto-spin-20261129-v1/app-validation.json)

两套载荷经标准 CLI 分别安装并创建无账号瓶。实际 `wineboot` 选择已绑定的 native，前缀内两位宽的 NTDLL 和 KernelBase 匹配。短试首次在提交前因复用包装器绑定错误退出，修复后沿用已装瓶。两侧各过双位宽 114 项，共 456 项。另有四次真实超时夹具，各覆盖零期限和先已置位的单次消费、绝对与相对无信号到期、各 24 个到期附近竞争，共 192 个竞争。未发信号的相对 8 ms 实测为 8.153–8.671 ms，绝对 8 ms 为 9.047–10.021 ms。夹具校验状态、时钟方向和一次消费，保留实际时长供诊断。[安装和首次启动](/Users/cervantes/Cider/out/waitall-mac-auto-spin-20261129-v1/paired-setup/result.json) · [正确性与无录制计时](/Users/cervantes/Cider/out/waitall-mac-auto-spin-20261129-v1/paired-pilot/result.json)

交流电、LPM0 下按 64／128／128／64 次顺序完成四轮，原双线程和 250,000 次工作量保持。两对的唤醒 p50 均为 3.9→3.9 µs，p99 分别为 78.2→77.7 µs 和 73.0→76.7 µs。中位数未改善，尾端变化方向不一致，保留 64 次，128 次候选不采用。独立复核通过实际 CLI、矩阵、超时、计时和私有 App／XPC／两瓶锁的收尾。没有新正式 N、U 性能判定，完整 M1 未通过。其余 N 单对象已归档的 PE64 结果先复算归表，避免重测历史 F27。[验收矩阵](85-m1-acceptance-matrix-20261024.md)
