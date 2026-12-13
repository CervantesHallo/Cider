# M1 余项：按原 N/U/S 与应用门禁核对

[本机协议 966 性能预览](174-r-v1-performance-preview-20261213.md)已完成保留原瓶的切换和一次无账号静音检查。协议 964 上的交接成绩与小时压力结果不转记到此版本。

依据：research17「测试与基准计划」原要求。83/84的结果不等于完整M1，也不覆盖全体Windows或游戏会话。当前继续可在Mac进行的部分，Windows主力机仍busy/不能重启、零连接。

**当前 M1 未通过。** [整合参考 `95675140…` 的逐项结果](#2026-12-13-当前候选的证据边界)中，原自动事件达 5.034 倍，私有临界区慢 19.55%，另六项单对象交接仅一项达到 5 倍，U 组 8／15 项落在 ±3% 内。该组合已通过[连续一小时的同步压力及泵节点回收](173-r-v1-waitall-width-admission-20261209.md#原参考的八线程连续一小时)，不能据此推断所有资源均无泄漏。

## 历史版本与前期检查

| 原项目 | 当前实际证据 | 下一步/边界 |
|---|---|---|
| 自动事件双线程信号到对端等待返回 p50 | `a2b92f5b…` 交流电原六轮 5.273 倍、私有 CS +2.19%。历史 F27 原交流电队列 5.0 倍、CS +0.61% | 当轮两个自动事件相关门槛通过 |
| 单对象信号量／互斥锁／手动事件交接 | 同一整合候选 `95675140…` 电池短测，PE32 信号量／互斥锁／手动事件为 4.286／3.000／3.935 倍，PE64 为 5.682／3.633／4.615 倍 | PE64 信号量在本组达到 5 倍。PE32 信号量、互斥锁和手动事件仍待优化，完整 N 待验收 |
| WaitAll许可、混合对象、8/64、APC、abandoned、命名/跨进程 | 两位宽当前短功能及自己的小时 | 保留原失败历史；未测项不借其它用例 |
| 随机3600秒/资源 | 自己的64547f41…/7b0cb109…78检查、758497967许可收支、peak36/fallback0 | 已过本轮，资源范围含启动/运行/退出，不泛化全进程泄漏证明 |
| 真实live登记终止回收 | 独立trace image双位宽各64轮0→1→0及missing-unwind负例 | 不是本体性能/hour或kernel-park/Windows对照 |
| U：CS/SRW/CV/WaitOnAddress/InitOnce | 双位宽、双模式正确性已过 | 全U基准±3%仍待，不能由正确性替代 |
| S：进程/线程、timer、IOCP、overlapped pipe及N混合 | 生命周期及新增双位宽、双模式正确性已过 | 不是吞吐/尾延迟证明；IOCP不直接塞入WaitForMultipleObjects |
| N：MsgWait、SignalObjectAndWait、Pulse、关闭中的句柄 | 新增双位宽、双模式18项契约已过；关闭等待中句柄不强造保证 | 超时仅观察；Pulse不宣称可靠交付；完整对象ping/尾分布仍待 |
| 应用级/CEF20次、5GB下载、游戏帧时间等 | 尚未在完整新R v1闭合 | 不换用户引擎或借v0图形/媒体游戏结果；依赖其它主题迁移与真实交互 |

## 2026-12-13 当前候选的证据边界

| 门槛 | 新的实际状态 |
| --- | --- |
| 原 WaitAll 20 项 | `65e1cdf0…` 首项的查重通过，其中 5 个 APC 检查失败，队列停止；`de595fc9…` 另名诊断 6 功能／14 短测均完成。旧证据对 APC 的优先级分歧未由当前 Windows 对照解决，不采用实验补丁。 |
| N 原负载 | `95675140…` 交流电正式两瓶六轮完整执行，唤醒 **5.034×** 达标，私有 CS **+19.55%** 不满足 ±3%。旧同瓶 4.941×／+10.74% 仍单列诊断，不拼接。该正式负载也不替代完整 N 的其它对象。 |
| 就绪和未就绪互斥锁 | 单次状态快照无 p50 收益；复用帧 TLS 的实测未完成且已有退步；有限自旋加长虽部分降低 p50，但 p99 上升并扩大期限窗口，三者均不采用。 |
| 私有 CS 布局试验 | 原生 `95675140…` 搭配 PE32 `7165823b…` 和 PE64 `5928c390…`。双宽双模式矩阵均过，四对同模式短测耗时缩短 8.26%–29.86%。正式两瓶 N 为 **4.867 倍、+38.18%**，两门均未过，回退原 PE。 |
| 有限互斥锁轮询 | `472cc9bd…` 已经双架构模型和两种来宾位宽实测。交接收益方向不同，512 次边界测试中原参考和候选都观察到已至期限才开始释放而等待取得。等待入口、内核返回和重查归因待核，未采用。 |
| 到期后的原生重查 | 两宽 256 条原生路径中 67 次到期释放后取得均经过原始等待返回及重查。分槽候选 `f4ac13f7…` 三批共 1,536 项含参考，候选符合时序的 387 次到期和 259 次提前释放与预期一致。有限交接四对 p50 退步，保留原参考。 |
| 分槽加无提示最终释放 | [组合诊断](173-r-v1-waitall-width-admission-20261209.md#分槽时钟和无提示快速释放的组合) 在两宽矩阵各通过 114 项。相对分槽单项的有限交接四对 p50 改善，但信号量两对及自动事件一对变慢。候选 768 份时序记录中，392 次到期、251 次提前及 96 次持锁符合预期，29 次跨界单列。未进入正式 N。 |
| 独立释放入口 | [34 项对照及 12 次边界](./173-r-v1-waitall-width-admission-20261209.md#独立的互斥锁释放入口) 通过两宽功能矩阵。候选 389 次到期超时、254 次提前取得、96 次持锁超时。29 次跨界单列。PE32 有限等待两对均慢 0.2 µs，自动事件两对反向，不采用。 |
| 私有临界区固定工作量 | [六次完整计数](173-r-v1-waitall-width-admission-20261209.md#固定操作数的临界区完整计数)、[顺序布局](173-r-v1-waitall-width-admission-20261209.md#临界区进入和退出的顺序布局)与[减少栈操作](173-r-v1-waitall-width-admission-20261209.md#无竞争进入和退出减少栈操作)已收尾。两版各通过两宽两模式功能和竞争转移。前者两对 msync 变慢，后者四对工作窗分别 +1.08%、−13.83%、−12.29%、−9.31%。不晋级，原两瓶 N 判定不变。 |
| 私有 CS 测试程序分派 | [八对同进程诊断](173-r-v1-waitall-width-admission-20261209.md#同一进程内绕过测试负载分派) 采用同一取放调用点，直接路径工作窗中位缩短 11.08%。第八对表路径的高指令记录保留。该结果不抵消正式 N 的 +19.55%，不计作引擎性能提升。 |
| 同进程返回首条路径 | [三组对照](173-r-v1-waitall-width-admission-20261209.md#同进程第三组返回首条路径) 24 组，切回时工作窗绝对变化中位 0.96%。表和直接两条路径均有启动间波动，不计引擎收益。 |
| 整合参考 U | [双位宽短测](173-r-v1-waitall-width-admission-20261209.md#整合参考的-u-双位宽预检及正式顺序)通过 372 项检查。首次同镜像[正式 90 项](173-r-v1-waitall-width-admission-20261209.md#整合参考的-u-正式成绩)全部完成，360 个测量批，11,772 项检查通过，8/15 格在 ±3% 内，U 未通过。 |
| KernelBase 完成态候选 | [双宽功能与同模式 PE64 配对](173-r-v1-waitall-width-admission-20261209.md#kernelbase-的-initonce-完成态与回退分离)。36 次均完成，12 对中 9 对改善，另 3 对变慢 26.62%、0.42%、28.80%，不采用。 |
| 四线程 InitOnce 分批计数 | [预热前后](./173-r-v1-waitall-width-admission-20261209.md#四线程-initonce-预热前后与连续执行)、[同进程双入口](./173-r-v1-waitall-width-admission-20261209.md#同进程交叉比较两种完成态实现)。两种实现同进程比较的 16 对中 7 对较快，不能作为稳定收益，不代替正式 U。 |
| 整合参考的交流电单对象 | [两瓶 36 次](./173-r-v1-waitall-width-admission-20261209.md#整合参考交流电两瓶的六格单对象交接)，147,456 个样本。PE32 信号量、手动事件、互斥锁分别 3.829、4.128、3.548 倍，PE64 分别 4.714、5.419、3.789 倍。 |
| 有单等待提示的信号量释放 | [34 次同模式与 12 次双瓶](./173-r-v1-waitall-width-admission-20261209.md#缓存信号量释放的同模式与跨模式结果)。原生及 Wine 功能通过，PE64 同模式一对 p99 变慢，候选两瓶 PE32／PE64 仅 4.282／3.568 倍。 |
| 信号量交接与缓存引用 | [两组 24 次跟踪](173-r-v1-waitall-width-admission-20261209.md#信号量交接与就绪通知的同轮边界)和[引用初读 50 次同瓶对照](173-r-v1-waitall-width-admission-20261209.md#就绪帧候选的同瓶-wine-结果)均已收尾。PE32 互斥锁 p50 和 PE64 自动事件 p99 各两对增加，不采用。 |
| 整合参考 N 正确性 | [两瓶双宽 8 次](173-r-v1-waitall-width-admission-20261209.md#整合参考两瓶的多对象等待和消息契约)共 928 项通过，含 WaitAny 2/8/64、WaitAll 2/8、消息、信号交接及超时状态。不解决先前的 APC 分歧。 |
| 整合参考 U/S 正确性 | [新增 server 两次](173-r-v1-waitall-width-admission-20261209.md#整合参考的-server-同步矩阵)共 228 项通过。历史 msync 两次另行读回。保留 U 性能 8/15 的失败。 |
| 信号量收端就绪事件 | [12 次实测](173-r-v1-waitall-width-admission-20261209.md#信号量交接中收端就绪事件的原生分段)，原生让出覆盖半程的样本占中位带 910/1,780、尾部 17/166。[替换调度入口](173-r-v1-waitall-width-admission-20261209.md#两个-darwin-调度入口的原生筛选)只做原生模型，未采用。 |
| 整合参考短压力 | [8 线程 45 秒](173-r-v1-waitall-width-admission-20261209.md#整合参考的八线程短压力预检)，78 项检查通过。许可取得与成功归还各 14,838,674 次，泵峰值 36，退出后在用节点为零。另有两个非零提示桶。 |
| 线程 CPU 计时 | [原生时间校准及开销](./173-r-v1-waitall-width-admission-20261209.md#线程运行时间与微秒采样扰动)。两个架构共 32,768 对读数。原生交接内部双读使选中项 p50、p99 八对全升，不作 Wine 停调量。 |
| 信号量批次计数 | [两端门控与批外读数](173-r-v1-waitall-width-admission-20261209.md#信号量收发两端的整批外部计数)。12 份合格计时，开关差异正反序不一致，另有一次因 PID 绑定拒绝。 |
| 单等待轮询分组 | [同瓶 29+25 项](173-r-v1-waitall-width-admission-20261209.md#轮询分组的真实-wine-结果)。18 项功能通过，1 对交接跨中断单列，另 13 对中 12 对 p50 上升，不采用。 |
| 信号量与辅助事件 | [16 次分角色计数](173-r-v1-waitall-width-admission-20261209.md#信号量与辅助自动事件的-wine-路径计数)。单等待分组的原始等待调用增加 35,967，按每个角色相同机会数比较，发端等待完成的增量最大。 |
| 自动事件短观察 | [50 项同瓶实测](173-r-v1-waitall-width-admission-20261209.md#缓存短观察的同瓶实测)，目标 p99 和 p99.9 两对均升，不采用。另有[两瓶共 1,536 次期限竞争](173-r-v1-waitall-width-admission-20261209.md#自动事件相对阈值与绝对期限的竞争)，单次消费检查通过。 |
| S 组 IOCP | [24 项软件投递](173-r-v1-waitall-width-admission-20261209.md#整合参考的双向-iocp-软件投递) 共 458,752 包，双位宽、双模式、2／4／8 线程。八线程四对 p99.9 均升，未分离泵 CPU 与能耗。 |
| S 组管道与混合等待 | [三对象 24 项](173-r-v1-waitall-width-admission-20261209.md#整合参考的重叠管道读写与三对象等待)与[句柄对照 32 项](173-r-v1-waitall-width-admission-20261209.md#同一管道程序的单句柄与三句柄对照)，共 1,114,112 个计时包。三对象跨模式 12 对 p50、p99 全升，吞吐全降。单句柄仍有差距。 |
| S 组管道完成 | [双宽原件 8 次短跟踪](173-r-v1-waitall-width-admission-20261209.md#管道挂起读的系统-apc-与完成事件)。各模式 288 个挂起读均收到 64 字节并完成回报。信号和唤醒路径不同，不证明耗时归因。 |
| 上下文就绪候选 | [8 项线程与 8 项路径对照](173-r-v1-waitall-width-admission-20261209.md#新建线程上下文时初始化完成状态)，另有[16 项无跟踪计时](173-r-v1-waitall-width-admission-20261209.md#上下文初始化的无跟踪性能对照)。两对跨段单列。双线程四对尾延迟上升，不采用。 |
| S 组计时器 | [原件 24 项](173-r-v1-waitall-width-admission-20261209.md#原参考的计时器和事件混合等待) 共 229,376 次，msync 的 p50 名义偏差 11 对上升，工作进程和服务端每次 CPU 12 对上升。 |
| 重新设定 | [12 份状态记录](173-r-v1-waitall-width-admission-20261209.md#同步计时器重新设定后的旧信号)中，未消费后重设的自动计时器误唤醒在原件／重链参考／候选为 96／96／0 次。候选仍有消费后查询分歧。[候选 48 项回归](173-r-v1-waitall-width-admission-20261209.md#重新设定候选的性能回归)无稳定性能收益。 |
| 消费后查询 | [读取当前状态](173-r-v1-waitall-width-admission-20261209.md#计时器消费后的非消费式查询) · [条件查询](173-r-v1-waitall-width-admission-20261209.md#仅在自动计时器可能已消费时读取实际值)。每版 1,728 对查询与等待一致。条件版相对全读版的 msync 八线程查询吞吐配对变化中位数 +11.63%，server 的八线程吞吐四对均下降。未晋级。 |
| S 组句柄 | [线程及进程句柄](173-r-v1-waitall-width-admission-20261209.md#线程及进程句柄与事件混合等待)，两位宽、两模式和反序共 16 项，2／4／8 个等待者共 59,136 次返回。线程组吞吐十二对上升，进程组退出前至返回 p50 十二对上升。含退出开销与较晚起等样本，不能当作纯唤醒。 |
| 当前参考连续小时 | [独立跑满 3,600.016 秒](173-r-v1-waitall-width-admission-20261209.md#原参考的八线程连续一小时)，78 项无失败，4,686 份现场快照，许可收支相等，泵节点峰值 36、退出在用 0、备用分配 0。提示桶另有三处非零。来宾句柄数无效。 |
| 泵线程 | [35 秒独立角色诊断](173-r-v1-waitall-width-admission-20261209.md#独立确认服务端泵线程) 仅在同批识别出泵线程，占该批服务进程 CPU 的 96.51%。 |
| 互斥锁接收端 | [互斥锁分段](173-r-v1-waitall-width-admission-20261209.md#互斥锁交接与接收端就绪通知) 12 次，8,192 对同轮记录。参考中位带就绪通知覆盖半程 319／437，尾部 7／45。另有[互斥锁接收端分段](173-r-v1-waitall-width-admission-20261209.md#互斥锁接收端就绪通知内部计时) 3＋9 项。开启记录时调度调用覆盖至少一半交接时间的样本在中位带为 878／1,763，尾部为 19／165。不能换算为可省的执行时间。 |
| 互斥锁协调路径 | [批外 CPU](173-r-v1-waitall-width-admission-20261209.md#互斥锁交接两端的批外计数) · [放锁后区间](173-r-v1-waitall-width-admission-20261209.md#互斥锁放锁后等待返回与再次取得协调锁) · [协调等待](173-r-v1-waitall-width-admission-20261209.md#互斥锁重新取锁中的底层协调等待) · [错误码筛选](173-r-v1-waitall-width-admission-20261209.md#唤醒调用直接返回错误码的原生筛选)。4,096 对中 1,492 对曾调用底层对象等待，其中 92 对在重查时再次调用协调等待，90 对与通知序号相同。载荷唤醒直接返回错误码未显示稳定收益。 |
| 入口时钟 | [期限功能](173-r-v1-waitall-width-admission-20261209.md#入口时钟候选的双位宽功能实测) · [短轮询](173-r-v1-waitall-width-admission-20261209.md#入口时钟候选的多对象轮询) · [八线程复验](173-r-v1-waitall-width-admission-20261209.md#八线程共同起跑的独立复验)。22 项回归与 4 项时限检查通过，16 项短轮询未达标。另做 16 项八线程共同放行，零等待吞吐改善 PE32 为 4／5，PE64 为 2／5。候选未采用。 |
| 后续 | 按[剩余性能差距](173-r-v1-waitall-width-admission-20261209.md#以已完成的对照定位同步性能差距)在[共享临界区及 InitOnce 分段](173-r-v1-waitall-width-admission-20261209.md#共享临界区与八线程初始化的工作窗口)基础上先分离同批 CPU 和持有者变化，保留互斥锁优化任务。N、U、S、能耗、整包、Steam 和《魔女的夜宴》尚未验收。 |

[本日实机、核读和清理证据](173-r-v1-waitall-width-admission-20261209.md)

## 2026-11-29 叠加候选验收状态

| 门槛 | 当前 KernelBase＋NTDLL 非默认候选 |
| --- | --- |
| 单事件唤醒至少 5 倍、私有 CS ±3% | 独立 AC 六轮执行通过，实际 2.8537 倍、CS +12.50%，两项性能门槛未过。电池批次第六轮后置供电被拒绝，六份原件均保留。 |
| 整套 U 两模式 ±3% | 独立电池 90 轮为 10/15；40 轮模式交叉及两／八线程完整阶段计数用于定位，正式判定保持。 |
| U/S 矩阵 | 同候选 `msync`、`server`、双位宽各 114 项经过实机及独立复核。 |
| WaitAll 扩展、N 其它对象及连续小时 | 先前 F27 已取得的部分证据保留。这组精确候选的其余必要门槛继续按原计划验收。 |
| Steam 和应用 | 应用级门槛仍待。用户报告的 Steam 字体偏糊已列入应用回归，待核 Retina 缩放与字体渲染。 [待办](../plan/13-roadmap.md) |

当前同宿主 F27 对照用于辨别两次 5 倍门槛差异，保留原 5 倍、CS ±3% 和正式 U 门槛。[当前运行记录](172-r-v1-native-scheduler-trace-20261127.md#叠加候选的单事件-n-门槛)

### 历史 F27 三类单对象的原始尾分布

复算原 LatePark 的 PE64 实际 CLI、双同步模式会话与每轮 4,096 个样本。信号量在较早批次，手动事件和互斥锁在后续批次，每类各只有一对。互斥锁 `msync` 的来宾完成标记后有 9 行原宿主转储，保留原完整日志及原解析拒绝，以下仅统计来宾完成前的样本。此次没有重新运行 Wine。[六份原始读回和摘要](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/pair-f27-historical-tail-audit-20261129-v1.json)

| 对象 | `server` → `msync` p50（µs） | p99（µs） | p99.9（µs） | p50 比 |
| --- | --- | --- | --- | --- |
| 信号量 | 11.1 → 5.5 | 88.8 → 79.2 | 134.6 → 87.3 | 2.02 倍 |
| 手动重置事件 | 38.8 → 10.1 | 629.7 → 121.8 | 7,013.6 → 591.9 | 3.84 倍 |
| 互斥锁 | 33.7 → 13.2 | 367.8 → 134.9 | 10,075.0 → 571.9 | 2.55 倍 |

历史 F27 的自动事件曾达到 5 倍，这三类各自的一对基线仍低于 5 倍。单自动事件的新 128 次预算的无录制 A/B 中位数和基线同为 3.9 µs，保留 64 次。当前叠加候选也仍待正式 N、U、稳定性及应用验收。[轮询 A/B](172-r-v1-native-scheduler-trace-20261127.md#单自动事件的前置读预算候选)

### 当前叠加候选的三类单对象电池实测

沿用正式 N 的两只无账号候选瓶，以同一叠加 NTDLL 和 KernelBase、同一原生库及原 PE32／PE64 夹具，交错比较 `server` 与 `msync`。三类各两位宽、每格一对，共 12 个真实 CLI 退出 0。每轮由两条线程完成 1,024 轮预热及 32,768 轮测量，原始 QPC 每 8 轮抽样，合计 49,152 项。各轮的前后端点均为电池供电、LPM0。独立复核了会话、实际载荷、六对分位、旧 240 份回执和私有 App、XPC 及目标瓶锁收尾。12 个来宾完成标记后均无对象转储。[实机回执](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/kernelbase-single-object-battery-v1/result.json)

| 对象 | 位宽 | `server` → `msync` p50（µs） | p99（µs） | p50 加速 |
| --- | --- | --- | --- | --- |
| 信号量 | PE32 | 12.2 → 5.1 | 75.8 → 54.9 | 2.39 倍 |
| 信号量 | PE64 | 13.0 → 5.5 | 84.7 → 74.4 | 2.36 倍 |
| 手动重置事件 | PE32 | 12.3 → 5.1 | 73.1 → 61.8 | 2.41 倍 |
| 手动重置事件 | PE64 | 11.9 → 4.7 | 71.0 → 70.1 | 2.53 倍 |
| 互斥锁 | PE32 | 11.3 → 5.7 | 77.6 → 78.7 | 1.98 倍 |
| 互斥锁 | PE64 | 10.7 → 5.5 | 58.1 → 81.2 | 1.95 倍 |

手动事件 PE32 的 p99.9 同时由 98.9 增到 169.0 µs。按既有样本顺序把每轮互斥锁分成八个连续 512 项块，PE64 的 `msync` 每块 p99 都高于对应的 `server` 块，PE32 有五块较高。这是各自一轮的分段对照，提示 PE64 尾部差并非仅集中在一个测量块。优先在相同互斥锁负载上拆开释放和等待的调用边界。正式 N 的交流电队列和 U 队列单列，完整 M1 仍未通过。[互斥锁分段复算](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/kernelbase-single-object-battery-v1/mutex-block-readback.json)

### PE64 互斥锁释放和等待的调用边界

沿用两只叠加候选瓶、原线程握手和同一工作量，按 `server` 仅计时、`msync` 仅计时、`msync` 分段、`server` 分段各跑一轮，每轮 4,096 项。仅计时的 p50／p99 分别为 11.0／57.8 µs 和 5.5／78.8 µs，复现 `msync` 的中位改善与 p99 上升。分段轮的 p50／p99 为 `msync` 6.3／74.0 µs、`server` 12.1／67.7 µs。额外 QPC 会改变时序，两个条件独立保留。四次 CLI 均退出 0，两端均为电池／LPM0，旧 12 个实机日志和 240 份旧回执摘要保持，私有 App、XPC 和双瓶锁收尾通过。[调用边界及完整日志索引](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/kernelbase-mutex-boundaries-battery-v1/result.json)

两次分段的 p99 尾各 41 项。`msync` 有 38 项、`server` 有 40 项的收端等待入口标记晚于发端释放返回标记。上述子组的间隔 p50 分别为 73.0／60.8 µs。其他 3／1 项的等待括取跨释放返回，保留原样。这些时钟标记将多数尾延迟定位到进入互斥锁等待前，下一轮查收端此前发出的就绪事件及宿主调度。此次没有观测内核停驻或实际运行状态。正式 N、U 和完整 M1 未通过。[四轮分段回执](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/kernelbase-mutex-boundaries-battery-v1/result.json)

随后仅在收端原 `SetEvent(ready)` 前补一个 QPC，原 Wait 入口标记沿用，用同瓶先 `msync` 后 `server` 各跑一轮。两次 CLI0、前后电池／LPM0、各 4,096 项，既有四次分段和 12 轮日志摘要保持。实测唤醒 p99 为 83.3／64.9 µs。两次 p99 尾各 41 项，82 项的释放返回标记都落在收端就绪发送前置标记与 Wait 入口标记之间，而且该段与唤醒计时的重叠均占当项总时长至少一半。两端模式的尾部该段 p50 分别为 83.6／74.7 µs。这段计时包含就绪发送调用及其后至 Wait 入口的间隔，尚无实际内核停驻或具体调度时长。接续拆开 `SetEvent(ready)` 返回前后，并核其原生调度提示路径。[就绪发送的两轮回执](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/kernelbase-mutex-ready-signal-battery-v1/result.json)

再加入 `SetEvent(ready)` 返回后的 QPC，沿用同两只叠加候选瓶和原测量轮次。两次 CLI0，前后均为电池／LPM0，旧分段及就绪记录保持。加入标记后的唤醒 p99 为 `msync` 82.0 µs、`server` 52.6 µs。各自 p99 尾的 41 项中，就绪调用括取与唤醒计时重叠至少一半的分别有 41／36 项，返回后至 Wait 入口的间隔达到这一比例的均为 0。两组尾部的调用括取 p50 为 86.3／66.1 µs，返回后间隔 p50 均为 0.5 µs。调用的用户态括取涵盖调用过程中可能发生的调度，继续查原生路径，不将时长直接归为某条系统调用或引擎代码执行。[就绪调用返回的两轮回执](/Users/cervantes/Cider/out/waitall-mac-initonce-fastpath-20261129/kernelbase-mutex-ready-return-battery-v1/result.json)

复用已签名的双端诊断 App 与精确原生探针，在新建的独立 `msync` 瓶中验证收端的就绪事件。来宾握手及工作量沿用，抽样点的就绪发送改用带旧状态指针的 `NtSetEvent`，四轮按关／开／开／关切换探针。四轮各 4,096 项、CLI0、前后电池／LPM0，开关轮的唤醒 p50 为 7.0／6.9／6.9／6.9 µs，p99 为 83.7／83.2／83.7／84.6 µs。两开启轮将 4,096 份原生记录分别按实际收端线程、就绪事件槽、序号和成功状态配对。既有瓶和历史日志摘要通过读回，私有 App、XPC 和新瓶锁收尾通过。[诊断实机与原生样本](/Users/cervantes/Cider/out/waitall-mac-dual-event-20261129-v1/mutex-native-ready-battery-v1/result.json)

开启轮的端到端 p99 尾各 41 项，原生 `sched_yield` 的调用括取 p50 均为 82.625 µs。用来宾标记扣除整段就绪调用中落在端到端计时之外的长度，再留出两个 QPC 刻度的余量，得出重叠时长下界。这个下界在 39／41、41／41 项中占当次唤醒至少一半。尾部两组分别有 35／34 次实际 ulock wake，其中 31／32 次返回 0，未见 Mach send。该轮已经将多数尾延迟定位到收端就绪发送内部的调度提示。探针未记录该段内线程的在核或可运行状态，也未用 wake 返回值推断接收方实际调度。下一步先核本机调度提示的实现及可替代路径，再选单变量对照。正式 N、U 和完整 M1 仍未通过。

### 快速自动事件改用 thread_switch 的候选

本机 macOS 26.7 的自有 x86_64 夹具在 Rosetta 下实际进入 `sched_yield` 再到 `swtch_pri`，断点、栈和正常退出已保留。Apple 发布的 XNU 源码中，`swtch_pri` 在调度器决定应让步时临时降低当前线程优先级。`thread_switch` 的 `SWITCH_OPTION_NONE` 分支仍可请求让步，参数不要求降优先级、等待或指定接收线程。公开源码与本机实际走到的用户态入口分别记证。互斥锁两次探针的 82 个尾部均走快速 `NtSetEvent`。 [本机调用路径](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/mutex-api-boundaries-v1/yield-native-host-v1/branch.stdout) · [Apple libpthread 源码](https://github.com/apple-oss-distributions/libpthread/blob/main/src/pthread.c#L2094) · [对应 XNU 分支](https://github.com/apple-oss-distributions/xnu/blob/xnu-12377.121.6/osfmk/kern/syscall_subr.c#L151)

构建单变量非默认候选，在快速自动事件原 `0→1` 提交完成后的相同位置调用 `thread_switch(MACH_PORT_NULL, SWITCH_OPTION_NONE, 0)`，并在初始化时解析和预热。沿用原资格检查，在缺少符号时进入原慢路径。事件值、发布、通知、等待和普通路径保持原逻辑。收益假设是保留原来的让步而缩短发端恢复的长尾，代价是不同的调度选择可能拖慢常见交接。回退为同一构建输入的 `1d57fe0d…` 基线。候选 `cc6ffb4d…`、300 个导出及依赖校验已通过。用同一隔离 App 的双位宽功能检查和电池正反序短测，分别验证自动事件中位数、互斥锁尾部是否稳定改善。正式 N 的 5 倍、CS ±3% 和 U 门槛单独保留。 [候选构建回执](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/fast-event-neutral-switch-v1/result.json)

同机 Rosetta 自有夹具以与候选一致的参数解析并调用 `thread_switch`，返回 `KERN_SUCCESS`。隔离 A/B App 的两套物理安装路径和精确 native 摘要均已绑定，签名核验通过。 [本机调用回执](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/mutex-api-boundaries-v1/yield-native-host-v1/call-neutral-switch.stdout) · [隔离 App](/Users/cervantes/Cider/out/waitall-mac-neutral-switch-20261129-v1/app-validation.json)

两套标准安装与 `wineboot` 均完成。基线与候选各过双位宽 114 项矩阵，共 456 项。原自动事件夹具和 PE64 互斥锁各按基线／候选／候选／基线跑四轮，供电端点均为电池／LPM0。报告回收私有 App、XPC，并核两瓶空锁。以下短测为同同步模式下的两个 native 版本比较。[安装回执](/Users/cervantes/Cider/out/waitall-mac-neutral-switch-20261129-v1/paired-setup/result.json) · [短测回执](/Users/cervantes/Cider/out/waitall-mac-neutral-switch-20261129-v1/paired-pilot/result.json)

| 夹具 | p50 正序／反序（µs） | p99 正序／反序（µs） |
| --- | --- | --- |
| 自动事件 | 3.8 → 3.2／3.9 → 3.2 | 76.8 → 15.7／78.6 → 16.8 |
| PE64 互斥锁 | 5.5 → 4.9／5.4 → 4.8 | 81.5 → 18.2／78.9 → 17.9 |

短测两项中位数和尾部同向改善，保留候选继续验收。使用标准入口新建同一候选的 `server` 对照瓶，确认 `wineboot` 结束、目标锁空闲后仅切换这只新瓶的同步模式。沿用原 v4 PE、250,000 轮唤醒、四线程各 1,600 万次热身和 2.56 亿次私有临界区测量，按原六轮顺序执行。六次 CLI0，实际模式及两瓶载荷匹配，电池／LPM0 两端回执有效，私有 App、XPC 和双瓶锁收尾通过。

`server`／`msync` 的唤醒 p50 中位数为 11.6／3.2 µs，加速 **3.625 倍**。私有 CS 为 1.094／1.474 ns/op，`msync` 增加 **34.73%**。两项均未达到原 5 倍和 ±3% 条件。本组单列为新候选的电池六轮，旧交流电结果、完整 U 及 M1 判定保持。[原工作量六轮与门槛](/Users/cervantes/Cider/out/waitall-mac-neutral-switch-20261129-v1/candidate-n-gate-battery-v1/result.json)

为定位私有 CS 差异，派生夹具仅执行原私有临界区本身，沿用同两瓶、相同线程数及热身和循环次数。按 `server`／`msync`／`msync`／`server` 完成四轮，实际分别为 1.115／1.787／1.089／1.108 ns/op。两对变化分别为 +60.27% 及 −1.71%。去掉前序项目仍出现一次慢轮，但两对差异不稳定。这四轮用于定位，下一步对慢轮核对每个工作线程的实际 CPU 时间、核驻留与计时窗口，保留正式六轮读数。[仅私有 CS 四轮](/Users/cervantes/Cider/out/waitall-mac-neutral-switch-20261129-v1/candidate-private-cs-only-battery-v1/result.json)

已有线程命名和宿主门控夹具改用每线程独立的 CS，沿用原 1,600 万次热身及 2.56 亿次测量，每线程各 32 个批次。门控只用于四线程的宿主计数和来宾 QPC 对齐。四次 CLI0，测量工作窗口依次为 2.278／2.245／2.266／2.257 秒，配对差 −1.43%／+0.38%，未复现此前较慢运行。各轮合计线程 CPU 约 6.79–6.82 秒，P 核上的 CPU 时间占 76.33%–76.61%，指令数约 1,028.0–1,028.9 亿。宿主计数校验了线程身份和工作窗口的上下界，保留两端的少量门控交接支出。[每线程 CPU、核类别及对时](/Users/cervantes/Cider/out/waitall-mac-neutral-switch-20261129-v1/candidate-private-cs-worker-cpu-battery-v1/result.json)

回到原 CS-only 循环，不引入宿主门控，仅将已有的首末批次 QPC 回传。两个正反序的四轮组都完成，八次 CLI0，前后均为电池／LPM0。四个配对的外部墙钟差依次为 −2.70%、+0.37%、−0.01%、+0.72%。同轮第 3 个 `msync` 与紧接第 4 个 `server` 的工作窗口均变长至约 2.77 秒，其余六轮为约 2.23–2.34 秒。八轮开始和收尾的总间隔为 0.09–0.17 ms。观测到的慢段在工作区间内，且两种模式各出现一次。测量仍待有实际慢轮的非门控宿主 CPU 计数，三套结果分别保留。 [原墙钟与每线程窗口](/Users/cervantes/Cider/out/waitall-mac-neutral-switch-20261129-v1/candidate-private-cs-window-battery-v1/result.json)

再沿用同一循环和两个瓶，在工作开始前标记四个线程名和本轮令牌，宿主常驻读数器通过本轮 Wine PID、出生时间、加载器和内核 TID 绑定。来宾无需等待宿主放行。八轮均正常退出，各 18 次请求。仅计算各线程实际 QPC 工作窗口内的计数差，约覆盖开始后的 1.3 秒，起止各有原时钟校准。数据和终态私有 App、XPC、瓶锁通过复核。 [无门控实测与终态](/Users/cervantes/Cider/out/waitall-mac-neutral-switch-20261129-v1/candidate-private-cs-live-cpu-battery-v1/result.json)

四轮工作窗口约 2.26–2.35 秒，另外四轮为 2.77–3.55 秒，后四轮包含三次 `server` 和一次 `msync`。八轮抽测区间的工作线程 CPU 占用为 87.9%–89.2%，P 核 CPU 时间占 71.3%–73.0%，周期数约 3.37–3.39／CPU ns。快组的指令／周期为 5.72–5.91，慢组为 4.38–5.11。读数将慢轮的差异定位到工作期间的执行速率，本轮没有确定降低指令率的原因。样本局限在实际采集的工作区间。正式 N 的原结果及 U、应用、稳定性门槛保持。接续对精确 `thread_switch` 候选拆测自动事件常见唤醒路径的原生区段。 [归一化计数对照](/Users/cervantes/Cider/out/waitall-mac-neutral-switch-20261129-v1/candidate-private-cs-live-cpu-battery-v1/counter-comparison.json)

### thread_switch 候选的自动事件中位路径

在既有双端探针中仅替换与新候选相同的预热及快速 `0→1` `thread_switch` 调用。复用原接收侧对象，导出和链接依赖匹配原探针。独立签名 App 和新瓶通过物理路径和组件摘要准入，用原 250,000 轮双线程自动事件夹具执行关／开／开／关。四次 CLI0，每轮 3,906 项，前后电池／LPM0，实际会话绑定试验模式和新引擎。私有 App、XPC 及瓶锁收尾证据通过。唤醒 p50 为 4.4／4.7／4.7／4.3 µs，p99 为 19.3／18.5／19.5／18.7 µs。关闭轮仍用了来宾阶段标记和原生 API 入口。计数留在探针组，正式 N 的 3.625 倍和 CS +34.73% 不改写。 [原生构建](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/n-dual-event-v1/neutral-switch-trace-build-v1/result.json) · [四轮原始路径](/Users/cervantes/Cider/out/waitall-mac-neutral-switch-dual-20261129-v1/trace/result.json)

来宾第 45–55 百分位区间包含并列值，两次开启轮分别有 444／502 项，收端执行原始 ulock 等待的有 191／219 项，其余 253／283 项没有该等待调用。前组的原始唤醒 p50 约 1.08／1.04 µs，唤醒返回标记至等待返回标记的有符号 p50 约 1.04／1.00 µs。后组原生 `NtWaitForSingleObject` 的 p50 均为 0.25 µs，原生发送 p50 为 0.666／0.625 µs。按原来宾标记，后组发送调用 p50 均为 1.8 µs，等待调用 p50 为 1.3／1.4 µs。其中 138／145 项在发送返回标记之后才到等待入口，条件间隔 p50 均为 0.8 µs。跨线程区间可重叠，分位值不相加。接续用同一候选的纯计时和不含原生探针的来宾标记区分真实开销与测量开销，再选直接的中位路径改动。 [从原始标记复算](/Users/cervantes/Cider/out/waitall-mac-neutral-switch-dual-20261129-v1/trace/median-marker-readback.json)

2026-11-30 同一份无原生插桩的 `thread_switch` 候选在原 `msync` 试用瓶完成六轮交流电正反序诊断。顺序为纯计时、Win32 边界标记、原生 API 边界标记、原生 API 边界标记、Win32 边界标记、纯计时。六次 CLI0，各 3,906 项，输出和会话摘要绑定实际指定夹具。两对纯计时的 p50 为 3.4／3.2 µs，对应 Win32 标记为 4.3／4.2 µs，约多 0.9／1.0 µs；这两对的原生 API 标记也为 4.3／4.2 µs。探针中的较大来宾调用间隔含测量开销，后续以无标记分布判断候选收益。纯计时的 p99 两轮分别为 22.4／14.5 µs，保留轮间差异。前后交流电／LPM0、App／XPC 收尾及瓶锁通过。 [六轮同候选回执](/Users/cervantes/Cider/out/waitall-mac-neutral-switch-20261129-v1/candidate-auto-event-guest-markers-ac-v1/result.json)

### 调度提示按等待登记触发的候选

在已测的 `thread_switch` 版本上做一个单变量改动，快速自动事件 `0→1` 提交前若观察到单对象等待提示或多对象登记，保留原提交后的让步，其他情况下省掉该调度提示。此处只读取保守提示，登记状态可并发改变。原可等待对象状态、通知、恢复、慢路径和 `server` 分支仍按原顺序。预计可减少没有观察到等待登记时的切换开销，也可能延后即将进入等待的线程。用同一 App 下的两套精确引擎、双位宽矩阵及自动事件／PE64 互斥锁原纯计时正反序验证。回退为当前无条件 `thread_switch` 的 `cc6ffb4d…`。新候选 `5b3dd060…` 已构建，导出 300 项和链接依赖匹配，采用仍按原性能、稳定性及应用门槛。 [差异与编译回执](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/fast-event-waiter-yield-v1/result.json)

两套精确引擎完成隔离安装和首次 `wineboot`，32 位、64 位矩阵共 456 项通过。两个纯计时夹具都按基线／候选／候选／基线执行，前后均为交流电／LPM0。自动事件的正反序 p50 从 3.2／3.2 升到 3.4／3.5 µs，p99 从 16.2／16.6 升到 18.1／16.8 µs。PE64 互斥锁的 p50 从 4.8／4.9 升到 5.2／5.3 µs，p99 从 17.5／17.7 升到 18.1／18.6 µs。八轮 CLI0，会话、私有 App／XPC 和两瓶收尾均核过。候选在两对中均未改善，保留无条件 `thread_switch`，接续该版本的交流电原 N 对照。 [实际安装](/Users/cervantes/Cider/out/waitall-mac-waiter-yield-20261130-v1/paired-setup/result.json) · [无录制正反序](/Users/cervantes/Cider/out/waitall-mac-waiter-yield-20261130-v1/paired-pilot/result.json)

### 无条件 thread_switch 候选的交流电原 N 对照

2026-11-30 在电池六轮用过的原两只无账号瓶上执行独立交流电队列。保持同一 `cc6ffb4d…` 引擎、原 v4 PE、原轮次和六轮顺序，恢复原来每 5 秒的背景 CPU 和 pageout 观测。六轮实际都退出 0，前后为交流电／LPM0。唤醒 p50 的 `server`／`msync` 中位数为 11.8／3.3 µs，加速 **3.576 倍**。私有 CS 为 1.278／1.213 ns/op，`msync` 低 **5.09%**；作为模式一致性对照，差值绝对值仍超出 3%。两门未通过。交流电和电池六轮保留为两组，终态 App、XPC 和两瓶锁通过。 [交流电原工作量六轮](/Users/cervantes/Cider/out/waitall-mac-neutral-switch-20261129-v1/candidate-n-gate-ac-v1/result.json)

同一对瓶和同一候选另完成信号量、手动重置事件和互斥锁的 PE32／PE64 对照。每格按预声明顺序实测一对，共 12 次 CLI0、每次 4,096 项，前后均交流电／LPM0。原始 QPC 复算及实际引擎、参数和同步模式会话摘要匹配；12 轮无完成后对象转储，App、XPC 与两瓶锁收尾通过。 [三类双位宽实机](/Users/cervantes/Cider/out/waitall-mac-neutral-switch-20261129-v1/candidate-other-n-ac-v1/result.json)

| 对象 | 位宽 | `server` → `msync` p50（µs） | p99（µs） | p50 加速 |
| --- | --- | --- | --- | --- |
| 信号量 | PE32 | 12.1 → 5.4 | 65.4 → 17.8 | 2.24 倍 |
| 信号量 | PE64 | 11.9 → 4.8 | 67.6 → 17.3 | 2.48 倍 |
| 手动重置事件 | PE32 | 12.2 → 4.8 | 71.7 → 18.0 | 2.54 倍 |
| 手动重置事件 | PE64 | 12.1 → 4.4 | 61.1 → 18.1 | 2.75 倍 |
| 互斥锁 | PE32 | 11.3 → 5.1 | 68.6 → 18.8 | 2.22 倍 |
| 互斥锁 | PE64 | 10.9 → 5.0 | 66.7 → 17.9 | 2.18 倍 |

收端快速等待返回 `STATUS_PENDING` 时，目前先提升取消保护并释放已有缓存引用，再通过原普通路径重新查找。已回读引用计数、关闭标记和句柄复用分支。下一项验证能否让普通路径复用仍开放的缓存引用，同时用实机覆盖关闭和复用竞态及唤醒性能；失效引用仍需原查找流程。此处为备选方向。正式 N、U 与完整 M1 未通过。

### 单事件等待回退复用缓存引用

在已测的无条件 `thread_switch` 版本上，仅在单事件非 alertable 等待回退时尝试沿用已固定的缓存引用。提升取消保护后重新检查事件类型、等待权限和关闭标志，合格时由原栈帧继续持有并在原收尾点释放。缓存关闭标志统一发布和读取，缓存字段仍由引用计数保护。关闭、无权限或不匹配的引用仍按原顺序释放并交给普通查找。快速 SetEvent 的回退保持原释放路径。

取消测试取实际栈帧函数的精确片段，在 x86_64 和 arm64 上分别通过原有 28 种排队、提升和清理场景及 5 个引用保留／拒绝定点场景。定点测试包含另一线程先关闭原句柄后，回退拒绝这份已闭引用。Win32 实机用等待结束后关闭并重新分配句柄、独立存活别名及访问权限检查。微软对尚未结束的等待中关闭同一 HANDLE 的返回行为留为未定义。 [微软 WaitForSingleObject 契约](https://learn.microsoft.com/en-us/windows/win32/api/synchapi/nf-synchapi-waitforsingleobject) · [本机测试目录](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/neutral-switch-wait-reuse-v1/native-fixture)

历史 `sync.o` 由 clang `2100.3.34.2` 生成，本机当前编译器重放源和录制参数后，去掉调试信息的对象仍有差异。此次用同一当前编译器重建两侧，并复用现有 `thread_switch` 的同一 `client-msync.o`。配对基线 `a593f385…` 与候选 `03755918…` 的 300 个导出和依赖一致。收益假设是减少实际回退中的查找和原子引用操作，代价是额外关闭检查和继续持有一次原引用。回退为同编译基线。短测先核双位宽实际句柄复用及矩阵，再按同 App、交流电、原自动事件和互斥锁时序核性能。短测与历史 `cc6ffb4d…` 及正式 N、U、M1 分开。 [候选与匹配基线](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/neutral-switch-wait-reuse-v1/result.json)

两套引擎在同一隔离 App 内安装并完成 `wineboot`。双位宽共 456 项矩阵通过，独立的句柄实测在四种版本／位宽组合各完成 256 次相同句柄值复用，总计 1,024 次。旧对象的存活别名、自动事件消费和仅修改权限的检查均通过。按基线／候选／候选／基线运行两种原纯计时夹具。实际 `msync` 会话、原始日志、前后交流电／LPM0、私有 XPC 和瓶锁收尾均通过读回。 [隔离安装](/Users/cervantes/Cider/out/waitall-mac-wait-reuse-20261130-v1/paired-setup/result.json) · [原始实机索引](/Users/cervantes/Cider/out/waitall-mac-wait-reuse-20261130-v1/paired-pilot/result.json)

| 夹具 | p50 正序／反序（µs） | p99 正序／反序（µs） |
| --- | --- | --- |
| 自动事件 | 3.2 → 3.2／3.3 → 3.1 | 16.1 → 16.2／15.9 → 15.6 |
| PE64 互斥锁 | 4.9 → 4.8／4.8 → 4.9 | 17.2 → 18.1／16.7 → 16.6 |

中位与尾部的成对变化不足以支持采用。保留原非默认 `cc6ffb4d…` 作为后续对照。这次短测只决定等待引用复用的取舍。正式 N 的交流电六轮仍为 3.576 倍、私有 CS −5.09%，完整 M1 仍未通过。

### 原生单等待者唤醒对照

`cc6ffb4d…` 使用的本地 overlay 中，事件的原始 payload 等待先在 owner 内登记。计数是按桶汇总的保守提示，可能包含碰撞和残留。提示饱和后保持未知，回收可在 owner 外递减。带 APC 的多对象路径等待每线程地址，借用的单个 APC 槽会先标记未知。正常通知在原提交的 owner 内执行，重放通知放在 owner 外。若以后尝试只唤醒一个线程，范围需限制为 owner 内已验证的自动事件和确知至多一个 payload 等待者，保留未知、多对象通知及重放的原路径。

Apple 发布的 XNU 中，单唤醒与全唤醒共用地址映射、ulock 查找及 turnstile 前后步骤，等待队列调用传入不同线程数上限。在本机用共享映射和一个同进程 pthread 对照两种调用。每轮确认目标已进等待状态，确认唤醒和等待返回成功并核对载荷。两种架构各按全／单／单／全执行，每块热身 128 次、保留 2,048 次。前后交流电／LPM0，x86_64 实际由 Rosetta 执行。 [Apple ulock](https://github.com/apple-oss-distributions/xnu/blob/xnu-12377.121.6/bsd/kern/sys_ulock.c#L913-L1004) · [Apple waitq](https://github.com/apple-oss-distributions/xnu/blob/xnu-12377.121.6/osfmk/kern/waitq.c#L2204-L2248) · [双架构原始样本和读回](/Users/cervantes/Cider/out/r-v1-ulock-wake-cardinality-20261130/readback.json)

| 架构 | 唤醒调用 p50 全 → 单，正序／反序（ns） | `wake` 入口至对端返回 p50 全 → 单（ns） |
| --- | --- | --- |
| Rosetta x86_64 | 1,333 → 1,334／1,375 → 1,334 | 3,125 → 3,250／3,209 → 3,167 |
| arm64 | 1,334 → 1,209／1,250 → 1,208 | 3,500 → 2,833／2,916 → 2,792 |

两对 Rosetta 的调用中位数差最多 41 ns，接收端中位数方向相反。样本只覆盖一个已停驻线程和这一共享地址，arm64 数据独立保留。当前 Engine R v1 仍为 Rosetta，暂不为单唤醒改 Wine。正式 N、U 及完整 M1 判定保持。

### 未置位事件提前回退

只在已有缓存引用、线程资格和事件映射的单事件快速等待中，增加一次原子 `signaled` 预读。读到零直接回到原普通等待，读到非零继续原事务并在 owner 内重查 epoch、类型和就绪状态。读取只用于路径选择，成功仍由原事务提交。超时核算、普通获取和恢复、等待登记及通知沿用现有路径。潜在收益是省掉一次最终回退的共享事务；代价是一次共享内存读，以及恰好并发置位时可能增加普通路径调用。回退为同一 `cc6ffb4d…`。

第一次重放的 `client-msync.o` 逐字节匹配，链接输出的 `__text` 一致，变化包含调试对象路径和时间以及 Mach-O UUID。用原链接输入路径、只重定向输出再次得到逐字节匹配的 `cc6ffb4d…`。只改该条预读的候选 `716959a2…` 已构建，300 个导出和链接依赖匹配。按同 App 交流电短测先确认双位宽矩阵和原超时夹具，再比较自动事件和 PE64 互斥锁。 [源码差异及构建回执](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/neutral-wait-preflight-v2/result.json)

精确提取两侧函数并沿用协调器测试，原生 x86_64 与 arm64 各版本各通过 19 项。未置位且预先设置 owner 等待提示时，基线释放一次原 owner 并推进唤醒序列，候选回退时保留提示和序列。手动事件的置位保持、自动事件的原提交、脏日志、fork 与 epoch 复核均通过。把候选按基线预期执行，恰好拒绝该路径。普通等待由实际 Wine 矩阵和超时夹具覆盖，性能由单独的纯计时配对验证。 [双架构正负例](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/neutral-wait-preflight-v2/native-fixture/result.json)

隔离安装后，四次双位宽矩阵共 456 项通过；原超时夹具四次各覆盖 24 个绝对和 24 个相对到期附近竞争，共 192 项，另保留零超时、预先置位及无信号到期结果。两组纯计时均按基线／候选／候选／基线执行，各轮前后为交流电／LPM0。日志、实际会话和安装字节通过独立读回，PE64 互斥锁分位从原始 QPC 样本复算。私有 XPC 注销、两个瓶锁均空闲。 [隔离实机](/Users/cervantes/Cider/out/waitall-mac-ready-wait-preflight-20261130-v1/paired-pilot/result.json)

| 夹具 | p50 正序／反序（µs） | p99 正序／反序（µs） |
| --- | --- | --- |
| 自动事件 | 3.2 → 3.3／3.2 → 3.3 | 15.5 → 17.2／16.7 → 14.5 |
| PE64 互斥锁 | 4.9 → 5.1／5.0 → 4.9 | 18.3 → 18.1／18.8 → 17.0 |

自动事件中位数两对都增加 0.1 µs，互斥锁中位数方向相反。保留 `cc6ffb4d…` 作非默认试验参考。正式 N、U 和完整 M1 判定保持。

### 双端探针全样本路径复算

复用两轮电池供电的 `thread_switch` 双端探针原件，校验日志和会话并按来宾索引、线程及槽对齐各 3,906 项。以下为带探针条件下的最近秩 p50，三个分组的进入时间不同。

| 收端路径 | 两轮样本数 | 唤醒 p50（µs） | 原生等待调用 p50（µs） |
| --- | --- | --- | --- |
| 快速获取 | 1,450／1,431 | 4.5／4.5 | 0.250／0.250 |
| 普通路径，有原始 ulock 调用 | 2,119／2,073 | 5.4／5.3 | 5.833／5.583 |
| 普通路径，无原始 ulock 调用 | 337／402 | 2.6／2.7 | 0.959／0.959 |

有 ulock 调用的样本占两轮的 54.2%／53.1%。该组的来宾 Wait 入口 p50 分别早于 Set 入口 1.7／1.6 µs，无 ulock 的普通组均早 0.3 µs，快速获取组则分别晚 2.0／1.9 µs。以同一来宾时钟计算这些差值，不跨时钟推断实际内核停驻。快速获取的原生调用较短，同时该组通常较晚进入 Wait。下一项分别核发送与等待开始之间的交接，以及已经进入 ulock 后的唤醒到实际调度，按路径选择候选。插桩、供电条件和按路径事后分组限制了外推，正式 N、U 和 M1 仍使用原验收数据。 [全样本分布](/Users/cervantes/Cider/out/waitall-mac-neutral-switch-dual-20261129-v1/trace/full-path-coverage-readback-v1.json) · [来宾进入顺序](/Users/cervantes/Cider/out/waitall-mac-neutral-switch-dual-20261129-v1/trace/full-path-entry-order-v1.json)

公开 `os_sync_*` 接口支持此类跨进程共享地址。Apple 的 libplatform 源码把四字节共享地址映射到原共享 ulock 操作，经 `__ulock_wait2` 和 `__ulock_wake` 执行。XNU 的原 `__ulock_wait` 也进入 `sys_ulock_wait2`。接口区别包括显式时钟参数、相对纳秒或绝对截止时间表示，以及错误映射。源码显示两条入口沿用同一等待队列，当前保留原 API 并继续排查两端线程交接。 [Apple 共享地址契约](https://developer.apple.com/documentation/os/os_sync_wait_on_address_flags_t/os_sync_wait_on_address_shared) · [Apple libplatform 实现](https://github.com/apple-oss-distributions/libplatform/blob/main/src/os/lock.c#L1284-L1418) · [Apple XNU 等待入口](https://github.com/apple-oss-distributions/xnu/blob/xnu-12377.121.6/bsd/kern/sys_ulock.c#L473-L503)

### 收端前一次 Set 与下一次 Wait 的实际交接

复用无条件 `thread_switch` 的已签名诊断 App 与已安装 probe，在新无账号瓶运行原同线程夹具。首试因 CLI 输出落点仍绑定旧目录，在启动前拒绝。改用新输出目录后，改名的 PE 按原工作量运行完成，探针按精确路径拒绝启用。随后沿用已安装引擎，仅新建隔离瓶并以固定原名运行，原瓶和旧日志保留。 [首试回执](/Users/cervantes/Cider/out/waitall-mac-neutral-switch-dual-20261129-v1/peer-before-wait-ac-v1/result.json) · [改名诊断](/Users/cervantes/Cider/out/waitall-mac-neutral-switch-dual-20261129-v1/peer-before-wait-ac-v2/result.json) · [固定入口的四轮实机](/Users/cervantes/Cider/out/waitall-mac-neutral-switch-dual-20261129-v1/peer-before-wait-ac-v3/result.json)

交流电／LPM0 的关／开／开／关四轮均 CLI0。唤醒 p50 为 4.4／4.6／4.7／4.3 µs，各轮 3,906 项。两次开启轮各取得 3,906 组同线程原生 Set 与后续 Wait，两者槽号不同，逐索引的原生 Set 返回早于或等于下一 Wait 入口。四轮先后及日志、会话、实际载荷读回通过，私有 App／XPC 和瓶锁收尾通过。关轮保留来宾 QPC，只关闭原生探针。

两开启轮有 1,003／1,017 项的来宾 Wait 入口晚于对端 Set 返回。其中 778／798 项在对端返回时仍处于收端前一次 Set 的来宾调用括取内，该子组原生 `thread_switch` 的括取 p50 为 4.333／4.250 µs。全迟进组的返回至 Wait 入口间隔 p50 均为 1.6 µs，前一次 Set 调用括取与间隔的重叠 p50 为 1.0／0.9 µs。时长比较无法回答原生 `thread_switch` 是否恰在对端返回之后。 [同轴来宾阶段](/Users/cervantes/Cider/out/waitall-mac-neutral-switch-dual-20261129-v1/peer-before-wait-ac-v3/phase-order-readback.json) · [原生阶段分组](/Users/cervantes/Cider/out/waitall-mac-neutral-switch-dual-20261129-v1/peer-before-wait-ac-v3/prior-yield-by-guest-phase.json)

按每轮来宾 QPC 与原生 uptime 之间存在一个恒定偏移作离线约束。用当轮 7,812 个同调用嵌套窗和整数纳秒下的 100 ns QPC 刻度求相容范围，两轮交集宽度均为 799 ns。奇偶索引分别构造的范围与另一半窗口均相容。迟进间隔取发送方 Set 返回后的 QPC 标记至收端下一次 Wait 前的 QPC 标记，只纳入正刻度差。加入端点量化后，在这项假设下，原生 `thread_switch` 与间隔有保证重叠的为 317／325 项，有保证占间隔至少一半的为 64／62 项。重叠中位数的保守下界均为零，上界分别为 99／41 ns。这些是已插桩观测的条件重叠界，仍待独立时钟对照和实际调度状态。 [时钟约束与量化](/Users/cervantes/Cider/out/waitall-mac-neutral-switch-dual-20261129-v1/peer-before-wait-ac-v3/diagnostic-clock-envelope-v1.json)

用相同约束分开前次原生 `thread_switch` 后置标记至原生 Set 末标记、随后至前次 Set 的来宾返回标记，以及两次 Set 的来宾返回标记之后至下一次 Wait 的起始标记。三段与迟进间隔的重叠 p50 范围第一轮为 0–191、368–1,016、401–599 ns，第二轮为 0–199、376–999、401–599 ns。分位数分别计算。原生末标记至来宾返回标记含探针尾部、调用返回和来宾 QPC，继续用更窄的边界或更低开销的对照区分。之后另以 Rosetta x86_64 原生进程实测 512 次 uptime／连续时钟括取，事后读数与两个 799 ns 区间均相容。仍保留上述同轮边界。正式 N、U 和 M1 保持原判定。 [调度提示之后的三段读回](/Users/cervantes/Cider/out/waitall-mac-neutral-switch-dual-20261129-v1/peer-before-wait-ac-v3/after-switch-phase-envelope-v1.json) · [事后宿主时钟读回](/Users/cervantes/Cider/out/waitall-mac-neutral-switch-dual-20261129-v1/peer-before-wait-ac-v3/host-clock-post-run-v1.json)

### 分开测量 QPC 和交接标记的开销

复用 `cc6ffb4d…` 的交流电两只隔离瓶。PE64 夹具在已热身的单线程上，以带 `lfence` 的 `RDTSC` 包住一次调用，按 `server`／`msync`／`msync`／`server` 执行。每轮八种操作各 4,096 个样本，按块轮换操作顺序。九个 QPC 括取的相容范围以约 1 ns 每 TSC tick 换算，TSC tick 不表示 CPU 周期。四轮实际确认 KernelBase 的 `QueryPerformanceCounter` 解析至 `RtlQueryPerformanceCounter`；Win32、Rtl、Nt 三个入口的 p50 均在 417–458 ns，Win32 p99 为 583–833 ns。相邻无调用括取的 p50 为 0、p99 为 42 ns，包含取样量化。此处为单线程呼叫括取，供诊断取时成本，无法由分位差量化纯分派时间。 [原始计时与校准](/Users/cervantes/Cider/out/waitall-mac-neutral-switch-20261129-v1/guest-clock-return-ac-v1/result.json)

同轮 `msync` 的已置位 `NtSetEvent` 和立即返回的手动事件 `NtWaitForSingleObject` p50 均为 459–500 ns，自动事件的实际 `0→1` `NtSetEvent` 两轮均为 750 ns，复位在计时窗外。三项 `server` 的 p50 范围分别是 7.917–8.083、8.792–8.958、8.333–8.709 µs。这些结果覆盖无竞争的受控调用，正式双线程唤醒和取消、恢复、长尾仍用原验收条件。四次 CLI0、实际会话、旧瓶配置、私有 XPC 和瓶锁通过复核。 [独立复算](/Users/cervantes/Cider/out/r-v1-guest-clock-return-20261130-v1/independent-readback.json)

在同一未插原生探针的候选和同一 PE 下，只切换六处附加阶段标记的 QPC 或 TSC 取时，端到端与往返测量沿用 QPC，实际 Set／Wait 入口保持。四轮按 QPC／TSC／TSC／QPC 执行，两个线程在工作循环外各留 16 个校准括取。两轮 TSC 的共有偏移与实际交接首末 QPC 标记相容。两对原端点唤醒 p50 为 4.3→3.3 和 4.5→3.4 µs，p99 为 19.9→16.3 和 19.6→16.9 µs。两组收端前一次 Set 后到下一次 Wait 前的标记差，中位数从 500 ns 降至 42 ns。同一工作量每轮 3,906 项均有效，供电为交流电／LPM0，程序、会话和收尾已经独立复核。结果用于选择低开销探针，正式 N、U 和 M1 保持原判定。 [附加标记正反序](/Users/cervantes/Cider/out/waitall-mac-neutral-switch-20261129-v1/peer-phase-clock-ac-v1/result.json)

### 低开销标记下的原生等待路径

在新无账号瓶沿用已有签名原生探针，六处辅助标记用 TSC，主要 QPC 端点保持。关／开／开／关四轮均 CLI0，每轮 3,906 项，唤醒 p50 为 3.2／3.5／3.6／3.3 µs，p99 为 16.2／14.6／16.3／15.5 µs。两次开启轮各取得 3,906 组同线程不同槽的原生 Set 和下一次 Wait。四轮为交流电／LPM0，原有瓶、四份历史探针日志和安装引擎摘要保留，私有 App、XPC 与瓶锁完成收尾。 [四轮实机](/Users/cervantes/Cider/out/waitall-mac-neutral-switch-dual-20261129-v1/native-peer-phase-clock-ac-v1/result.json)

| 两次开启轮的收端路径 | 样本数 | 唤醒 p50（µs） | 原生 Wait 括取 p50（µs） |
| --- | --- | --- | --- |
| 快速获取 | 1,547／1,584 | 3.6／3.6 | 0.250／0.250 |
| 普通路径，有原始 ulock 调用 | 1,830／1,807 | 4.4／4.3 | 5.542／5.583 |
| 普通路径，无原始 ulock 调用 | 529／515 | 1.6／1.6 | 0.833／0.833 |

原始 ulock 调用占 46.9%／46.3%。开启轮晚进 Wait 的 748／736 项中，前次 Set 括取跨发送方返回标记为 706／694 项。按每轮恒定相对偏移、利用嵌套调用约束再将上下界各放宽 100 ns，以整数时间标记估算 `thread_switch` 与迟进间隔的重叠 p50 范围为 150–724／67–641 ns。此处重叠范围与较高开销的 QPC 辅助标记结果分开。 [同轮路径和重叠边界](/Users/cervantes/Cider/out/waitall-mac-neutral-switch-dual-20261129-v1/native-peer-phase-clock-ac-v1/phase-readback-v1.json)

有原始等待调用的两组，从收端第一次原始等待入口标记到发端 Set 前置标记的 p50 相容范围均为 567–1,141 ns。该组约束只比较调用入口，实际驻留内核、发端置位及接收方可运行时点仍需各自证据。普通路径无原始等待的实测分布用来选择下一轮可验证的候选，先核原有轮询在本机的实际时间预算及能覆盖的交接。正式 N、U 和 M1 保持原判定。 [原始等待入口间隔](/Users/cervantes/Cider/out/waitall-mac-neutral-switch-dual-20261129-v1/native-peer-phase-clock-ac-v1/raw-wait-entry-gap-v1.json)

### 单自动事件的较长前置轮询候选

按当前构建源码提取实际的 `pause` 加原子读取循环，以 Rosetta x86_64 单线程重复读取已热身且无其他写者的载荷。轮换预算 0／64／128／256／512／1,024 次的 p50 为 0／42／83／166／291／500 ns。加入 2,048 次后的独立短测，64 和 1,024 次的 p50 分别复现 42 和 500 ns，2,048 次为 1,042 ns。热载荷括取量化约 42 ns，真实线程间读写、调度和等待影响仍由隔离 Wine 短测量化。 [初次校准](/Users/cervantes/Cider/out/r-v1-guest-clock-return-20261130-v1/event-spin-clock-readback.json) · [2,048 次校准](/Users/cervantes/Cider/out/r-v1-guest-clock-return-20261130-v1/event-spin-clock-plus-readback.json)

在原 `cc6ffb4d…` 上构建只调整轮询预算的候选 `a2b92f5b…`。非 alertable 的单个自动重置事件在登记前可用 2,048 次，低于 1 ms 的有限剩余时间、手动事件及多对象路径沿用原预算。用原 owner 内的类型和资格决定预算，零超时、原截止时间检查、登记、原子获取和唤醒顺序保持。预期覆盖约微秒尺度内的交接，代价是无即将置位事件时的额外 CPU 读取，以及改变发收调度。按同 App、双位宽功能和到期竞争、两种原负载纯计时正反序验证。原基线对象重放及原输入路径复链逐字节匹配，300 个导出和链接依赖匹配。回退为原候选。 [构建及源码差异](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/neutral-single-auto-spin-v1/result.json)

两个版本的精确晚等待辅助函数以 Rosetta x86_64 和 arm64 原生夹具验证，每个组合 14 个线程已回收、321 项通过，覆盖状态就绪、真实共享等待、取消、重复进入和到期。`EINTR`／`EFAULT` 在同次 helper 内重试仍只消耗一轮 64 或 2,048 次预算。1 ms 在进入 helper 前检查，内部的原截止检查仍在晚登记之后。调度暂停仍可能改变临界到期竞争。实际 Wine 的双位宽和到期结果单独验证。 [精确原生辅助函数](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/neutral-single-auto-spin-v1/native-fixture-v2/result.json)

交流电／LPM0 两套隔离安装通过，双位宽共 456 项矩阵和 192 个实际到期邻近竞争通过。两种原负载按基线／候选／候选／基线执行，实际日志、会话摘要、同步模式和收尾通过读回。 [安装回执](/Users/cervantes/Cider/out/waitall-mac-single-auto-spin-20261130-v1/paired-setup/result.json) · [纯计时短测](/Users/cervantes/Cider/out/waitall-mac-single-auto-spin-20261130-v1/paired-pilot/result.json)

| 夹具 | p50 正序／反序（µs） | p99 正序／反序（µs） |
| --- | --- | --- |
| 自动事件 | 3.3→2.3／3.2→2.1 | 15.6→12.7／13.8→15.2 |
| PE64 互斥锁 | 4.9→4.7／4.9→4.7 | 17.7→18.5／15.6→18.7 |

自动事件 p50 的改善约为 30%／34%，互斥锁 p99 两对上升。候选进入同一精确版本的交流电原 N 六轮，尾分布和额外 CPU 开销仍待复验。

#### 精确候选的原自动事件 N 六轮

同一已安装 `a2b92f5b…` 另建无账号 `server` 瓶，与已验过的候选 `msync` 瓶配对。标准初始化后核对候选实际载荷、两瓶配置和锁，再按原六轮顺序 `server`／`msync`／`msync`／`server`／`server`／`msync` 执行。固定 v4 夹具、250,000 轮唤醒和原私有 CS 四线程工作量，每线程热身 1,600 万次、测量 2.56 亿次。全部 CLI0，前后为交流电／LPM0，原后台采样保留。六份原始日志、会话、实际引擎、私有 XPC 注销和双瓶空锁读回通过。 [候选的正式六轮](/Users/cervantes/Cider/out/waitall-mac-single-auto-spin-20261130-v1/candidate-n-gate-ac-v1/result.json)

`server` 与 `msync` 的自动事件唤醒 p50 中位数为 11.6／2.2 µs，**5.273 倍**。私有 CS 为 1.142／1.167 ns/op，差值 **+2.19%**。原自动事件的 5 倍和私有 CS ±3% 两道门槛在本轮均通过。下一项以同一精确候选交叉核信号量、手动事件和互斥锁的双位宽延迟。完整 N 的余项、U、稳定性、应用和完整 M1 继续按各自条件验证。

#### 同一候选的三类单对象双位宽对照

沿用原六轮的 `a2b92f5b…` 和两只无账号瓶。首试一个 PE32 信号量 `server` 来宾正常退出，封装误将读回指向正式自动事件日志目录，终止并收尾。该次没有合格的后置供电记录，原件与失败回执保留。修复为原 CLI 会话校验与单层宿主监控后按原队列执行。十二轮均 CLI0，每轮 4,096 个有效样本，前后交流电／LPM0，实际会话、引擎和空锁读回通过。原六轮正式回执保持，十二轮来宾完成后均未见对象转储。 [首次拒绝](/Users/cervantes/Cider/out/waitall-mac-single-auto-spin-20261130-v1/candidate-other-n-ac-v1/result.json) · [有效十二轮](/Users/cervantes/Cider/out/waitall-mac-single-auto-spin-20261130-v1/candidate-other-n-ac-v2/result.json)

| 对象 | 位宽 | `server` → `msync` p50（µs） | p99（µs） | p50 加速 |
| --- | --- | --- | --- | --- |
| 信号量 | PE32 | 12.1→4.9 | 62.8→20.2 | 2.47 倍 |
| 信号量 | PE64 | 11.8→4.5 | 71.0→17.3 | 2.62 倍 |
| 手动事件 | PE32 | 12.1→4.2 | 70.8→16.1 | 2.88 倍 |
| 手动事件 | PE64 | 12.0→3.5 | 71.0→17.0 | 3.43 倍 |
| 互斥锁 | PE32 | 11.1→5.0 | 63.4→18.6 | 2.22 倍 |
| 互斥锁 | PE64 | 10.9→4.7 | 75.4→17.9 | 2.32 倍 |

三个对象的两种位宽均仍低于原 5 倍门槛。下一项只改变单个手动事件在余量足够时的轮询预算。单独原生候选 `fe45de9f…` 已构建，同编译基线 `a2b92f5b…` 重放匹配。自动事件预算、短剩余时间回落准则、WaitAll 多对象、登记与唤醒沿用已验路径。预期减少手动事件进入原始等待的频率，代价是同一事件的多个等待者可能增加同时轮询的 CPU 工作。先做手动事件双位宽配对和自动事件回归，回退为 `a2b92f5b…`。完整 N、U、稳定性、应用和 M1 仍待验收。 [手动事件单变量构建](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/single-manual-spin-v1/result.json)

手动事件的私有 App 已签名构建。双候选安装前在九个已收尾的私有源树回收 100 个可重建 Swift 缓存目录。缓存作用域、终态回执和九套已打包 App 的 27 个程序摘要经独立复核。实际可用空间从 24.771 GiB 增至 28.004 GiB，越过该次安装所需的 28 GiB，后续步骤继续读取实际可用量。 [清单和终态](/Users/cervantes/Cider/out/r-v1-guest-clock-return-20261130-v1/manual-spin-storage-recovery-v1.jsonl)

#### 单手动事件轮询短测与跨模式对照

同一私有 App 的 `a2b92f5b…`／`fe45de9f…` 均采用 `msync`，手动事件的两种位宽各按基线／候选／候选／基线实测。双位宽合计 456 项功能矩阵、192 个临近到期竞争通过。所有 20 次短测及功能 CLI 均退出 0，原件与会话、交流电／LPM0、私有 XPC 与双瓶空锁已独立复核。 [安装](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/paired-setup/result.json) · [短测](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/paired-pilot/result.json)

| 夹具 | p50 正序／反序（µs） | p99 正序／反序（µs） |
| --- | --- | --- |
| 手动事件 PE32 | 4.1→3.2／4.1→3.2 | 17.1→16.3／17.1→18.1 |
| 手动事件 PE64 | 3.2→2.6／3.4→2.4 | 17.2→16.8／16.1→17.8 |
| 自动事件 PE64 | 2.3→2.2／2.3→2.2 | 18.2→16.7／15.8→13.1 |

以同一精确 `fe45de9f…` 的 `msync` 和新建 `server` 隔离瓶，沿用手动事件的原 PE32 和 PE64 顺序。四次 CLI 均正常结束，各 4,096 个样本，原始记录均含实际会话与前后交流电／LPM0。外层汇总器仍遍历全部对象，在四轮完成后报错，原回执保留退出失败和进程收尾。按当轮只包含手动事件的队列从原始样本单独复算，保留四次运行，不重跑。 [原回执](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/manual-both-modes-ac-v1/result.json) · [四轮独立读回](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/manual-both-modes-ac-v1/qualification-readback-v1.json)

| 手动事件 | `server` → `msync` p50（µs） | p99（µs） | p50 加速 |
| --- | --- | --- | --- |
| PE32 | 12.1→3.2 | 72.3→17.2 | 3.781 倍 |
| PE64 | 11.9→2.7 | 68.1→15.8 | 4.407 倍 |

保留手动事件改动作为后续实验候选。两个位宽的手动事件尚未达到 5 倍，`fe45de9f…` 的自动事件回归只完成短测。正式 U、其它 N、稳定性与应用仍用原范围和门槛。

#### 手动事件位宽差异与收端就绪调用取证

在同一 `fe45de9f…` 的 `msync` 瓶按 PE32／PE64／PE64／PE32 实测单线程热路径。三种 QPC 入口的 p50 分别为 500／458／458／500 ns，已就绪的 `NtWaitForSingleObject` 为 542／500／500／542 ns。有证据的是无竞争调用括取中约 42 ns 的位宽差。这比前述手动事件跨模式试验中观察到的 0.5 µs `msync` 位宽差小，竞争路径需单独定位。每轮包含九个时钟锚和每种调用 4,096 项，实际 PE、会话、供电、时钟和退出收尾已独立复核。 [双位宽调用成本](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/guest-clock-widths-ac-v1/result.json)

随后保留原手动事件 QPC 端点，在同一瓶按相同位宽顺序四轮，用 TSC 单独标记发送 Set 与收端 `Set(ready)` 的前后边界和下一次 Wait 的返回标记。四轮各 4,096 个样本，整数模型下的共同 TSC 偏移与两线程校准括取、当轮主 QPC 端点相容。按原 QPC 结果的 45–55 百分位取中位附近的样本，含并列。发送方 Set 后置标记仍在收端 `Set(ready)` 括取内的样本依序为 **305／432、266／455、283／455、290／445**。该段只记录来宾标记的顺序。具体调度提示、离核时长、内核停驻和因果贡献仍待核对。收端下一次 Wait 入口未在这组试验中采样。此处仅供归因，正式门槛沿用原负载。 [阶段原始回执](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/manual-phases-widths-ac-v1/result.json)

#### 单信号量轮询候选

基于 `fe45de9f…` 构建 `3c80363b…`，只有单个非 alertable 信号量在有足够余量时增加 2,048 次只读轮询。将事件晚登记资格与轮询预算分开，检测到状态变化后沿原路径重新获取信号量。信号量余量低于 1 ms 时使用原零轮询，事件保持既有预算和登记，唤醒函数字节保持。潜在收益是减少竞争场景进入原始等待的次数，代价是等待无变化时多做读取。回退为 `fe45de9f…`，先按两种位宽做信号量配对和原有事件回归。 [构建与精确差异](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/single-semaphore-spin-v1/result.json)

Rosetta x86_64 和 arm64 的原生夹具各通过 357 项并回收 16 个线程。在新增的两个情形中，信号量于轮询中变化时走原重试且保留状态，实停驻后则由共享唤醒返回。两种情形都未发布事件等待登记。该夹具覆盖精确辅助函数及自己的替身和内核唤醒，下一步仍需 Wine 双位宽实测。 [原生夹具](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/single-semaphore-spin-v1/native-fixture/result.json)

#### 复用基线的单信号量 Wine 配对

沿用已安装的 `fe45de9f…` 和无账号基线瓶，只新增一个 `3c80363b…` 引擎和一个试验瓶。独立签名的嵌套私有 App 仅额外准入两个精确的路径及摘要，供两侧使用，原 App 与旧瓶仍保留。根据前一次同输入构建约 0.47 GiB 的实际用量，App 预留 1 GiB。单次克隆／安装和建瓶参考约 1.85／1.59 GiB 的既有载荷，分别按 2 GiB 峰值复核，另保留 20 GiB。安装前实际可用 22.336 GiB，新增引擎及瓶完成后为 20.706 GiB。若阶段空间不足，保留原基线和已完成的产物，关闭后续提交。 [私有 App 与身份](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/single-semaphore-app-v1/app-validation.json)

旧收尾工具固定寻找原 App，复用前增加只接受新嵌套 App 的宿主关闭工具，仍在原私有数据根检查 Wine 进程。App-only 的 `engine list` 实际完成，首次收尾因子任务尚未退出而拒绝。待它自然退出后只执行收尾，按出生时间和路径关闭新 App 的 PID 47790，两次空检查及 XPC 注销完成。原 App 与其 XPC 仍为空闲，首份失败回执保留。后续实机收尾同样按作用域核对，再写成功状态。 [首试](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/single-semaphore-app-smoke-v1/result.json) · [实际关闭读回](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/single-semaphore-app-smoke-v1/cleanup-readback-v1.json)

两侧均为 `msync`。新候选的双位宽矩阵合计 228 项通过，既有事件的 96 个到期邻近竞争通过。20 次 CLI、原样本、实际 PE／引擎／瓶、计时运行的交流电／LPM0 及收尾经独立复核。信号量各轮 4,096 项，两种位宽四对 p50 和 p99 均改善。 [隔离实机](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/single-semaphore-pilot-v1/result.json)

| 夹具 | p50 正序／反序（µs） | p99 正序／反序（µs） |
| --- | --- | --- |
| 信号量 PE32 | 5.1→3.6／5.0→3.6 | 19.1→16.4／18.2→17.3 |
| 信号量 PE64 | 4.6→3.2／4.5→3.3 | 17.9→13.7／18.2→17.1 |
| 自动事件 PE64 | 2.1→2.2／2.3→2.2 | 16.3→14.5／16.7→14.7 |

手动事件的单次回归配对中，PE32 p50 为 3.1→3.5 µs、p99 为 15.8→16.2 µs。PE64 p50 均为 2.6 µs、p99 为 16.1→18.0 µs。保留这一组并复核 PE32 正反序。信号量的原 5 倍门槛仍需同一精确候选跨同步实测。

#### 信号量跨模式与实际发送调用取证

在原试验瓶只切换同步设置，停止 App 并确认瓶锁空闲后再按 PE32 `server`／`msync`、PE64 `msync`／`server` 运行。两侧使用同一 `3c80363b…` 及原始工作量，各轮保留 4,096 项。结束时恢复原 `msync` 配置字节，另外三个试验瓶配置保持。无新增瓶，八次 CLI、实际引擎和会话、前后交流电／LPM0、样本复算、进程退出及 XPC 注销均经独立复核。末次 LaunchServices 操作的返回码 1 随原回执保留。 [四轮跨模式及四轮手动回归](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/single-semaphore-modes-v1/result.json)

| 信号量 | `server` → `msync` p50（µs） | p99（µs） | p50 加速 |
| --- | --- | --- | --- |
| PE32 | 12.6→3.5 | 50.8→16.9 | 3.600 倍 |
| PE64 | 12.0→3.3 | 61.7→17.6 | 3.636 倍 |

PE32 手动事件正反序回归的 p50 为 3.1→3.0／3.2→3.2 µs，前一组单对 p50 退步未复现，p99 两对仍从 16.9→18.1／16.6→18.8 µs 上升。保留这两组边界。信号量两种位宽已改善，仍低于 5 倍。完整 N、U、稳定性、应用和 M1 保持原判定。

用同一候选、原 QPC 端点和低开销 TSC 附加标记，按 PE32／PE64／PE64／PE32 执行四轮信号量阶段取证。每轮 4,096 项，原件与同轮共同偏移经独立复算。含并列的 p45–p55 范围中，发送 `ReleaseSemaphore` 的来宾括取 p50 为 2.542／2.583／2.625／2.250 µs。其返回后置标记仍处在收端 `Set(ready)` 括取内的为 9／455、16／487、14／438、71／461。该分布显示发端 Release 是信号量值得继续拆解的路径。它涵盖来宾分派、实际调用及可能的调度，内核唤醒和离核成本仍待单独验证。 [信号量阶段取证](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/single-semaphore-phases-v1/result.json)

#### 信号量的保守等待提示候选

已构建 `5f56a3c3…`，在 `3c80363b…` 的轮询预算之外，将现有事件的晚登记用于信号量的原始共享等待。没有相应等待提示时，普通客户端通知可省去一次原始唤醒，恢复分支照常唤醒，Mach 多对象路径保持。信号量有限剩余不足 1 ms 时仍不轮询。收益假设是降低发端 Release 在无对应睡眠线程时的成本，代价是实际停驻前需要登记并再检查就绪状态。先用双位宽单对象、WaitAll、超时和事件回归验证，回退为 `3c80363b…`。 [候选构建](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/single-semaphore-payload-hint-v1/result.json)

对精确晚登记、等待辅助函数和通知条件，在两种宿主架构的原生替身夹具各执行 321 项并回收 14 个线程。信号量在活跃轮询时已就绪的情形保持未登记，可省一次通知。实际共享 ulock 停驻的情形保留登记并正常唤醒。当前证据限于提取函数、通知条件和原生共享内核调用，待 Wine 的完整矩阵与实机配对。 [原生夹具](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/single-semaphore-payload-hint-v1/native-fixture/result.json)

#### 同瓶等待提示配对和受控阻塞回归

沿用上一组无账号瓶、已安装引擎路径和全部 PE 载荷。新签名私有 App 在同一路径精确绑定 `3c80363b…` 与 `5f56a3c3…` 两个 NTDLL 摘要，保持 wineserver 和加载器摘要。每次换角色先关闭该 App 并确认 Wine 清点和瓶锁空闲，再原子替换模块。原 inode 从实际切换前便有同卷链接和恢复回执保护，替换失败注入已验证暂存退出和恢复。两侧应用与环境完全相同。两组已收尾的可重建 Swift 缓存回收约 0.369 GiB，随后以 1 GiB 峰值和 20 GiB 保留量构建同输入私有 App。没有新增引擎或试验瓶。 [缓存回收](/Users/cervantes/Cider/out/r-v1-guest-clock-return-20261130-v1/sem-hint-storage-recovery-v1.jsonl) · [新 App 身份](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/single-semaphore-hint-app-v1/app-validation.json) · [启动与退出](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/single-semaphore-hint-smoke-v1/result.json)

候选双位宽共 228 项功能矩阵通过，新增的阻塞信号量夹具每位宽 32 例，包括单对象、信号量排在已置位事件前的阻塞 WaitAll、等待线程及命名对象跨进程的释放和超时。两种位宽各通过 64 轮生命周期和四个子进程各四角色、每角色 100,000 次的既有跨进程用例。新增夹具核对是否消耗许可证和回收对象，实际原生停驻状态另由原生专项探针取证。24 次 CLI、原件、会话、引擎角色、供电及原 inode 17557754、链接数和瓶配置恢复均经独立复核。 [同瓶 Wine 结果](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/single-semaphore-hint-pilot-v1/result.json)

| 夹具 | p50 正序／反序（µs） | p99 正序／反序（µs） |
| --- | --- | --- |
| 信号量 PE32 | 6.4→5.5／6.7→5.9 | 36.8→34.7／39.2→38.4 |
| 信号量 PE64 | 6.9→5.2／5.6→6.1 | 41.9→35.7／34.5→40.9 |
| 自动事件 PE64 | 4.4→4.9／4.4→4.7 | 31.5→32.8／31.7→34.4 |

手动事件单对 PE32 的 p50 为 5.5→5.5 µs、p99 为 32.3→34.5 µs，PE64 为 4.7→4.9 µs、p99 为 30.8→30.3 µs。实验期间的一次宿主快照显示其它桌面和 Steam 活动，未逐轮测量背景。PE64 信号量两对方向相反，自动事件两对退步，继续保留 `3c80363b…` 作为参考，并另测没有等待者的 Release 括取。完整 N、U、稳定性、应用和 M1 保持原验收条件。

#### 无等待者释放成本与缓存释放候选

沿用同一引擎槽和试验瓶，每位宽按基线／等待提示候选／等待提示候选／基线执行。单线程从零计数释放一个许可证，紧接着在测量窗外用零超时取回，确认计数归零。围栏 TSC 只包围 `ReleaseSemaphore`，每轮 4,096 项，以九组 QPC 锚验证整数纳秒尺度。两侧仍为 `msync`，八次 CLI、会话、时钟、前后交流电／LPM0 及原 inode 和配置恢复通过读回。 [无等待者 Release 原件](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/single-semaphore-hint-release-v1/result.json)

| 位宽 | p50 正序／反序（ns） | p99 正序／反序（ns） |
| --- | --- | --- |
| PE32 | 1,458→875／1,500→916 | 15,500→9,125／19,000→11,167 |
| PE64 | 1,375→833／1,375→833 | 14,709→9,375／14,041→9,416 |

该对照确认静默释放调用的局部收益。含等待者的交接、PE64 两对方向及自动事件退步保持上一组结果，采用仍按完整门槛。

基于等待提示原源码加入缓存信号量释放候选 `8609bad3…`。已缓存且有修改权限的信号量只有在协调器和类型校验通过、当时未观察到单对象与多对象等待者时可走短路径。发现等待者及需要更完整检查时回到原实现，超限返回保留原错误。提交后继续同一唤醒与恢复协议。收益假设是减少静默释放的入口和准备成本，代价是每次缓存尝试多查两类等待者，后续需要控制有等待者的交接及事件回归。基线 `c4e0a45b…` 用同一当前编译器重链。重建的 `sync.o` 与历史目标文件有字节差，保留原 `5f56a3c3…` 作历史对照而以 `c4e0a45b…` 作该候选的配对和回退参考。 [编译与基线](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/semaphore-fast-release-v1/result.json)

两种宿主架构的精确提取夹具各 548 项通过，回收 38 个线程。构造的迟到 Mach 登记进入已提交后的恢复，两种取消条件下均有一次恢复、两次替身消息和一次 `__ulock_wake` 调用。覆盖静默释放、超限、不合格入口、原生日志恢复与回收。结果限于提取的原生函数、替身和宿主原语调用，候选尚待双位宽 Wine 实测。 [原生快路径夹具](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/semaphore-fast-release-v1/native-fixture/result.json)

#### 缓存释放的双位宽 Wine 配对

在原私有试验瓶的同一引擎槽比较重链基线 `c4e0a45b…` 与缓存释放 `8609bad3…`。上一试验的 `3c80363b…` 以原 inode 掌握恢复，退出后只恢复这份原件。双位宽的两侧各完成 16 轮释放 API 权限拒绝、超限和许可守恒检查，候选另外完成双位宽矩阵和每位宽 32 例阻塞信号量回归。32 次 CLI 的实际会话、供电、前后引擎摘要、两个测量态、原 inode 17557754、链接数和瓶配置恢复均经独立复核。背景采样保留 54 个区间，仅作为活动观测。 [App 实际启动](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/semaphore-fast-release-smoke-v1/result.json) · [实机配对](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/semaphore-fast-release-pilot-v1/result.json)

| 夹具 | p50 正序／反序（µs） | p99 正序／反序（µs） |
| --- | --- | --- |
| 无等待者 Release PE32 | 0.958→0.542／1.000→0.542 | 2.416→1.208／1.667→1.167 |
| 无等待者 Release PE64 | 0.916→0.500／0.917→0.500 | 4.125→1.166／1.583→0.709 |
| 信号量交接 PE32 | 3.5→2.8／3.6→3.5 | 20.5→16.7／17.1→17.2 |
| 信号量交接 PE64 | 2.8→3.0／3.0→3.1 | 15.6→14.6／14.6→14.1 |
| 自动事件 PE64 | 2.2→2.2／2.1→2.3 | 14.5→16.1／14.4→15.5 |

手动事件单对 PE32 的 p50 为 3.2→3.3 µs、p99 为 15.9→17.2 µs；PE64 的 p50 均为 2.5 µs、p99 为 17.3→19.1 µs。无等待者的 p50 改善 416–458 ns，PE64 信号量交接 p50 两对退步、事件 p99 亦有退步。保留这项局部结果和全部反例，原 N 和完整 M1 判定保持。接续从同一重链基线单独验证收端快路径。

#### 缓存的已就绪信号量等待候选

构建 `ebbbffd7…`，仅当单个非 alertable 信号量已缓存、有同步权限并观测到非零计数时，尝试已有就绪帧的有界协调入场。进入后按类型、epoch 和 `prepare_acquire` 重新校验并提交原许可获取，未就绪或资格不合则沿原路径。零超时的尝试上限与原已就绪事件一致，事件和释放逻辑保持。该候选以同一 `c4e0a45b…` 做配对与回退，隔开前一缓存释放改动。收益假设是减少收端已就绪调用的入口成本，代价是每次缓存尝试多一次读取并可能回到普通等待。两种宿主架构的原生提取夹具各完成 20 项，覆盖两次各消费一个许可、用尽后回退以及忙锁、脏日志、epoch 和 fork 条件。 [构建输入与基线](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/semaphore-ready-wait-v1/result.json) · [原生夹具](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/semaphore-ready-wait-v1/native-fixture/result.json)

#### 互斥锁交接取证及单独轮询候选

在已恢复的 `3c80363b…` 私有 `msync` 瓶，沿用 x86 低开销标记和原 QPC 端点，按 PE32／PE64／PE64／PE32 执行四轮。每轮 4,096 项，原会话、实机 PE、时钟、交流电／LPM0 和 XPC、空锁收尾已独立复核。交接 p50 依序为 5.0／4.8／5.0／4.9 µs。在原 QPC 结果含并列的 p45–p55 子集中，发送 `ReleaseMutex` 括取的 p50 为 2.167／2.042／2.084／2.125 µs，收端自己的 `Set(ready)` 后置标记至 Wait 后置标记为 4.750／4.750／5.084／4.791 µs。按各自分布计算。标记覆盖来宾调用与线程交接，其间实际停驻和调度仍待别的取证。 [同瓶四轮](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/single-mutex-phases-v1/result.json)

以 `3c80363b…` 单独构建 `1e3b0555…`。新改动只让有余量的单个非 alertable 互斥锁使用既有的 2,048 次读取预算，短余量仍为零。只观察 owner 字段，发现变化后走原协调获取。宿主停驻和唤醒继续走原路径，回退为 `3c80363b…`。收益假设是避免部分即将可获取的等待进入内核，代价是互斥锁持续被别的线程持有时多做读取。构建后以双位宽单对象和放弃、再入及事件回归验收。 [单变量构建](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/single-mutex-spin-v1/result.json)

原生首试替身沿用事件置位才通知的规则，导致清零 owner 的用例没有执行通知。按最终一层互斥锁释放的实际通知条件修正替身，原失败读数仍保留。两宿主架构各 370 项通过并回收 17 个线程，覆盖轮询中释放走原重试、实际共享 ulock 停驻后唤醒、放弃状态走原获取。 [首试记录](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/single-mutex-spin-v1/native-fixture/x86_64.stdout) · [修正后原生夹具](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/single-mutex-spin-v1/native-fixture-v2/result.json)

两个独立候选共用一份私有 App。它只在同一确切引擎槽下为这两对模块绑定四个摘要，并绑定同一 wineserver 和加载链。实际队列每次只选 `c4e0a45b…`／`ebbbffd7…` 或 `3c80363b…`／`1e3b0555…`，各有自己的回执，原槽均恢复为 `3c80363b…`。回收已收尾的 18 个私有 Swift 缓存目录，实际增加约 0.621 GiB；签名构建通过，复用原安装和瓶。App-only 查询及目标进程退出、XPC 和空锁读回通过。 [实际空间](/Users/cervantes/Cider/out/r-v1-guest-clock-return-20261130-v1/ready-mutex-storage-recovery-v1.jsonl) · [App 摘要](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/ready-mutex-pairs-app-v1/app-validation.json) · [启动与退出](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/ready-mutex-pairs-smoke-v1/result.json)

#### 互斥锁轮询的双位宽 Wine 配对

在同一私有试验瓶以 `msync` 配对 `3c80363b…` 和 `1e3b0555…`，22 次 CLI 均正常结束。候选两位宽各通过 114 项矩阵、825 项 WaitAll 正确性和 64 轮互斥锁生命周期检查，覆盖递归、放弃、退出和终止。读回了真实会话、两端模块摘要、交流电／LPM0 及原模块 inode 17557754 和瓶配置恢复。39 个背景活动窗口随原始计时保留。 [实机配对与回执](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/single-mutex-spin-pilot-v1/result.json)

| 夹具 | p50 正序／反序（µs） | p99 正序／反序（µs） |
| --- | --- | --- |
| 互斥锁交接 PE32 | 4.9→4.0／4.9→4.1 | 18.3→17.1／18.0→20.0 |
| 互斥锁交接 PE64 | 4.7→3.6／4.8→3.7 | 17.6→17.4／18.6→16.7 |
| 手动事件 PE32 | 3.1→3.1 | 16.7→19.4 |
| 手动事件 PE64 | 2.7→2.7 | 13.8→17.2 |
| 自动事件 PE64 | 2.2→2.2／2.2→2.2 | 13.7→15.1／13.5→17.1 |

互斥锁 p50 四对减少 0.8–1.1 µs，PE32 反序及两类事件的 p99 上升。候选单独保存，回退仍为 `3c80363b…`。本轮范围为同模式比较，跨模式 5 倍和完整 M1 仍待验收。 [候选补丁](../../engine/patches/candidates/msync/single-mutex-spin-budget.patch)

2026-12-01 同一 `1e3b0555…` 在原瓶切换瓶级同步设置，各位宽固定正反序四轮。8 次 CLI 均退出 0，每轮 4,096 项原始 QPC，首尾电池／LPM0。配置原字节、原槽 inode 17557754、App、XPC 和瓶锁均读回。PE32 `server`→`msync` 的 p50 为 11.3→4.1／11.2→4.0 µs、p99 为 71.4→19.0／59.9→18.9 µs。PE64 p50 为 10.8→3.6／11.0→3.9 µs、p99 为 75.6→20.7／62.8→20.1 µs。两种位宽尾延迟均下降，四对 p50 加速 2.756–3.000 倍。继续优化互斥锁交接，完整 N 待验收。 [8 次跨模式](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/single-mutex-spin-modes-v1/result.json)

#### 互斥锁的晚登记候选

在 `1e3b0555…` 上单独把已有原始等待晚登记扩到互斥锁。单对象轮询保持原预算，无 alert 的 WaitAll 选中的阻塞对象也在原始共享等待前登记。登记与就绪复查在同一协调器内，复用 `prepare_acquire` 判定，真正获取、放弃、饱和及再入仍按原事务。无已登记等待者时，普通释放可省一次共享唤醒，代价是实际停驻前多次检查和一次登记。Mach 通知、恢复和 server 的放弃通知保留。实测进程都须使用同一镜像，新通知端与未登记的旧等待端混用可能漏唤醒。每次换槽须先确认隔离运行时全部退出，回退用 `1e3b0555…`。 [原生构建](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/single-mutex-late-wait-hint-v1/result.json)

候选 `5631d234…` 与基线的 300 项导出和链接依赖一致。arm64 和 Rosetta 各通过 446 项原生检查，各回收 20 条自有线程。夹具提取真实的登记、唤醒选择、等待和获取准备函数，覆盖轮询时释放、实际停驻时释放、发布前抢先释放或放弃，以及原始唤醒与 Mach 发送替身同时触发。实际 Win32／Win64 仍对照确认 WaitAll、放弃、生命周期与事件回归。 [原生夹具](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/single-mutex-late-wait-hint-v1/native-fixture/result.json)

同一试验瓶 `msync`、电池／LPM0 的 22 次实际调用均退出 0。候选两位宽各通过 114 项功能矩阵、825 项 WaitAll 正确性，及三组各 64 轮生命周期检查。原 inode 17557754、配置与私有运行时收尾读回，保留 38 个背景活动窗口。 [Wine 短测](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/mutex-late-hint-pilot-v1/result.json)

| 夹具 | p50 正序／反序（µs） | p99 正序／反序（µs） |
| --- | --- | --- |
| 互斥锁交接 PE32 | 4.1→3.8／4.1→3.8 | 21.2→18.1／22.6→18.4 |
| 互斥锁交接 PE64 | 3.6→3.5／3.8→3.3 | 17.9→17.0／17.7→17.2 |
| 手动事件 PE32 | 3.5→2.6 | 16.8→20.4 |
| 手动事件 PE64 | 2.4→2.6 | 16.1→16.5 |
| 自动事件 PE64 | 2.2→2.1／2.0→2.3 | 13.8→16.2／14.5→14.6 |

互斥锁 p50 四对减少 0.1–0.5 µs，p99 四对下降。手动和自动事件 p99 上升的配对保留。本轮为同模式，接续候选自己的跨模式测量。

#### 互斥锁晚登记的同瓶跨模式对照

同一 `5631d234…` 在同一试验瓶切换瓶级同步。PE32 按 `server`／`msync`／`msync`／`server`，PE64 反序。8 次实际 CLI 正常结束，各轮 4,096 项 QPC 原数据，前后为电池／LPM0。保存 16 个背景活动窗口与六次模式变更。隔离 App、XPC、瓶锁及配置和原模块 inode 17557754 均复核。 [跨模式原始记录](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/mutex-late-hint-modes-v1/result.json)

| 位宽 | p50 `server`→`msync` 两对（µs） | p99 `server`→`msync` 两对（µs） | p50 比 |
| --- | --- | --- | --- |
| PE32 | 11.3→3.7／11.4→3.8 | 77.3→19.3／67.4→17.7 | 3.054／3.000 |
| PE64 | 10.9→3.6／11.0→3.2 | 63.0→18.8／71.0→18.1 | 3.028／3.438 |

四对 `msync` 尾延迟均下降，互斥锁 p50 仍低于 5 倍要求。使用自身对照继续定位发端与收端的余量。该补丁保留为独立候选，正式 N、U、小时与完整 M1 的门槛保持。 [候选补丁](../../engine/patches/candidates/msync/single-mutex-late-wait-hint.patch)

#### 互斥锁的阶段配对与已就绪等待候选

采用同一 `msync` 瓶对照 `1e3b0555…` 与 `5631d234…`，PE32 先基线，PE64 先候选，均为电池／LPM0。四轮各保留 4,096 个 QPC 与同索引 TSC 样本。逐轮 p45–p55 选组后计算括取。PE32 的 `ReleaseMutex` p50 为 2.000→1.125 µs，PE64 为 2.042→1.084 µs。`Set(ready)` 返回至后续 Wait 返回的 p50 为 PE32 1.834→1.708 µs、PE64 2.500→1.583 µs。两种位宽的 `Set(ready)` 调用括取与 Release 重叠的样本比例随角色变化，阶段百分位不能相减。 [阶段原件](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/mutex-late-hint-phases-v1/result.json)

带标记的端到端 p50 为 PE32 4.2→4.0、PE64 3.7→3.4 µs，p99 为 16.3→17.4、16.7→17.4 µs。原未标记四对按各自证据保留。四轮收尾复核原模块 inode、配置、私有 App、XPC 和空锁。当前把后续试验聚焦到已就绪互斥锁的收端入口。

新候选 `7483504d…` 针对单个非 alertable 且有 `SYNCHRONIZE` 的缓存互斥锁。原子读取 owner 仅筛除明确属于别的线程的对象，进入现有有界协调门后再次核对类型和 epoch，复用 `prepare_acquire` 的递归、饱和和放弃语义。单 WaitAny 和 WaitAll 的放弃状态同为 `0x80`。其余等待走原入口。预计减少已就绪调用的准备开销，代价是缓存探测和必要时回退。两种宿主架构各 18 项原生检查通过。配对回退 `9638ea37…` 以同一编译器重链，`sync.o` 与历史 `5631d234…` 不同。Win32／Win64 热调用的权限、递归、放弃、计时和原功能矩阵在独立瓶复验。 [同编译候选](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/mutex-ready-wait-v1/result.json) · [原生原件](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/mutex-ready-wait-v1/native-fixture/result.json)

#### 已就绪互斥锁的 Wine 功能与性能

30 次 `msync` CLI 正常结束，逐轮前后均为电池／LPM0。精确模块对为 `9638ea37…` 与 `7483504d…`，候选两位宽各通过 114 项矩阵、825 项 WaitAll 正确性及三组各 64 轮生命周期。在 8 次热调用计时前，来宾确认无同步权限的副本被拒、递归两次后只允许两次释放，并实际等待持有 mutex 的线程退出，获取时收到 `WAIT_ABANDONED_0`。围栏 TSC 只包围零超时等待，释放在测量窗外。原模块、配置、私有 App、XPC 和瓶锁完成恢复。 [实机原件](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/mutex-ready-wait-pilot-v1/result.json)

| 夹具 | p50 正序／反序（µs） | p99 正序／反序（µs） |
| --- | --- | --- |
| 已就绪等待 PE32 | 1.083→0.583／1.083→0.583 | 1.750→1.250／1.875→1.125 |
| 已就绪等待 PE64 | 1.000→0.500／1.000→0.500 | 1.750→0.708／1.833→1.166 |
| 互斥锁交接 PE32 | 3.5→3.3／3.8→3.6 | 17.5→16.7／23.2→18.4 |
| 互斥锁交接 PE64 | 3.1→3.0／3.4→3.1 | 18.6→17.5／17.2→17.6 |
| 手动事件 PE32 | 3.3→3.0 | 15.3→17.9 |
| 手动事件 PE64 | 2.7→2.6 | 15.4→16.4 |
| 自动事件 PE64 | 2.1→2.2／2.1→2.0 | 14.8→13.6／16.3→11.1 |

已就绪等待 p50 四对均缩短 0.500 µs，交接 p50 四对缩短 0.1–0.3 µs。PE64 反序交接与手动事件的 p99 上升。接续精确候选跨模式测量，完整 M1 继续按原门槛。

#### 已就绪互斥锁的同瓶跨模式对照

同一 `7483504d…` 执行 8 次短测。每轮 4,096 个原始 QPC 样本，首尾电池／LPM0。用原瓶只改变同步设置，PE32 正反两对，PE64 反转顺序。原配置和模块 inode 17557754、私有 App 与瓶锁全部恢复。 [跨模式原件](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/mutex-ready-wait-modes-v1/result.json)

| 位宽 | p50 `server`→`msync`（µs） | p99 `server`→`msync`（µs） | p50 比 |
| --- | --- | --- | --- |
| PE32 | 11.0→3.2／11.2→3.4 | 70.9→20.3／66.4→19.0 | 3.438／3.294 |
| PE64 | 11.2→3.0／11.1→3.1 | 69.3→18.5／63.0→20.0 | 3.733／3.581 |

四对 p99 均低于对应 `server`，p50 比均低于 5 倍。实测补丁可在晚登记源码上重放，回退为同编译 `9638ea37…`。已记录同模式的事件尾延迟和完整验收余项。 [缓存等待补丁](../../engine/patches/candidates/msync/mutex-ready-wait.patch)

以 `ca6d8afb…` 为基线，整合 `7483504d…` 中已测的 mutex 等待登记、轮询预算和缓存获取。两个对象继续各自用原来宾权限和类型约束，原释放语义与可恢复提交保持。两个对象的短余量和多对象分支均维持各自预算。私有整合候选 `95675140…` 已编译，300 项导出和依赖匹配。两条分支的原始实机成绩单列，整合后先执行统一功能回归和同镜像的原对象短测，正式采用仍按原门槛。 [整合构建](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/r-v1-integrated-object-waits-v1/result.json)

#### 整合候选的统一 Wine 回归与交接短测

在同一私有瓶和精确 `95675140…` 上完成 14 次功能检查。两位宽各通过 114 项矩阵、825 项 WaitAll、三组各 64 轮生命周期、32 个信号量阻塞与 16 轮释放契约。两位宽的两类缓存等待均验证权限拒绝，另有信号量许可、互斥锁递归和实际线程退出后的放弃获取。热测只作为入口正确性的证据。原镜像和瓶配置恢复。 [真实功能回执](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-object-validation-v1/result.json)

同候选再做 14 次跨模式短测，PE32 先 `server` 后 `msync`，PE64 反序。各位宽的三种对象均沿用冻结的 4,096 项 QPC，PE64 自动事件用原计时夹具的 3,906 项来宾摘要。每项各一对，电池／LPM0。逐轮复核真实会话和模块，最终读回原 3c 模块 inode、配置、XPC 及空瓶锁。保留 24 个背景活动窗口。 [交接短测](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-object-modes-v1/result.json)

| 对象 | 位宽 | p50 `server`→`msync`（µs） | p99 `server`→`msync`（µs） | p50 比 |
| --- | --- | --- | --- | --- |
| 信号量 | PE32 | 12.0→2.8 | 71.2→18.7 | 4.286 |
| 互斥锁 | PE32 | 11.1→3.7 | 72.6→18.0 | 3.000 |
| 手动事件 | PE32 | 12.2→3.1 | 67.0→16.8 | 3.935 |
| 信号量 | PE64 | 12.5→2.2 | 59.1→17.7 | 5.682 |
| 互斥锁 | PE64 | 10.9→3.0 | 64.7→16.6 | 3.633 |
| 手动事件 | PE64 | 12.0→2.6 | 72.6→17.1 | 4.615 |
| 自动事件 | PE64 | 11.7→2.2 | 62.2→13.9 | 5.318 |

七对 p99 均下降，PE64 的信号量与自动事件 p50 比在该轮达到 5 倍。以各行 `server` 读数计算，PE32 信号量还差 0.40 µs，PE32／PE64 互斥锁还差 1.48／0.82 µs，手动事件还差 0.66／0.20 µs。正式自动事件六轮与私有 CS、U、候选自己的小时及应用门槛待验。整合补丁从 `ca6d8afb…` 的源码重放，三份源码与实际编译输入逐字节一致。 [可重放的整合补丁](../../engine/patches/candidates/msync/integrated-object-waits.patch)

#### 整合后的未就绪等待回退

基于 `95675140…` 单独构建 `d255c6ab…`。在单个非 alertable 信号量或互斥锁的已就绪尝试未命中时，先按已有顺序屏蔽取消并恢复保存类型，再确认已固定句柄未关闭且仍有同步权限。满足时由原栈帧继续持有引用并进入普通等待，减少一次释放和重复查找。其它对象和未通过复查的句柄走原查找。共享关闭标志采用 release／acquire，沿用原句柄生命周期，发生顺序关闭再复用时仍按新句柄重新查找。收益假设是缩短未就绪的入口，代价是一次状态复查。回退为 `95675140…`。 [构建](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/r-v1-integrated-wait-pin-reuse-v1/result.json)

两种宿主架构各通过 28 个取消场景、1,448 项检查及 9 个保留／拒绝场景。原生夹具以精确栈帧函数和替身复现关闭发布，实机须另外验证真实句柄值复用、存活别名和权限，以及二类对象和事件计时。该候选保持隔离。 [原生夹具](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/r-v1-integrated-wait-pin-reuse-v1/native-fixture/result.json)

同瓶 `msync` 两位宽共 40 次真实调用完成。两角色在每个位宽对信号量和互斥锁各实际复用 128 次句柄值，均先完成等待再关闭，验证原别名继续指向旧对象并阻止缺权限的等待。候选额外通过 14 项整合功能回归。每轮首尾核电池／LPM0，共 63 个背景活动窗口。私有 App、XPC、瓶锁和原模块均读回复原。 [40 次实机回执](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-wait-pin-pilot-v1/result.json)

| 对象 | p50 正序／反序（µs） | p99 正序／反序（µs） |
| --- | --- | --- |
| 信号量 PE32 | 2.6→1.8／2.8→3.1 | 18.1→17.0／14.4→19.0 |
| 信号量 PE64 | 2.0→2.5／1.8→2.3 | 13.3→15.1／23.3→15.4 |
| 互斥锁 PE32 | 3.3→3.4／3.3→3.4 | 17.8→17.4／17.0→19.0 |
| 互斥锁 PE64 | 3.1→3.0／2.9→3.0 | 17.9→15.9／16.5→16.3 |

手动 PE32 的 p50 为 3.0→3.3 µs，PE64 的 p50 为 2.5 µs，自动 PE64 的 p50 为 2.2 µs。PE64 信号量与 PE32 互斥锁的 p50 各两对增加，保留 `95675140…` 为后续精确参考，`d255c6ab…` 留作证据。2026-12-02 在共享锁内核查五个已结束试验的回执和进程后回收 30 个 Swift 编译缓存，实际可用空间增加 1,003,159,552 字节，保留签名 App、源归档和结果。 [缓存回收](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/post-pilot-swift-cache-recovery-20261202-v1.json)

#### 同一整合镜像的收端就绪边界

用 `95675140…` 在同一 `msync` 瓶跑 6 轮来宾阶段对照，每对象两位宽各一轮，首尾电池／LPM0。每轮用 4,096 个原 QPC 与同索引 TSC 样本，并保留角色四锚。表中阶段 p50 以各轮 QPC p45–p55 含并列选样。末列按每项 TSC 检查 `Set(ready)` 对 `send_begin` 至 `wait_end` 的重叠是否至少占该项一半。六次 CLI 退出 0。原模块和配置恢复，私有 App、XPC 与瓶锁均收尾。 [原始阶段记录](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-handoff-phases-v1/result.json)

| 对象 | 位宽 | 交接 p50（µs） | 发送调用 p50（µs） | 收端 `Set(ready)` p50（µs） | 重叠至少一半 |
| --- | --- | --- | --- | --- | --- |
| 互斥锁 | PE32 | 3.2 | 1.209 | 4.292 | 249/481 |
| 互斥锁 | PE64 | 2.9 | 1.209 | 3.875 | 225/447 |
| 手动事件 | PE64 | 2.7 | 0.583 | 4.458 | 265/438 |
| 手动事件 | PE32 | 3.0 | 0.625 | 5.125 | 260/442 |
| 信号量 | PE32 | 2.9 | 0.667 | 5.083 | 206/471 |
| 信号量 | PE64 | 2.1 | 0.584 | 3.958 | 174/510 |

互斥锁和手动事件的四组中位带里，超过半数样本的收端就绪调用至少覆盖一半交接区间。后续将同一镜像的 `Set(ready)` 括取与原生状态更新、唤醒和调度提示进一步对应。这里的交接读数包含采样影响，各阶段相互重叠，百分位不能相减，也无法判定内核停驻或线程被切出时长。正式验收沿用未标记工作量与原门槛。

#### 整合候选收端就绪调用的原生分段

以 `95675140…` 的源码编译私有诊断模块 `78512770…`。收端只在抽样轮用带 previous-state 的 `NtSetEvent` 发送就绪信号，其余仍走原 Win32 入口。原生 TSC 记录按单个收端 TID、固定对象槽、同轮 4,096 个索引及来宾括取逐一验证。PE32 互斥锁和 PE64 手动事件各用一次原模块控制，诊断模块内按关／开／开／关。十轮退出 0，首尾电池／LPM0。四轮关闭与两轮原模块控制无探针记录，四轮开启各有 4,096 条。原模块 inode、配置与私有 App、XPC 和空锁复验。 [构建与限定入口](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/integrated-ready-set-trace-v1/result.json) · [十轮原件](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-ready-set-trace-v1/result.json)

| 负载 | 原模块控制 p50（µs） | 诊断关／开／开／关交接 p50（µs） |
| --- | --- | --- |
| PE32 互斥锁 | 6.0 | 4.5／4.3／3.9／4.7 |
| PE64 手动事件 | 4.3 | 3.9／3.0／4.5／3.5 |

开启后各轮的 QPC 中位带全部走快 setter，全轮快路径数依次为 4,095／4,095／4,095／4,096。中位带对应的原生阶段如下。通知计时从入门至提交和恢复结束，普通路径同槽的此前日志恢复也可能进入该窗口。中位带内快路径无 Mach 发件，表内唤醒列是调用次数。

| 负载 | 样本 | 协调入场 p50（µs） | 状态提交 p50（µs） | `thread_switch` 括取 p50（µs） | 原始唤醒次数 | 调度提示覆盖至少一半交接 |
| --- | --- | --- | --- | --- | --- | --- |
| PE32 互斥锁第一轮 | 462 | 0.041 | 0.083 | 3.083 | 178 | 137/462 |
| PE32 互斥锁第二轮 | 454 | 0.041 | 0.083 | 2.959 | 162 | 103/454 |
| PE64 手动事件第一轮 | 495 | 0.041 | 0.084 | 1.334 | 207 | 78/495 |
| PE64 手动事件第二轮 | 422 | 0.041 | 0.125 | 0.667 | 200 | 134/422 |

相同中位样本中，实际调用原始唤醒的一组在四轮的调度提示括取 p50 为 4.208／3.750／3.208／1.292 µs，未调用原始唤醒的一组为 1.292／2.667／0.666／0.542 µs。尾部按各轮原 QPC p99 含并列选取，调度提示覆盖该交接区间至少一半的为 2/42、1/41、7/41、7/41。结合控制结果，下一轮把优化验证聚焦到实际通知调用后的调度提示，保留原生产工作量作无探针对照。两个负载分别报告，阶段括取可能包含宿主调度，交叠区间和百分位也都不能换算成可省的时间。正式 N、U、M1 判定保持。 [同轮原始唤醒分组](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-ready-set-trace-v1/yield-by-observed-wake-v1.json)

#### 按实际唤醒返回值收窄调度提示的候选

候选 `a2b0b355…` 只在快速自动事件完成 `0→1`、本次原始唤醒确实返回 0、且本次通知未走 Mach 分支时略过 `thread_switch`。未调用原始唤醒、非零返回、Mach 分支和恢复保留原调度行为。单条目提交把成功分类传给快速 setter，普通消费者继续按原真值使用。该假设面向唤醒后的交接中位数，代价是即使调用返回 0，略过提示也可能改变接收线程被调度的时机。两架构各通过七项精确提取替身，覆盖空路径、0／非零返回、Mach 成功与超时、以及原提交恢复状态。 [候选与原生替身](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/integrated-wake-result-yield-v1/native-proof.json)

回退对照为 `4e334fd2…`。同一源码和共享头编译，只恢复原无条件调度提示。反汇编两者都从快速 setter 调 `msync_coord_commit_one`。历史 `95675140…` 继续留作独立参考，原快 setter 经过通用分派。用原无探针工作量比较两侧，先验功能、主要交接和事件控制，再决定收益与回归。完整 M1 保持未通过。 [同分派对照](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/integrated-wake-result-yield-v1/control/result.json)

十八次同瓶 `msync` 无探针 CLI 全部退出 0，候选双位宽各通过 114 项功能矩阵。16 次计时按负载交替正反序分块，前后为电池／LPM0。两侧均为同分派的精确模块。PE64 自动事件沿用原 3,906 项唤醒摘要，其余每轮各留 4,096 项 QPC。八对 p50 和 p99 均上升，保留 `95675140…` 作后续精确参考。原 `3c80363b…` inode 17557754、配置、私有 App、XPC 与瓶锁均读回复原。 [实际配对与恢复](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-wake-result-yield-pilot-v1/result.json)

| 无探针负载 | p50 两对（对照→候选，µs） | p99 两对（对照→候选，µs） |
| --- | --- | --- |
| PE32 互斥锁 | 3.4→6.4／3.3→6.3 | 16.9→19.9／18.4→19.6 |
| PE64 手动事件 | 2.6→5.4／2.5→5.1 | 17.3→18.7／13.3→20.9 |
| PE64 信号量 | 2.0→5.4／2.2→5.5 | 18.9→24.7／17.4→19.7 |
| PE64 自动事件 | 2.3→4.9／2.2→5.0 | 13.5→19.3／14.9→17.9 |

磁盘波动期间保留 20 GiB 储备。回收三套已退出 App 的 18 个可重建 Swift 缓存，实测增量 596,582,400 字节。新隔离 App 用 640 MiB 峰值预算重编宿主，沿用同一 Git 源码归档且签名仍通过的 CLI／Bridge。发布后两工具字节摘要与原件一致，保留原打包签名和启动探测。正式 N、U、稳定性及应用验收仍按原门槛。 [缓存回收与保留件](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/recompact-swift-for-wake-result-20261202-v1.json) · [打包来源](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-wake-result-yield-app-v1/packaging-inputs.json)

#### 已缓存互斥锁的最后一次释放

保留 `95675140…` 的调度行为。六轮阶段记录中，两种位宽互斥锁发送调用括取 p50 均约 1.21 µs，继续检验缓存释放入口。修正版 `24d01c75…` 只在已有缓存和当前 epoch 有效、调用线程持有最后一层、现场无单对象提示或多对象登记时，在协调门内提交原释放值。原通知保留写后检查，迟到 Mach 超时仍按原 APPLIED 协议完成。其它owner、递归、登记或门不可用走普通路径。可能收益是减少静默释放的查找和入门开销，代价是尝试失败时多一次缓存与门的检查。待在原无探针工作量比较释放成本及完整交接，回退为 `95675140…`。 [修正版构建](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/integrated-final-mutex-release-v2/result.json)

首次构建 `7d6eb7bb…` 的快入口把零权限掩码当作不满足权限，真实入口提取的负例两架构均确认 helper 从未被调用。修正后按完整掩码比较，与普通释放合同一致。两宿主架构各验证七项入口场景，包含零掩码可达、类型／权限／关闭等回退。释放 helper 源和共享头与首版完全相同，原两架构各 14 项 helper 测试覆盖持有者、层数、过期、已登记与迟到 Mach 的一次提交和恢复。已编译 PE32／PE64 契约及 Release-only TSC 夹具，真实 Wine 仍待完成。 [入口正负例与夹具摘要](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/integrated-final-mutex-release-v2/native-proof.json)

同槽 `95675140…` 与 `24d01c75…` 的 28 次 Wine 已全部结束，双位宽矩阵各通过 114 项。四对独立释放的来宾测试均通过零访问别名、递归前值、无所有者错误和线程退出放弃。每轮 4,096 项 TSC 只包围 `ReleaseMutex`，等待位于括取前。完整交接沿用无探针负载。全队列前后电池／LPM0，原 `3c80363b…` inode 17557754、瓶配置、私有 App、XPC 与空瓶锁复核。 [同模式实际结果](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-final-mutex-release-pilot-v2/result.json)

| 负载 | 位宽 | p50 两对（对照→候选，µs） | p99 两对（对照→候选，µs） |
| --- | --- | --- | --- |
| 最终释放 | PE32 | 1.000→0.542／0.916→0.542 | 1.750→0.833／2.000→0.667 |
| 最终释放 | PE64 | 0.958→0.500／0.958→0.500 | 1.625→0.584／1.667→0.584 |
| 互斥锁交接 | PE32 | 3.6→3.1／3.4→3.3 | 19.0→18.5／18.2→17.1 |
| 互斥锁交接 | PE64 | 3.0→2.7／3.0→2.4 | 18.4→17.9／17.3→17.3 |
| 手动事件交接 | PE64 | 2.4→2.7／2.3→2.5 | 15.4→18.5／17.9→15.1 |
| 信号量交接 | PE64 | 2.2→2.4／2.5→2.1 | 14.8→16.7／14.5→16.7 |
| 自动事件交接 | PE64 | 2.1→2.2 | 14.2→15.2 |

互斥锁的局部释放和完整交接 p50 在双宽四对中均下降，手动事件 p50 和信号量 p99 各有两对增加。回归保留，实际夹具输出验证行为和计时，快路每次命中率仍需按原生探针单独论证。候选进入同镜像双模式 WaitAll 与单对象短测，正式采用待原门槛。

#### Server WaitAll 的重复等待对象校验

双模式队列的首个 PE32 `server` WaitAll 已进入来宾，起首子项恢复运行后，原 wineserver `7b0cb109…` 在 `semaphore_sync_satisfied` 断言 `sem->count` 非零。此后 CLI 达 150 秒上限，按序队列的功能回执和跨模式计时均为空。该子项使用同一初始计数为 1 的信号量句柄两次，期望参数拒绝及许可保持。按原源码，`check_wait` 对数组逐项观测就绪，`end_wait` 再逐项消费，重复项会进入第二次消费。首个子项身份由源顺序和同轮日志支持，未得到独立子项完成行。Win32 等待接口规定句柄数组中的句柄不可重复。 [失败原始会话](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-final-mutex-release-modes-v2/safe-recovery-v1.json) · [等待接口约定](https://learn.microsoft.com/en-us/windows/win32/api/synchapi/nf-synchapi-waitformultipleobjects)

控制器常规收尾因崩溃后仍有私有子进程而拒绝恢复。随后在共享锁内绑定精确 App、XPC 作业和私有瓶，通过已持有签名的作用域停止器确认退出，空瓶锁后按原字节恢复 `msync` 配置，并恢复 `3c80363b…` inode 17557754。原失败回执保持失败状态。 [原失败状态](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-final-mutex-release-modes-v2/result.json) · [独立恢复回执](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/integrated-final-mutex-release-modes-v2/safe-recovery-v1.json)

修复 `65e1cdf0…` 在原有句柄解析和 `SYNCHRONIZE` 校验之后、入队前，对多对象 `SELECT_WAIT_ALL` 查重底层同步对象。重复返回与现有 msync 同类检查一致的 `STATUS_INVALID_PARAMETER_MIX`。WaitAny、SignalAndWait、单对象路径沿用原逻辑。代价只落在多对象 WaitAll，最多 64 个同步对象各取放一次引用并比较身份。原 `thread.o` 的非调试差异只涉及展开表编码，归一化展开匹配，修正版链接依赖相同。两架构各九项精确提取准入测试通过，旧入口对重复未拒绝并到达入队替身。实机仍须校验签名候选和隔离瓶，再完成原 20 项队列。回退为 `7b0cb109…`，完整 M1 尚未通过。 [修复构建](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/server-waitall-unique-v1/result.json) · [准入正负例](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/server-waitall-unique-v1/native-proof.json)

2026-12-09 候选 `24d01c75…` 与 `65e1cdf0…` 的签名隔离 App 已完成 `engine list` 启动及退出核对。20 项队列的离线预检通过，临时文件实验证实可以切换并恢复同一 inode 的两个入口，遇到未知成员时两个入口均保持原状。用已有 CLI 原始输出核对实际会话的瓶 ID、参数和运行标识。当前磁盘余量低于本轮的 20 GiB 加 128 MiB 要求，主机电量为 6% 且正在放电，Wine 队列尚未启动。 [签名 App 启动回执](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/server-waitall-unique-smoke-v1/result.json)

2026-12-12 空间和供电新鲜检查合格，原装隔离 Wine 自行重建并释放锁，原 `65e1cdf0…` 队列实机首格执行。PE32 `server` 的重复对象子项通过，825 项中仍有此前旧日志已有的 5 项用户 APC 优先级失败，19 项未跑。原 NTDLL、server 双入口、配置、XPC 和空锁均实机读回恢复。只改变多对象已就绪 alertable WaitAll 顺序的 `de595fc9…` 候选另行诊断；须区分 Cider 夹具通过与现代 Windows 行为判定。完整 M1、N、U 与稳定性结论未改变。 [实机证据及候选边界](173-r-v1-waitall-width-admission-20261209.md#首项实机查重通过apc-仍未通过)

#### 已就绪信号量的双位宽 Wine 配对

同一私有试验瓶以 `msync` 比较 `c4e0a45b…` 和 `ebbbffd7…`。候选两位宽各通过 114 项功能矩阵和 32 项阻塞用例。两侧已就绪夹具在计时前用仅有修改权限的副本等待，确认拒绝且合法句柄仍能消费原许可。已就绪计时每轮 4,096 项，用九组 QPC 锚核对围栏 TSC 的名义纳秒尺度。28 次 CLI、会话、供电和恢复均经独立复核。读回原 inode 17557754、链接数 1、私有 XPC 和瓶锁，并核对四份瓶配置。保留 47 个背景活动窗口。 [原始实机结果](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/ready-semaphore-pilot-v1/result.json)

| 夹具 | p50 正序／反序（µs） | p99 正序／反序（µs） |
| --- | --- | --- |
| 已就绪等待 PE32 | 1.042→0.583／1.083→0.583 | 2.166→1.042／1.791→0.916 |
| 已就绪等待 PE64 | 1.000→0.459／1.000→0.500 | 1.791→3.709／3.208→0.875 |
| 信号量交接 PE32 | 3.4→2.7／3.3→3.1 | 19.3→20.2／18.4→17.7 |
| 信号量交接 PE64 | 2.9→2.6／2.9→2.7 | 16.0→19.0／16.6→14.1 |
| 手动事件 PE32 | 3.4→3.1 | 15.4→17.2 |
| 手动事件 PE64 | 2.6→2.7 | 16.7→17.6 |
| 自动事件 PE64 | 2.2→2.1／2.0→2.2 | 11.9→13.6／19.5→12.5 |

已就绪等待 p50 四对减少 459–541 ns，信号量交接 p50 四对减少 0.2–0.7 µs。PE64 就绪等待一对、两宽交接各一对及两宽手动事件 p99 上升。下一轮锁定 `ebbbffd7…` 原生模块做同瓶跨模式配对。既有 N、U 和完整 M1 判定保持。

#### 已就绪信号量的同瓶跨模式对照

同一私有瓶、同一 `ebbbffd7…` 原生模块及同一冻结双位宽夹具。PE32 依次 `server`／`msync`／`msync`／`server`，PE64 顺序相反。八次实际 CLI 均退出 0，逐轮核对会话配置、同步环境、交流电／LPM0 和 4,096 项原始 QPC 计时。切换前均确认私有宿主收尾和瓶锁空，结束后恢复原配置字节与 `3c80363b…` 原 inode 17557754。原始 16 个背景活动窗口随记录保留。 [实测回执](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/ready-semaphore-modes-v1/result.json)

| 位宽 | p50 `server`→`msync` 两对（µs） | p99 `server`→`msync` 两对（µs） | p50 比 |
| --- | --- | --- | --- |
| PE32 | 11.9→3.1／12.0→3.0 | 73.9→18.5／62.9→20.4 | 3.839／4.000 |
| PE64 | 11.7→2.8／11.8→2.6 | 70.9→18.5／59.4→15.3 | 4.179／4.538 |

`msync` 的对照 p99 四对下降，四对 p50 加速均低于 5 倍。以各自的 `server` 读数计算，要达到 5 倍，PE32 的 `msync` p50 还需降低 0.60–0.72 µs，PE64 还需降低 0.24–0.46 µs。保留候选与同模式回归，正式 N、U 与完整 M1 判定保持。两份新增补丁从 `3c80363b…` 对应源码分支顺序重放，最终三个源码文件与编译输入逐字节一致。 [源码回放](/Users/cervantes/Cider/out/r-v1-guest-clock-return-20261130-v1/semaphore-ready-patch-replay-v1/result.json)

故障注入复现了测量控制器固定暂存名在替换失败后的回滚冲突。实机八次及原槽恢复均完成，已归档运行时的原控制器。后续版本将每次配置暂存放进同卷独占临时目录。注入同一替换故障后，恢复到原 `msync` 字节并清空暂存目录。 [原控制器](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/ready-semaphore-modes-v1/controller-as-run.py) · [修复后控制器](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/run_ready_semaphore_modes.py)

#### 就绪候选的来宾阶段对照与单条目提交

双位宽各四轮使用同一 `msync` 瓶、`c4e0a45b…` 和 `ebbbffd7…`，保留原 QPC 和附加围栏 TSC 标记。PE32 按基线／候选／候选／基线，PE64 反序。八次 CLI 均退出 0，每轮 4,096 个等待交接样本。以每轮 QPC 的 p45–p55 含并列选样，再在同一批索引统计各阶段。原模块 inode、配置与隔离 App、XPC 和瓶锁收尾均复验。 [原始阶段记录](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/ready-semaphore-phases-v1/result.json)

| 位宽 | 端到端 p50 两对（µs） | `ReleaseSemaphore` 括取 p50（µs） | `Set(ready)` 返回至 Wait 返回 p50（µs） |
| --- | --- | --- | --- |
| PE32 | 3.6→2.8／5.3→3.0 | 1.292→1.958／1.792→1.875 | 1.834→2.958／5.292→2.875 |
| PE64 | 2.8→2.7／2.8→2.5 | 1.708→1.791／1.750→1.708 | 2.708→2.750／2.708→2.625 |

PE32 反序基线的端到端 p99 为 93.7 µs，另三份基线为 15.5–22.1 µs，全部保留。阶段区间可能跨线程重叠，各阶段百分位数分别计算，来宾数据不能决定宿主停驻原因。

构建 `31dfaf71…`，基线为 `ebbbffd7…`。唯一源码差异是在已就绪信号量的提交调用处使用 Clang 语句级内联属性。反汇编核对该调用从通用 `msync_coord_commit` 分派改为直接调用同一头文件里的 `msync_coord_commit_one`。单条目函数仍有独立调用，事务和写入语义沿用原实现。该变体的收益假设是去掉通用分派的开销，代价是代码布局、编译器扩展和需要核对的回归。300 项导出与链接依赖一致。以同一瓶的功能和计时配对验证，回退为 `ebbbffd7…`。 [构建结果](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/semaphore-ready-inline-v1/result.json)

#### 单条目分派候选的 Wine 实测

新签名的私有 App 在同一瓶、同一引擎槽内比较 `ebbbffd7…` 与 `31dfaf71…`。各轮首尾为电池供电、LPM0，两侧均使用 `msync`。28 次 Wine CLI 正常退出。候选两个位宽各通过 114 项功能矩阵和 32 项信号量阻塞用例。两侧的热调用夹具在计时前核对权限被拒及原许可可消费。真实会话、QPC／TSC 原样本及 51 个背景活动窗口保留。原 `3c80363b…` 模块 inode 17557754、链接数和私有瓶配置均已恢复，目标 App 和 XPC 已退出，瓶锁读回空闲。 [App 启停](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/ready-inline-smoke-v1/result.json) · [28 次 Wine 回执](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/ready-inline-pilot-v1/result.json)

| 夹具 | p50 正序／反序（µs） | p99 正序／反序（µs） |
| --- | --- | --- |
| 已就绪等待 PE32 | 0.542→0.583／0.583→0.583 | 1.167→1.125／3.625→1.208 |
| 已就绪等待 PE64 | 0.500→0.500／0.500→0.500 | 0.791→0.916／0.917→0.834 |
| 信号量交接 PE32 | 3.2→3.0／2.9→3.1 | 15.5→16.1／15.1→17.7 |
| 信号量交接 PE64 | 2.5→2.8／2.6→2.5 | 14.9→15.8／15.5→15.6 |
| 手动事件 PE32 | 3.2→2.8 | 17.9→16.7 |
| 手动事件 PE64 | 2.0→2.4 | 20.3→17.8 |
| 自动事件 PE64 | 2.3→2.1／2.3→2.2 | 16.5→15.9／12.7→16.6 |

已就绪等待的 p50 没有下降，信号量交接 p50 两升两降、p99 四对上升。停止推进 `31dfaf71…`，保留 `ebbbffd7…` 做后续组合的参考。正式 N、U 及完整 M1 执行原门槛。绑定停止助手的空闲探测已加共享锁，持锁负例确认不会启动实际停止命令。该修复只影响试验控制器。

#### 缓存释放与就绪等待的组合实测

将 `892b593d…` 缓存释放补丁原样叠到 `ebbbffd7…`。零 fuzz 重放的三个源码与生成输入逐字节一致，候选 `ca6d8afb…` 的 300 项导出、链接依赖和编译器版本匹配。测试只增加这一份补丁，回退为 `ebbbffd7…`。收益假设是就绪收端保留现有路径时，发端可减少无等待者的释放成本。现有释放补丁会在观察到等待者时回到普通路径，并改变共享事件操作器的分派，因此须复验实际交接和事件。 [编译与重放](/Users/cervantes/Cider/out/ntdll-initonce-fastpath-20261129/semaphore-ready-release-pair-v1/result.json)

在同一试验瓶、同一槽和 `msync` 模式完成 38 次 Wine 调用。两位宽各通过 114 项功能、32 项阻塞及 16 轮释放检查，覆盖权限拒绝、超限和许可守恒。计时两端均为电池／LPM0。逐轮读回会话与原始计时，保留 63 个背景活动窗口。原槽 inode 17557754、配置、私有 App、XPC 与瓶锁均收尾。 [App 实际启停](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/ready-release-pair-smoke-v1/result.json) · [38 次回执](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/ready-release-pair-pilot-v1/result.json)

| 夹具 | p50 正序／反序（µs） | p99 正序／反序（µs） |
| --- | --- | --- |
| 无等待者 Release PE32 | 1.000→0.542／1.000→0.500 | 1.792→0.792／2.709→6.167 |
| 无等待者 Release PE64 | 0.917→0.500／0.958→0.500 | 1.625→0.625／1.667→0.708 |
| 已就绪等待 PE32 | 0.583→0.583／0.583→0.583 | 1.167→0.959／0.916→0.750 |
| 已就绪等待 PE64 | 0.500→0.500／0.500→0.500 | 0.625→0.625／1.042→0.833 |
| 信号量交接 PE32 | 3.2→3.0／3.1→2.9 | 16.0→15.1／17.2→15.8 |
| 信号量交接 PE64 | 2.6→2.3／2.7→2.2 | 15.7→15.8／17.4→15.6 |
| 手动事件 PE32 | 3.0→3.2 | 15.9→19.2 |
| 手动事件 PE64 | 2.2→2.3 | 18.1→16.2 |
| 自动事件 PE64 | 2.2→2.1／2.4→2.4 | 13.9→17.6／16.4→14.3 |

信号量交接 p50 四对缩短 0.2–0.5 µs，PE64 正序 p99 增 0.1 µs。手动事件的 p50 两对变长，PE32 手动、PE64 自动正序及 PE32 无等待者释放反序的尾部也增加。以同一个 `ca6d8afb…` 继续对照两个同步模式。正式 N、U、小时及完整 M1 仍按原门槛。

#### 收发组合的同瓶跨模式对照

同一 `ca6d8afb…` 在原瓶只改变瓶级同步设置。PE32 按 `server`／`msync`／`msync`／`server`，PE64 反序。8 次实际 CLI 退出 0，前后均实查电池／LPM0。每轮 4,096 原 QPC 样本复算与记录一致。私有 App 与 XPC 收尾后，同一配置字节和原 3c 模块 inode、摘要及链接数读回复原。记录 16 个背景活动窗口。 [原始跨模式回执](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/ready-release-pair-modes-v1/result.json)

| 位宽 | p50 `server`→`msync` 两对（µs） | p99 `server`→`msync` 两对（µs） | p50 比 |
| --- | --- | --- | --- |
| PE32 | 12.1→3.1／12.0→2.7 | 62.9→21.8／59.5→16.3 | 3.903／4.444 |
| PE64 | 11.9→2.0／11.9→1.7 | 64.0→16.6／67.7→20.1 | 5.950／7.000 |

PE64 两对在本电池批次达到 5 倍，PE32 以各自 `server` 读数计算还需缩短 0.30–0.68 µs。四对 `msync` p99 均低于对应 `server`。仍保留同模式事件回归，正式供电对照、其余 N 对象、U、稳定性与应用门槛继续验收。

以同一 `ca6d8afb…` 的 `msync` 路径追加四轮阶段取证，PE32／PE64／PE64／PE32。带标记的端到端 p50 为 2.2／2.0／2.6／2.4 µs，对照保留未标记八轮。各轮含并列的 p45–p55 样本中，Release 括取 p50 为 0.708／0.625／0.583／0.708 µs，收端 `Set(ready)` 为 3.041／2.709／4.708／3.500 µs。发送 Release 返回时收端仍在 `Set(ready)` 括取内的为 127/530、148/568、284/424、135/482。区间可能重叠，分位数分别计算。此诊断的带标记读数不与未标记的 `server` 相除，也不能由这四轮确认固定 WoW64 差额。 [四轮原始阶段记录](/Users/cervantes/Cider/out/waitall-mac-single-manual-spin-20261130-v1/ready-release-pair-phases-v1/result.json)

## 新的有界 U/S 正确性实现

`sync-matrix.c`分别使用真实CS竞争、SRW读写、带谓词循环的condition-variable生产消费、WaitOnAddress/WakeByAddressAll和InitOnce。每个自有线程在释放栈/锁之前join，超时不能返回越过仍活跃的存储。WaitOnAddress与CV允许spurious/stolen唤醒，必须复查谓词；不因ready计数宣称已进入内核阻塞。[条件变量契约](https://learn.microsoft.com/en-us/windows/win32/sync/condition-variables)、[WaitOnAddress契约](https://learn.microsoft.com/en-us/windows/win32/api/synchapi/nf-synchapi-waitonaddress)。

InitOnce返回的context值低保留位为0，并核对真实回调只执行一次，不存放伪代码指针。[微软契约](https://learn.microsoft.com/en-us/windows/win32/api/synchapi/nf-synchapi-initonceexecuteonce)。

S组独立源以同一个check回调汇总，pending IO与OVERLAPPED backing storage必须先安全排空，不能在活跃IO仍指向栈时返回。全套初次只支持correctness，不把它记作新的性能比较。编译、Wine实际运行、server对照、归因基准和应用级状态分别记录。

## 本轮实际 U/S 正确性结果

两位宽分别在msync/server各运行一次，四次均114检查0失败，检查清单与结果完全相同。均使用原64547f41…/7b0cb109…及冻结双PE；未借trace产物或重新跑已过小时/基准。

审查发现并修复新夹具两项P2：缺失检查行也可被不完整metadata接受，以及SRW只检查递增计数不足以证明shared/exclusive互斥。现有完整source-defined inventory、总数/失败计数/类型核对、立即/异步write两条合法分支；额外收紧后对原四份raw结果离线验证，原字节/原passed不改，不冒充新运行。源checker漏掉任意清理项亦被拒绝。

SRW加入worker实际持shared/exclusive期间的opposite TryAcquire与最终uncontended检查。独立省略shared acquire/release的负例实际触发U.SRW.shared_blocks_exclusive失败，其余安全清理完成，不当正常案例通过。

S复审纠正即时WriteFile完成使用HasOverlappedIoCompleted的契约越界；仅此前IO_PENDING才用该宏。写入字节统一来自GetOverlappedResult，管道改为message-read保证单payload完整性，不强加byte-stream原子读取。取消不等于完成，不能排空则终止自有进程而不越过活跃栈I/O。[WriteFile](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-writefile)、[消息模式](https://learn.microsoft.com/en-us/windows/win32/ipc/named-pipe-type-read-and-wait-modes)、[完成宏约束](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-hasoverlappediocompleted)。

这闭合本轮U/S正确性子集；U组±3%性能归因、N其它ping/尾分布、其余API和应用级门禁仍待，不声明完整M1。

## 新增 N 契约实际结果

`sync-nt-extra.c`在PE32/PE64各以msync/server运行一次，每次18检查零失败，匹配相同F27 native/PE产物。消息等待只接受队列返回索引后取到指定载荷；系统事件的无消息唤醒继续等待原绝对期限。SignalObjectAndWait核对真实往返信号、peer退出和自动事件消耗，不声称该API提供原子信号加等待。[消息等待](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-msgwaitformultipleobjectsex)、[SignalObjectAndWait](https://learn.microsoft.com/en-us/windows/win32/api/synchapi/nf-synchapi-signalobjectandwait)。

Pulse以已置位的manual event开场并验证前提，核对无waiter时最终复位。没有把不可靠的Pulse交付或等待中关闭句柄的未定义行为变成强制保证。[Pulse契约](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-pulseevent)。

审查修了两个可能误报通过的夹具P2（等待超时后仍读取排队消息、Pulse从未置位事件开场），以及一个会误报失败的解析缺口（遗漏timeout_observation类型）。两个限定API-result double实际分别被message_payload和final_reset_only拒绝；它们验证夹具，不冒充引擎破坏变体。

0／1／15.6／100ms的实际QPC观察全部保留。四次运行分别约0.0095–0.0113／1.2569–1.2704／17.6115–17.6708／100.3336–101.1458ms；仅核对STATUS_TIMEOUT及单调时钟，无新增精度门槛、统计等效或原生Windows结论。`out/sync-nt-extra-20261024`保留构建、源审、冻结runner、四原回执、负例与真实GUI退出/两次空观察。原5倍、CS±3%和自己的小时不重跑或改写。

## U组固定性能比较：运行正常，归因门槛未过

独立源码/回执复审后，以同一PE和F27 native pair做2/4/8线程、五种用户态原语、每种模式三次，共90次；每次四个固定warmup/measurement batch。主要指标是全部worker QPC区间包络/完成迭代数，不是单API裸延迟或唤醒百分位。CV含配套CS/谓词循环，WaitOnAddress按实际wait/wake调用计数。没有扣减开销、删样或重试；AC/LPM0、真实session环境与run ID、PE/native摘要均核对，运行和真实清理通过。

下表为msync相对server的成本差异，**粗体超出原±3%门槛**：

| 原语 | 2线程 | 4线程 | 8线程 |
|---|---:|---:|---:|
| CS争用 | **+4.16%** | +1.86% | **-11.58%** |
| SRW读写 | +0.94% | +2.26% | **+5.72%** |
| 条件变量 | +1.23% | -0.30% | **+25.04%** |
| WaitOnAddress | -1.51% | +1.28% | **-8.43%** |
| 已初始化InitOnce | **+16.73%** | **+45.51%** | **-4.86%** |

7/15单元在门槛内，8/15越界，故更广U归因不通过。源/运行检查通过不替代这一结论，也不能把双向差异自动说成msync回归或宿主噪声。原F27的5倍/私有CS控制/小时证据仍只覆盖原冻结范围，完整M1和默认采用继续未通过。

新夹具复审的两项P2（缺失final状态也可接受、超时/等待计数不一致）已修，最终复审无剩余具体P1/P2；原10个预检回执离线按更严校验仍过，19个回执破坏负例被拒绝。预检/正式各有冻结runner/validator，旧字节不改。原始区间、每worker计数、全部batch和实际清理在out/sync-user-bench-20261024。

有限源码检查显示两个tid-alert函数体无直接msync分支，不是间接调用、调度或整体归因证明。另核对Wine ThreadTimes发现macOS可能回退进程CPU时间，因此不能直接把GetThreadTimes数据当真实每线程CPU；后续计量必须先验证这一来源，不以假精度通过门槛。

## WaitAny与WaitAll的对象数量覆盖

sync-wait-widths.c覆盖WaitAny2/8/64和WaitAll2/8，manual/auto/semaphore混合，核对最低就绪索引、只消耗选中对象、manual保持、未就绪WaitAll不消耗、就绪WaitAll和不可重复消耗；另有真实peer信号和有界join，不宣称已kernel-park。WaitAll成功按文档范围判断，不强制索引0。[公开契约](https://learn.microsoft.com/en-us/windows/win32/api/synchapi/nf-synchapi-waitformultipleobjects)。

四次实际执行（双位宽×双模式）各214检查0失败。首个PE32/msync的运行器按Python3.10的Counter零项相等规则编写，在本机Python3.9.6误报失败；修为显式移除零项，保留首个raw passed:false，以独立sidecar验证正确性和所有运行条件，只运行其余三项，未重跑首项或改写旧回执。初审没有识别该版本差异，后续实际诊断闭合，不能宣称初审全覆盖。三个删组/删检查/重复检查负例均被拒绝；真实GUI退出/两次空观察确认。证据在out/sync-wait-widths-20261024。
