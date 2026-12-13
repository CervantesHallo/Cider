# 02 Engine R：自建 Wine 引擎、补丁队列与性能

2026-12-13 [仅本机的 966 性能候选](../research/174-r-v1-performance-preview-20261213.md)已切换原 Steam 瓶。收益预期来自整合等待路径和计时线程修正，代价是引入尚未完成游戏对照的组合。双位宽系统文件读回和短测已过，保留原引擎及快照。采用为公开默认引擎前仍需独立完成 M1、Steam、媒体、图形、外设及游戏验收。

2026-12-13 [等待入口时钟候选](../../engine/patches/candidates/msync/wait-relative-clock.patch)已回退。原参考与候选在同一无账号瓶完成 22 项回归和 4 项直接多对象时限验证。两、四线程的五种零等待吞吐只有两至三种提高。八线程短批中 35 项没有公共工作窗口，改用共同放行、加长工作批且每八项保留一个读数，代价是固定抽样和单独一批机时。独立对照的 PE64 全部就绪八对象 WaitAll 四对吞吐降低且 p99.9 均升。没有达到预定的双位宽、各线程数下至少四种零等待吞吐提高并复核尾部与 CPU 的条件。保留 `95675140…` 作为试验参考，默认配方不变。[期限功能](../research/173-r-v1-waitall-width-admission-20261209.md#入口时钟候选的双位宽功能实测) · [短轮询](../research/173-r-v1-waitall-width-admission-20261209.md#入口时钟候选的多对象轮询) · [八线程复验](../research/173-r-v1-waitall-width-admission-20261209.md#八线程共同起跑的独立复验)

2026-12-13 互斥锁两端批外计数及协调慢路径已核实。延长轮询会影响全部竞争等待，而 4,096 个带标记的交接中，确认再次调用协调等待且对应区段覆盖至少一半完整交接的只有 4 个。保留旧轮询预算和通知事务顺序。直接返回载荷唤醒的错误码可避免某些失败时修改线程 errno，代价是改变错误返回形式，且未显示稳定收益。原生互斥锁中位耗时仅一对下降，自动事件 CPU 四对都升，未进入 Wine。保留原调用，正式门槛与默认配方不变。[批外 CPU](../research/173-r-v1-waitall-width-admission-20261209.md#互斥锁交接两端的批外计数) · [放锁后区间](../research/173-r-v1-waitall-width-admission-20261209.md#互斥锁放锁后等待返回与再次取得协调锁) · [协调等待](../research/173-r-v1-waitall-width-admission-20261209.md#互斥锁重新取锁中的底层协调等待) · [错误码筛选](../research/173-r-v1-waitall-width-admission-20261209.md#唤醒调用直接返回错误码的原生筛选)

2026-12-13 `95675140…` 参考组合已独立跑满 3,600.016 秒，泵节点始终有界且退出后归零。仅确认该项门槛。额外的 35 秒角色诊断带有采样干扰，分开记录。下次需确认泵线程时，在同轮活体期间取得栈、启动时间和两端计数。时钟提案 `40c2dcd8…` 双架构提取模型和链接核对通过，未改默认引擎。[原参考一小时](../research/173-r-v1-waitall-width-admission-20261209.md#原参考的八线程连续一小时) · [泵线程](../research/173-r-v1-waitall-width-admission-20261209.md#独立确认服务端泵线程) · [等待入口时钟](../research/173-r-v1-waitall-width-admission-20261209.md#等待入口仅在需要时读取系统时间)

2026-12-13 [以已完成的对照定位同步性能差距](../research/173-r-v1-waitall-width-admission-20261209.md#以已完成的对照定位同步性能差距)。PE32 三种交接和 PE64 互斥锁在三轮任意取值内都不达 5 倍，先查两位宽共通的互斥锁耗时。另有一项零超时轮询的独立提案。参考版在多对象等待开始时无条件读取系统时间，只在负的相对超时需要该值。拟只在换算相对期限时读时钟，保留原绝对期限、等待重查和零等待的竞争语义。预期减少非阻塞轮询开销，代价是改变相对路径的分支与读时位置。验证无期限、零、绝对、相对、已到期、重试和原子性，再以反序、两位宽和 CPU 测量决定是否保留。回退到原 `95675140…`。原单对象实测使用相对超时，不能将轮询优化计为交接达标。

2026-12-13 S 组线程、进程句柄与普通事件混合等待，在一次冷启动中依次激活 2、4、8 名等待者。保留两位宽、两模式和反序，节省 32 次启动，代价为组内顺序固定。全量检测索引、重复信号和代次，实测 16 项均完成。线程组各阶段吞吐增加，进程组从退出前读时到等待返回的 p50 均增加。后者同时包含调度和目标退出开销。未改变退出和句柄关闭顺序。未来若针对进程做优化，先分开创建和进入目标之前的路径，独立复验身份、退出码、生命周期、尾部和 CPU，保留原组件回退。[线程及进程句柄](../research/173-r-v1-waitall-width-admission-20261209.md#线程及进程句柄与事件混合等待)

2026-12-13 计时器消费后查询改为不消费信号地读内部对象。正确性对照 `294016cb…` 在 msync 中始终进入协调区，避免读取已消费的旧信号，代价为额外协调。条件版 `4076b643…` 仅在自动类型已记录为触发时再查内部对象。依赖服务端是唯一置位方、手动等待不消费和重设清零。两版状态和跨线程检查通过。msync 八线程查询的四对中位时延改善，但三对 p99.9 升高，server 八线程吞吐四对均降。保留为非默认候选，恢复原服务端。若未来改变上述前提需重新验证。 [读取当前状态](../research/173-r-v1-waitall-width-admission-20261209.md#计时器消费后的非消费式查询) · [条件查询](../research/173-r-v1-waitall-width-admission-20261209.md#仅在自动计时器可能已消费时读取实际值)

2026-12-13 S 组同步计时器重新设定后仍可能取到旧信号。候选 `3e2af537…` 在设置时清理旧状态，保留独立取消的行为。双模式与双位宽对照均消除了该误唤醒。代价是旧信号已消费时仍可能执行重置，48 项对照没有稳定性能收益。PE32 八线程 msync 两序的 p99 与进程 CPU 均升高且吞吐降低，暂不纳入默认配方。下一项提案是只在查询时读实际可等待状态，避免误报已消费的信号。服务端事件和 msync 共享槽需要分别验证，不能用一次消耗信号的零等待来实现查询。须覆盖初始、到期、重复查询、消费、重设、取消与并发等待，保留前一版及原服务端作回退。 [计时器实测](../research/173-r-v1-waitall-width-admission-20261209.md#原参考的计时器和事件混合等待) · [重设状态](../research/173-r-v1-waitall-width-admission-20261209.md#同步计时器重新设定后的旧信号) · [重设回归](../research/173-r-v1-waitall-width-admission-20261209.md#重新设定候选的性能回归)

2026-12-13 确认挂起读完成的两条系统 APC 路径。对新建线程上下文的 msync 内部同步对象，试验将完成状态与创建合并，省一次单独置位。前提是该上下文在寄存器复制期间尚无合法等待者。已有挂起上下文沿用原通知。两位宽、两模式的嵌套挂起及退出检查通过，候选日志少一次置位。双线程四对 p99、p99.9 均增，不纳入配方。回退后仍用原组件。两种模式共 576 次写入后的等待都成功返回。其中 msync 的 288 次能逐一核对写完成事件的槽号及置位。保留写结果提交和等待句柄的回收顺序，继续 S 组定时与句柄测量。 [完成链路](../research/173-r-v1-waitall-width-admission-20261209.md#管道挂起读的系统-apc-与完成事件) · [上下文候选](../research/173-r-v1-waitall-width-admission-20261209.md#新建线程上下文时初始化完成状态) · [无跟踪配对](../research/173-r-v1-waitall-width-admission-20261209.md#上下文初始化的无跟踪性能对照)

2026-12-13 固定参考的重叠管道实测在所有 12 对中出现延迟和吞吐退步。减少等待对象数量后，msync 的每包 CPU 降低，单句柄仍慢于 server。下一项提案是短诊断观察系统 APC 及异步读完成分支，核对线程和同次请求。收益是区分多等待登记与两条路径共有的完成开销。代价是额外记录可能扰动时序，诊断不计性能。若无法与原始请求逐项对齐，保留反例并回到原参考。保留原 APC 优先级、挂起和退出处理，未采用新的引擎改动。 [管道混合等待](../research/173-r-v1-waitall-width-admission-20261209.md#整合参考的重叠管道读写与三对象等待) · [句柄数量对照](../research/173-r-v1-waitall-width-admission-20261209.md#同一管道程序的单句柄与三句柄对照)

2026-12-13 非警觉单自动事件等待在获取协调锁前使用部分原轮询预算，预期减少提示登记和原始等待调用，代价是可能增加取锁延迟。候选 `f43438df…` 正反序目标 p99 分别增加 3.3 和 0.6 µs，未采用。另测原参考 `95675140…` 的 IOCP 双向软件投递，八线程两宽正反序 p99.9 均升。先补管道 I/O 与 N 组混合等待，比较实际 I/O 和软件投递是否都出现多通道同时延迟，再按证据选择单一改动。各方向的每包耗时、吞吐、双宽语义、尾部和 CPU 需分别报告。保留原有 5 倍、±3%、连续一小时及应用门槛，默认配方未改。 [分角色计数](../research/173-r-v1-waitall-width-admission-20261209.md#信号量与辅助自动事件的-wine-路径计数) · [候选实测](../research/173-r-v1-waitall-width-admission-20261209.md#缓存短观察的同瓶实测) · [IOCP](../research/173-r-v1-waitall-width-admission-20261209.md#整合参考的双向-iocp-软件投递)

2026-12-13 真实工作批的 PE32 慢档两端指令较多，试验将单等待轮询的计数更新合并到每四步一次，保留每步的独立读取和提前退出。满额原生测试指令减少约四分之一，但同一预算可能更早耗尽。实际 Wine 同瓶交接 13 对完整对照有 12 对中位数增加。原生槽已复原至 `3c80363b…`，后续仍用 `95675140…` 作参考。三组原生模型支持按对象角色进一步验证登记与等待调用，不能证明 Wine 原因。下一步只对诊断构建作批次计数，若开启后明显扰动原负载，不推断频率。私有宿主用固定链接输入先重现原件再重编 CiderStore，减少构建空间，保留原全量编译回退。继续采用双位宽语义验证、正反序、尾部和 CPU、同镜像双瓶 5 倍及原全套门槛。 [补丁](../research/173-r-v1-waitall-width-admission-20261209.md#单对象等待与受阻事件的轮询分组) · [对照](../research/173-r-v1-waitall-width-admission-20261209.md#轮询分组的真实-wine-结果)

2026-12-13 本机原生时间基解释的当前线程计数在两个架构都与忙闲窗口相容。将双读放入微秒交接的原生模型，八对选中项 p50 和 p99 均变慢。保留产品引擎计时行为。下一步用批外计数验证收发端线程处于同一进程与同一工作批，比较关闭观察时的吞吐和交接尾部。收益是减少逐次调用扰动，代价是只能取得批次级证据。若身份或覆盖不全，保留原来宾计时，拒绝该批的 CPU 归因。[时钟校准](../research/173-r-v1-waitall-width-admission-20261209.md#线程运行时间与微秒采样扰动) · [实测](../research/173-r-v1-waitall-width-admission-20261209.md#在交接内部读取计数的实际影响)

2026-12-13 接收端就绪调用已按通知、调度、帧清理与返回分段。原始唤醒没有与本批 TSC 发送至等待返回区间重叠，仍可能影响更早的交接。试验在原生简化模型中用 Darwin `swtch()` 代替无目标的 `thread_switch`，希望减小入口成本，代价是增加对另一系统符号的依赖且调度选择可能变化。许可交接 p50 四对均未下降、进程 CPU 四对均增加，不进入 Wine，原实现不变。下一步对照同轮线程运行与停调并量化测量扰动。只有能验证重复收益、尾部及 CPU 不退步的候选才继续跨模式和原回归。45 秒八线程只验短测流程，不代替满小时。[对照与边界](../research/173-r-v1-waitall-width-admission-20261209.md#两个-darwin-调度入口的原生筛选) · [短压力](../research/173-r-v1-waitall-width-admission-20261209.md#整合参考的八线程短压力预检)

2026-12-13 就绪路径引用初读用顺序一致的原子读代替带锁比较，仍由原条件递减或屏蔽取消后的最终释放完成。收益假设是减少缓存命中时的带锁操作，竞争可能使初读过期。原生测试和两宽同瓶功能通过，PE64 已就绪信号量两对各少 41 ns。PE32 互斥锁 p50、PE64 自动事件 p99 均两对增加，不采纳，退回 `95675140…`。原参考补齐 N、U/S 的部分正确性，未改变正式性能判定。下一试验只在隔离诊断版区分接收端就绪自动事件调用内的原始唤醒、让出与帧清理，避免把整段重叠视为调度成本。计时本身可能改变路径分布，需对照关闭标记的相同工作量，改变代码前先检查扰动。候选须通过双位宽功能与正反序、同镜像两瓶 5 倍和原全套门槛。 [实测与回退](../research/173-r-v1-waitall-width-admission-20261209.md#就绪帧候选的同瓶-wine-结果) · [正确性范围](../research/173-r-v1-waitall-width-admission-20261209.md#整合参考的-server-同步矩阵)

2026-12-13 InitOnce 的 24 次隔离诊断区分了同一进程的调用位置与两种完成态入口，收益方向依批次及布局而异，保持原件。整合参考交流电两瓶单对象交接的六格中五格不足 5 倍。单等待已登记时，试验在已有协调锁内屏蔽取消并提交信号量释放，保留类型、权限、上限和迟到通知恢复。收益假设是减少再次取引用和加锁，代价是延长短保护区以及碰撞时的多余操作。实机有 PE64 p99 退步，双瓶信号量两宽未过线，回退原参考。接续按同轮分段诊断收发耗时，仍需同模式正反对照、跨模式 5 倍及全部原回归。 [阶段证据](../research/173-r-v1-waitall-width-admission-20261209.md#四线程-initonce-预热前后与连续执行) · [候选及回退](../research/173-r-v1-waitall-width-admission-20261209.md#缓存信号量释放的同模式与跨模式结果)

2026-12-13 整合参考正式 U 8/15 格满足 ±3%，未通过。KernelBase 在 InitOnce 已完成时直接返回的路径上，试验将未完成状态委托给单独函数，以减少 PE64 栈调整。PE32 多保存寄存器，未完成路径多一次尾跳，其他导出地址也有变化。两宽两模式通过专项语义和矩阵，PE64 同模式 12 对计时中 9 对改善、3 对变慢，尚无可重复的净收益。不采用，原 KernelBase、NTDLL、两瓶均已还原。下一步以固定四线程的每批宿主计数区分启动间差异，不修改正式判定。[U 数据](../research/173-r-v1-waitall-width-admission-20261209.md#整合参考的-u-正式成绩) · [候选与回退](../research/173-r-v1-waitall-width-admission-20261209.md#kernelbase-的-initonce-完成态与回退分离)

2026-12-12 第三组复测确认两条分派路径共同存在跨进程差异。保持原 v4，未将测试程序差额扣除。用独立的共享锁、SRW、CV、WaitOnAddress 和 InitOnce 原始 U 负载检验整合参考。原始程序和验证器按封存摘要，私有执行器映射到当前两只同模式测试瓶，增加每轮宿主和 XPC 退出验证。启动成本另列，仍以工作线程测量区间计算。回退原生模块和核对两瓶状态后判定。 [预检和正式方案](../research/173-r-v1-waitall-width-admission-20261209.md#整合参考的-u-双位宽预检及正式顺序)

2026-12-12 同一诊断程序两种路径的八对比较均显示跳过负载分派后工作窗缩短，最后一轮出现明显的表路径高指令组。该差异不计作引擎优化。接续重复同进程的首组选择，增加一组测量以区分分派相关差别与启动后阶段变化。各组仍重新创建线程，额外时长、预热和调度均可能影响结果。沿用原引擎和正式 v4。 [实测与证据边界](../research/173-r-v1-waitall-width-admission-20261209.md#同一进程内绕过测试负载分派)

2026-12-12 拆分低频分支后 PE64 常用路径不再调整栈指针，PE32 仍有栈帧。该候选三对加速，一对 msync 退步 1.08%，指令差的保守下界为每操作增加 1.79 条。不晋级，恢复原配方和原模块。接续在同一程序、同一进程做诊断路径对照，固定取放次数、对调顺序且保留工作窗与内外两段计数。收益是减少跨启动波动对归因的影响，局限是测试分派和代码布局会一同变化。结果不能代替正式程序。 [实机与计数范围](../research/173-r-v1-waitall-width-admission-20261209.md#无竞争进入和退出减少栈操作)

2026-12-12 四线程私有临界区的固定工作量对照中，两个相邻 server 进程每次操作分别约 78.09 和 94.61 条宿主指令。同进程两组相差至多 0.18 条。对进入、退出同时提示分支方向，预期减少跳转，代价是少见分支布局变化。两对 msync 变慢，不采用。下一步拆分非热路径，直接比较有无 PE64 栈调整的整体效果。PE32 保留栈帧，GCC 专用属性、回溯和错误日志归属均是代价。保留原 PE 作回退，按双宽双模式矩阵、竞争转移及正反配对结果筛选，采用仍以完整门槛为准。 [完整计数](../research/173-r-v1-waitall-width-admission-20261209.md#固定操作数的临界区完整计数) · [配对及代价](../research/173-r-v1-waitall-width-admission-20261209.md#临界区进入和退出的顺序布局)

2026-12-12 独立互斥锁入口复用原组合的 msync 对象，将试探引用与回退处理移至单独的 Apple 入口。共用分派反汇编恢复原选择逻辑，优点是事件和信号量无需判断互斥锁，代价是另一处引用与回退逻辑。实测信号量改善，PE32 有限交接变慢，自动事件结果不一致，撤回该层并保留 `95675140…` 试验参考。 [实测与退回依据](../research/173-r-v1-waitall-width-admission-20261209.md#独立的互斥锁释放入口)

2026-12-12 互斥锁最后一层的无提示释放在分槽时钟上复用已有的短保护、引用和协调锁。已登记的等待仍走普通路径。可缩短无提示释放，代价是失败时的两次尝试和共用分派的代码变化。组合 `eeb2f8e4…` 的有限交接快于分槽对照，信号量两对较慢。保留实验补丁，下一步只改变快速释放入口所在位置，核对原有权限和取消保护、双宽交接、非互斥对象和期限边界。撤回此层恢复 `f4ac13f7…`，撤回两层恢复 `95675140…`。实际采用仍须原完整门槛。 [同轮观测与对照](../research/173-r-v1-waitall-width-admission-20261209.md#分槽时钟和无提示快速释放的组合)

2026-12-12 有限互斥锁等待的分槽释放时钟试验占用原协调头内空闲的 48 KiB，保持现有映射长度。它允许按已记录的释放时间判断超时，避免仅凭等待返回时间误拒绝及时释放。代价是部分释放增加读钟及共享写入，覆盖冲突、未登记、同槽无标记写入和时钟跳变仍有局限。两位宽严格边界样本有改善，有限交接四对 p50 全部增加。仅保留候选补丁，回退为 `95675140…`。采用需验证有限及无限等待、并发恢复和完整原门槛。 [设计、反例与三组实机](../research/173-r-v1-waitall-width-admission-20261209.md#按互斥锁槽位记录释放时钟)

2026-12-12 以 `95675140…` 和两瓶正式参考拆查私有临界区。在同一进程重建四个线程后，局部的性能核指令／周期相近。零自旋、无竞争入口采用两处编译器预测提示后，双宽的原子取放与递归路径通过，实机四对同模式短测耗时均下降。代价是竞争分支布局变化及仍然存在的跨启动波动。新 PE 仅在唤醒 ≥5 倍、CS 偏差 ≤3% 及其它原门槛通过后考虑采用。实测 **4.867 倍／+38.18%**，已恢复原 `4bc4aaf0…`／`31f626b2…`。保留诊断补丁，不启用该候选。 [配对、正式六轮及回退](../research/173-r-v1-waitall-width-admission-20261209.md#零自旋临界区入口布局候选)

2026-11-29 专用 Cider 前台全屏时的离屏卡片召回已通过一次实机对照。先固定 Win64 `1794536281`、同一无账号瓶和诊断引擎，再启动 Steam。第一轮实际点击发生在采样停止之后约 1.83 秒，保留未验收。第二轮将操作与启动期限分开计时。点击前再次从窗口菜单核对全屏，最近连续两次宿主采样均为同一登录窗离屏且专用 Cider 在前台。真正点击目标卡片后看见「已请求显示 Steam 窗口。」。同一窗在操作记录区间内第一次在屏，随后两次宿主采样均在屏且其窗口宿主在前台。这个区间只用于判定先后，无法给出精确响应耗时。[首次未验收回执](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/window-state-steam-fullscreen-recall-v1/result.json) · [第二轮实机回执](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/window-state-steam-fullscreen-recall-v2/result.json)

101 次清点共匹配同窗 33 次，26 次离屏，7 次在屏。25 次离屏和 7 次在屏匹配到两侧原生状态。原生首先显示 Steam 窗口宿主激活，随后窗口进入活动 Space，窗口号、宿主代次和标题摘要一致。ScreenCaptureKit 的 1400×880 同窗图像通过非均匀像素检查。101 次启动审计摘要及退出后读回相同，两套私有 App／XPC 收尾通过。独立复核确认卡片元数据和像素终态均通过。此结果覆盖这次独立瓶全屏操作，生产版、应用性能与正式冷启动批次仍按各自条件验收。[同窗状态](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/window-state-steam-fullscreen-recall-v2/window-join.json) · [终态判定](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/window-state-steam-fullscreen-recall-v2/recall-terminal.json)

2026-11-29 在固定 Win64 `1794536281` 的无账号诊断瓶完成实际桌面对照。辅助功能的 Raise 操作结束时，前台 PID 仍为 1072，Steam 登录窗仍离屏。随后通过访达打开已在运行的专用 Cider。在这个操作区间内，第一次确认同一登录窗在屏时访达仍在前台，约 9.79 秒后才首次采到专用 Cider 在前台。85 次清点中，55 次同窗离屏、16 次在屏。全部 71 次都有两侧原生记录，离屏时 `activeSpace=0`，在屏时为 1。可见、未隐藏、未最小化和 Steam 进程未激活状态保持一致。证据把变化限定在桌面切换期间，无法归因于专用 Cider 前置。[原生和宿主同窗记录](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/window-state-steam-recall-v2/window-join.json)

同一窗口之后通过 1400×880 的 ScreenCaptureKit 独立窗采样和非均匀像素检查。图像来自该窗口，物理显示质量另行验收。没有点击 Cider 卡片，终态明确拒绝计入离屏卡片召回和正式冷启动。启动审计、瓶配置及两套私有 App／XPC 收尾均匹配，经独立复核。开跑至最低空闲变化为 1,181,757,440 字节，含同期 VM 写入；保留前次 2.36 GB 记录作为再次冷启动的估峰依据。下一次对照先确认专用 Cider 在前台时，同窗仍离屏，才点击卡片。[实机回执](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/window-state-steam-recall-v2/result.json) · [验收判定](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/window-state-steam-recall-v2/recall-terminal.json)

独立验证了下一轮会使用的专用 Cider 前台全屏场景。实际点全屏后菜单显示「退出全屏幕」，恢复后窗口三控件重现。宿主对两者都读到相同的准确前台 PID。未启动 Wine，退出后私有 XPC 注销，瓶、引擎清单和启动审计摘要匹配。下一轮在启动 Steam 前建立这个场景，随后保持当前桌面，在同一 Cider 实例前台且目标登录窗仍离屏时验证卡片。准备场景的通过不计 Steam 验收。[前台全屏及恢复回执](/Users/cervantes/Cider/out/r-v1-space-provenance-20261114/recall-fullscreen-scope-v1/result.json)

2026-11-29 已接好下一次 Steam 召回对照。专用 Cider 用后台方式启动，在实际宿主环境注册了准确的私有 XPC，启动前和注册时读取的前台 PID 一致。该 App 与 XPC 正常回收，现有瓶配置、引擎清单和启动审计摘要一致，本轮只有 App 生命周期。下一次真实 Steam 会话先确认同窗离屏，再以公共时钟分别记录前置和卡片点击。只将点击后短时间内连续两次的同窗在屏、两 App 和 XPC 终态、以及启动审计一致一起计为召回元数据验证。精确同窗截图会另做非均匀像素检查，已对历史登录图和纯黑图复用判定。新一次预检需要 23,867,912,192 字节，现场约 23.20 GB，未提交实际 Steam 启动或点击。正式冷启动计数维持原有结果。[激活 App 实际回执](/Users/cervantes/Cider/out/r-v1-space-provenance-20261114/recall-activation-lifecycle-v2.json)

2026-11-29 新无账号 Steam 瓶已实际完成官方 Win32 `1769731672` 和 Win64 `1794536281` 更新。先分别校验 19 和 14 个缓存包，Steam 自行读取供应商清单并提交更新。第一次更新后原先预置的 Win64 缓存已不在包目录，按仍保留的原件补入后完成 Win64 更新，安装 PE 的架构与精确摘要均匹配。两轮分别有 68 和 45 次在屏与离屏元数据清点，未识别出登录窗。两轮指定瓶停止、App 和 XPC 回收及私有配置核对均通过。[Win32 更新](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/window-state-steam-first-bootstrap-v1/result.json) · [Win64 更新](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/window-state-steam-win64-bootstrap-v1/result.json) · [原始更新包展开量](/Users/cervantes/Cider/out/r-v1-space-provenance-20261114/window-state-package-expansion-v1.json)

随后的固定 Win64 启动中，17 次宿主清点有 7 次命中同一登录窗，7 次全离屏。6 次按 PID、出生时间、窗口号和同一时钟获得两侧 Winemac 快照。这 6 次均显示窗口可见、未隐藏、未最小化，且窗口不在活动 Space、应用不活跃。第 7 次在所选分析区间内缺后一侧。空闲由 22,853,435,392 字节降至采样最低 20,493,914,112 字节，低于 20 GiB 储备。同一时段 VM 卷出现两份各 1 GiB 的系统交换文件，空间变化同时包含测试和系统写入。控制器停止指定瓶，两个专用 App 和 XPC 均已回收，保留原始记录。已在私有 Cider 定位新瓶卡片，资源中止前没有点击或取得登录窗像素。独立复核通过，活动 Space 是后续对照变量，尚无根因或修复结论。下次先按这轮约 2.36 GB 的卷空闲下降重新核算入场，启动后单独对照前置 Cider 与实点卡片，保留冷启动正式计数 0 通过、1 已测。[登录观测中止回执](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/window-state-steam-login-v1/result.json) · [同窗离线读回](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/window-state-steam-login-v1/abort-native-external-readback-v1.json) · [激活 App 收尾](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/window-state-steam-login-v1/activation-app-cleanup.json)

2026-11-29 四线程 InitOnce 在同一诊断 PE 下完成结束后等待与自旋的四格对照。四轮各执行一次，启动、来宾结果、宿主计数和收尾均已独立复核。msync 相对 server 的 QPC 包络在等待组缩短 14.3%，在自旋组延长 19.6%。宿主 CPU 合计也在两组间反转。后续取证须保留完成策略和同轮核心调度，原 U 组及完整 M1 门槛保持。[方法、原始读回与边界](../research/172-r-v1-native-scheduler-trace-20261127.md#2026-11-29-四线程-initonce-完成策略对照)

2026-11-29 诊断引擎已通过常规入口新建无账号瓶，并运行官方 Win32 安装器的 `/S` 配方。两次 CLI 均退出 0，实际 `wineboot`、安装会话、`msync` 和精确加载器均匹配，生成的 4,379,496 字节 PE 与先前官方安装结果一致。安装后无客户端更新日志、包目录和已知帐号记录，终态旧保护摘要、私有 App 及 XPC 收尾经独立复核通过。分段按 3 GiB 初始化与 128 MiB 安装估峰，加同一 20 GiB 保留量，实测最低分别为 24,558,292,992 和 24,540,176,384 字节可用。接续从已校验的官方缓存走客户端更新。该安装阶段未验证登录窗和召回。[实机安装回执](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/window-state-steam-provision-v1/result.json)

2026-11-29 同窗诊断的独立 Cider 入口已构建并签名。子进程策略探针允许显式选中的新引擎，拒绝同一私有根下未选中的旧引擎。实际 CLI 经该 App 的私有 XPC 执行 `engine list`，返回两个预期的 Wine 11.18 实验引擎。CLI 退出 0，之后确认此 App 退出、XPC 注销，私有根已有瓶配置、引擎清单及启动审计摘要匹配。已校验官方安装器、配方和 33 个更新缓存包，准备通过常规创建流程建立新的无账号瓶。此次请求未启动 Wine 或 Steam。用户反馈找不到上一轮临时窗口，未取得隐藏或同窗召回成功的实点证据。下一项是在新瓶内实测同一窗口，历史冷启动计数保持 0 通过、1 已测。[私有策略读回](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/source/out/window-state-probe/child-policy-probe-result.json) · [实际 XPC 回执](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/window-state-app-smoke-v1/result.json) · [Steam 输入读回](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/source/out/window-state-probe/steam-input-readback-v1.json)

2026-11-29 Steam 同窗诊断已封包并在独立 Space 测试目录安装。归档为 502,267,484 字节，完整读回 5,315 项，按成员复用 5,312 项，仅替换 manifest 和 `winemac.so`。正常 `ciderctl engine install <目录>` 支持从已构建目录进入 EngineStore。两阶段各由实际一份载荷的 2,101,739,520 字节页舍入量核算至 3 GiB 峰值，加 20 GiB 保留量。首次准备漏 8 项 provenance，启动提交数为 0。复验已暂存的 5,306 项后只补齐该目录，最终提交一次并退出 0，安装后逐项核对 5,314 项载荷及 12 项生成宿主文件。旧引擎、原瓶与旧试用会话的保护核对、启动审计不变和 XPC 收尾均通过。独立 EngineStore 读回确认两引擎均不可自动选为默认，按新 ID 显式查找成功。外部 SCK 以已安装新路径实际返回受限空清点和同域时钟。归档安装峰值及正式冷启动门槛保持，尚未用诊断引擎启动 Wine 或 Steam。[归档](/Users/cervantes/Cider/out/r-v1-space-provenance-20261114/window-state-package-v1/result.json) · [首次暂存结果](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/window-state-directory-install-v1/result.json) · [实际目录安装](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/window-state-directory-install-v2/result.json) · [默认与显式选择](/Users/cervantes/Cider/out/r-v1-space-provenance-20261114/window-state-package-v1/default-selection-readback-v1.json)

2026-11-29 加入非默认 Steam 同窗状态诊断候选。使用归档链接命令复链并按原标识签名，基准 `winemac.so` 与隔离安装件 `e19a72e1…063c7` 逐字节相同。只重编 `cocoa_window.o` 后的新 x86-64 模块通过严格签名、动态依赖及导出表核对。显式开启 `WINEMAC_OBSERVE_STEAM_WINDOW_STATE=1` 后，诊断最多观察 120 秒活动时间，按同一进程出生时间和 Cocoa 窗口登记记录可见、活动 Space、隐藏、最小化及激活状态，采样不调用窗口放置或焦点接口。窗口关闭、变标题、变子窗或重新查找失配即结束该窗采样。arm64 与 Rosetta 的状态模型夹具和真实时钟读回通过。外部 SCK 探针在现有权限下完成私有空窗口清点，返回正宽 `CLOCK_UPTIME_RAW` 窗。关联器拒绝零宽、状态变化、不同窗口身份及过远的两侧证据，邻近两次一致也不外推连续状态。该构建阶段仅完成局部验证，当时尚未安装或运行 Steam。实际目录安装见上方记录，同窗实测仍按资源准入执行；回退为关闭诊断开关或退出该隔离候选。[候选补丁](../../engine/patches/candidates/steam-display/steam-window-state-observation.patch) · [链接读回](/Users/cervantes/Cider/out/r-v1-space-provenance-20261114/steam-window-state-source-v3/build-result-v3.json) · [夹具](/Users/cervantes/Cider/out/r-v1-space-provenance-20261114/steam-window-state-source-v3/fixture-readback-v2.json) · [外部时钟读回](/Users/cervantes/Cider/out/r-v1-space-provenance-20261114/steam-window-state-source-v3/external-clock-readback-v1.json)

2026-11-29 在现有 Wine 跟踪的单个写入区间把两条已核实样本扩至 838 项可分类结果。无原生等待记录的长交接（≥50 µs）有 40 项，其中 33 项在 `sched_yield` 内可证实至少一半时间离 CPU。有原生等待记录且能匹配成功唤醒与实际切换的 364 项中，runnable 到 dispatch 的 p99 为 36.667 µs。未分类项和两个窗外丢失标记保留。这为后续采集和调优选择提供局部依据，原 A/B 的采用判定和完整 M1 仍待验证。[同轮分布](/Users/cervantes/Cider/docs/research/172-r-v1-native-scheduler-trace-20261127.md#2026-11-29-已保留-wine-写入区间的分布)

2026-11-29 离线重放先前四轮 Steam 原生排序日志及两个宿主窗口接口，用外部采样的 PID、出生时间、窗口号和标题固定每轮窗口，并按 PID 与窗口号对齐原生标记。历史 Space `59d694…` 的同一窗先有 15 条在屏，再有 44 条离屏。从编号 040 到 041 的观测，两种接口的报告都由在屏变为离屏，最后一条原生排序快照仍是同一条 `active-space=1`。原生排序快照只描述其发出时状态，后续外部观察需要靠同时刻的原生状态快照判断。下一次现有 `WINEMAC_OBSERVE_WINDOW_ORDER` 可定位创建及排序，另对齐同轮后续原生可见与 Space 状态后再归因。这次仅重放已冻结文件，不更新历史和当前候选的正式计数。[旧原生排序与窗口读回](/Users/cervantes/Cider/out/r-v1-space-provenance-20261114/window-order-history-v1.json)

2026-11-29 精简原生录制只保留 Thread Activity 和 Points of Interest。两线程身份、已知等待后的就绪与切入、八 CPU 局部链和同轮可检测丢失通道均复核通过。启用子类 789→522，约 212 ms 裁剪行数仍为约 194 万→191 万。精简录制原始附件约 7.78 GB，未取得降低采集资源预算的证据。当前复查约 24 GiB 空闲，不进入下一次重录或 Wine，接续验证更短的实际保留窗口与资源准入。[原生对照](/Users/cervantes/Cider/docs/research/172-r-v1-native-scheduler-trace-20261127.md#2026-11-29-精简仪表的原生对照)

2026-11-29 同一隔离瓶、Win64 `1794536281`、`msync` 与远程渲染启动参数取得三条诊断正例。先预登记组件 Cider，记录提交时及各次采样的前台 PID。前台臂第 15.83 秒首次采到在屏登录窗，后台臂为 16.27 秒。两臂各三次同窗在屏且通过非均匀像素检查。随后在同样的电池供电和低电量模式设置下，确认组件 App 与私有 XPC 均未登记，由 CLI 临时拉起，第 16.05 秒采到离屏登录窗，第 22.18 秒起三次在屏。实际会话、图像、三份增量日志、无已识别的看门狗消息及各自清理均核对。前台和预登记均有成功的对照，历史冷启动失败尚不能归因于任一条件。顺序、缓存、桌面状态和与早前失败不同的电源来源仍限制比较。这三个诊断均不计入正式序列，保留第 01 轮失败。接续核对启动上下文与同一窗口从离屏到在屏的系统状态，再选择受控改动。[前台臂](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/steam-win64-component-front-v1-foreground/result.json) · [后台臂](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/steam-win64-component-front-v1-background/result.json) · [无预登记对照](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/steam-win64-auto-component-probe-v1/result.json)

已核对实际安装 `winemac.so` 摘要 `e19a72e1eca8a552122f124ad90a75ec805f8bf8fefd9cd7cad19e3fd22063c7`，含现有 `WINEMAC_OBSERVE_WINDOW_ORDER` 观测开关及同一窗口号的可见、所属活动 Space、隐藏和最小化四项日志。资源准入后可用该已存在的观测开关核对失败路径，记录实际窗口状态再判断是否改动放置行为。[现有观测补丁](../../engine/patches/candidates/steam-display/host-window-order-observation.patch)

2026-11-29 召回 App 提前登记后做了两个启动方式的区分试验。正常打开时，同一登录窗的 25 条观察均已在屏。仅在同一 App 的打开参数增加 `-g` 时，出现同一登录窗 25448 的 9 条离屏观察并发布了合法点击挑战。随后只在访达把已运行的隔离 Cider PID 22888 切到前台。准备点击前再次独立采样，同一窗已在屏，未点卡片。随后精确单窗捕获为 1,400×880，像素检查非均匀。没有提交点击回执，正式离屏卡片召回仍未通过。两轮各自的启动审计、瓶配置、保护项和两套私有 App／XPC 收尾均匹配。前台条件成为下一项优先对照变量，访达前置与登录窗上屏的确切触发关系仍待验证。下一轮固定同一客户端、引擎、渲染参数及瓶，以组件 Cider 在启动请求前已确认处于前台为唯一对照条件，核查自动出现的同窗和日志。保留既有冷启动第 01 轮失败。[正常提前登记](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/steam-win64-card-recall-v4/result.json) · [前置后的同窗核对](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/steam-win64-card-recall-v5/operator-foreground-precheck.json) · [像素读回](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/steam-win64-card-recall-v5/foreground-only-login/parent-readback-v1.json) · [后台登记终态](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/steam-win64-card-recall-v5/result.json)

2026-11-29 固定 Win64 `1794536281` 的远程渲染候选进入正式冷启动序列。第 01 轮实际会话为 `WINEMSYNC=1`，候选 x86-64 PE 字节匹配。120 秒内 23 次采样，20 条绑定同一登录窗且均离屏。三份日志均有新行，WebHelper 报告首绘及创建登录弹窗，未发现已识别的看门狗或挂起消息。无在屏像素，本轮失败并停在 0 通过、1 已测。指定瓶、私有 App／XPC 已收尾，原保护项和瓶配置匹配。序列保留失败项，后续改善需重新固定单变量和验收输入。[首轮回执](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/steam-win64-cold-gate-v1-01/result.json) · [会话与窗口核对](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/steam-win64-cold-gate-v1-01/parent-readback-v1.json)

2026-11-29 实点现有 Steam 卡片的定向激活通过。隔离候选同一登录窗 25323 先两次离屏，在点击前已自行上屏。Cider 出现「已请求显示 Steam 窗口」，前台从私有 Cider PID 19658 切到该窗所属 WebHelper PID 19458。启动审计不变，两套私有 App 与 XPC 均收尾。这次覆盖已可见登录窗的实际前置，离屏召回仍待确证。检查时发现本机 Python 的 `monotonic_ns()` 数值按进程起算，实际记录按文件时序复核，响应耗时没有量化。下一版把采样与实点观察时间统一到 `CLOCK_UPTIME_RAW`，并提前登记召回 App，减少打开该 App 对离屏前置的干扰。[实点前台回执](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/steam-win64-card-recall-v3/operator-visible-focus-v1.json) · [运行终态](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/steam-win64-card-recall-v3/result.json)

2026-11-29 在独立无账号 Wine 瓶录到冻结 `yield=keep` 的 4,096 个同步样本。第 25,160 轮的接收者阻塞标记至就绪为 62.750 µs，再到切入为 49.375 µs。同一轮发送者在来宾释放调用区间三次离 CPU，调用后的一次阻塞至被接收者唤醒为 63.042 µs，再到切入为 11.083 µs。8 CPU 的局部链连续，完整附件有 2 条可检测丢失，第 16,192 轮最长无原生等待样本缺调度行。保留第一次清理收据与后续两次空状态，回收仅来自本次失败导出的临时索引。接着限定记录范围以补缺失证据，不据一个样本改 `yield` 或提升性能计数。[实机取证](../research/172-r-v1-native-scheduler-trace-20261127.md#2026-11-29-wine-发收线程同轮取证)

2026-11-29 补齐同轮原生调度录制、标记校准、八个 CPU 的切换接续和可检测丢事件核对。模型与原始附件复算一致，忙线程切出至跨 CPU 切入相隔 152.042 µs，独立复审通过 [171 的原生方法准入](../research/171-r-v1-wake-release-boundaries-20261127.md#下一轮取证边界)。下一项是独立 Wine 同轮发送和接收线程，不将原生正例计入正式 M1 或作为 `yield` 改动的收益。[原始记录及方法边界](../research/172-r-v1-native-scheduler-trace-20261127.md#2026-11-29-同轮模型与原始附件读回)

2026-11-29 实机预检确认旧 Space 性能试用会话仍在。四组 `top` 样本中，后三组 WebHelper 约占单核 85.3–86.7%，其 `wineserver` 占 50.2–51.0%。宿主短栈采样分别出现 CEF 渲染线程和服务端请求处理。此读数只覆盖观测窗口，现有栈未归因到 msync 或具体请求，亦未绑定此前配对。保留试用会话，后续正式性能须记录宿主负载及两侧可比性。[宿主负载实测](/Users/cervantes/Cider/out/r-v1-host-contention-20261129/top-own-pids.txt)

2026-11-29 读回四线程已初始化 InitOnce 的两组实际 CPU 诊断。沿用冻结 F27 及原两只 LatePark 瓶，每个 worker 固定执行 6,400 万次。窗口内记录来宾 QPC 起止，结束后阻塞等待放行。宿主在前后门之间按进程出生时间、加载器、唯一线程名和内核线程 ID 读取 user/system CPU。`server→msync` 的墙钟包络为 713.30→504.18 ms，四线程合计 CPU 为 2,384.51→1,659.00 ms。按预先固定的 `msync→server` 反序运行，两值为 478.04→851.54 ms 和 1,561.53→2,405.51 ms。两组的 `msync` 墙钟和 CPU 均较低，观测差异同时涉及运行时间与墙钟。CPU 区间包含门交接，核心驻留和频率未绑定，旧批次结束后的自旋也与此处不同。保持原 ±3% 结果，后续须配同轮核心和调度证据，再判断归因或优化。四轮来宾及目标空检查通过，原私有 GUI 和 XPC 留驻。[首组读回](/Users/cervantes/Cider/out/r-v1-u-cpu-attribution-20261128/once-four-actual-readback-v1.json) · [反序读回](/Users/cervantes/Cider/out/r-v1-u-cpu-attribution-20261128/once-four-reverse-actual-readback-v1.json)

2026-11-28 对同一已签名私有 `wineserver` 执行 SIGHUP 正向对照。以新来宾夹具保持互斥锁和事件，并按独立瓶进程清单、宿主文件 inode、UID、PID 及出生时间绑定单个服务端。首轮信号调用成功，观察未到回调标记，经指定瓶清理收尾。第二轮在发信号前、发出后和观察结束时确认同一 PID 6030／出生时间，宿主报告注册了 SIGHUP 处理且没有忽略。约四秒观察期间无回调标记，随后按原令牌让来宾释放对象并正常退出。CLI 退出 0，正常关闭标记在同一 PID 上成对出现，未见对象转储，私有 App／XPC 已收尾。该结果区分了发信号成功与实际回调观察，SIGHUP 正向条件仍未达成。下一步核清宿主信号递送或线程掩码才决定继续诊断，不把这两轮用于旧对象转储归因、泄漏判断或 M1 性能计数。[首次回执](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/f27-dump-private-v1/private-lab/sighup-dump-control-v1/result.json) · [受控释放和终态](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/f27-dump-private-v1/private-lab/sighup-dump-control-v2/result.json)

源码核对显示客户端先通过 `server_connect` 连接或创建服务端，随后才设置自己的 `server_block_set`。F27 的 Mach 消息泵另在本线程屏蔽信号。Cider 的 `posix_spawn` 未显式设置子进程信号掩码。本轮采样只取得进程级处置，未取得服务端主线程的实际掩码。后续可用只在私有服务端启动和信号事件路径读取的标记区分继承掩码、原生处理入口和延后回调。

2026-11-28 修正后续配对脚本对 msync 启动端口的解析。冻结的服务端用 `%lx` 输出前缀目录 inode。旧瓶本次端口 `974931` 只有数字，新私有瓶实际端口 `10206ec` 含字母。新读法核对真实 `msync` 会话的前缀 inode 和紧随的就绪行，只移除这两条已识别启动行。两份实际日志及错模式、错 inode、无就绪行的反例通过，历史已执行脚本与原运行记录保留。本项离线解析核对未重跑 Wine。[两个实际日志夹具](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/f27-msync-port-actual-fixtures-20261128-v1.json)

2026-11-28 完成 F27 宿主退出标记的私有构建、独立安装与原长度互斥锁试验。只在正常关闭与 SIGHUP 的既有对象转储调用前后加标记，链接复用 44 项原输入。原样重编时请求对象的非调试区段匹配，信号对象只有 `.eh_frame` 编码不同，解码的 unwind 记录一致。首轮原始字节拒绝保留。私有 App 的首签因历史 entitlements 格式失败，用同一 App 的实际 XML 签名信息复核后成功，未重编。非默认私有安装通过 5,220 项读回与宿主链接验证。在新无账号的 msync 瓶实际执行原冻结 x64 互斥锁夹具，4,096 个来宾样本、CLI 及对象终态通过。完成后 `close_socket_timeout` 的 begin／end 匹配同一宿主 PID 3735，无对象转储，也无 SIGHUP 标记。私有进程与 XPC 收尾通过。此轮证实正常关闭标记的实机链路，旧轮 9 行转储未复现，无法追认旧轮入口或长期泄漏。不同前缀及诊断引擎下的数值不计性能。[构建回执](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/f27-dump-marked-build-v2/result.json) · [安装回执](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/f27-dump-private-v1/private-lab/install-once/result.json) · [实际关闭标记](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/f27-dump-private-v1/private-lab/mutex-dump-origin-once/result.json)

2026-11-28 已在原 LatePark msync 瓶完成一次缩短的互斥锁退出诊断。仍用原冻结 F27 和原夹具逻辑，改为 32 轮预热、256 轮测量，仅为本轮开启 `trace+server`。会话和 `init_first_thread ... debug_level=1` 确认启用。真实 CLI 退出 0，32 条来宾样本及对象终态通过，原始来宾完成在第 32,130 行。宿主第 32,680 行记录 `wineserver: exiting (pid=569)`，本轮无完成后的对象转储。原解析器误报 debug 请求未见，修正后用同一原始文件离线验证，保持原回执。这个短轮证明退出观测路线可用。负载规模和跟踪开销均有变化，旧长轮的 9 行转储仍未归因，不将本轮换算为性能或泄漏结论。[原始运行](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/mutex-exit-diagnostic-v1/result.json) · [修正读回](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/mutex-exit-diagnostic-v1/readback-v2.json)

2026-11-28 将互斥锁 msync 完成标记后的 9 行对象转储与本轮所用的精确 F27 `wineserver` 二进制核对。该二进制的 `_close_socket_timeout` 调用 `_close_objects`，后者进入 `_dump_objects`。`_sighup_callback` 也可进入同一转储函数。两条入口由机器码确认，当前日志无法确定本次入口或对象持续时间。保留完整来宾时序和原解析拒绝。后续用单独的宿主退出取证区分正常关闭时仍持有的对象与其他触发，再判断是否存在随轮次累积的泄漏。[二进制与原始日志核对](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/mutex-wineserver-dump-readback-20261128-v1.json)

2026-11-28 接通电源后运行 Steam 卡片召回复测。首轮得到离屏登录窗，但召回 App 在启动阶段有子进程，尚未发布点击令牌即停止，两套私有 App 与 XPC 已收尾。调整为在限时内等待 App 子进程退出且 XPC 身份匹配。第二轮中登录窗在打开召回 App 前自行上屏。46 次采样中有 42 次绑定同一登录窗并报告在屏。单窗捕获的 1,400×880 像素已核对，包含清晰的空白登录表单。没有发出卡片召回请求，未计入 20 轮。该轮指定瓶、App 和 XPC 收尾通过。召回仍需在确切离屏前提下触发，当前结果用于固定 Win64 启动的在屏正例。[首轮终态](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/steam-win64-card-recall-v1/result.json) · [第二轮终态](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/steam-win64-card-recall-v2/result.json) · [画面读回](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/steam-win64-card-recall-v2/pre-recall-visible-login/parent-content-readback.json)

2026-11-28 恢复交流电后，以冻结的 x64 夹具在原 LatePark `server` 和 `msync` 隔离瓶实测手动重置事件与互斥锁，各模式 4,096 个有效时钟样本。手动事件 p50 为 38.8→10.1 微秒，p99 为 629.7→121.8 微秒。互斥锁来宾记录的 p50 为 33.7→13.2 微秒，p99 为 367.8→134.9 微秒。两项中位数改善为 3.84 倍与 2.55 倍，均低于原 5 倍条件。四次 CLI 均退出 0，来宾记录均有成功完成标记。互斥锁 msync 在完成标记后另有 9 行宿主对象转储，保留原解析拒绝，独立复算的数值只覆盖完整来宾段。Wine 空检查通过，既有私有 GUI／XPC 进程仍驻留。对象转储的退出含义待查，完整 M1 仍未通过。[四轮原始读回](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/pair-real-m1-readback-20261128-v1.json)

2026-11-28 重新读回《魔女的夜宴》正式瓶和试用瓶的现有资料。两份目录各有 90 个登记文件，每份 3,203,561,766 字节，逐文件 SHA-256 均匹配原复用回执，两边 inode 独立。正式瓶 Steam 安装清单仍为 `11913959`、`StateFlags=4`，试用瓶仍缺该清单。已有文件可继续作为试用 Steam 的校验输入。同版本性能条件仍须由试用瓶 Steam 验证，未改游戏与存档，未启动 Steam 或游戏。[文件与安装状态读回](/Users/cervantes/Cider/out/r-v1-game-performance-20261114/content-readback-20261128-v1.json)

2026-11-28 已为后续 Steam 冷启动验收接入启动日志增量读回。运行前记录三个日志的文件身份、长度和摘要，收尾后只统计原前缀后的完整新行。日志不更新、轮换、截断或就地改写时，回执将对应通道标为覆盖不足。用固定 Win64 的默认、远程渲染和 Space 三个真实累计快照复算，后两轮各自新增一次共享页面首绘和登录弹窗创建，均未出现已识别的 `killing unresponsive browser`／WebHelper 记录。另用人为追加消息验证看门狗识别。本次是离线读回，20 次实际冷启动计数仍为零。[日志增量与对照](/Users/cervantes/Cider/out/r-v1-space-provenance-20261114/steam-activation-preflight-v1/startup-log-delta-controls-v1.json)

2026-11-28 已接入 Steam 窗口截图的实际像素检查。旧脚本用 PNG 超过 150,000 字节估算画面。历史正常登录截图为 136,500 字节，旧规则会拒绝；加元数据的 160,145 字节纯黑对照会通过旧规则。新检查解码截图，接受历史正常图，拒绝历史纯黑图和大文件纯黑对照，并在读回时匹配捕获摘要和尺寸。结果只表明捕获的不透明像素是否均匀，登录内容及可交互性仍由实机观察判定。保留旧脚本和原始结果，下一轮召回观察器在成功捕获后接入像素检查。本轮仅作离线验证，电量已降至约 4%。[像素对照](/Users/cervantes/Cider/out/r-v1-space-provenance-20261114/steam-activation-preflight-v1/pixels-controls-v2.json)

2026-11-28 Steam 卡片召回的一次性运行入口已接通。仅在独立瓶内用已测远程渲染参数启动固定 Win64 客户端，两次看到同一离屏登录窗后才打开正式构建的隔离副本。确认副本和私有 XPC 就绪后，再采一次同一离屏窗口才允许点击。卡片反馈与私有 App 的 PID、bundle ID、窗口号、窗口归属 PID、出生时间和操作时钟绑定。反馈后两次确认同一窗在屏，成功判定和终态均复核启动审计原始字节。窗口在屏后才可执行绑定的单窗捕获。结束先清 Steam 和组件 App，再回收激活 App 和相应 XPC。历史原始窗口记录回放，以及陈旧回执、换窗、反馈前采样、App 启动引起的提前显示和新增派生的对照均通过。现场仍有 macOS 低电量警告，真实入口在创建新会话目录前退出。本项实测和固定 20 轮仍待进行。[召回观察器](/Users/cervantes/Cider/out/r-v1-space-provenance-20261114/steam_card_recall.py) · [现场低电量回执](/Users/cervantes/Cider/out/r-v1-space-provenance-20261114/steam-activation-preflight-v1/runtime-admission-power-v2.stderr)

2026-11-28 已准备 Steam 卡片协作激活的隔离复测。复用 [170](../research/170-main-steam-install-action-20261114.md) 已验证的正式构建，签名副本使用独立 App 标识、固定私有 `CIDER_HOME` 启动参数及另一个 XPC 标签。用同一 Release 模块离线读回此瓶的唯一 Steam 卡片、候选引擎和两个同文件加载器路径，并确认正式策略仍拒绝派生这个实验引擎。`AppLifecycle.start` 发现目标已有进程时先返回，再由前台 App 进行已有窗口的协作激活。实测应以原私有 App 启动 Steam、绑定现有离屏窗口，再从签名副本的卡片发出请求并读回同一个窗口。两套私有 XPC 当前均未注册，进程清点为空。Mac 低电量警告仍在，本次未启动 App、Steam 或走激活入口。[卡片与加载器读回](/Users/cervantes/Cider/out/r-v1-space-provenance-20261114/steam-activation-preflight-v1/catalog-v1.json) · [签名副本回执](/Users/cervantes/Cider/out/r-v1-space-provenance-20261114/steam-activation-preflight-v1/signed-recall-app-v1.json)

2026-11-28 固定 Win64 的第三条路线仅在远程渲染基础上追加登录窗 Space 选项。第 15.82 秒观察到 700×440 登录窗，32 条同一身份记录全部离屏。宿主诊断与该窗口的 PID、HWND 和 CG 窗口号匹配，`CanJoinAllSpaces` 已应用，应用后 `isOnActiveSpace` 仍为假。另一次同出生时间 AppKit 采样显示 WebHelper 为 regular、未隐藏、未激活。没有截图输入，未开始正式 20 轮。三条路线均完成指定瓶停止和私有 XPC 注销。下一项应在隔离瓶内验证正式 Cider 已有的、以用户选中 Steam 卡片为入口的协作激活是否可召回同一窗，再判断宿主显示调整。三条 CLI 取证仍有顺序、缓存和桌面状态混杂。结束时 Mac 仅剩约 9% 电量并发出警告，下一次批量实测先核交流电。[第三条路线读回](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/steam-win64-login-space-v1/parent-visibility-readback.json) · [正式协作激活证据](../research/170-main-steam-install-action-20261114.md)

2026-11-28 固定 Win64 `1794536281` 启动的 35 次宿主采样均无登录窗标题或在屏窗口，Steam 来宾日志已记录共享页面首绘和登录弹窗创建。沿用同一瓶与加载器，只增加远程渲染选项后，第 16.10 秒观测到 700×440 登录窗，同一窗口身份的 32 条记录全部离屏。两轮范围内回收和 XPC 注销通过。两轮为顺序取证，瓶缓存与宿主桌面状态未固定。没有登录像素或正式冷启动通过记录。[默认启动](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/steam-after-win64-v1/result.json) · [两轮原始读回](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/steam-win64-remote-v1/parent-comparison.json)

2026-11-28 从已装 Win32 `1769731672` 的隔离瓶单独启动，确认 Steam 转入官方 Win64 更新并请求 `1794536281`。六分钟原下载轮推进至 31,461／240,202 KB，未提交 Win64。该轮停止和私有 XPC 收尾通过。按当轮请求与 Valve 清单核对 14 个包共 245,967,297 字节，全部通过尺寸和 SHA-256 检查后导入同一停止瓶。缓存续跑由 Steam 自己验证和提交，`steam.exe` 变为 x86-64，Win64 清单及已安装记录均可读回。更新器随后再次退出，25 秒没有自行重启。该阶段不计冷启动次数。[原下载终态](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/steam-after-win32-v1/result.json) · [Win64 安装回执](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/steam-cache-bootstrap-win64-v1/result.json)

2026-11-28 用完整核验的 Win32 包恢复一次更新。Steam 官方进程实际验证缓存、展开包并写入 `1769731672` 清单，新 `steam.exe` 摘要与初装引导程序不同。提交后约 21.4 秒首次读到已装 Win32 版本；官方日志报告更新完成后 `Shutdown`，后续六个样本持续 25 秒没有 Steam 进程。Win64 清单和登录界面仍未出现。指定瓶已停止，回收与 XPC 注销通过，保护摘要匹配。下一次从已装 Win32 的同一无账号瓶继续，记录 Win64 更新及登录画面，之后才固定版本进入 20 轮验收。[缓存恢复实测](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/steam-cache-bootstrap-v1/result.json) · [Valve 更新日志](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/steam-cache-bootstrap-v1/bootstrap_log.txt)

2026-11-28 Space 新瓶第一次 Steam 自更新按默认界面参数单次执行。Win32 `1769731672` 下载在约六分钟到达 35,844／241,937 KB，未进入登录界面。指定瓶停止后 Wine 清点为空，安装收尾器另发现一个状态为 `Z` 的直接子进程，PID 与本轮启动回执一致。单独回收该私有 App 后两次清点为空，XPC 注销。保留原超时与首次收尾拒绝。组件 App 复用早于 `4a43ec4` 的命令对象，僵尸进程已在这套实验 App 观察到，正式版需用自身结果判断。随后按实际请求和 Valve 清单核对 19 个 Win32 包，共 247,744,217 字节，其中 4 个历史缓存精确匹配，15 个由 Valve Akamai CDN 取得。全部通过大小和 SHA-256 校验后写入同一已停止无账号瓶的 `package` 目录。本轮无冷启动计数。[首次更新](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/steam-first-bootstrap-v1/result.json) · [收尾恢复](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/steam-first-bootstrap-v1/terminal-recovery.json) · [更新包读回](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/steam-win32-cache-import-v1/result.json)

2026-11-28 Space 独立安装树中新建无账号 Steam 瓶，复用官方配方曾实际执行的安装器字节与 `/S`，通过私有 App／XPC 提交一次安装。等待式 CLI 退出 0，实际会话的瓶 ID、候选加载器及 `WINEMSYNC=1` 匹配，新 `steam.exe` 为 4,379,496 字节。未复制其他 Steam 瓶的状态，现场无登录记录或 userdata，原 Steam 和组件瓶保护检查及私有进程收尾通过。客户端首次更新、登录画面和固定版本的 20 次冷启动分开验收。[安装及会话回执](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/steam-cold-install-v1/result.json)

2026-11-28 Space 同一无账号瓶完成 GPU 与窗口双位宽回归。两种位宽的 GPU 夹具各通过 575 项检查及四个共享纹理像素场景。窗口夹具各通过 1,415 项检查，覆盖 4 个窗口、56 个交换链与 168 次 Present。四次 CLI 退出 0，日志和会话摘要、候选加载器、实际瓶路径、builtin D3D11 加载记录，以及瓶内双位宽 `d3d11.dll` 与安装件摘要均复核。私有 App 和 XPC 已收尾，保护摘要匹配。此处通过的是组件回归，接下来按既定计划补 Steam 和柚子社实机。M1 配对性能仍等交流电，调度跟踪仍等确认 Instruments 附件设置。[图形实测](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/component-graphics-v1/result.json) · [原始读回](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/component-graphics-v1/parent-raw-readback.json)

2026-11-28 Space 已在独立安装树中的新无账号瓶完成首次托管媒体准备和 WMA 双位宽回归。为此增量构建、签名独立 App，仅把已有 Space 支持分支绑定到本次安装路径，核对 11 项精确摘要。归档安装用 App、正式 Cider 和 Steam 保护摘要匹配。实际等待式 CLI 两次退出 0，i386 和 x86-64 各通过 32 项空输出检查、32,768 字节解码、参考差值 7、耗尽与引用计数。76 项媒体文件名、描述、注册表与实际加载器及会话均复核。新私有 App 和 XPC 已收尾，无待回收进程。覆盖本候选的冷媒体准备与 WMA 路径，其他媒体和真实游戏表现仍待验收。[专用 App 构建](/Users/cervantes/Cider/out/r-v1-space-provenance-20261114/component-app-build-v1/result.json) · [媒体实测](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/component-media-v1/result.json)

2026-11-28 Space 归档已写盘并通过完整读回。434,207,944 字节的磁盘文件与既有压缩流 SHA-256 一致，5,315 个 tar 条目、单一 CRC64 XZ 流和 tar 结束块通过检查。通过私有打包 App 和 XPC 正式提交一次独立安装，CLI 退出 0，5,313 个非清单载荷成员、改写后的清单和宿主链接通过核验。引擎允许显式查找，默认选用被拒。私有 App 已退出，XPC 已注销，原 Cider 和 Steam 保护摘要匹配。安装范围内有 0 个瓶，无 Wine 启动记录。后续继续隔离同步取证，并对这份已安装的候选执行图形、媒体和 Steam 实机回归。完整源码重建、应用性能与 M1 仍分别验收。[归档回执](/Users/cervantes/Cider/out/r-v1-space-provenance-20261114/space-write-20261128-v1.json) · [安装终态](/Users/cervantes/Cider/out/waitall-mac-clean-20261114-space-install/result.json)

已按 clean R v1 的原始回执核对后续组件回归所需的 8 个输入。Space 已安装的 24 项对应 PE 组件中有 22 项摘要相同，另两项为 `i386` 和 `x86_64` 的 `d3d11.dll`。此次只校验这些输入和已装组件。下一次图形回归须绑定 Space 实际加载路径，并保留 GPU 与窗口两套夹具的双位宽结果。[回归输入](/Users/cervantes/Cider/out/r-v1-space-provenance-20261114/space-component-fixtures-20261128-v1.json)

2026-11-28 已完成 M1 手动重置事件和互斥锁的独立配对预检。两项复用冻结 x64 夹具和现有 LatePark `server`／`msync` 无账号瓶，各模式将保留 4,096 个 QPC 样本。新控制器用真实信号量 CLI 收据、会话和原始日志做了 34 项正反核对，独立审查后的修正确认了在运行锁内失去交流电时不会占用结果目录。两瓶空闲，夹具和引擎摘要、瓶配置、原生加载器及 PE `ntdll` 均通过核对，约 136 GiB 空闲满足实验储备。Mac 正用电池供电，按既有配对条件在提交前退出，仍待实测。[手动重置事件预检](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/pair-manual-event-preflight-v1.json) · [互斥锁预检](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/pair-mutex-preflight-v1.json)

2026-11-27 已实际录制原生调度控制。首轮在停止／保存超时，保留可离线读取的原始附件与失败。第二轮目标正常退出，录制器和夹具均返回 0；四个实际标记绑定同一 PID 和两条内核线程，时钟投影交集宽 1,792 ns。等待方模型记录 84.264 毫秒阻塞、12.125 微秒就绪未运行，随后在 CPU 6 运行。同轮 CPU 0 窄视图没有数据，唯一通用 Time Mapping 条目不能判定丢事件。原生录制与标记已验收，完整覆盖／丢失证据和 Wine 准入仍关闭。下一项补同轮证据，不改 `yield`。详见 [172](../research/172-r-v1-native-scheduler-trace-20261127.md)。

2026-11-27 对原四轮 `yield` 对照补做发送方时序投影。最慢 2.3088 毫秒样本中，原生唤醒返回标记至发送方 `ReleaseSemaphore` 调用后的 QPC 标记为 2.190501–2.190934 毫秒；到接收方最后一次原生等待返回标记只再隔 12.816–13.249 微秒。另一个 0.3307 毫秒样本，两段分别为 0.518–1.117 和 322.008–322.607 微秒。两种相反分布均从原始日志独立复算。下一轮须同时绑定发送、接收两条宿主线程，先验证能区分阻塞、就绪未运行和实际运行的跟踪；QPC 标记不等同精确 API 返回，区间不能用于调度归因。项目卷复查约 7.47 GiB，未达到原运行门槛；没有启动 Wine 或录制跟踪，也未更改 `yield`。详见 [171](../research/171-r-v1-wake-release-boundaries-20261127.md)。

2026-11-14 已复算四轮 yield 对照的原始记录。每轮仍为 4,096 项。带原生信号量等待记录的分别为 1,641、3,470、3,608、1,608 项，其中至少 50 微秒的分别为 0、7、10、1 项。在这 18 项中，11 项从发送方唤醒返回到接收方最后一次等待返回的墙钟时长至少占总交接的一半。最慢一项总交接为 2.3088 毫秒，原生唤醒返回后 2.203750 毫秒才出现最后一次等待返回，随后 500 纳秒取得许可。按等待记录分组受实验开关影响，以上为描述统计。等待记录无法单独证明内核停车，每个区间也可包含多次等待或重试。[原始记录分组](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/semaphore-cohort-v1/ready-stages/yield-ab/wait-tail/partition-wait-v1.json)

自有共享 ulock 夹具在 arm64 和 Rosetta x86-64 各完成三次基线、三次等待返回标记前暂停、三次返回后延迟。夹具仅暂停其身份已匹配的接收线程。暂停组增加的是唤醒返回至用户态等待返回标记的时长，返回后延迟组增加的是该标记至取得许可的时长。两架构共 18 项通过，独立审查复核了调用顺序和原始记录。Instruments 仅查询了 System Trace 模板记录参数，未开始记录。下一步在独立 Wine 瓶取得确切接收线程的状态和运行时间，再与等待边界比对。长尾的调度归因和完整 M1 仍待验收。[原生对照](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/semaphore-cohort-v1/ready-stages/yield-ab/wait-tail/native-wait-phases-v1.json) · [模板查询](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/semaphore-cohort-v1/ready-stages/yield-ab/wait-tail/system-trace-metadata-v1.json)

2026-11-14 已用同一私有诊断二进制、四个独立无账号前缀完成 ready 事件的保留／跳过／跳过／保留对照。首轮预热在事件绑定前保留原行为，全部测量轮按绑定的接收线程及 ready 槽位执行开关。每轮 4,096 条，保留组观测到 4,096 次 yield，跳过组为 0，四轮调用阶段均确定处于各自来宾 ready 区间。第一轮后第二轮预检曾因空间退出，现场恢复后继续剩余三轮，第一轮未重跑。四组 CLI 退出 0，目标及私有 App 的进程与 XPC 收尾通过。[固定方案](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/semaphore-cohort-v1/ready-stages/yield-ab/matched-plan-v1.json) · [四轮原始结果汇总](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/semaphore-cohort-v1/ready-stages/yield-ab/matched-ab-v1.json)

两对跳过组减保留组的 p99 分别为 −62.1 和 +7.6 微秒，p99.9 分别为 −34.4 和 +19.1 微秒。至少 50 微秒且无原生信号量等待记录的样本分别由 156 和 5 降至 0。含原生等待记录的对应样本由 0 增至 7、由 1 增至 10。第一对跳过后的最大交接达 2.309 毫秒，接收方经过原生等待，发送方唤醒返回至许可获取间隔为 2.204 毫秒。第二对则从 3.295 毫秒降至 0.101 毫秒。当前不采用此变更。后续先将两个路径独立计量，再为有原生信号量等待的异常补比较证据。待重复性和原 M1 门槛验证后再考虑应用到一般事件。[配对差值与原始摘要](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/semaphore-cohort-v1/ready-stages/yield-ab/matched-ab-v1.json)

2026-11-14 Ready-stage 候选已在独立 App／XPC 安装并完成一次 Wine 实测。4,096 轮中 4,095 轮的原生阶段标记确定落在来宾 `SetEvent(ready)` 内，另 1 轮在时钟误差范围内相容，越界为零。4,095 轮走快速路径，1 轮走普通路径。CLI 与私有进程回收通过，wineserver 锁空闲、XPC 已注销。[运行终态](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/semaphore-cohort-v1/ready-stages/private-lab/wine-cohort-once/terminal.json)

136 个至少 50 微秒的交接中，有 130 个的 `sched_yield` 区间与释放前至接收方等待前的区间重叠，且重叠下界达到总交接时长的一半。该批次里协调器进入最高 0.125 微秒、提交最高 6.583 微秒、首次通知最高 6.042 微秒，三者区间有嵌套。最长交接 1,017.6 微秒，原生信号量等待调用区间 1,010.5 微秒，ready 的 yield 区间仅 1.542 微秒。接下来对同一诊断二进制只切换已绑定 ready 事件的 yield 提示，成对比较，并保留单独的信号量长尾。当前证据是调用墙钟区间，未建立调度原因或可采用性能收益。[拆测结果](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/semaphore-cohort-v1/ready-stages/private-lab/wine-cohort-once/analysis.json) · [区间重叠](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/semaphore-cohort-v1/ready-stages/yield-overlap-v1.json)

2026-11-14 已在第二个无账号前缀完成一次接收方 ready 边界诊断，沿用同一已装引擎，只在采样轮的 `SetEvent(ready)` 前后加两次 QPC。4,096 个样本及原生记录齐全。交接至少 50 微秒的 116 项中，111 项有至少一半总时长与 ready 调用区间重叠。调用返回后的间隔在这 116 项中位数为 0.5 微秒，最大 10.1 微秒。最慢一轮交接 952.2 微秒，释放前至等待前的正向区间中，946.7 微秒在 ready 调用内，0.5 微秒在返回后。原生等待未发生。CLI 退出 0，新旧隔离前缀均空闲，私有 GUI 退出、XPC 注销，前一轮审计前缀字节匹配。[结果](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/semaphore-cohort-v1/private-lab/wine-ready-boundary-once/analysis.json) · [终态](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/semaphore-cohort-v1/private-lab/wine-ready-boundary-once/terminal.json)

两次额外 QPC 有观察开销，本轮长尾分布独立保存。冻结源码在 auto-reset event 从 0 置 1 后，快速路径在协调器事务结束后调用 `ready_event_yield`，普通路径相同阶段调用 `sched_yield`。接下来只取证该 ready 事件的协调器进入、提交／唤醒及 yield 前后，再判断是否值得比较取消该提示或其他单变量。调用区间是墙钟耗时，内部阻塞和调度仍无直接证据。原性能门槛继续保留。[快速路径](/Users/cervantes/Cider/out/waitall-late-park/msync.c:1261) · [普通路径](/Users/cervantes/Cider/out/waitall-late-park/msync.c:1098)

2026-11-14 运行前观察到早前的 1 GiB 交换文件已消失。重新实测空闲 21,671,288,832 字节达到原门槛，随后只克隆无账号前缀，使用已安装的 Cohort 引擎真实运行一次。CLI 退出 0，4,096 个来宾样本均有同轮次原生记录。接收方有 2,452 个样本实际进入原生信号量等待，另外 1,644 个样本直接取得许可。交接耗时 p50／p99／最大值为 6.0／81.8／128.0 微秒。双重空进程观察、wineserver 锁和 XPC 注销通过。[运行终态](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/semaphore-cohort-v1/private-lab/wine-cohort-once/terminal.json) · [采样统计](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/semaphore-cohort-v1/private-lab/wine-cohort-once/analysis.json)

本次至少 50 微秒的 106 个样本都没有原生信号量等待，且释放前标记至接收方等待前标记均占交接时长至少一半。运行自身 Rosetta 偏移区间宽 333 ns。投影后前 32 个长尾样本的接收方等待前标记均晚于原生唤醒入口。最慢样本为第 3,856 测量轮，交接 128.0 微秒，发送方释放调用 2.9 微秒，接收方等待调用 2.3 微秒。接收方等待前标记晚于释放前标记 124.6 微秒，原生唤醒返回 `ENOENT`。这组实测把调查重点前移到接收方发布 ready 与进入等待之间，下一轮在原 `SetEvent(ready)` 前后打点，区分调用内部与返回后间隔。调度原因、正式性能收益和完整 M1 仍待验证。[长尾分组](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/semaphore-cohort-v1/wine-tail-partition-v1.json) · [同次校准投影](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/semaphore-cohort-v1/clock-calibration/wine-tail-projection-v1.json)

2026-11-14 已核对 Cohort 安装中的 x64 `kernel32`、`kernelbase`、`ntdll` 和冻结链接对象。来宾 10 MHz QPC 由 `mach_continuous_time` 换算；原生探针用基于 `mach_absolute_time` 的 `CLOCK_UPTIME_RAW`。arm64、Rosetta 各取两批 128 组括号样本，偏移区间宽 126 和 292 ns。加上 QPC 量化，在本次 Rosetta 样本所围区间内，单个 QPC 标记的投影区间上界减下界为 391 ns。两种架构分别换算。实际 Wine 运行时须现场重新采集同一启动前后 Rosetta 样本。校准结果按区间报告，重叠样本的先后记为不确定。两种时钟用于对齐调用边界，内核调度仍须另有实测。[本机校准](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/semaphore-cohort-v1/clock-calibration/native-calibration-v1.json) · [Apple Libc 时钟实现](https://github.com/apple-oss-distributions/Libc/blob/main/gen/clock_gettime.c#L98-L126)

新控制器保留已装 Cohort 字节，启动前和 CLI 退出后各采一次校准，只在原始会话、日志和区间摘要均匹配时离线投影。校准缺失或超界时仍能单独验收原两时钟内的结果。原生样本与合成会话已验证正常投影，并拒绝错启动、错架构、溢出、超出区间及原始记录漂移。首轮预检实测可用 20,595,671,040 字节，当时拒绝启动。[首轮预检](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/semaphore-cohort-v1/clock-calibration/run-preflight-v1.json)

2026-11-14 4,096 样本的 Cohort 诊断引擎已通过私有 App／XPC 独立安装。CLI 退出 0，5,220 项实际读回与暂存一致，宿主硬链接及相对符号链接匹配，私有 App 退出、XPC 注销。第一次在提交前因可用空间跌破安装门槛退出。最终安装收尾时可用 21,660,041,216 字节，随后读数降至 20,583,985,152 字节。无账号前缀准备在创建目录前拒绝，Wine 未启动。已安装候选保留，运行门槛仍为 21,609,054,208 字节。[安装回执](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/semaphore-cohort-v1/private-lab/install-once/result.json) · [安装后空间读数](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/semaphore-cohort-v1/post-install-space-v1.json)

复算既有 Win32 调用边界日志，两模式各 4,096 样本。交接至少 50 微秒时，`msync` 的 123 个样本中 119 个、`server` 的 166 个样本中 156 个，其总时长至少一半落在发送方释放前标记到接收方等待前标记之间。至少 100 微秒时分别为 5／5 和 12／14。其余区间按等待调用重叠和外侧区间分列。这个结果只定位到接收方调用前的时间，尚不能区分运行时工作、阻塞或调度。后续仍以新候选同轮次的原生边界验证，再选择优化点。[原日志分段复核](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/semaphore-cohort-v1/baseline-partition-v1.json)

2026-11-14 已将信号量槽位诊断接到原长尾夹具。保留 1,024 轮预热、32,768 轮测量及每八轮采样，绑定发送与接收 TID，新增四个原始 QPC 调用边界。私有模块按两个线程的轮次写入固定大小缓冲区，接收线程完成且夹具核对最终计数后才输出。解析器复算全部 4,096 个样本的 QPC 差值及其百分位，以同轮次关联共享槽位的唤醒、等待和许可获取。允许许可在未调用原生等待时取得，保留唤醒与等待的原始返回值。QPC 和宿主 uptime 分别统计。12 项解析控制通过。[模块构建](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/semaphore-cohort-v1/build-cohort.json)

arm64 与 Rosetta x86-64 各按关、开、开、关顺序完成四次原生共享 ulock 对照，每次完成 33,792 轮。四份开启日志各有 4,096 个完整样本，均有 2,048 个样本包含等待记录。关闭日志均为空。两种架构的开关运行耗时波动，固定插桩开销尚无法分离。以上仅验证原生夹具和收集协议。独立 App 签名和 5,220 项暂存读回通过。最近运行预检实测空闲 21,336,948,736 字节，低于 21,609,054,208 字节运行门槛，也低于安装门槛。新候选尚未安装或执行 Wine。继续准备只清理可重建的旧构建产物，按实测空间准入，接着测量 Wine 长尾的各调用区间。[原生对照](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/semaphore-cohort-v1/native-cohort-terminal.json) · [运行预检](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/semaphore-cohort-v1/run-preflight-v2.json)

2026-11-14 在私有 F27 诊断引擎中实测 x64 零计数信号量。共享槽位 29 的接收线程在等待调用边界内两次被采到 WAITING，相隔 2.337 毫秒。释放令牌发布后，发送方看到计数 1，唤醒调用返回 0，接收方等待返回 0 并取得许可，最终计数恢复为 0。调用边界记录的唤醒耗时 2.458 微秒，等待返回到获取许可 2.375 微秒。来宾和 CLI 退出 0。原控制器把十六进制端口标识限定为十进制数字而退出 1。保留失败收据，另用准确的前缀 inode 复验相同原始日志和会话、启动审计、宿主采样及空闲终态。原运行未重放。[原始失败收据](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/semaphore-payload-v1/private-lab/wine-payload-dispatch-v2/terminal.json) · [同会话复核](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/semaphore-payload-v1/wine-payload-reanalysis-v1.json)

本轮通过门控夹具验证了实际共享等待路径。等待区间包含人工放行延迟。两个状态样本、唤醒返回值和调用边界不提供内核的唤醒目标、持续阻塞或调度延迟。下一步将同槽位记录接到原 4,096 样本长尾夹具，给每个入选轮次绑定 QPC、等待入口、唤醒及许可获取。分别报告调用前、调用内及等待返回后的区间，先核对插桩开销及队列完整性，再决定单变量优化。原未插桩性能和完整 M1 门槛继续单独验收。

2026-11-14 已完成 F27 私有信号量路径诊断模块的增量编译。探针限定带 nonce 的夹具进程和接收线程，为同一个共享槽位记录等待、唤醒和许可获取，两个工作线程退出后的零超时检查才输出记录。编译重用 24 个链接对象，原 F27 源、已测组件与引擎保持原样。首轮编译误取通用头文件，修正后绑定 F27 构建回执、对应头文件和复用对象。模块保持非默认。[模块构建回执](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/semaphore-payload-v1/build-v3.json)

arm64 和 Rosetta x86-64 的共享 ulock 正例分别在接收方处于 WAITING 时完成唤醒及单许可消费。早唤醒对照先得到 `ENOENT`，随后发布许可，接收方的等待仍返回 0 并消费许可。等待返回 0 无法单独证明阻塞。原生夹具先前失败保留，显式触页及提前返回检测加入后四次均通过，单项因果未分别验证。解析器同样拒绝缺行、错槽位与截断记录，按每个线程分别核对时序。该证据覆盖原生夹具，Wine 实际路径与宿主调度仍待对应运行。[四轮原始输出复核](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/semaphore-payload-v1/native-validation-v5.json) · [Darwin ulock 实现](https://github.com/apple-oss-distributions/xnu/blob/main/bsd/kern/sys_ulock.c#L933-L989)

诊断包已在同一 APFS 卷完成写时复制暂存及私有 GUI／XPC 安装，安装命令退出 0。5,220 个载荷成员全部读回，与暂存一致。相对原 F27 暂存，只有 manifest 与诊断 `ntdll.so` 内容变化。首轮 App 打包使用了无效的签名显示输出，提取签名内的 XML 权限后复用现成链接产物签名，严格校验通过。只读 EngineStore 探针对实际安装确认默认选择拒绝、显式查找和精确子进程预检通过。父方及独立终末核对宿主链接、空闲锁、私有进程退出和 XPC 注销，资料区仍无瓶及 Wine 启动审计。接下来用无账号实验前缀和已编译的 sender TID 夹具做一次 Wine 路径取证。[安装终末](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/semaphore-payload-v1/install-terminal-v1.json) · [选择探针](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/semaphore-payload-v1/default-engine-probe-v1.json)

2026-11-14 已在隔离 LatePark `msync` 瓶实际运行 x64 零计数信号量夹具并通过独立终末复核。接收方和自旋对照各自的宿主内核线程 ID 保持稳定，两次释放前采样分别读到 WAITING 和 RUNNING。接收方两次样本相隔 2.222 毫秒，最后一次采样结束后，释放令牌在 1.384 至 2.964 毫秒内发布。夹具核对释放前计数为零、单个许可被消耗、两个线程均退出，CLI 退出 0。主方另行在实验室锁下取得两次空进程清点及两瓶 wineserver 锁空闲。采样只验证两个离散时点的宿主线程状态。实际等待对象、长尾归因和完整 M1 仍待测。[状态记录](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/semaphore-scheduler-v1/wine-binding-run-once/state-observations.json) · [终末读回](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/semaphore-scheduler-v1/wine-wait-state-parent-terminal-v1.json)

随后同一夹具及采样器在隔离 LatePark `server` 瓶实测一次。两次分别读到同一接收线程 WAITING、同一自旋线程 RUNNING，接收方采样相隔 2.357 毫秒，令牌在末次采样结束后 1.071 至 2.780 毫秒内发布。来宾和 CLI 退出 0，两瓶锁及实验室终态再次核对为空闲。两模式都能取得此状态信号，单次观测不用于比较性能。[server 状态记录](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/semaphore-scheduler-v1/wine-binding-server-once/state-observations.json) · [终末读回](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/semaphore-scheduler-v1/wine-wait-state-server-parent-terminal-v1.json)

已对照 F27 构建记录核对五份源码、复用对象及两份实际安装 native 二进制。按源码，非 alertable 单信号量走 in-process 分支时，空计数在共享值上调用 Darwin ulock 等待；释放提交计数后调用共享 ulock 唤醒。协调器自身也有阻塞锁入口，单凭 WAITING 无法判别具体阻塞位置。普通事件的 64 次短自旋与延迟登记只适用于自动和手动事件。下一次路径诊断拟记录同一共享槽位的等待、唤醒与许可消费，在退出后读回固定大小记录。此方案仍需核对实际系统调用和调度时序，再决定改动。[F27 构建记录](/Users/cervantes/Cider/out/waitall-late-park/build-result.json)

2026-11-14 已将接收线程状态探针接入隔离 LatePark `msync` 夹具。原启动与回收控制器保留。新夹具在两个接收方发布标记后，以相同的宿主内核线程 ID 分别观察自旋和零计数信号量等待。两次观察符合预期才允许发布释放令牌，并核对发布后的时间上限。模拟中令牌发布超过上限会拒绝验收并转入清理，即使来宾已看到令牌。11 项控制通过，现场私有瓶空闲；19,887,099,904 字节低于 21,609,054,208 字节准入，当时在创建运行目录前拒绝启动。[Wine 预检](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/semaphore-scheduler-v1/wine-wait-state-preflight-v2.json)

2026-11-14 原生 arm64 和 Rosetta x86-64 的正负夹具确认了接收线程状态的观测方法。宿主先以同一内核线程 ID 连续两次读到 WAITING，再对该线程和零计数 Mach 信号量定向唤醒；两种架构均成功，接收线程从限时等待返回并完成 join。只发布标记并自旋的对照未观察到 WAITING，定向唤醒返回 KERN_NOT_WAITING。此结果仅为自有原生夹具，不能外推到 Wine 的具体等待对象或连续阻塞时长。下一轮接入隔离 Wine 瓶时，需保留精确线程身份和采样窗口，标记与宿主状态观察分别统计。[原生正负夹具回执](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/semaphore-scheduler-v1/native-wait-state-v1.json)

2026-11-14 按等待前与释放前 QPC 标记的先后重析原分段诊断，各模式仍为 4,096 个样本。等待前标记较晚时，server 有 2,516 个样本，其中 13 个交接至少 100 微秒；其余 1,580 个中有 1 个。msync 对应为 1,608 个中 5 个、2,488 个中 0 个。此分组只反映调用前标记。下一组诊断增加接收端已到达阻塞等待的正向宿主观察，单列其观察开销与结果，再判断是否需要改引擎路径。现有事件等待提示的适用范围保留为自动及手动事件。[标记顺序重析](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/thread-counter-cost-v1/marker-order-v1.json)

2026-11-14 在同一 Mac 分别以 arm64 和 Rosetta x86-64 运行自有线程的采样成本夹具，各 64 批、每批 128 次。x86-64 的批均值中位数，Mach `THREAD_BASIC_INFO` 为 570 ns，libproc `PROC_PIDTHREADID64INFO` 为 299 ns；arm64 分别为 1,145 ns 与 497 ns。计时包含循环、内核调用和可能的调度停顿，不含 Wine 跨边界开销。本次未测计数精度，正式交接测量采用外部阶段采样。[宿主取样成本](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/thread-counter-cost-v1/cost-result-v1.json)

2026-11-14 用已重编并核对摘要的 30 个窗口驱动对象，在两个新私有目录独立链接。两次均匹配此前重编后链接的 654,528 字节产物，完整签名文件的 SHA-256 同为 `7c37c0c0f79d086fe2a2d1610ba292b69d5e88959f6af56b45ddbc28fe2c277d`，严格签名校验通过。链接继续复用两份已冻结共享库，现装驱动和先前只重编两项的参考产物各自保留。整包源码重建、安装与运行仍待验收。[重复链接回执](/Users/cervantes/Cider/out/r-v1-space-provenance-20261114/winemac-rebuilt-reproducibility-v1/result.json)

2026-11-14 查明当前 Wine 源码中 `GetThreadTimes` 经 wineserver 请求。macOS 分支缺少对应宿主线程计数实现，当前线程伪句柄会退回进程累计时间，普通句柄在此分支保持零值。`QueryThreadCycleTime` 返回未实现。后续同步归因继续用已验证的宿主线程 ID 与外部 CPU 采样覆盖工作阶段，逐轮可运行、实际运行与阻塞时间仍需独立调度证据。暂不往每个信号量样本加入这些 Windows API。

2026-11-14 Space 的窗口驱动已从现有源码重编全部 30 个直接对象。30 个 SHA-256 均匹配冻结对象，合计 3,942,144 字节。再使用这些对象和原有的两份共享库重新链接并严格校验签名。相对先前规范化产物，33 个 Mach-O 节的内容或零填充布局记录一致，声明依赖以及导出树、链式修正、函数起点和代码段内数据表四块的摘要一致。完整签名文件和 UUID 仍不同，两份共享库与整包的完整源码重建、安装及 Wine 实测仍待完成。[直接对象重编](/Users/cervantes/Cider/out/r-v1-space-provenance-20261114/winemac-objects-from-source-v1/result.json) · [重新链接](/Users/cervantes/Cider/out/r-v1-space-provenance-20261114/winemac-all-objects-link-v1/result.json)

2026-11-14 信号量长尾的宿主调度观测前置验证，对单个自有原生进程尝试 System Trace 的 3 秒记录，外层 12 秒超时。仅留下 RunIssues 数据库，导出报缺少模板；目标已回收，未启动 Wine。当前没有可用于长尾归因的调度记录，也未据此判断失败原因或修改同步路径。[能力探测](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/semaphore-scheduler-v1/native-capability-v1/result.json)

2026-11-14 在同一对 LatePark 隔离瓶运行带 Win32 调用边界的 x64 信号量诊断夹具。两边各 4,096 个有效样本，CLI 与 guest 均退出 0。额外 QPC 调用会影响时序，本轮另存，与原基线分开。server 最大样本为第 6,088 个测量轮，交接 1,072.6 微秒，释放调用 10.6 微秒、等待调用 11.2 微秒，接收端的等待前标记比发送端的释放前标记晚 1,060.6 微秒。msync 最大样本为第 15,856 轮，交接 138.1 微秒，释放调用 2.8 微秒、等待调用 1.8 微秒，两个调用前标记相差 135.3 微秒，次序相同。之前未插桩的 msync 两个超过 500 微秒的长尾本轮未再出现。这轮最大样本的延迟主要出现在接收端记录等待前标记之前，仍需关联宿主线程的可运行与实际运行记录来确认延迟来源。先做这个关联，再决定是否改释放或等待路径。[server 诊断](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/semaphore-path-v1/actual-pair-v1/server.json) · [msync 诊断](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/semaphore-path-v1/actual-pair-v1/msync.json) · [双空终态](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/semaphore-path-v1/actual-pair-v1-terminal.json)

2026-11-14 用户决定优先全面验收并深度优化 Engine R v1，米哈游系列无限期搁置。下文 HYP 与 HY1–HY5 相关记录供历史查证。当前先在隔离 Wine 瓶取得 Win32 工作线程身份与 CPU 的正向映射，跑同步对象尾延迟对照，再查完整 M1 的归因缺口。优化按单变量比较，以正确性回归、既有门槛及稳定性样本验收。包的重建／安装读回、图形与媒体、Steam 冷启动和《魔女的夜宴》同场景性能继续逐项取证。采用新引擎前仍须完成通用门槛与回退验证。[执行顺序](13-roadmap.md)

2026-11-14 首次在隔离 LatePark `msync` 瓶实测 Win32 线程映射。两次宿主采样的线程身份一致，忙线程和休眠线程的 CPU 增量为 210.309 和 0.084 毫秒，夹具报告两个线程均已回收，CLI 报告退出 0。原控制器未处理日志开头两行 `msync` 启动信息而退出 1。保留原失败回执；对现有日志、审计与样本单独重析，随后在实验室锁下核对两次空清点和两个瓶的空闲 wineserver 锁。此项验证采样对象映射，U 组归因仍待测。[线程数据重析](/Users/cervantes/Cider/out/r-v1-thread-binding-20261114/wine-thread-live-reanalysis-v1.json) · [终态读回](/Users/cervantes/Cider/out/r-v1-thread-binding-20261114/latepark-terminal-readback-v1.json)

2026-11-14 在原 LatePark 同引擎隔离瓶做了首对 x64 信号量交接，顺序为 `server` 后 `msync`。各自 4,096 个样本，进程均退出 0，工作线程退出和最终对象状态通过。`server`／`msync` 的 p50 为 11.1／5.5 微秒，p99 为 88.8／79.2 微秒，p99.9 为 134.6／87.3 微秒，最大值为 343.0／963.8 微秒。`msync` 有两个样本超过 500 微秒。保留这两个序号与原始日志，先用带路径归因的诊断区分调度等待与引擎热路径，再选下一次单变量改动。这一对仍是诊断基线，完整 M1 与采用门槛保持。[server 回执](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/pair-semaphore/server.json) · [msync 回执](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/pair-semaphore/msync.json)

2026-11-14 《魔女的夜宴》场景采样入口已接通。它核验同一进程的出生时间、加载器身份与 Steam 安装清单，在第一次核验后采 CPU／内存，再从该进程选唯一在屏普通窗口，采样后复核进程身份。两次观测分开记录时钟，交付帧和采样点 RGB 变化各有间隔统计。场景和普通／快进模式由操作者声明。10 项控制通过，现场正式瓶未观察到可绑定的游戏进程，试用瓶仍缺 Steam 安装清单，均在采样前退出。游戏开场、实际交互、性能对照与 guest Present 均未验收。[采样入口预检](/Users/cervantes/Cider/out/r-v1-game-performance-20261114/scene-measurement-preflight-v1.json)

2026-11-14 帧采样器的低频和持续变化夹具均实测通过。原静态窗口在两个端点由 418×270 变成 420×272 点，缩放均为 2。后续使用无边框无阴影夹具，并在采样前连续核对五次窗口尺寸与缩放。两组通过结果的实际帧缓冲均为 840×480，完整帧内的内容区域和缩放保持。低频组保留基准和两次颜色变化，最后两次采样间隔 1,001.09 毫秒。持续变化组共 190 条含基准的记录，间隔中位数 33.27 毫秒。旧静态拒绝原样保留，两项夹具调整未分别归因。结果限于已交付图像的 256 个采样位置，《魔女的夜宴》实际帧间隔与 guest Present 仍待实测。[旧尺寸读数](/Users/cervantes/Cider/out/r-v1-game-performance-20261114/window-cadence-native-v4.json) · [通过回执](/Users/cervantes/Cider/out/r-v1-game-performance-20261114/window-cadence-native-v6.json)

2026-11-14 早期 AppKit 夹具记录。第一轮 ScreenCaptureKit 给静态窗口交付了 337 个标记为完整的帧，完整帧数不能直接用于统计画面更新。修订版同时保留交付时钟，并比较连续帧内 256 个采样位置的 RGB 值，输出只含时间及元数据。动态窗在约 6.1 秒内有 462 个完整帧，含基准的像素采样变化序列共 184 条，间隔中位数 33.33 毫秒。静态窗本轮及仅静态的复测都因首尾窗口几何不同被拒绝，这两轮对照未通过。原始失败和动态样本分别留存。游戏画面和 guest Present 延迟均未测。[第一轮](/Users/cervantes/Cider/out/r-v1-game-performance-20261114/window-cadence-native-v1.json) · [动态样本](/Users/cervantes/Cider/out/r-v1-game-performance-20261114/window-cadence-native-v2.json) · [静态复测](/Users/cervantes/Cider/out/r-v1-game-performance-20261114/window-cadence-native-v3.json)

2026-11-14 为《魔女的夜宴》准备的帧采样器已编译，10 项时序夹具与无效范围拒绝通过。它只对身份匹配的单个在屏窗口读取 ScreenCaptureKit 完整帧的 Mach 显示时钟，区分采集区间和首末完整帧，并对区间内已经交付的异常停止回调拒绝出报告。采样起止分别核对窗口身份和几何；输出只有时序和元数据。实际游戏窗口采集、游戏帧对照及 guest Present 延迟仍待实测。[时序夹具回执](/Users/cervantes/Cider/out/r-v1-game-performance-20261114/window-cadence-offline-v2.json) · [Apple 帧时钟文档](https://developer.apple.com/documentation/screencapturekit/scstreamframeinfo/displaytime)

2026-11-14 《魔女的夜宴》进程身份检查已接入 CPU／内存采样。前后核对 C: 映射、Steam 安装清单与 build `11913959`、瓶配置、游戏文件及 loader 身份，并要求 31 条同一进程样本，每相邻采样间隔至少 200 毫秒。10 项聚焦夹具通过。现场主瓶未观察到可绑定的游戏进程，试用瓶缺安装清单，两边均在采集前退出。此处仅就绪的是指定游戏进程的资源采样，帧时间和同场景性能验收仍待实测。[采样准入回执](/Users/cervantes/Cider/out/r-v1-game-performance-20261114/bound-game-sampler-preflight-v1.json)

2026-11-14 《魔女的夜宴》正式瓶和试用瓶的游戏可执行文件摘要、瓶前缀设备与 inode、引擎配置和 native loader 路径、同 inode 别名、摘要及 Mach-O UUID 已只读核对。游戏进程扫描按完整 guest 路径选择，拒绝可见的瓶号与前缀冲突，以及重复瓶号或 PID。10 项选择器夹具与独立复核通过。现场扫描未观察到匹配行，游戏实际启动后仍须将正向匹配与同一 native 出生时间和 loader 绑定，再采集完整实机样本。[身份预检](/Users/cervantes/Cider/out/r-v1-game-performance-20261114/game-identity-preflight-v2.json)

2026-11-14 Space 窗口驱动已在两个独立目录中分开重编 `cocoa_window.m` 和 `window.c`，各对象与冻结对象逐字节一致。复用并核对另外 30 个直接链接输入，统一调试对象相对路径和调试时间戳。两份 657,424 字节签名产物逐字节一致，SHA-256 为 `bb26b48006ef54fae430238dcf56cb88904caae0a55ffb963c124b047e26ea4a`，UUID、30 条 OSO 记录和严格签名校验均匹配。现装驱动的签名摘要为 `e19a72e1…63c7`。整包独立安装与完整源码重建仍待完成。[重编原始回执](/Users/cervantes/Cider/out/r-v1-space-provenance-20261114/reproducible-link-v1/result.json)

2026-11-14 为《魔女的夜宴》准备的进程 CPU 和内存采样器已通过自有 arm64 与 Rosetta x86-64 夹具实测及独立复核。原生 arm64 采样保留原始刻度，并对 `proc_pid_rusage` 的 CPU 计数应用本机 Mach 时间基准。两个忙循环与目标进程 `getrusage` 差均小于 40 微秒，两项内存计数都读到约 16 MiB 增量。后续游戏运行还要用目标 guest 路径、瓶归属及 loader 摘要绑定采样对象，保留完整采样和正常退出回执。游戏场景、帧时间和总引擎资源未实测。游戏再核对仍为正式瓶 build `11913959`，试用瓶尚无 Steam 安装清单，客户端文件摘要不同。[夹具回执](/Users/cervantes/Cider/out/r-v1-game-performance-20261114/usage-fixture-v2.json) · [Apple XNU 进程计数](https://github.com/apple-oss-distributions/xnu/blob/xnu-12377.121.6/osfmk/kern/bsd_kern.c#L1094-L1122)

2026-11-14 Space 独立安装预检通过独立对抗式审查及修正复核。复用 154 已核对的私有 App 构建，实际安装将复制到新目录并使用单独的 `CIDER_HOME` 和 XPC 标签。实测原 App 的 39 项完整，旧、新 XPC 标签均未注册，并用真实历史 CLI 回执验证格式。新只读 EngineStore 探针用单独的合成清单验证默认选择拒绝和显式查找，覆盖非默认字段为真或缺失的失败情形。实际预检观测到 14,823,989,248 字节可用，低于安装峰值加储备的 26,765,575,224 字节，在创建新目录或提交安装前退出。归档仍待写盘，实际安装、5,313 个非清单载荷成员读回及 Wine 验收继续待办。[安装预检](/Users/cervantes/Cider/out/r-v1-space-provenance-20261114/space-install-preflight-v1.json) · [选择探针离线结果](/Users/cervantes/Cider/out/r-v1-space-provenance-20261114/space-default-probe-offline-v1.json)

2026-11-14 Win32 线程实测控制器已接到原有隔离 LatePark `msync` 瓶。它以完整 guest 路径、启动审计和 native PID 出生时间绑定采样对象，验证两个工作线程的宿主计数、实际 join 和等待式 CLI 的退出回执。历史退出及审计回执已复跑，独立审查后补上释放门前的时限和空间检查。失败清理保留停止、CLI 回收和进程清点结果，仍标记为未完全验证。实际预检在提交前因空间不足拒绝。该控制器首轮用于 LatePark，当前 Space 和 U 组正式性能仍须分别实测。[预检结果](/Users/cervantes/Cider/out/r-v1-thread-binding-20261114/wine-controller-preflight-v2.json)

2026-11-14 已从 BASE 归档和 16 项独立差异文件在内存管道中流式组装 Space。生成的 434,207,944 字节压缩流完整读回，共 5,315 个 tar 条目。最终版本逐项核对元数据和载荷摘要，并验证 tar 的全零结束块、尾部填充和单一 CRC64 XZ 流。三轮压缩流摘要一致。写盘准入按 20 GiB 储备加当前估计峰值，空间不足时在创建归档前拒绝。Space 包尚待写盘和通过私有 GUI／XPC 安装，安装读回已准备了载荷、manifest 来源改写和宿主链接的检查。[流式验证](../research/evidence/r-v1-space-archive-stream-20261114.json)

U 组 Wine 线程计量的离线校验器与私有目录握手已通过 21 项测试。校验器核对启动时间、PID、线程名、guest TID 与宿主内核 ID，计算两次外部采样的单调 CPU 增量。审查发现旧 `done` 文件可在发布 `go` 后移入并被误接纳。修正后要求 `done` 出生时间晚于 `go` 实际发布并留出时钟误差余量，同时拒绝目录祖先的符号链接。下一步仍需在同一自有 Wine 进程中验证实机映射及退出。[离线结果](/Users/cervantes/Cider/out/r-v1-thread-binding-20261114/binding-offline-evidence-v3.json)

2026-11-14 从 BASE 归档流式核对 5,309 项，并逐项核对当前 Space 安装树的 5,326 项。安装树有 5,298 项与 BASE 完全一致，16 项需从保留文件补入，12 项属于安装后生成的宿主状态。16 项均找到与当前树不同 inode 的来源，逐项核对文件大小、模式和摘要。该输入清单覆盖未来二进制组装，Space 归档、独立安装及完整源码重建仍待执行。[成员清单](/Users/cervantes/Cider/out/r-v1-space-provenance-20261114/package-delta-v2.json) · [差异来源](/Users/cervantes/Cider/out/r-v1-space-provenance-20261114/space-retained-byte-sources-v1.json)

2026-11-14 U 组线程计量前置实验在 arm64 和 Rosetta x86-64 实际运行。自有子进程分别创建忙线程和休眠线程，父进程用唯一名称和内核线程 ID 在工作前后找到同一线程，并核对 pthread 和 Mach ID。两种架构均能区分两种线程的 CPU 时间，旧线程句柄误用对照均被拒绝。Win32 命名夹具与宿主采样器已编译。采样器在自有原生进程上两次读到相同的线程 ID，并拒绝错误出生时间、路径和名称。Wine 宿主映射、正式采样和 U 组 ±3% 归因仍待实测。[计量证据](/Users/cervantes/Cider/out/r-v1-thread-binding-20261114/binding-evidence-v1.json)

2026-11-14 补录当前 Steam Space 候选最终窗口驱动的来源。安装清单保留的是早期 `winemac.so`，本机发布回执记录了后续替换。已复核当前九个组件摘要，并从早期源码精确重放最终补丁，两个修改文件重编出的对象均与原件一致。按历史命令链接原路径的 32 个输入并签名，得到与已安装驱动逐字节一致的产物。使用隔离路径的两个重编对象链接时，输出的调试对象路径和时间不同，签名产物摘要也不同。整包从源码重建和运行验收继续分别执行。[构建证据](../research/evidence/r-v1-space-final-provenance-20261114.json)

2026-11-14 补齐 M1 单对象尾延迟的测量工具。手动事件、信号量、互斥锁的独立测试已编译 PE32 和 PE64。每个模式以 QPC 留存 4,096 个从发信号前到对端等待返回后的样本，计算 p50、p99、p99.9。首轮拟在原有两只隔离 LatePark 瓶做 x64 信号量的 server／msync 对照。两瓶空闲、同步设置和冻结引擎文件已核对。新运行器按原保留量加 128 MiB 预算，实测低空间时在提交前拒绝。空间满足后仍须验证实际样本和收尾。既有 auto-event 队列及验收门槛保留。[计时工具](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/README.md) · [首轮预检](/Users/cervantes/Cider/out/r-v1-single-object-ping-20261114/pair-preflight-v2.json)

2026-11-14 用户要求加速 R v1 迭代。当前正式瓶仍用 CX 26.3 派生的 R v0，性能试用瓶用 R v1 Space 候选。先沿 [13](13-roadmap.md) 接回 HYP 窗口问题，应用性能对照并行准备。以《魔女的夜宴》中文版做第一组同场景对照。两份现有目录各有 90 个登记文件匹配历史回执，每份共 3,203,561,766 字节。正式瓶 Steam 清单为 build `11913959`，试用瓶尚无该游戏的安装清单。实测前须由试用瓶 Steam 校验文件并确认版本，之后固定分辨率、画面设置和场景，分别记录到标题画面的时间、正常推进和 Control 快进的帧时间及 CPU、内存。当前 Steam 客户端版本也不同，涉及 Steam 的启动与资源开销应在版本一致时比较。单组数据用于定位下一次增量修改，完整 M1 和采用条件继续按原门槛验收。[游戏准备记录](../research/156-r-v1-fresh-steam-galgame-trial-20261106.md)

最新 [154](../research/154-r-v1-private-archive-install-20261106.md)。新归档经打包 GUI／XPC 完成一次私有安装，4807 项冻结文件字节核对通过，manifest 更新为实际归档来源并保留非默认标记。只读 EngineStore 探针实测默认拒绝、显式查找通过。独立安装、非默认选择、完整 M1 分别跟踪。

最新 [153](../research/153-r-v1-isolated-binary-assembly-20261106.md)。同 ID 非默认冻结包从已核对的来源组装到独立暂存，4808 个文件、488 个目录、12 个内部链接完整读回。新树归档与 146 的归档字节一致。后续通过 GUI／XPC 验证新归档的私有安装和非默认门禁。依赖源码重建与完整 M1 另行跟踪。

最新[141](../research/141-r-v1-cef-cold-batch-20261102.md)：固定快照20轮完成，原较强门槛18／20，实际彩色主界面19／20。第6无主窗／无后续应用SetParent；第19已有主窗及迁移，仅一个context且有commit-hung，症状分列。全部原失败保留、清理确认；不改门槛或宣布通过。限定源审无已证P1／P2，继续有界失败现场guest调用者取证，不按猜测回退F27／server／旧DLL；M1及默认仍不升级。

最新[140](../research/140-r-v1-clean-build-runtime-20261102.md)：完整Wine构建／install-lib成功，114映像签名和相对加载候选核对；新整包托管媒体初备、20子进程项、双PE WMA32／32768PCM、GPU575及窗口1415实际通过。原生／shader等外部依赖仍用合格引用，不称全部从零重建。真实HYP初两次启动失败保留；之后server、旧core／PE对照及原new+msync反转、新空瓶均成功，存在状态／时序混杂，不能归因或宣布修好。正按原CEF20项从启动前快照固定批次，不重试挑样；完整M1、交互、性能和游戏门禁不升级。

最新[139](../research/139-dxgi-unsupported-status-20261102.md)：在整树Wine编译期间关闭94遗留的DXMT无返回值warning。0002让原未实现的通知明确返回E_NOTIMPL，避免release不确定返回／debug断言；不发cookie、不操作事件、不宣称硬件支持。双PE编译／重链接／五项导出对照及实际各11项错误与句柄检查通过，清理恢复确认。冻结预览／默认不自动替换；138完整编译继续，原M1与游戏边界不变。

最新[138](../research/138-r-v1-clean-source-20261102.md)：完整源码计划已固定明确分支和逐补丁摘要，43补丁零fuzz／offset重建，原30份合格组件源码及新增构建清单匹配。整树配置首次暴露两份共享头未登记，0032修复后configure成功，隔离的完整Wine编译进行中。构建生产者传递非默认标记并移除直接执行Wine；轻量metadata检查通过。源码／配置不代替编译、运行或M1，继续完整编译、DXMT／依赖输入和整包接续；原游戏／Windows条件不变。

最新[137](../research/137-r-v1-local-preview-20261102.md)：非默认本地组件预览包和配套App已完成归档、真实GUI/XPC安装、新建瓶和门禁验收。`default_eligible=false`要求显式选择；F27只在精确四组件摘要且非默认时登记子进程策略能力。双PE父子四组合的正常子进程／16次真实拒绝在准入前及配套App分别通过，默认误选／错误标记／加载器改动均在派生前拒绝，清理回退确认。不是新整树清洁构建、完整M1或游戏／性能验收。接续整理完整R v1可重建输入／配方，再闭合原M1余项；原HY顺序和Windows条件不变。

最新[136](../research/136-r-v1-real-hyp-caption-20261102.md)：真实 HYP／CEF 主窗、完整自绘顶部、用户设置及最小化恢复、正常退出和官方入口重开已分项通过。0031 将原 CX 的 style-mask／client-visible／caption 语义迁入新基线；25 文件精确重建和普通窗口双位宽回归通过。1.18 固定包观察与更新到 1.19 的重开分列，不升级完整安装／更新／登录／游戏／性能裁定。测试实例已实际清理，私有配置精确恢复，默认与用户两瓶不动。下一继续原非默认可回退实验包／引擎整合。

最新[135](../research/135-r-v1-exported-resize-20261102.md)：真实Win32/backbuffer放大而色块仍旧356x196的缺陷已修，最终双向521/0＋893/0，各128000pixels/2ResizeBuffers/20Release，SCK436x236与真实Cocoa bounds一致；6route/2free和回退保护通过。新coalesced窗口事件实际接通，原local用例双PE各1415/0且各9个bounds确认在geometry回调内；337源码输入/实际图/组件/gate/清理绑定。0030五文件精确重建25代码；异常回滚P2源码闭合但未注入故障，正式性能/物理/默认不升级。下一真实CEF/米哈游测试runtime→可回退包，原HY/Windows条件保持。


最新[134](../research/134-r-v1-owner-transition-20261102.md)：renderer真实拥有初始Root/child、host仅拥有目标Root，严格bootstrap后同device/swapchains local→foreign→local，双向493/0＋735/0或736/0；三图/实际Native owner PID A→B→A、6精确route退役/2本地free后ACK，再各owner自毁窗口/真实join。259源码输入/raw/组件/gate/图像/清理回退绑定；测试白背景窄修及原失败保留，默认/门禁不变。下一原图形阶段更新/ResizeBuffers与实际画面，再CEF/启动器/可回退包；原HY/Windows条件保持。


最新[133](../research/133-r-v1-unified-local-ownership-20261102.md)：实验开关开启时，本地初始也沿既有导出owner/known-ticket/RO许可路径；单文件0029严格重建、源码复审与配套链接通过，双PE原本地生命周期各1415/0，56实际self-root context但仅55本地freed，完整合作回收不计过。代价和回退已记录，性能/截图/local↔foreign/resize/CEF未验收，不默认采用。下一由renderer真正拥有初始Root/child的往返与存活回收门禁，保持原图形阶段及HY/Windows条件。


最新[132](../research/132-r-v1-renderer-reparent-20261102.md)：同一device/2swapchain普通SetParent Root1→Root2→Root1，双向host501/0、renderer635/0，6真实读回/Present、红蓝→蓝红→红红窗口PNG；真实4迁移/6精确route SAFE退役/2本地freed后ACK/kerneljoin。229源码输入/组件/raw/gate/六图/清理回退绑定；反向首次GUI清理未知原failed保留，finally清理及两次旧PID ESRCH另行闭合。canonical USER源审P2已修，Map仅允许暂未就绪的有界重试，旧失败不覆盖；宿主外框宽880/884如实保留。下一同阶段初始local→foreign与更新/resize，再CEF/启动器及可回退包；默认/游戏门禁/HY/Windows条件不变。


最新[131](../research/131-r-v1-renderer-consumer-20261102.md)：普通Win32/D3D11实际foreign HWND前端双向host244/0、renderer301/0，2交换链/4帧真实读回与红蓝/蓝红WindowServer空间对应、真实本地资源释放后ACK/kerneljoin通过。0028普通候选保持原缓存/ABI，6→8Unix表成组构建，零fuzz/offset重建24文件。CIDER实验变量过滤已改Wine命名空间；Metal映射VirtualQuery元数据缺口单列未修，不以它冒充D3D读取失败或成功。独立raw/组件/恢复证据复核已通过，419当前输入与1历史记忆上下文分列，下一实际reparent/更新→CEF/启动器→可回退包；初始local→foreign/输入/性能/游戏与默认仍未验收。


最新[130](../research/130-r-v1-three-images-20261101.md)：真实三进程双方向host144/0＋两个producer各35/0，实际WindowServer两矩形139552红→蓝，逐块69776px／40列白间隔，A先完整退出B仍ACTIVE再退出。判定器4P2已修／复审／11合成控制单列；9闭包252输入/源二进制图像gate/4清理恢复保护另行绑定。历史评审记忆按准确Git快照固定，代码实际字节检查不降。指定两三进程图像集合完成，接实际renderer foreign前端/CEF；不同颜色逐producer对应在采用路径验证，物理/输入/性能不冒称，默认/门禁不变。

最新[129](../research/129-r-v1-window-images-20261101.md)：实际双方向WindowServer红蓝窗口PNG通过，host66/0、producer35/0，704×468相同矩形69776红→蓝像素，4清理/原恢复保护完整。截图工具路径/晚完成P2修复；onScreen过约束按Apple独立Space契约纠正，AppKit初始化缺口修后真实取图，旧failed保留。不是引擎隐藏/锁屏问题；物理显示/输入/性能不冒称通过。继续原三进程图像→foreign前端/CEF，默认/门禁保持。

最新[128](../research/128-r-v1-three-pixel-20261101.md)：实际同Root两个producer并发，双方向host142/0及两个producer各35/0；先A全退出/归还observer，再fresh B仍model1/context持有，之后B完整退出。两槽诊断源审/NDEBUG/9闭包236输入/1430独立检查/7清理恢复保护通过。首轮stdout完整JSON拼行误拒，仅严格重判原raw；反向另验。仍非屏幕/foreign HWND/输入/游戏。原生截图准确ID/PID/title但onScreen=false，未采图/ACK；Mac未锁屏，继续查真实窗口可见性后再原前端，默认/门禁保持。

最新[127](../research/127-r-v1-cross-pixel-20261101.md)：真实双进程相反位宽红蓝各16000像素读回，host62/0、producer35/0，四握手/SAFE/GPU drain/kerneljoin/exit0无强制；Native autoreleasepool修后两份限定复审、14闭包202输入/424独立检查/6清理及原恢复保护通过。首屏幕模式CUA超时failed保留，明确GPU-only无截图ACK；首方向控制器计数误拒仅重判原raw，不重跑。屏幕/foreign HWND/三进程/输入/性能仍待；继续原三进程准备，默认/门禁不变。

最新[115](../research/115-r-v1-reply-independent-consumer-20261101.md)：真实一次安装后，测试消费者不使用回复结果决定释放，双PE各25/0；按已知ticket取消，实际模型0／ROSAFE后才销毁context。适配器只隔离消费者的回复知识，没有真实通信失败，不作为完整未知回复验收。仍在当前阶段，正式采用及后续门禁保持。

最新[114](../research/114-r-v1-reservation-isolation-20261101.md)：同producer两个真实RO预留页正常隔离验收，双PE各29/0。取消A不使B或整个producer完成，producer释放后收齐剩余页；普通组件复用且未重编。仍是当前阶段元数据契约，不宣称实际共享context、故障并发、跨进程或后续采用。

最新[113](../research/113-r-v1-lifecycle-order-20261101.md)：当前per-host阶段的取消先行双PE各25/0，已安装根关闭各22/0，实际RO许可、模型状态及context释放顺序均核对。普通组件未改、未重编，不前移多进程；跨进程私有草稿parked且未构建运行。关键NT失败并发验收继续保留，当前门槛未通过不进入后续采用。

最新[112](../research/112-r-v1-live-host-status-20261031.md)：真实导出CAContext、RO先映射再known-ticket INSTALL/取消，同进程双PE各25/0。安装后真实父图层/登记/选择各1，取消后实际ROSAFE及0/0/0，原context仍持有，再实际释放；producer页与本地NT清理完成。9依赖闭包114输入/2raw/组件/5清理/原恢复/保护4独立绑定，五文件诊断重建精确。不是像素/GPU/跨进程或全部renderer采用。111关键清理失败/取消并发门槛仍被工具审查拦截，继续保留；下一补该缺口，再做多进程资源、事件reparent、两三进程像素，默认/门禁不变。

最新[111](../research/111-r-v1-host-status-metadata-20261031.md)：0027候选实现真实host NT页及USER96-v2预留/已知ticket安装取消端点，逐调用NT owner与协议幂等两项源码缺陷已修。普通元数据双PE各28/0，实际RO身份/保护/SAFE、旧ticket拒绝和producer完成页通过；错误回复身份缺失首轮失败保留，v5修后重验。5份清理及组件/原字节恢复独立绑定。未发送可用ticket的实际INSTALL；下一真实图层安装取消。并发故障夹具子代理被自动安全审查拦截，4部分文件未构建运行、未换代理重试；该项仍待，不提升完整采用/默认或游戏状态。

最新[110](../research/110-r-v1-partial-host-model-20261031.md)：0026补模型独立登记、安装/更新job退役栅栏及重入代次选择，三项具体审查问题修后接纳，普通source-v8/Native/NDEBUG构建完成。真实挂图层异常及首回滚异常，双PE正例各30/0；仅索引缺失即成功的对照各19/1只CHECK19，frozen removed/attached/ledger=1/1/1，内部cleanup=false保留，外层进程清理另证。4raw/组件/10清理/原字节恢复/保护4独立绑定，补丁精确重建。重入/legacy交接/一般Retina仍待实际验收；per-host页与已知ticket安装/取消接续，未切默认或提升游戏结论。

最新[109](../research/109-r-v1-recovery-epoch-20261031.md)：旧zero/newARM指定竞态实际验收，普通代次判断保留；两PE各29/0/CLI0。仅去判断的反例均先过19项，再CHECK20实际needed0、CHECK23无法自主排空，23/2/CLI1；内部cleanup=false如实保留，外层实际进程清理另证。三份限定独立复审无新增P1/P2，10组有效include闭包/126项目输入，4raw及组件/10清理/普通恢复/保护4独立绑定，四文件补丁精确重建。接续per-host/未知INSTALL取消、真实资源、事件reparent及像素；不提升一般并发/渲染/游戏/默认结论。

最新[108](../research/108-r-v1-recovery-fifo-20261031.md)：两真实protected setup owner，明确单消费者调度下锁内实际tail顺序旧/新1/0，两PE各20/0；只将失败retry插head的对照各20/1，仅CHECK14，实际0/1且完整清理。三P2修后复审完成，旧控制器错误单独更正，PE64有效raw复用仅补PE32，4raw/12清理/组件/恢复独立绑定。普通实现不变；继续旧zero/newARM代次，再per-host/取消/资源与呈现，不提升全并发/游戏/默认结论。

最新[107](../research/107-r-v1-startup-failure-recovery-20261030.md)：无PE watch的真实section准备失败和临时thread关闭失败，两PE每模式各25/0/CLI0；Root销毁后owner保留、实际清保护后Native/PE timer owner自主归零。0025修复控制pin阻塞时最后FIFO交接丢失；前后关联的真实retry见证已复审并实际观察。4raw/组件/10清理/普通恢复/保护4独立绑定，旧基线/复审失败保留。FIFO多owner公平和旧zero指定时序仍待，然后继续per-host/未知安装取消/资源、事件reparent及呈现；foreign/默认/HY/U8/15不变。

最新[106](../research/106-r-v1-producer-terminal-cell-20261030.md)：0024已接实际producer NT页/终端发布及writer清理；PS-01/02/FIFO源码修复、Native登记/普通NDEBUG/两PE匹配构建及限定复审完成。最终双向正常父29/0读22/0；唯一请求guard负例只读方CHECK16/SAFE5失败；真实close故障父33/0读22/0/c0000235、纯观察确认恢复。6raw/组件/14清理/普通恢复/保护4独立绑定。无watch失败启动/临时H故障及epoch/FIFO实测仍待，不用正常故障替代；接着补这些路径，再到per-host/未知安装取消和renderer资源。foreign/默认/原HY及U8/15保持。

最新[105](../research/105-r-v1-request-inflight-20261030.md)：0023以真实request_inflight替代busy，最后请求归还后才允许finalize；普通/NDEBUG编译、native链接和精确重建过。夹具RIF-01/02经同锁决定记录及槽位引用转交修复，最终限定源审0新P1/P2；实际两PE修后各20/0，唯一省略guard负例各20/1、只CHECK12，绑定10清理/组件/普通恢复/保护4。不是PE终端ACK或实际Cocoa安装重入；状态发布、取消和producer资源接入继续。完成20旧树及24份prefix EXE副本归档清理，保留fixed-r3工作组，foreign/默认/原HY与U8/15不变。

最新[104](../research/104-r-v1-status-cell-stress-20261030.md)：原160B组件不改，双向各100万publish，全部动态字段与高低word相关检查通过，不一致0。父18/0读10/0/CLI0，独立绑定raw/session/组件/4次清理及普通恢复/保护4。中断首轮无完整CLI回执不接纳，真实恢复后新路径补齐。限定源审0新P1/P2；非性能或coordinator接入。继续请求inflight、取消和producer资源，foreign/默认不启用。

最新[103](../research/103-r-v1-status-cell-20261030.md)：未接入的160B/atomic32完成页与真实NT section owner已编译/限定复审，身份别名P2修后两PE精确旧2/2对新2/0。实际64→32/32→64父各52/0、读各35/0，RO拒写c0000022、真实close失败c0000235重试及HWND销毁后view读回通过；6次raw/session/组件与8清理独立绑定，普通恢复/保护4一致。仍由夹具发布，连续争用/取消序号/inflight及producer资源接入待做，foreign/默认/评级不启用。


最新[102](../research/102-r-v1-cocoa-model-retirement-20261026.md)：0022 Cocoa model退役完成owner已实现、链接和限定复审；真实selfprocess/CAContext两PE各20/0，省略保护负例各20/1精准CHECK12，受控false完成重试各20/0；原窗口各1415/56/168通过。raw/组件/清理恢复独立绑定，完成8整树已按差异归档清理。只证明model层，尚非compositor/GPU、跨进程renderer或游戏。下一终端完成发布/取消序号及producer资源仍提案，foreign/默认不启用。


最新[101](../research/101-r-v1-real-close-inflight-20261026.md)：真实NtClose保护失败/同句柄成功重试双向各28/0；最终在途对照修后保留PENDING，去掉保护条件则在有效句柄仍在途时过早SUCCESS。四客户端28/0且最终关闭，负例依据是不变量而非泄漏。严格时钟/独立源审/raw组件清理绑定完成，已归档清理15整树。下一步先补Cocoa实际退役完成栅栏，再做producer资源/撤销状态、事件reparent及两三进程像素；当前该栅栏是提案，foreign/默认/游戏未启用。


最新[100](../research/100-r-v1-process-lease-faults-20261025.md)：0021一次STOP丢交付和STOP后真实worker终止已做双向修后/精确错误分支对照，分别68/0对68/1及28/0对28/2；失败观察补证实际PE所有者遗留，源审与独立运行绑定完成。已清理4引擎/4stage/11重复备份并保留精确差异。继续失败NtClose/在途完成实际对照，再到真实CAContext资源/事件/reparent及两三进程呈现；foreign路由、默认及游戏评级未启用。


最新[99](../research/99-r-v1-typed-producer-leases-20261025.md)：0021类型化消息/真实进程租约及PE恢复实现已精确重建、成组链接、NDEBUG编译和限定复审；最终双向跨位宽各68项、实际退出/主动释放/高32位代次拒绝通过，原窗口受影响双PE各1415/56交换链/168Present通过并有独立log/组件/清理恢复绑定。0020旧PE32清理缺口另已定向补齐，旧failed保持。下一步失败清理/worker死亡真实对照→CAContext资源及事件/reparent→两三进程呈现；foreign路由仍未启用，故障/屏幕/CEF/游戏不计完成，不切默认。


95窗口生命周期后续双PE各1415项/56交换链/168Present通过，资源释放两顺序/resize尺寸与变色读回已覆盖；夹具两P2修后实际重验，原1247子集不提升。继续foreign-child/CEF，完整屏幕/精确竞态/原生与游戏门槛保留，详见[95文末](../research/95-r-v1-legacy-window-bridge-20261025.md)。

回调真实运行接续[96](../research/96-r-v1-registry-roundtrip-20261025.md)：0018保留真实安全属性/继承和错误，修尾部分隔符叶键；双PE回调各33项、直接A/W及视图各195项通过，故障所有权/精确负例/错误变体拒绝已实际闭合。公开源码与运行输入精确绑定，私有诊断不作为普通采用；下一项仍是窗口释放重建与foreign-child/CEF。完整R v1、原生Windows/游戏和U8/15缺口不提升。

完整legacy接口接续[95](../research/95-r-v1-legacy-window-bridge-20261025.md)：24槽192B表/120B快照及成组驱动已链接；原M-A真实双PE各120 Present零失败。3项限定源审P2修后闭合；registry v2真实往返/故障所有权、窗口生命周期/视觉与CEF跨进程继续。源码/链接/局部运行与完整桥接采用分开，不借初次呈现替代这些门槛，原U8/15不变。

GPU销毁依赖最新见[94](../research/94-r-v1-gpu-teardown-20261025.md)：TLS/allocator双PE最小新旧对照完成；R2集成失败保持，0014修rtworkq payload/callback释放依赖后R3原GPU各575项及offscreen各46通过，原生异常严格拒绝。保留原图形/队列/上传后备，无测试pin或sleep。限定组件运行不提升为完整MF/CRT/R v1/游戏；接续完整legacy/foreign-child/CEF窗口，U8/15原失败不变。

GPU/窗口最新接续见[93](../research/93-r-v1-gpu-shared-and-window-foundation-20261025.md)：固定Highball7421共享/keyed/所有权边界双PE各46项通过；MF真实GPU样本PE64四case575项过，PE32 native异常使整批仍未通过。已定位DXMT设备成员初始化顺序，保留管线的两文件候选正成组重建，不默认采用。0011窗口设备/分配基础经修复复审、编译链接及重建通过，完整legacy ABI/foreign-child/CEF运行仍待。原U8/15、HY顺序和Windows待重启条件保持。

MF主题接续（2026-10-25）见[92](../research/92-r-v1-mf-allocator-20261025.md)：0010已按新base语义迁移，保留原上传/queue生命周期，补有限池完成/输出pending/EOS及processor真实Flush。双PE各300 SourceReader和各63真实CPU帧检查通过；最后异步reservation反例用同故障DIAG双PE各99检查闭合，原负例与失败保留。源码/组件与三文件重建已核，候选不默认采用，GPU/共享纹理和完整MF仍待。此工作属于原媒体迁移，U8/15不变，原HY顺序及Windows待重启条件保持。


媒体主题实际结果与产品准备接入见[91](../research/91-r-v1-media-preparation-20261024.md)：原冷入口20s失败保留；显式准备后WMA双PE各32空输出/32768PCM/耗尽/参考metric7/refs通过。托管媒体包授权首次执行时在瓶子锁外准备，导入仍不执行；缓存逐文件校验、Stop实际回收与发布后备份均已实现。原生正负验证及5项底层检查、真GUI/XPC创建/正常运行/两种准备期Stop通过，全部私有清理与四摘要确认；源码限定复审无具体P1/P2，App/Commands构建过。非视频/完整MF/首次全冷游戏或默认采用证明。接续原MF allocator/视频及CEF主题，U8/15仍未过，Windows仍busy/不操作。

## 当前Mac接续（2026-10-24）

F27/0123精确64547f41…/7b0cb109…已过自己的13阶段/11份身份、原AC固定六轮5.0倍/CS+0.6135%、自己的连续3600秒78检查0失败与资源核对（3567有效快照账平、peak36/fallback0）。它仍为非默认，完整M1与游戏/Windows状态不提升；补充真实Wine live hint双位宽各64轮回收已过；扩展U/N/S正确性已通过。完整U组固定90次比较运行正常，但8/15单元超±3%，归因未通过、不默认采用；继续核对计量来源，旧失败保持，见83–85与路线图顶部。后续继续原HY顺序，Windows仍忙/不能重启且未操作。

独立主题准备继续：原命令行追加/自动渲染器选择已迁移并双PE组件编译、精确重建及限定源审通过，尚未链接/运行/采用；用户名上游路径已存在，旧槽镜像与新整体GSBASE方案仍按跨界核对。见[86](../research/86-r-v1-profile-renderer-source-20261024.md)。这不解除U性能归因和完整M1门禁，也不改变原HY顺序。

随后实际参数双位宽各23检查、未迁移实验基线五项语义负例，以及D3D9新双位宽/旧实验基线各16检查和4096像素读回均通过；普通CLI失败下的自有进程清理也已实测。范围与初版故障见86，不上升为完整图形、ABI或游戏验收。接续原GS intrinsic/Fiber/异常/回调与媒体主题，U归因门槛保留。

GS/FS限定实际回归见[87](../research/87-r-v1-gs-boundary-20261024.md)：两位宽各108检查通过，错误读数双负例拒绝且清理确认，限定独立源审无具体P1/P2。上游整体GSBASE保留；原v0槽镜像补丁不改、不叠进新布局。所有异步信号/宿主QoS仍未覆盖，完整M1/U±3%及游戏状态不提升；接续原媒体主题与性能归因。

WinMM/MMDevice的原媒体迁移见[88](../research/88-r-v1-winmm-metadata-20261024.md)：新base生命周期/就绪/有效角色依赖已修，四次cold双位宽各39检查过，私有候选保留、格式策略与全部通知并发不计完成。共享runner实际SIGINT清理过。U已有90回执离线归因见[89](../research/89-u-cohort-offline-attribution-20261024.md)，8/15仍超门槛，不能把变化自动归因为噪声；下一步先验证线程计量来源，原正式门槛不改。

线程计量前置[90](../research/90-darwin-thread-cpu-source-20261024.md)已有两架构真实观察与进程CPU负例，Rosetta CLOCK_THREAD量级失败原件保留。libproc15与显式sec/usec子检查不提升为整组通过；需kernel64身份、正确Wine宿主边界后才能用于新诊断。旧90队列未使用该clock，其8/15结论保持。下一媒体受影响运行复用已修DMO的实际组件，避免重复构建。

## 最新状态（2026-10-24）

用户已恢复推进。F24/0120自己的13阶段/11份身份通过，但AC六轮4.434782609倍/CS+11.0273327%失败，不采用、不跑自己的小时。真实覆盖诊断中ping的22052次尝试只148次成功；组合门回退11927次、事件未就绪9972次，不能把组合项都归因于owner竞争。始终就绪控制的10000次获取全命中。当前先基于该证据研究有界owner重试，不变更获取/恢复/取消保护，不把插桩比例当未插桩性能证明。完整M1仍未通过；Windows仍busy/零操作，原HY顺序保持。细节见79与路线图顶部。

## 先前状态（2026-10-23）

完整M1仍未通过。F20原生命周期第46轮5000ms就绪超时不含明显宿主时钟间断，仍未定位；补跑未执行阶段和扩大诊断不覆盖原失败。所有模式现拒绝宿主时钟间断；原失败、超限日志与独立队列均保留，详见13顶部/77。F21短功能通过但正式4.50倍/CS+41.1765%均失败。随后真实guard诊断及F22普通事件保守提示候选已完成；F22短功能、两位宽单事件生命周期通过，固定六轮3.607142857倍/CS−9.209572%均失败，不采用/不借小时。取消策略和5倍/CS±3%不改，详见78。Windows仍busy/零操作。

## 先前状态（2026-10-21）

详见13顶部/77。原M1尚未通过：后续源码/编译/短功能通过与性能失败分开记录，所有候选非默认。F17/F18-v3与F17/F19-v4各12次已完成，均未过5倍/CS±3%；不借F7/F8小时。当前F20只复用相同native线程数据，保持0115原O2事务/恢复，实际Wine验证进行中。Windows仍busy，其他原HY阶段状态不提升。

## 2026-10-20 接续

当前源码和Mac运行状态见[路线图顶部](13-roadmap.md)与[77](../research/77-waitall-mac-runtime-20261018.md)。F7/F8各自小时与功能通过；十份完整电池性能队列均未达5倍，全部保留、不默认采用。F15槽缓存控制通过但只有4.5455倍；继续原F8的F16 native frame线程数据复用，11阶段功能通过但正式性能4.3043倍/控制失败；F17只组合0107/0111/0112机械优化，11阶段功能及pair通过；低背景探针未过，新条件性能/小时未开始。Windows仍busy/暂不能重启。下节为历史检查点，完整M1尚未通过。

## 2026-10-18 WaitAll Mac运行验收（进行中）

最新：电池供电可以做正式性能，采用独立预声明同条件队列，不拼接旧AC13/15。F8 v3三对完成，单事件4.5909倍未达5、CS+2.1019%通过控制；机械TLS候选F9三对4.5909倍、CS−5.0895%，新v4只读stop夹具F8三对4.6818倍、CS+10.4962%，后两者控制失败，全部保留。旧AC13/15及v2归档原字节未变，自身续测仍须同条件，不作为阻止电池工作的理由。取舍：增加独立三对机时换取不依赖接电的可比较证据；电源切换/睡眠则该轮拒绝，门槛不变。F7/F8各一小时和F8剩余功能均已过，不重跑；F9只有短功能，不能借小时。只读未就绪候选F10实际11阶段短功能通过，但三对性能仍4.5909倍（控制+1.6209%通过），无主要收益，保持非默认/无自己的小时。现继续更小的0104分支：复用函数内native数据、优化本线程控制计数，原事务不改；独立信号/生命周期审查及11阶段短功能已过，固定三对比较4.5909倍且控制−14.4611%未过。候选不采用，转为单独的原F8分段诊断，先取得热点证据，诊断不计性能验收。通知分支0108 revision2也已完成native guard及11阶段Wine短功能，但固定三对只有2.5897倍（控制−0.1002%通过），实际更慢，不采用。接续从原F8审查提交者直接finish和带版本的phase原子确认，减少重复取门；目前仅设计，未修改/运行/采用。性能验收和完整M1仍未通过。

本轮按用户授权在独立GUI/XPC、私有CIDER_HOME中执行完整Wine11.18。0102的OFD正常路径实测性能不足，0103保留原槽/Mach/ulock/inproc、整体提交及死亡恢复，改为原子准入和内核租约证明，修复真实线程终止时的fd_cache锁、调用pins和等待节点回收；正常状态路径无fcntl。最终变更9文件精确重建、匹配native pair和双PE组件构建及限定复审完成。

PE32/PE32+基础各825检查、生命周期各64轮/5780检查、八线程100000次/worker竞争通过。45秒预检许可平衡，真实泵约150万次回收保持有界。F7第三次连续小时压力已通过：78检查零失败，guest3600019ms、宿主活动3607.786s，无检测到的睡眠，约6.54亿次获取/归还相等；真实节点峰值36/fallback0。两位宽四子进程竞争也通过，原版同用例亦通过，不声称复现旧版失败。前两轮822秒/249.961秒合盖中断分别保留，不拼接为通过。固定v2三轮单事件signal→peer-return p50候选2.2µs/server10.4µs/旧非原子1.3µs，RTT4.4/20.8/2.3µs，均4.727倍未达5；私有CS控制+24.08%未达±3归因要求，全部原始轮次保留，v1的4.79倍失败不覆盖。另导出非默认0104本地准入候选：保留全局事务/死亡证明/提交/通知，SC每线程发布与fork扫描减少共享计数开销；构建、两位宽基础/64轮生命周期及短压通过，在独立bundle id/空瓶运行另一小时，原F7不替换。0104连续小时也已通过；v3保持门槛固定延长控制，因用户5分钟后合盖仅完成13/15轮，剩余两轮同协议续测，不能判完整性能验收。两根实验进程已清零/桥接卸载，私有候选未采用；F7追加PE32八线程竞争已通过。取舍及证据边界见[77](../research/77-waitall-mac-runtime-20261018.md)。

候选非默认，生产EnginePolicy和配方未采用，用户App/瓶子及Windows未改。先闭合当前冻结构建的连续压力/预定义性能结果，不将组件通过上升为完整M1、游戏Verdict或Windows kernel通过；原HY顺序与目标保留。

## 2026-10-18 WaitAll协调源码修复（上一阶段）

按用户“Windows暂不能重启，先修WaitAll”推进原02。非默认0102移除逐对象暂取/回滚，保留16字节共享槽/Mach/ulock/inproc接口，统一等待、释放/查询、事件、server信号/abandon和槽复用；加入可恢复提交、线程代际、退出及fork隔离。协议963→964由当前工具生成，15个变更文件/完整候选链20文件精确重建；server/native及双PE ntdll最终构建0错误0警告，限定源码复审未再发现P1/P2。**源码修复完成，不等于运行、Windows和性能验收完成。**正常状态操作新增2次fcntl及局部准入，状态更新暂时串行，另有128MiB+64KiB稀疏映射，实际RSS/延迟未测。候选保持未选中，不切用户引擎/瓶子或提升游戏裁定。收益、代价、验收及回退见[research76](../research/76-r-v1-waitall-coordination-20261018.md)。原HY顺序/目标保留；Windows busy、准备2309/测试3600/无pending未变，未新增或运行测试、未触发Actions。

接续平台构建也已完成：Wine启动器、wow64/wow64cpu、win32u和winemac.drv共9产物链接。新增范围30条未修改基线winemac源码警告单独保留，未运行或扩成完整引擎通过，详见76补充。

## 2026-10-18 同步源候选（历史，续修见76）

R v1独立候选0100/0101已接macOS msync及same-binary host loader，协议由962生成963（非CX1810），16文件精确重建；server/native ntdll/两PE模块已编译链接，未执行/安装。源修包括真实初始化/映射/分配失败、稳定原子页表、共享ref与alert索引、WaitAll abandoned/owner回滚/期限和登记清理。独立审查仍确认旧WaitAll暂取与并发Release会使semaphore count>max的P2，**未修、阻止默认采用**；不能钳位/丢许可/禁用WaitAll冒充修复。需统一状态协调及线程死亡恢复，原M3为候选机制，不计M1/M3完成。稳定表2/8MiB每原生进程代价、验收及回退见research75/evidence；无Windows/新测试或游戏门禁提升。用户暂不能重启，Windows busy/余准备2309测试3600无pending保持。

> v1 · 2026-09-27 · 依赖 00（ADR-002/004/005/006/007）、研究 02/12/17/18/20。只写现在要做和马上要做的；后续按窗口卡补充。

## 目标

1. **自己构建 Engine R**：不再依赖别人的二进制引擎。构建要可复现：固定输入 + sha256，本机与 CI 使用同一套脚本。
2. **把现在能用的组合（Highball 引擎 + DXMT）变成自己的引擎**：Steam、千恋＊万花都已在上面跑通。
3. **在自己的引擎上解决性能与身份问题**：这类问题只能改引擎才能解决（见“性能工作项”）。

## 当前状态（2026-10-18）

- **Engine R v0 已自建并在用**：本机 Steam 的实际进程使用 `cider-cx26.3-r1-wma1-mm1-x86_64`。已安装 manifest 记录 CX26.3/Wine11.0 + Highball0001–0013 + Cider0001/0002/0007/0008 的本地构建来源。工具链、源码哈希、构建脚本和可重复配方均在本仓库；原路线图E0/E1已有构建、冒烟及游戏证据。
- **引擎层研发已持续进行**：窗口顶部/Dock、同步、媒体、WinMM冷初始化及对象生命周期/主令牌引用分别有源码和证据。mm2音频配方及K1–K3完整修复源码本次全部恢复；K2的Windows原生对照仍待，候选kernel补丁保持非默认，不因源码恢复切换用户瓶子。
- **R v1尚未宣称完成**：按原计划在v0 Steam跑通后进入主题化迁移。当前开始整理实际配方、补丁依赖与复用证据，再固定新Wine输入与主题逐一迁移；不会把旧CX树重命名当作v1。下表的wine-11.18是原计划基线，实际采用前须核对来源/哈希，后续Wine12目标同样是计划门槛。
- **v1首步已执行**：`engine/porting/r-v1-inputs.json`固定wine-11.18 tag及实际commit `7b3fff76fa5178f6ce0141b2c776afa2a822f101`、源码SHA256和现有5份CX配方的21补丁主题/依赖。preflight、D3D9 COPY评分、组件覆盖路径及DMO状态清理共四项已迁移，zero fuzz/offset比对通过；其他主题仍按依赖推进。四项受影响组件和两架构Wine C++/C++ABI归档已编译，但未构建完整新v1或执行它，不替换现有引擎。
- **Engine A 是后续阶段**：00/ADR-003和P3原排期为2027年6–8月，在此前做probe/FEXUnixLib/A-lite，依赖arm64平台支持、entitlement和实际探测结果。当前主线仍为自建R，以柚子社全系及三款官方国服Windows本地兼容为目标。
- **接续顺序**：完整源码恢复及主线构建 → HY1剩余真实交互/入口收尾 → HY2原生契约与依赖组 → HY3许可闭环 → HY4/HY5游戏会话。独立可做的R主题整理和P-3性能研究随原02推进；Windows机时受既有账本限制，恢复源码不追加额度。

### 2026-09-27 初始状态（历史记录）

- 在用：`highball-11.0-0011b-dxmthb-x86_64`，即 Highball 0011b（CX 26.3 源码 + Highball 0001–0011）+ Highball 版 DXMT。这是别人的二进制，被剥离过，依赖靠 APFS 克隆的 Gcenx dylib 补齐（`libraryPaths: [frameworks]`）。
- Steam 在 msync 下工作正常，已改为瓶子级默认（`SyncMode`）。
- 限制：
  - 只有会话里第一个进程带 CiderWineHost 身份，子进程直接 exec 真实 loader；
  - 引擎没有调试符号，Rosetta 下无法 profile。

## 基线与版本线

| 线 | 源码 | 用途 | 时间 |
|---|---|---|---|
| **v0 `cider-cx26`** | `crossover-sources-26.3.0.tar.gz`（Wine 11.0 底座，sha256 固定）+ 挑选的 Highball 补丁 + Cider 补丁 | 第一个自建引擎，替换当前的 Highball 二进制；同时充当 00 里的 CX oracle | 现在 |
| v1 `cider/devel` | wine-11.18 + CX 26.3 补丁按主题拆分（ADR-004） | 1.0 主线，逐 tag rebase，12.0 定为 1.0 基线 | v0 跑通 Steam 后开始 |

v0 先行的理由：它与现在跑通 Steam 的组合在源码上等价，差异可控。先把构建管线、布局、签名、冒烟跑通，v1 的 rebase 只需替换源码输入。

### v0 补丁选择（来自 highball-engine/patches）

| 补丁 | 取舍 | 理由 |
|---|---|---|
| 0001 use-the-real-user-name | 取 | 瓶子用户目录 = macOS 用户名，与现有瓶子一致 |
| 0002 wined3d auto renderer opengl-first | 取 | macOS 上 wined3d-vk 在 32 位程序下崩溃（千恋＊万花实测：MoltenVK 外部内存 buffer 报错） |
| 0003 ntdll WINEDLLPATH prepend | 取 | 让组件覆盖目录优先于引擎 builtin，DXMT/D3DMetal 不再需要克隆引擎变体 |
| 0005 yield after auto event set | 取 | Highball 针对启动器卡顿的修复 |
| 0006 kernelbase per-exe CommandLineAppend | 取 | profile 的 argv 追加动作（ADR-009 `cider-rules` 的一部分）先用它实现 |
| 0007 winemac 跨进程子窗口 swapchain（C1） | 取 | Steam CEF 能渲染的根本原因 |
| 0008/0009 TEB FiberData/QoS 槽位 | 取 | 0011b 带着它们时 Steam 已验证可用；逐个复核后再决定是否上游化 |
| 0010 mfreadwrite video processor | 取 | 视频播放（开场动画）相关 |
| 0011 LastError 放进 gs 槽 | 取 | 0011b 已含 |
| 0012 x87sidecar | 已在实际 v0 配方编译，默认不启用 | 实验入口须显式环境配置；未验收、不能作为米哈游适配依据 |
| 0013 NX compat under Rosetta | 已在实际 v0 配方编译 | 保留单独验收要求；配方状态与最初提案分别记录 |

Cider 自己的补丁（主题化，尾注 `Cider-Topic:`）：

- `r3/preflight`（`cider/0001`，已写）：`NtCreateUserProcess` 拒绝 `CIDER_PREFLIGHT_DENY` 列出的映像，返回 `STATUS_ACCESS_DISABLED_BY_POLICY_DEFAULT`（与 Windows AppLocker/SRP 拦截一致，Win32 错误 1260）。瓶子里的启动器也无法拉起被门控的游戏。

- `macos-ux/host-identity`：所有 Windows 进程都从 CiderWineHost.app 的 loader 启动（修改 loader 的自我 exec 路径与 `WINELOADER` 处理）。目标是 Dock、通知和 TCC 只显示一个身份。
- `cjk/systemlink`：Tahoma / MS Shell Dlg 的 SystemLink 默认回退到 macOS 的 CJK 字体。修掉 Steam 引导程序对话框里中文不显示的问题。
- `perf/*`：见下文。

## 工具链（本机与 CI 相同）

**原则**（研究 12）：
- 宿主工具用 arm64 原生；
- x86_64 依赖用 Xcode clang `-arch x86_64` 交叉编译，不用 x86 Homebrew；
- Wine 本体用 `arch -x86_64 configure/make`，这是上游验证过的做法。这棵源码树的 unix 侧只能构建 x86_64（`d3dmetal_objc.h` 位于 `__x86_64__` 宏之下）。

| 组件 | 来源 | 备注 |
|---|---|---|
| bison ≥3、pkgconf、ccache | 源码构建（arm64） | 装到 `~/Library/Caches/Cider/toolchain/host` |
| mingw-w64 gcc（i686 + x86_64） | binutils + gcc + mingw-w64 源码自建 | llvm-mingw 编出的 kernelbase 会让 Steam 登录卡住（研究 17）；llvm-mingw 只留给 Engine A 的 arm64ec |
| freetype、gnutls（gmp/nettle/libtasn1/libunistring）、SDL2、libpng | 源码，`-arch x86_64` | 装进 `toolchain/x86_64`；进引擎的 dylib 一律改成 `@rpath` |
| MoltenVK | 固定到带 shadow-import 的 1.4.2 之前（ADR-006），官方 release | universal |
| GStreamer | 1.28 官方 framework（universal） | 引擎内置所需插件（ADR-012 之后），暂时沿用系统 framework |
| Wine Mono / Gecko | dl.winehq.org，按 `addons.c` 里的版本号 | 免去首次启动时的下载弹窗 |

**SDK 必须与部署目标匹配**（2026-09-27 实测）：用 Xcode 27 的 macOS 27 SDK 构建时，configure 检测到了 `pipe2`（macOS 27 才有）。它被弱链接，在 macOS 26 上解析为空指针，`wineboot` 一启动就在 pc=0 崩溃。因此依赖和 Wine 一律用 Command Line Tools 里的 MacOSX15.x SDK（`CIDER_SDK` 可覆盖），部署目标 14.0。CI 的 macos-26 runner 同样要显式指定。

2026-10-18：v1配置实测发现两架构PE C++17前端缺失。已准备`engine/pe-cxx-toolchain.sh`，以同一固定GCC15.2归档、新prefix/新对象补C++前端，原C工具链保持；双架构前端已构建、Wine C++17检测通过，已实际构建Wine自带C++/C++ABI；尚未接入默认引擎配方。取舍、来源及核验边界见`engine/porting/README.md`。

构建入口：`engine/build.sh <recipe>`。recipe 是 `engine/recipes/<id>.json`，包含源码 URL + sha256、补丁列表、configure 参数、组件。产物是 `out/engines/<id>/`，外加 `manifest.json`（Ed25519 签名在 CI 做）和 tarball。本机用它做冷构建（8 GB 可行，但慢）和单 DLL 增量构建；等有了 GitHub 仓库，由 CI 接手冷构建。

## 引擎布局

```
Engines/<id>/
  manifest.json            # EngineManifest；libraryPaths 只指向引擎内部
  engine/{bin,lib,share}   # wine、wineserver、lib/wine/{i386,x86_64}-{windows,unix}
  frameworks/              # 引擎自带的 dylib（@rpath），不再从别的引擎克隆
  CiderWineHost.app        # 由 EngineHost 生成；host-identity 补丁让所有进程都走这里
```

DXMT 作为组件（ADR-006），不再克隆整个引擎：0003 补丁生效后，组件目录放在 `WINEDLLPATH` 前部即可。`winemetal.dll` 的占位按 highball 的做法放进引擎 builtin。

## 性能工作项（来自 2026-09-27 的卡顿问题）

实测背景：M3 / 8 GB，Steam 下载 千恋＊万花 时出现按键延迟和加载卡顿。

| # | 问题 | 现状与证据 | 做法 | 验收 |
|---|---|---|---|---|
| P-1 | Steam UI 卡顿 | 旧配置对 Steam 关闭 msync，所有同步都往返 wineserver；开启 msync 后用户确认不卡 | 已改为瓶子级 msync 默认 ✔。补 ADR-005 的门禁：msync 下 Steam UI 冷启动 20 次零看门狗 | 脚本化 20 次冷启动，截图非纯色，webhelper 无挂起 |
| P-2 | 下载时 steam.exe 占 119% CPU | 解压与校验在 Rosetta 下进行；3.9 GB swap | 自建引擎后先有符号再 profile；检查 bcrypt/crypt32 路径（gnutls 版本、哈希实现） | 相同下载速率下 CPU 降低 ≥30%，或给出不可降的证据 |
| P-3 | Kirikiri（千恋＊万花）标题画面主线程约 90% | 2026-09-27 用带符号的 v0 引擎 + `scripts/wine-profile.py`（lldb）定位：① 全屏黑边导致每帧“部分呈现”，走 wined3d 的 GDI 回退（`glGetTexImage` + `StretchBlt`）→ `cider/0002` 优先选 COPY 交换格式，已消除；② 游戏每帧 `GetRenderTargetData` + `LockRect` 读回渲染目标（游戏本身的设计），Apple 的 GL 在 CPU 上还原分块布局并同步等 GPU。PBO 读回可以去掉 CPU 还原，但总 CPU 没有下降，已撤回；③ 0013（NX）让辅助线程从约 13% 降到约 6%。总体从 120–150% 降到 100–115% | 下一步：GetRenderTargetData 的读回改为异步或走共享内存纹理（Apple 的 client storage / `GL_STORAGE_SHARED_APPLE`）；把 Kirikiri 自身合成的开销单独量出来（Rosetta 下的 SSE 路径） | 标题画面主线程 ≤40%，画面无回归（截图 SSIM） |
| P-4 | 8 GB 内存压力 | Steam CEF ≈1.5 GB，游戏 ≈1 GB | Cider 启动游戏时 Steam 带 `-silent` ✔；在 UI 提示 Steam 设置（库为首页、低性能模式、关特惠弹窗）；研究 CEF 在隐藏窗口时的节流（winemac 遮挡通知 → `WM_SHOWWINDOW`/occlusion） | Steam 窗口隐藏时 webhelper CPU ≈0，内存不再增长 |
| P-5 | 代理 TUN 的额外开销 | mihomo gVisor 栈在下载时占 34% | 不属于引擎问题：在环境检查里提示 TUN 协议栈可选 mixed/system；Steam CDN 直连规则写进 Cider 的“网络建议”文档 | — |
| P-6 | Rosetta 首次运行卡顿 | AOT 翻译缓存（`/var/db/oah`）在首次运行时生成 | 安装程序或首次运行时预热常用 PE/unix 模块（只读访问触发翻译），与引擎安装一起做 | 第二次启动与第一次的差距 ≤20% |

性能工作使用**带符号的自建引擎**，该构建前提已在v0具备；P-2/P-3余项是进一步分析和修复，不能继续记为“等待自建引擎”。发布版本剥离符号，另存一份 dSYM 与 PE `.debug` 包供诊断下载。

## 验收（v0）

1. 用 `engine/build.sh cider-cx26` 从零构建成功，产物里没有 `/usr/local`、`/opt/homebrew` 引用（`otool -L` 与 `DYLD_PRINT_LIBRARIES` 检查）。
2. 冒烟：`wineboot --init`、`cmd /c ver`、`syswow64\cmd /c ver`。
3. Steam 瓶子切换到 v0：登录记忆仍在；商店页渲染；千恋＊万花能启动并显示标题画面。
4. 所有 Windows 进程都在 CiderWineHost 身份下（`ps` + `lsappinfo` 检查）。
5. 旧的 Highball 引擎保留为回退，`switchEngine` 前自动快照。
