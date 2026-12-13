# 独立候选补丁

本目录不由任何当前引擎配方引用。候选代码、模块构建、运行对照和最终采用分开记录；有导出或构建产物不代表API已支持，不用于游戏放行。

| 顺序 | 补丁 | 范围与依赖 | 记录 |
|---|---|---|---|
| 1 | 0009-token-kernel-object-mapping.patch | server token的kernel对象映射、登记/首次引用失败处理；已有CX26.3审计树 | [56](../../../docs/research/56-token-object-candidate-20261013.md) |
| 2 | 0012-reference-callers.patch | 构造、排队及异常清理的真实错误/所有权，依赖0009 | [62](../../../docs/research/62-quarantine-kernel-repairs-20261015.md) |
| 3 | 0013-object-reference-lifetime.patch | 同权限稳定句柄、map/ref/FREE同步及对齐，依赖0012 | [62](../../../docs/research/62-quarantine-kernel-repairs-20261015.md) |
| 4 | 0015-close-borrowed-object-cleanup.patch | CLOSE分配IRP失败不误释放借用文件，依赖0013 | 后续真实Wine验证记录 |
| 5 | 0016-ioctl-allocation-buffer-ownership.patch | IOCTL分配失败保留context拥有缓冲并回收独立/替换旧缓冲 | 后续真实Wine验证记录 |
| 6 | 0017-primary-token-release.patch | 委托已有对象管理器释放引用 | [70](../../../docs/research/70-k2-contract-and-refusal-evidence-20261017.md) |
| 7 | 0018-process-primary-reference-ownership.patch | 已保留process对象的真实primary token强引用助手 | [71](../../../docs/research/71-k2-owned-reference-runtime-20261018.md) |
| 8 | 0019-owned-primary-token-reference.patch | 归属本地址空间manager的真实对象引用/异常回滚；server/ntdll协议1810须配套 | [71](../../../docs/research/71-k2-owned-reference-runtime-20261018.md) |
| 9 | 0020-primary-token-ddk-declarations.patch | 公共DDK声明与实现/stdcall导出一致 | [71](../../../docs/research/71-k2-owned-reference-runtime-20261018.md) |

0010已撤出并仅保留在rejected作历史追溯，不能按旧57记录加入队列。当前顺序以[修复队列](QUARANTINE-REPAIR.md)为准。

32/64模块构建采用既有macOS15.4配置。通用事件/引用/回调已在私有Wine进程进行定向验证；既有通用对象结果不覆盖token；K2新增定向Wine结果另记research71，仍不覆盖Windows原生kernel，也没有部署常用引擎。原生生命周期、失败/并发、访问范围及整个权限依赖组通过后，才评审加入配方；不能仅复制补丁列表便认为阶段已完成。

Steam 的独立候选见 [169](../../../docs/research/169-steam-remote-startup-timeout-20261113.md)。在已应用 0032 的 Wine 11.18 整树上顺序应用 `steam-display/0033-window-incarnation.patch`、`steam-display/0034-root-dispatcher.patch`，按协议 966 配套构建。DXMT 的 `steam-display/dxmt-view-failure.patch` 分别应用到两份相同的 swapchain 源码后按各架构重链。私有整合已观察到真实渲染安装，登录显示稳定性仍待验收。当前配方未引用这三份候选。

同组私有诊断先应用 `steam-display/host-window-order-observation.patch`，再应用 `steam-display/steam-login-active-space.patch`。前者建立宿主窗口号关联，后者仅在显式启用的 Steam 登录根离开当前 Space 时尝试迁移。当前配方不引用这两份补丁，迁移分支仍待实测。

InitOnce 候选以冻结 F27 的 Wine 11.18 树为基线，先应用 `initonce/ntdll-initonce-completed-fastpath.patch`，再叠加 `initonce/kernelbase-initonce-completed-fastpath.patch`。两种位宽已独立链接和实机回归。两份可独立回退，当前配方未引用，采用仍按原 U 和完整 M1 门槛。[构建与实测](../../../docs/research/172-r-v1-native-scheduler-trace-20261127.md#2026-11-29-kernelbase-完成态快路径候选)

在 NTDLL 的 InitOnce 快路径之后，独立试验 [临界区入口布局](ntdll-cs-entry-layout.patch)。补丁 SHA-256 为 `1950194c17cf9a23af09a8297b169ebb6b17006bb1fbc58a7a5a97aae0d9c8c1`。从 F27 重放两步得到的 `dlls/ntdll/sync.c` 与编译输入逐字节相同。两种位宽均通过两模式功能检查，PE64 四对独立启动的临界区耗时下降。新 PE 正式两瓶 N 的唤醒为 4.867 倍、私有 CS 为 +38.18%，两项均未达标。保留原 PE 作参考，此候选未采用。 [实机与回退](../../../docs/research/173-r-v1-waitall-width-admission-20261209.md#零自旋临界区入口布局候选)

自动事件候选从 F27 已应用 0123 的 `msync.c` 重放。先应用 [快速自动事件调度提示](msync/fast-auto-event-thread-switch.patch)，再应用 [单自动事件轮询预算](msync/single-auto-event-spin-budget.patch)。每步重放所得源码均与实测构建输入逐字节一致。最终 `msync.c` 的 SHA-256 为 `1b5bab3f11e633d1950c48b92461ccb78bfecba3fb226e23c532565862d0bef1`。交流电正式测试绑定两份 InitOnce PE 候选及 `a2b92f5b…` 的原生 NTDLL。自动事件 5 倍和私有 CS 两门均通过，候选保留在本目录等待其余验收。 [精确候选实测](../../../docs/research/85-m1-acceptance-matrix-20261024.md#精确候选的原自动事件-n-六轮)

在上述自动事件候选上可单独叠加 [单手动事件轮询预算](msync/single-manual-event-spin-budget.patch)。实测源码重放 SHA-256 为 `c133f8f1b7b613941b2585240ab943a48e95ffefffa0b9bdae0ec79a5771e59b`，对应原生 NTDLL `fe45de9f…`。手动事件短测两个位宽 p50 均改善，跨模式对照仍低于 5 倍。该补丁保留独立回退点。 [手动事件对照](../../../docs/research/85-m1-acceptance-matrix-20261024.md#单手动事件轮询短测与跨模式对照)

[单信号量轮询预算](msync/single-semaphore-spin-budget.patch) 叠加在手动事件候选之后。实测源码重放 SHA-256 为 `01935687cbb13931163d9010d07ca73797328ad460dfa8b7156ff7263939b4a6`，对应原生 NTDLL `3c80363b…`。两个位宽的 `msync` 短测 p50 与 p99 改善，跨模式 p50 仍低于 5 倍。手动事件回归 p99 仍需复验。 [信号量跨模式](../../../docs/research/85-m1-acceptance-matrix-20261024.md#信号量跨模式与实际发送调用取证)

[单互斥锁轮询预算](msync/single-mutex-spin-budget.patch) 可在上述信号量轮询候选之后单独叠加。实测源码重放 SHA-256 为 `e84ca89002ad2393eedfe2ba7942294d206722ade03fbc5cb7bb795cac39dd9d`，对应原生 NTDLL `1e3b0555…`。两个位宽的 `msync` 交接 p50 均改善，事件 p99 有退步。候选仍需复验，独立回退为 `3c80363b…`。 [互斥锁配对](../../../docs/research/85-m1-acceptance-matrix-20261024.md#互斥锁轮询的双位宽-wine-配对)

[互斥锁晚登记](msync/single-mutex-late-wait-hint.patch) 叠加在 `1e3b0555…` 的源码后。重放的 `msync.c` SHA-256 为 `89f95dfcbf1bcf8ffe91a4bc1813518372eeb50f75ff96eb58162bfd17d9d152`，对应原生 NTDLL `5631d234…`。两位宽同模式 p50 和 p99 四对均下降，跨模式仍低于 5 倍。切换时要求同瓶所有进程先退出，保持等待者与通知者使用相同镜像。试验回退为 `1e3b0555…`。 [晚登记跨模式](../../../docs/research/85-m1-acceptance-matrix-20261024.md#互斥锁晚登记的同瓶跨模式对照)

[缓存的已就绪互斥锁等待](msync/mutex-ready-wait.patch) 叠加在上述晚登记源码后。三个源码重放与编译输入字节一致，补丁 SHA-256 为 `09017b8d10970b26010c97cb1d901724dd0a8e22ea03ae0f7e6286100ea4c7f1`。对应 `7483504d…`，同编译回退为 `9638ea37…`。已就绪等待 p50 四对缩短，交接 p50 两种位宽同模式有改善，跨模式仍低于 5 倍。 [双位宽实机](../../../docs/research/85-m1-acceptance-matrix-20261024.md#已就绪互斥锁的同瓶跨模式对照)

信号量收端分支从 `3c80363b…` 对应源码出发，先应用 [信号量等待提示](msync/single-semaphore-payload-hint.patch)，再应用 [缓存的已就绪等待](msync/semaphore-ready-wait.patch)。`msync.c` 重放 SHA-256 为 `a6102ff9adeb48c572c99536f1084b85d9966dbdb4d4ad21fe540ddfb0cdf85b`，`sync.c` 为 `753488265e39046d340a816fae4865bf43fc574c4a2523207effba2377cc7bb7`，`msync.h` 为 `63ce00583b6f6ff3228a12f71d0e7de1dd1afcf22af86c29f1d018621de6ca48`。实测对应 `ebbbffd7…`，两个位宽的跨模式 p50 加速均低于 5 倍。同模式回退参考是只含等待提示的同编译重链 `c4e0a45b…`。 [双位宽跨模式](../../../docs/research/85-m1-acceptance-matrix-20261024.md#已就绪信号量的同瓶跨模式对照)

在 `ebbbffd7…` 对应源码上可单独叠加 [缓存信号量释放](msync/semaphore-fast-release.patch)，应用后与 `ca6d8afb…` 的编译输入逐字节一致。补丁 SHA-256 为 `892b593dc8dd92c54a7e46e0d20bd66648b63f6e4e6585ec283e046b10c70e74`。两位宽同模式交接 p50 均缩短。电池跨模式读数中，PE64 两对达 5.950／7.000 倍，PE32 为 3.903／4.444 倍。事件回归及正式门槛仍待，独立回退到 `ebbbffd7…`。 [组合实测](../../../docs/research/85-m1-acceptance-matrix-20261024.md#缓存释放与就绪等待的组合实测) · [跨模式](../../../docs/research/85-m1-acceptance-matrix-20261024.md#收发组合的同瓶跨模式对照)

[信号量与互斥锁整合补丁](msync/integrated-object-waits.patch) 接续 `ca6d8afb…` 这条源码路径，将互斥锁的轮询、晚登记和缓存获取纳入同一镜像。补丁 SHA-256 为 `282eaad19581991d7b8f805fa151cf35bb8cf053739ad291a6f9bd716f24f813`，对应实机 `95675140…`。同镜像功能通过，电池短测有两项达到 5 倍，完整 N 等正式验收继续。试验回退为 `ca6d8afb…`，切换前退出整个隔离瓶。 [整合实测](../../../docs/research/85-m1-acceptance-matrix-20261024.md#整合候选的统一-wine-回归与交接短测)

[按槽记录互斥锁释放时钟](msync/mutex-release-clock.patch) 从 `95675140…` 的整合源码单独重放，依赖同一份 LatePark 协调头。补丁 SHA-256 为 `62d080dd3ff98cca08d134b9f2c47266a45f962fd07f0081b60200a8af5a3a2e`。正向重放得到实测 `f4ac13f7…` 的编译输入，反向恢复原始字节。期限边界改善，有限等待四对 p50 均上升，保留作试验。 [实机和局限](../../../docs/research/173-r-v1-waitall-width-admission-20261209.md#第二版的同进程与跨进程复核)

[缓存互斥锁的最终释放](msync/cached-final-mutex-release.patch) 原件 SHA-256 为 `ac44c586c6138318d1d48d296d55031df0e671cfeb709c94332b01231a2eafa4`。在分槽 `f4ac13f7…` 上正向重放得到 `eeb2f8e4…` 的三个源码输入，逆向重放逐字节恢复。互斥交接改善，信号量和自动事件存在回退观察，未加入配方。 [组合诊断](../../../docs/research/173-r-v1-waitall-width-admission-20261209.md#分槽时钟和无提示快速释放的组合)

以下两份临界区试验补丁都从整合参考的 NTDLL PE 源码 `d940ef52…` 单独重放。均已正反逐字节核验，不叠加早先的入口布局补丁，不加入引擎配方。

- [进出顺序布局](ntdll-cs-paired-layout.patch) 的 SHA-256 为 `15ceafd9e95292dbcb70d9b34a3c30bc95d2dc921696e97fb5ec3826978a181f`。msync 两对较慢。 [诊断](../../../docs/research/173-r-v1-waitall-width-admission-20261209.md#临界区进入和退出的顺序布局)
- [减少栈操作](ntdll-cs-leaf-layout.patch) 的 SHA-256 为 `422a401446694d2d10f2e882b1862a3a321f1902f445b345cd15b7229ad40eba`。使用本次 MinGW GCC 的 `noipa`，PE64 常用路径无栈调整，PE32 保留栈帧。负递归诊断函数名变化，首对 msync 两组均慢。 [诊断及差值范围](../../../docs/research/173-r-v1-waitall-width-admission-20261209.md#无竞争进入和退出减少栈操作)

[KernelBase InitOnce 未完成分支分离](initonce/kernelbase-once-tail.patch) 的 SHA-256 为 `5e0d2ec289396017b083dbda88e82c825c084b3af9f81bafeb753f439fac2a95`。在已有的 [KernelBase 完成态候选](initonce/kernelbase-initonce-completed-fastpath.patch) 基础上单独重放，基准源码 `fe251f7b…`，逆向还原已验证。双位宽功能通过，PE64 12 对中有 3 对较慢，仅保留试验补丁。[编译及实际比较](../../../docs/research/173-r-v1-waitall-width-admission-20261209.md#kernelbase-的-initonce-完成态与回退分离)

[有单等待提示时的信号量释放](msync/semaphore-hinted-release.patch) 基于整合参考 `95675140…` 的 msync.c 单独重放，补丁 SHA-256 为 `9a24a09821a1d318767ed6c35e6cfcd34e8ac16d74416e0e33c170eb92ffba53`。正反重放均与存档源文件一致。保留既有多等待回退和提交后通知恢复。PE64 尾部有回归，两个位宽的双瓶信号量对照均未达到 5 倍，未纳入配方。 [原生与 Wine 结果](../../../docs/research/173-r-v1-waitall-width-admission-20261209.md#缓存信号量释放的同模式与跨模式结果)

[就绪帧引用初读](msync/ready-frame-refcount-load.patch) 从整合参考 `95675140…` 单独重放，SHA-256 为 `ad9e98a578a8fd6ac6a429c4acd1fb9f07ba292e0ce9e786f02c6967da5271da`。只将帧退出时的引用初读改为顺序一致的原子读，实际条件递减、争用回退和最后引用处理不变。候选 `844f698d…` 在 PE32 互斥锁和 PE64 自动事件出现回退，不纳入配方。 [原生和同瓶实测](../../../docs/research/173-r-v1-waitall-width-admission-20261209.md#就绪路径归还缓存引用的初读)

[单等待轮询四次分组](msync/single-wait-poll-groups.patch) 从 `95675140…` 的 `msync.c` 单独重放。补丁 SHA-256 为 `d7f3c8869872dcfcc0cb33c50ca4d7c926fc8e62d33723aed42d7bcbb88f758c`。保持步数及每次状态读取，提取函数的原生满额轮询较快。成品 `a75f8f36…` 在 Wine 中的 13 对未跨中断交接有 12 对 p50 上升。不纳入配方，保留原实现。 [原件和回退](../../../docs/research/173-r-v1-waitall-width-admission-20261209.md#轮询分组的真实-wine-结果)

[自动事件缓存路径的短观察](msync/auto-event-ready-budget.patch) 的 SHA-256 为 `17542d186817dcee13d38b0e1814df4fdb11411d7ac42c8889d6e81080903948`。从 `95675140…` 单独重放，在缓存快路径中，从最多 512 次取锁尝试中借出至多 256 步，在取锁前观察自动事件。命中仍在锁内验证和提交，普通等待的登记和 2,048 步上限不变。产物 `f43438df…` 的目标自动事件 p99 和 p99.9 在正反序都上升，不纳入配方。 [同瓶 50 项](../../../docs/research/173-r-v1-waitall-width-admission-20261209.md#缓存短观察的同瓶实测) · [相对与绝对期限](../../../docs/research/173-r-v1-waitall-width-admission-20261209.md#自动事件相对阈值与绝对期限的竞争)

[新建线程上下文时初始化完成状态](msync/context-ready-on-create.patch) 对应 Wine 参考服务端的 `server/thread.c`。补丁 SHA-256 为 `c8c3f4e7c748ac92afe7e3e34ddfe720c5ebae1af7a968146df3faa216e108b6`。仅为 msync 的带上下文 select 且原先没有上下文时预置内部完成状态。已有挂起等待仍须收到原通知。签名重链参考 `5c18dce8…` 与候选 `bb3734cf…` 比较时，双线程四对 p99 及 p99.9 均升，不采用。 [验证及回退](../../../docs/research/173-r-v1-waitall-width-admission-20261209.md#上下文初始化的无跟踪性能对照)

[计时器重设时清除未取走的旧信号](msync/server-timer-rearm.patch)，SHA-256 为 `d3c12b6cd51768d5153404ccf2f02de06d81bd6a2e0f742e6d8b591acca223b8`。仅改 Wine `server/timer.c` 的 set_timer 逻辑，适用于 server 和 msync。原件和签名重链参考都复现了同步计时器的旧信号，候选 `3e2af537…` 修正了重设后的等待行为。没有改独立取消的行为。自动消费后和下次重设前的状态查询仍与等待不一致，保留为隔离候选。 [原参考、候选及状态对照](../../../docs/research/173-r-v1-waitall-width-admission-20261209.md#同步计时器重新设定后的旧信号)

计时器查询候选按以下顺序叠在重设修复上，均未纳入默认配方。

- [读取实际状态](msync/server-timer-current-state.patch) 的 SHA-256 为 `19666d453c0fb56133e989e6832b12463c1e4bef6741672516e6f3673c6abdad`。候选 `294016cb…` 的普通事件查询不消费信号，msync 读共享状态时持有协调锁。
- [限定读取条件](msync/server-timer-consumption-check.patch) 的 SHA-256 为 `ceb1150f805976fea55f95975e5998d86d6b6cc7513b41c7f8275e9589bfb1fe`。候选 `4076b643…` 仅在已触发的自动类型上读取实际槽。八线程查询吞吐在 msync 提高、在 server 降低。[读取当前状态](../../../docs/research/173-r-v1-waitall-width-admission-20261209.md#计时器消费后的非消费式查询) · [条件查询](../../../docs/research/173-r-v1-waitall-width-admission-20261209.md#仅在自动计时器可能已消费时读取实际值)

[等待入口的相对期限换算](msync/wait-relative-clock.patch) SHA-256 为 `cefedbe5479de9f91f5a18c3b3dd791c813d1ae69d3a0535d7d2483f14d959f3`。在整合参考 `95675140…` 上独立试验。仅在负的相对期限换算时读取入口时钟，保持重试和剩余时间计算。候选 `40c2dcd8…` 已[提取验证和重链](../../../docs/research/173-r-v1-waitall-width-admission-20261209.md#等待入口仅在需要时读取系统时间)，[Wine 功能与轮询实测](../../../docs/research/173-r-v1-waitall-width-admission-20261209.md#入口时钟候选的双位宽功能实测)中功能通过，吞吐筛选未过，PE64 八线程全就绪 WaitAll 四对吞吐均降。已回退到整合参考。
