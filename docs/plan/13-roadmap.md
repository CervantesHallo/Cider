# 13 路线图与待办（执行顺序）

2026-11-07 独立 HYP prefix 准备实际通过，见 [162](../research/162-hyp119-disposable-prefix-20261107.md)。2129 个文件严格 COW、当前源前后清单、目录身份、四字段配置和 Swift 类型读回通过，原 Steam／共享身份保持，独立终末审查完成，三门关闭。下一项先验证正常启动模式下的 guest 观测器握手和退出，再接入真实 HYP 现场。

2026-11-07 已采用独立 HYP 诊断 namespace 的准备方案，取舍、预算、验收与回退见 [162](../research/162-hyp119-disposable-prefix-20261107.md)。源审已通过，当前只准入文件／配置的 COW 准备；真实 HYP 启动继续单独审查。

2026-11-07 诊断空间清理见 [161](../research/161-obsolete-pe-object-cleanup-20261107.md)。仅退休旧 build-msync 的 5242 个已映射 PE 中间对象，实际净回收约 0.985 GiB。保留文件、源文件、最终二进制和原 Steam 保护核对通过，独立终末审查完成，门已关闭。为新的 HYP 诊断 prefix 继续按实际峰值加 20 GiB 守门。

2026-11-07 共享运行时指定瓶停止见 [160](../research/160-hyp119-targeted-stop-20261107.md)。D1／D2 的原方法失败与独立安全收尾分列保留，D2 确定为合格硬链接路径拼写比较拒绝。D3 改为已限定别名下的六项身份键后，单次真实等待停止、9 个进程退出、持锁两次空观察及 Steam／GUI 保护核对通过，门已关闭。下一项准备独立 HYP 诊断 prefix 并验证实际角色观测器，完整 M1 仍待。

2026-11-07 自有进程发现前置见 [159](../research/159-hyp119-owned-discovery-20261107.md)。唯一实际运行两次有界快照均为 8 进程／35 线程／3 同名候选，仅重新打开两个已知子进程，路径和线程归属通过，退出复核及三门关闭。真实 HYP 角色仍待。下一项先验证共享 Steam 存活时的指定瓶停止，再审全新诊断瓶方案及真实 HYP 观测。

2026-11-07 guest 角色读取前置见 [158](../research/158-hyp119-owned-role-read-20261107.md)。复用自有夹具的唯一一次实际角色字段读取通过，权限拒绝、解析负例、双阶段映射和退出核对完成，三门关闭。下一项为同一自有夹具中的发现与 Chromium 角色分类，之后才接入真实 HYP 失败现场。

2026-11-07 HYP 身份前置接续见 [157](../research/157-hyp119-owned-thread-identity-20261107.md)。单次自有合成夹具已验证 guest/native PID 映射及退出，原 Steam 保护摘要匹配，三门关闭。下一项是在同一自有夹具验证有界 guest 角色字段读取，再回到真实失败实例取证。

2026-11-07 用户 Steam 试用准备见 [156](../research/156-r-v1-fresh-steam-galgame-trial-20261106.md)。独立全新客户端更新完成，90 个《魔女的夜宴》游戏文件已复用。最后一次受限 UI 对照观察到登录窗口元数据，账号和游戏验收等待用户。可重建测试树已按回执压缩，原数据和当前引擎保留。工程继续用自有合成进程验证 HYP 身份观测。

2026-11-06 本机交接见 [155](../research/155-r-v1-local-performance-trial-20261106.md)。常规 App 已更新并确认读回原资料。clean R v1 通过独立入口和新建专用瓶供用户手动测试。共享私有运行时留给试用，工程侧先做失败角色身份夹具的离线准备。正式性能与 M1 继续按原门槛验收。

2026-11-06 新归档安装见 [154](../research/154-r-v1-private-archive-install-20261106.md)。一次私有 GUI／XPC 安装实际返回 0，4807 项冻结文件匹配，manifest 保留非默认标记。只读探针在已安装目录实测默认拒绝和显式查找通过。安装清理确认，两门关闭。完整 M1 及 HYP 失败侧取证仍按各自的计划推进。

2026-11-06 R v1 独立组装与归档见 [153](../research/153-r-v1-isolated-binary-assembly-20261106.md)。独立暂存完整读回 4808 个普通文件、488 个目录和 12 个内部链接。新树生成的 434185456 字节归档与原归档摘要完全一致。组装门已关闭。下一项为新归档的私有 GUI／XPC 安装及非默认门禁。

2026-11-06 HYP 同实例重连对照见 [152](../research/152-hyp119-main-reconnect-20261106.md)。唯一一次诊断出现有画面的绑定主窗，重连前已有两个 renderer context，两次 CDP 连接均收到六项应答。149 的失败现场第二窗仍为四域超时。正常对照和失败现场各自保留，下一项是失败侧 HYPHelper 角色绑定和有界栈采集准入。原瓶恢复，三道门关闭。

2026-11-06 组装来源接续 [151](../research/151-r-v1-frozen-binary-inputs-20261106.md)。4696 个直接复制选择、111 个独立留存文件与一个实际重现的 shim 覆盖冻结账本全部 4808 个普通文件。同 ID 冻结二进制组装仍是提案，签名与托管媒体重生成单列。下一项是审查复制接口、目录及内部链接和执行时核对，随后才能验收独立暂存和归档。

2026-11-06 组装证据接续 [150](../research/150-r-v1-assembly-input-readback-20261106.md)。1737 个普通 Wine 直接输入和 2959 个保留组件输出已逐文件核对，单独重现的 winegstreamer.so 匹配冻结输出。合计覆盖 4697／4808 个输出。32 个签名前输入及 76 个托管媒体当前源已有读回摘要，签名、媒体变换和生成文件仍待验证。HYP 取证按 [149](../research/149-hyp119-safety-recovery-20261106.md) 接续。

2026-11-06 接续 [149](../research/149-hyp119-safety-recovery-20261106.md)。独立 50 秒安全恢复通过 39 项随附离线检查和 5 项独立临时用例。唯一一次有界诊断复现无主窗，完成同实例两个 CDP 观测窗并独立复核。启动窗记录了 DOMContentLoaded 和 35 个未见终态的请求标签。追加窗发现和附加通过，四项页面域启用超时。常规清理确认原配置和注册表恢复，三道运行门关闭。下一证据是同一失败实例的线程角色和调用栈。完整 M1 与逐款游戏仍待验收。

2026-11-06重大运行阻塞见[148](../research/148-hyp119-failed-live-diagnostic-20261103.md)：失败现场诊断前8轮为正常仪器控制，第9轮观测尾段与合盖睡眠重叠，恢复执行时截止已过，方法未完成，原自动恢复也因单次截止已过而未能停止进程。单独有界安全恢复已真实确认并独立复核，三执行门关闭；原1.19隐藏主窗失败根因未证，不开新实验。先修清理预算不得依赖已过期观察截止，再审后决定运行。组装来源草案与未执行变换见[147](../research/147-r-v1-assembly-origins-20261103.md)，保留待用。

2026-11-03当前阻塞更新见[144](../research/144-hyp119-runtime-20261103.md)：v2已在9轮后failed-incomplete，前8通过；第9完整75秒方法通过但无最终主窗／1context，纯黑图来自同瓶explorer初始化窗。已创建命名的隐藏主候选及初始化迁移与最终无main分列；无nested／commit-hung，不归因。清理／恢复和父空进程确认，独立终末复核通过，不开第三验收队列；转失败现场有界诊断，完整M1／默认不升级。

2026-11-03归档接续见[146](../research/146-r-v1-clean-archive-20261103.md)：现有clean非默认包首次形成434185456字节归档，5309含根成员的工具流式读回／输入复验通过；目录PAX边界与末端余量P2已修并独立复审，49项包工具测试／442份源码政策通过。最终独立原始tar流结果复核通过；完整来源组装配方、安装与完整M1仍待，生产准入不扩大。

2026-11-03方法接续：144的动态目录扫描缺口已通过18项独立离线检查／增量复审，未追认第12现场根因。采用独立v2队列的准备方案以取得尚缺的完整20次同方法数据，新目录／新协议／原75秒和UI条件／首失败停，旧失败与正样本不混入。先核新路径AST等价、政策和独立复审，双执行门保持false；重操作串行且按峰值加20GiB重测，不直接重绑旧协议。

2026-11-03包输入接续见[145](../research/145-r-v1-package-input-lock-20261103.md)：已补只读输入锁校验器与完整暂存成员账本，4808普通文件／488目录／12内部链接及21证据／84生产引用真实核验通过；路径别名P2修复、25测试与独立源审通过，实际结果独立读回复核通过。此项只绑定列明文件，完整组装配方／新clean归档仍待，不重跑整编或已过小时任务。

2026-11-03当前版本对照见[144](../research/144-hyp119-runtime-20261103.md)：1.19独立固定队列实际在12次尝试后failed-incomplete，前11次75秒方法／原UI条件通过；12为父监控器约26秒FileNotFound中断，未到最终界面观察，不能归CEF失败。紧急清理／原恢复及父空进程观察确认，不补13至20或直接重跑；离线定位方法候选并独立复核。原1.18的18／20、完整M1及游戏边界不变。

2026-11-03接手维护见[142](../research/142-handoff-maintenance-20261103.md)：普通源码注释清理、两处实际路径错误及App访问控制修复完成独立复核，串行150项及App构建通过，原失败保留；后续安装夹具清理／终末截止修复、两个负例及该套11项通过并独立复审，未追改前次全套。用户明确保留144份历史补丁输入，今后补丁禁新增注释。诊断v2已结束，不重复运行；新的单次guest取证只取得GPU／renderer候选，main附加超时使整批仍失败，清理／恢复确认。HYP根因、原CEF20及完整M1不升级；继续原阶段，有具体证据才修引擎。

最新[141](../research/141-r-v1-cef-cold-batch-20261102.md)：原CEF20批次已完成且未达冻结门槛（18／20）；按实际图像主窗19／20，6和19症状不同，原始拒绝不追改。当前继续有界现场调试与来源复核，尚无源审已证根因；不修改真实实现来适配猜测，不采用同步降级，不切用户默认或游戏裁定。调试附加造成的异常单列，不算原故障。

最新[140](../research/140-r-v1-clean-build-runtime-20261102.md)：完整Wine整树编译及私有安装完成，新字节的门禁／媒体／GPU／窗口实际子集通过；HYP初始失败尚未闭合，正做固定20轮、快照控制的启动观测。后续成功与替换结果有缓存／时序混杂，不采用server回退或旧DLL当修复。CUA常规点击已获用户授权，但绑定仍timeout，尚无新整包按钮／正常退出验收。继续原M1与整包整理，不切用户默认或游戏裁定。

最新[139](../research/139-dxgi-unsupported-status-20261102.md)：原DXMT采用前无返回值缺陷已修，双位宽实际各11项失败／资源边界检查通过。未实现通知明确失败，未增加硬件能力或成功空桩；配置／DLL回退与进程清理确认。候选留待整包整合，完整Wine编译仍按138进行，原M1／HY／Windows／游戏顺序与条件不变。

最新[138](../research/138-r-v1-clean-source-20261102.md)：继续原02整包整合，固定43补丁及明确同步分支，重建31项摘要（30组件源码＋新构建清单）匹配。0032闭合真实整树configure的共享头登记错误；新configure已过，完整Wine编译正在独立目录执行。非默认manifest生产与GUI唯一Wine派生边界已修，源码／构建／运行状态分开。接续完整编译、DXMT／运行依赖和整包，不借137预览或局部通过解除完整M1／游戏门禁。

最新[137](../research/137-r-v1-local-preview-20261102.md)：完成可回退的非默认R v1本地组件预览包、配套App构建和真实归档安装／新瓶运行。自动选择排除、精确门禁能力登记、双位宽四组合20项子进程检查与三类派生前拒绝均通过；实际清理／回退／受保护摘要确认。没有切换用户引擎或解除游戏门禁，不把组件组装称整树清洁构建／完整M1。下一按原02整合可重建输入／配方，再补M1既定性能归因、尾分布与应用级缺口；登录／Retina、Windows和逐款游戏各自待验。

最新[136](../research/136-r-v1-real-hyp-caption-20261102.md)：新引擎真实米哈游 CEF／D3D11 主窗已渲染；0031 迁移原有自绘客户区／caption 修复后，client／visible 顶边 86／116→86／86。用户确认设置、最小化恢复、正常菜单退出和更新后官方入口重开正常。固定 1.18 与后续 1.19 证据分列，旧路径派生前失败不算引擎崩溃；完整更新同意过程未记录。独立源审、配套链接、25 文件精确重建、普通窗口双 PE 各 1415 零失败及实际清理回退通过。登录／验证码、Retina、长期、游戏和整体性能仍待；下一非默认可回退实验包与原引擎整合，HY／Windows 条件不变。

最新[135](../research/135-r-v1-exported-resize-20261102.md)：真实Win32/backbuffer放大而色块仍旧356x196的缺陷已修，最终双向521/0＋893/0，各128000pixels/2ResizeBuffers/20Release，SCK436x236与真实Cocoa bounds一致；6route/2free和回退保护通过。新coalesced窗口事件实际接通，原local用例双PE各1415/0且各9个bounds确认在geometry回调内；337源码输入/实际图/组件/gate/清理绑定。0030五文件精确重建25代码；异常回滚P2源码闭合但未注入故障，正式性能/物理/默认不升级。下一真实CEF/米哈游测试runtime→可回退包，原HY/Windows条件保持。


最新[134](../research/134-r-v1-owner-transition-20261102.md)：renderer真实拥有初始Root/child、host仅拥有目标Root，严格bootstrap后同device/swapchains local→foreign→local，双向493/0＋735/0或736/0；三图/实际Native owner PID A→B→A、6精确route退役/2本地free后ACK，再各owner自毁窗口/真实join。259源码输入/raw/组件/gate/图像/清理回退绑定；测试白背景窄修及原失败保留，默认/门禁不变。下一原图形阶段更新/ResizeBuffers与实际画面，再CEF/启动器/可回退包；原HY/Windows条件保持。


最新[133](../research/133-r-v1-unified-local-ownership-20261102.md)：实验开关开启时，本地初始也沿既有导出owner/known-ticket/RO许可路径；单文件0029严格重建、源码复审与配套链接通过，双PE原本地生命周期各1415/0，56实际self-root context但仅55本地freed，完整合作回收不计过。代价和回退已记录，性能/截图/local↔foreign/resize/CEF未验收，不默认采用。下一由renderer真正拥有初始Root/child的往返与存活回收门禁，保持原图形阶段及HY/Windows条件。


最新[132](../research/132-r-v1-renderer-reparent-20261102.md)：同一device/2swapchain普通SetParent Root1→Root2→Root1，双向host501/0、renderer635/0，6真实读回/Present、红蓝→蓝红→红红窗口PNG；真实4迁移/6精确route SAFE退役/2本地freed后ACK/kerneljoin。229源码输入/组件/raw/gate/六图/清理回退绑定；反向首次GUI清理未知原failed保留，finally清理及两次旧PID ESRCH另行闭合。canonical USER源审P2已修，Map仅允许暂未就绪的有界重试，旧失败不覆盖；宿主外框宽880/884如实保留。下一同阶段初始local→foreign与更新/resize，再CEF/启动器及可回退包；默认/游戏门禁/HY/Windows条件不变。


最新[131](../research/131-r-v1-renderer-consumer-20261102.md)：普通Win32/D3D11实际foreign HWND前端双向host244/0、renderer301/0，2交换链/4帧真实读回与红蓝/蓝红WindowServer空间对应、真实本地资源释放后ACK/kerneljoin通过。0028普通候选保持原缓存/ABI，6→8Unix表成组构建，零fuzz/offset重建24文件。CIDER实验变量过滤已改Wine命名空间；Metal映射VirtualQuery元数据缺口单列未修，不以它冒充D3D读取失败或成功。独立raw/组件/恢复证据复核已通过，419当前输入与1历史记忆上下文分列，下一实际reparent/更新→CEF/启动器→可回退包；初始local→foreign/输入/性能/游戏与默认仍未验收。


最新[130](../research/130-r-v1-three-images-20261101.md)：真实三进程双方向host144/0＋两个producer各35/0，实际WindowServer两矩形139552红→蓝，逐块69776px／40列白间隔，A先完整退出B仍ACTIVE再退出。判定器4P2已修／复审／11合成控制单列；9闭包252输入/源二进制图像gate/4清理恢复保护另行绑定。历史评审记忆按准确Git快照固定，代码实际字节检查不降。指定两三进程图像集合完成，接实际renderer foreign前端/CEF；不同颜色逐producer对应在采用路径验证，物理/输入/性能不冒称，默认/门禁不变。

最新[129](../research/129-r-v1-window-images-20261101.md)：实际双方向WindowServer红蓝窗口PNG通过，host66/0、producer35/0，704×468相同矩形69776红→蓝像素，4清理/原恢复保护完整。截图工具路径/晚完成P2修复；onScreen过约束按Apple独立Space契约纠正，AppKit初始化缺口修后真实取图，旧failed保留。不是引擎隐藏/锁屏问题；物理显示/输入/性能不冒称通过。继续原三进程图像→foreign前端/CEF，默认/门禁保持。

最新[128](../research/128-r-v1-three-pixel-20261101.md)：实际同Root两个producer并发，双方向host142/0及两个producer各35/0；先A全退出/归还observer，再fresh B仍model1/context持有，之后B完整退出。两槽诊断源审/NDEBUG/9闭包236输入/1430独立检查/7清理恢复保护通过。首轮stdout完整JSON拼行误拒，仅严格重判原raw；反向另验。仍非屏幕/foreign HWND/输入/游戏。原生截图准确ID/PID/title但onScreen=false，未采图/ACK；Mac未锁屏，继续查真实窗口可见性后再原前端，默认/门禁保持。

最新[127](../research/127-r-v1-cross-pixel-20261101.md)：真实双进程相反位宽红蓝各16000像素读回，host62/0、producer35/0，四握手/SAFE/GPU drain/kerneljoin/exit0无强制；Native autoreleasepool修后两份限定复审、14闭包202输入/424独立检查/6清理及原恢复保护通过。首屏幕模式CUA超时failed保留，明确GPU-only无截图ACK；首方向控制器计数误拒仅重判原raw，不重跑。屏幕/foreign HWND/三进程/输入/性能仍待；继续原三进程准备，默认/门禁不变。

最新[126](../research/126-r-v1-cross-reparent-20261101.md)：实际SetParent宿主自有childslot Root1→Root2→Root1，驱动自动退休旧Root1模型/发布HostSAFE，移回不复活，无CANCEL/手动refresh/RootChanged注入/重INSTALL。双方向各host64/0、producer30/0，CLI0/kerneljoin/exit0无强制；严格源审/9闭包136输入/2raw双EXE组件/5清理/恢复/保护4及重建，3树2EXE归档。非producerHWND前端/物理输入/任意竞态；下一真实两三进程像素/呈现，更广输入/故障如实留待，默认/门禁保持。

最新[125](../research/125-r-v1-cross-resource-20261101.md)：指定per-host集合补至124后，按原顺序进入双进程真实资源；64host→32producer及反向各host55/0、producer28/0，CLI0/kerneljoin/exit0无强制。实际ctx/RO/host模型1→0与SAFE后释放绑定三握手真实身份/nonce/seq。setup部分清理P2修后审查接纳，首方向preparse nonce误拒保留failed，只重判原raw未重跑。NDEBUG/160v2/200v1/Unix8/watch2，9闭包131输入/2raw双EXE组件/7清理/恢复/保护4及精确重建，4树4EXE归档。旧parked未改，新副本host自有childslot，非producer HWND路由/像素；下一事件/reparent→两三进程像素，默认/门禁保持。下方“当前per-host/parked”的早期状态为历史检查点，按本条接续。

2026-11-01执行顺序重申（用户决定）：维持当前per-host安装/取消/清理阶段，补齐本阶段正常取消先行、根关闭与仍待验的关键故障契约，再推进多进程消费者、事件reparent、两三进程像素。跨进程私有草稿已搁置、未构建运行，不挪用后续进展替代当前门槛，也不降低原验收标准。

最新[124](../research/124-r-v1-native-async-20261101.md)：普通Native两次refresh实际接纳jobs1/2并在真实Cocoa屏障解除前排队，Wine预检true/true、Cocoa旧false/新true，仅新进入方法users1，两个普通disposer归还后1/0，双PE各32/0。限定审查/NDEBUG/9闭包124输入/2raw组件/5清理/恢复/保护4及五文件重建，3树2EXE归档。限定方法入口/逻辑job完成，不冒称回调尾/线程join/队列全空/全部内存；指定per-host集合已补至Native异步，下一原顺序多进程真实资源消费者→事件reparent→两三进程像素，更广泛故障覆盖如实保留，默认/门禁与游戏结论不变。

最新[123](../research/123-r-v1-busy-predecessor-20261101.md)：实际A更新users1时嵌套B，真实拒绝交接/B回滚，A仍1且retire_requested0→1，最后use才移除，双PE各25/0。原ctx保持至实际双退役及缺失/disarm后释放。限定审查/NDEBUG/9闭包138输入/2raw组件/5清理/恢复/保护4及五文件重建，3树2EXE归档。caller unmanaged标签，不是Native ticket/全重入证明；当前下一Native异步更新任务实际调度/完成，再原多进程资源/事件reparent/像素，默认与门禁保持。

最新[122](../research/122-r-v1-cocoa-generation-20261101.md)：实际unmanaged Cocoa代次重入正例双PE25/0、旧A0/新B1；唯一去两处后置发布guard对照各12/1只CHECK12，旧A1/新B0，均真实双退役清理。限定正/错源审（错仅诊断）、NDEBUG/固定9闭包124输入+wrongCocoa/4raw组件/10清理/两批恢复/保护4及精确重建，6树4EXE归档。caller高位generation不是Native ticket；继续使用中的旧对象交接、Native异步更新管线，再原多进程资源/事件reparent/像素顺序，默认与门禁保持。

最新[121](../research/121-r-v1-model-use-20261101.md)：实际普通Cocoa更新/局部Retina翻转恢复/移除重入双PE各37/0。setter内真实users1、操作后0；真实scale和裁剪几何匹配。移除请求下模型仍1，最后使用归还才移除0，原ctx/RO保持直到真实CANCEL/SAFE。限定审查/NDEBUG/9闭包133输入/2raw组件/5清理/恢复/保护4及五文件重建绑定，3树2EXE归档。尚非Native异步更新管线/任意代次/busy交接/全局DPI，下一旧新代次与busy交接再原后续多进程资源、事件reparent、像素，默认/门禁与游戏结论不变。

最新[120](../research/120-r-v1-host-status-legacy-20261101.md)：普通legacy→managed交接双PE各30/0，真实旧层1→0、新层1，原context保留；独立旧责任checked retirement及实际缺失确认。legacy-only各22/0明确ProducerSAFE时旧层仍1/ctx持有，旧责任独立清理后才释放。限定源审/NDEBUG/11闭包124输入/4raw组件/9清理/两批恢复/保护4及五文件重建绑定，4树4EXE归档。仍补busy/重入交接、对象更新pin、新旧代次与Retina等当前缺口，再多进程资源、事件reparent、像素；普通实现/默认/门禁和游戏结论保持。

最新[119](../research/119-r-v1-host-status-attached-cancel-20261101.md)：真实挂层期间普通Wine线程CANCEL双PE各32/0；实际图层/ledger1、在途guard1、非SAFE保留至回调恢复，安装返回6及实际移除后才SAFE。另两条真实中止回归各双PE33/0，先ABORT后Native入口和门超时未进入Native均实际join后清理，不伪造done/消耗未用序号。两P2修后最终源审接纳、NDEBUG、13闭包131输入/6raw组件/13清理/三批恢复/保护4及五文件重建绑定，6树6EXE归档。Rootclose直接从Cocoa调用的初案构建前弃用，最终NT/控制仅Wine线程。仍补对象更新pin/新旧代次/legacy/Retina剩余运行，再原后续多进程资源、事件reparent、像素；不改普通实现/默认/门禁或游戏结论。

最新[118](../research/118-r-v1-host-status-timeout-20261101.md)：真实普通USER INSTALL超时/晚安装/原ticket取消通过，双PE均false/ERROR_TIMEOUT1460/3001ms、36/0。超时返回时实际job/control/request仍在、context/RO保留且非SAFE；解除自有事件后实际模型1，唯一CANCEL到模型0及Host/producerSAFE后释放。独立源审/NDEBUG/9闭包122输入/复用对象/raw组件/5清理/恢复/保护4及复用六文件重建绑定，3树2EXE归档。该有限未知回复场景已验收，仍补当前重入/legacy交接，再按原顺序多进程资源、事件reparent、两三进程像素；不扩大为所有timeout/CANCEL组合或默认/游戏通过。

最新[117](../research/117-r-v1-host-status-overlap-20261101.md)：当前安装在途／取消指定交错双PE各36/0，实际control/job/request尚在时USER CANCEL返回997，实际图层0仍RO非SAFE并持有context；真实事件释放/join后操作返回6、guard归零，Host/producerSAFE后实际释放。普通实现不改，独立复审、NDEBUG、raw组件/5清理/恢复/保护4及六文件重建绑定，3树2EXE归档。INSTALL为私有入口进入普通函数，尚非真实USERtimeout或commit入口见证；下一真正未知传输结果及剩余重入/交接，再原后续阶段，默认/游戏状态不变。

最新[116](../research/116-r-v1-host-status-cleanup-20261101.md)：此前关键 NT 失败／CANCEL 指定竞态已实际验收，0027 owns_cell 原实现保持；真实 NtClose=c0000235 后保留部分 owner，另一 CANCEL control 在途时普通计时器重试确实未取得 cell，原 cell／登记／owner 完整保留，真实 join／一次清保护后自主关闭归零。Native NDEBUG、双PE各42/0/CLI0，独立复审两P2修后接纳，raw/104输入/组件/5清理/原恢复/保护4绑定、五文件诊断重建，4树2EXE归档清理。旧工具错误保留历史，本次源码构建运行成功。仍补当前阶段实际安装在途／未知结果取消及重入等运行证据，再进入原后续阶段；不把指定交错推广为全部并发或默认／游戏通过。

最新[115](../research/115-r-v1-reply-independent-consumer-20261101.md)：当前阶段消费者策略有限检查，测试适配器真实调用INSTALL一次、独立记录回复但不提供给消费者决策；双PE各25/0，context/ticket/RO持有至实际模型0及SAFE再释放。普通组件不改，2raw/组件/5清理/原恢复另行绑定。不是实际消息丢失／超时，不提高未知transport或故障并发状态。用户已交Dot反馈客服、处理中，工程门槛不变，不重复询问同一入口或Mac权限。

最新[114](../research/114-r-v1-reservation-isolation-20261101.md)：当前阶段同producer双预留元数据隔离，双PE各29/0；A实际SAFE后B仍ACTIVE，已取消A服务器拒绝安装不影响B，释放producer收齐剩余B及producer完成页。普通组件不改，2raw/组件/5清理/原恢复/保护4另行绑定。不是共享真实context／故障并发或跨进程证明，关键门槛和原顺序保持。

最新[113](../research/113-r-v1-lifecycle-order-20261101.md)：按当前阶段补齐正常时序，真实context取消先行双PE各25/0，消费者发送前拒绝已SAFE ticket；真实安装后根关闭各22/0，保留RO页证明Host／producer完成及模型归零后释放。普通引擎和Native helper字节复用，4raw/组件/10清理/原恢复/保护4另行绑定。跨进程草稿保持parked；关键NT失败并发验收仍待，不以正常用例代替，不进入后续开发或默认采用。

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


用户要求的紧急存储清理已完成，首批净回收60.29GiB；本轮再归档3套诊断引擎/4套stage/3份重复备份，当前系统可用约60GiB。完整清单和精确差异保留，当前工具链/工作包/用户游戏存档不动，见[97](../research/97-storage-cleanup-and-coordinator-checkpoint-20261025.md)。按峰值+20GiB规则继续，旧stage缺失不自动重下大包。

协调器最新见[98](../research/98-r-v1-root-host-coordinator-20261025.md)：0020普通root-local源码/链接/耗尽P2修后复审完成；实际双PE高位夹具各32项/9snapshot/两故障零失败，旧耗尽分支精确4失败，清理恢复及独立绑定完成。普通窗口双PE各1415项零失败，但PE32首次清理回执丢失、断言失败，原因未知，整批仍拒绝；最终及收尾无pending/普通恢复已确认。保留该缺口，后续控制器先保存原始清理结果再判断，不盲重跑。继续producer租约/消息/进程退出/reparent→两/三进程实际呈现；foreign-child/完整桥接未通过，不切默认或提升游戏。最新私有恢复点work-resume-checkpoint-v2.json；原HY顺序、U8/15和Windows条件保持。

CEF/foreign-child当前源准备见[95文末](../research/95-r-v1-legacy-window-bridge-20261025.md)：0019几何/独立裁剪容器/代次限定host helpers已精确重建并链接，源审两P2修后闭合；仍未签名/接route/运行或解除foreign-child拒绝。下一步root coordinator的事件/租约/退役，再做两/三进程真实验收；完整ABA/跨backend reparent等缺口保持，不能借旧1415作为新模块通过。

窗口生命周期后续已接续[95文末](../research/95-r-v1-legacy-window-bridge-20261025.md)：最终双PE各1415检查/4窗口/56交换链/168Present零失败，真实detach/destroy各56；夹具源审两P2修后复审及新运行完成。纹理读回不代替屏幕，精确重入/同token并发/foreign-child仍待。继续原CEF跨进程迁移，不切默认引擎。

最新回调接续[96](../research/96-r-v1-registry-roundtrip-20261025.md)：0018修真实RegCreate安全属性及尾部分隔符；双PE各33回调检查/195直接API检查通过，四精确负例与五故意错误变体拒绝完成，14运行独立绑定。原底层4失败和旧尾路径12失败保留；不是完整权限/Windows/内核/游戏验收。诊断候选不采用，继续95的窗口释放/重建→foreign-child/CEF；HY顺序、U8/15、Windowsbusy待重启不变。

最新窗口接续[95](../research/95-r-v1-legacy-window-bridge-20261025.md)：完整24槽表/120B快照、两PE驱动和2native模块已构建/精确重建；原M-A双PE各120 Present/零失败且实际走新前端。缓存重复消耗和持锁同步主线程两P2、快照event借用及registry清理失败所有权均修后限定源审闭合。registry v2无64KiB/忽略SA限制，真实五API往返/释放故障注入仍待；窗口视觉、反复销毁/重建、同token并发、foreign-child/CEF未验收。接着做这些新缺口，不重跑无变化基线，不默认采用或提升游戏。原HY顺序/Windowsbusy待重启/U8/15保持。

最新销毁依赖接续见[94](../research/94-r-v1-gpu-teardown-20261025.md)：私有CRT TLS及allocator最终公开探针均有双PE新旧故障对照；reader/allocator次序修正后R2集成仍失败，原件保留。再修rtworkq result payload先于callback owner释放后，R3原GPU fixture双PE各575项/4路径和受影响offscreen各46通过，真实清理/恢复/四摘要核对。限定独立源审闭合，不等于完整MF/CRT或R v1采用。继续原legacy窗口桥接→foreign-child/CEF与真实窗口运行；Windowsbusy/待重启、U8/15、原HY顺序和游戏门禁保持。

最新图形接续（2026-10-25）见[93](../research/93-r-v1-gpu-shared-and-window-foundation-20261025.md)：固定Highball共享/keyed边界双PE各46项过；真实MF样本PE64四case575项过，PE32 native异常仍拒绝，不能按主线程零失败放行。设备初始化顺序源修正成组重建，窗口0011基础已编译/修后复审，完整桥接/窗口运行仍待。继续此真实缺口再接原CEF主题，原HY顺序/Windows忙与待重启/U8/15/门禁不变。

最新MF接续（2026-10-25）见[92](../research/92-r-v1-mf-allocator-20261025.md)：Highball0010按新base保留上传后备/队列，补输出pending、真实Flush/复制存储和异步reservation错误。reader v7/provider v6双PE完整编译/四模块链接/三文件精确重建；真实SourceReader双PE各300、实际CPU processor各63通过，旧base及旧Flush负例拒绝。两次分配失败的同故障对照中，source6各丢1回调，source7诊断各99检查并分别完成sample/nativeOOM；原失败及未交付标记的首轮保持，最后恢复普通实验候选并确认清理/四摘要。不是GPU共享纹理、完整MF、Windows或游戏验收，不默认采用。接续原GPU/CEF窗口与U归因，原HY顺序和Windows待重启条件保持。


媒体主题实际结果与产品准备接入见[91](../research/91-r-v1-media-preparation-20261024.md)：原冷入口20s失败保留；显式准备后WMA双PE各32空输出/32768PCM/耗尽/参考metric7/refs通过。托管媒体包授权首次执行时在瓶子锁外准备，导入仍不执行；缓存逐文件校验、Stop实际回收与发布后备份均已实现。原生正负验证及5项底层检查、真GUI/XPC创建/正常运行/两种准备期Stop通过，全部私有清理与四摘要确认；源码限定复审无具体P1/P2，App/Commands构建过。非视频/完整MF/首次全冷游戏或默认采用证明。接续原MF allocator/视频及CEF主题，U8/15仍未过，Windows仍busy/不操作。

## 最新接续（2026-10-24）：从暂停点恢复，先核对真实覆盖

用户明确恢复持续推进，不恢复自动任务或Goal，Windows仍busy/不能重启。本机四个受保护路径摘要仍相同。F24的诊断overlay固定两程序通过：ping22052次尝试仅148次ready成功，组合fork/busy/dirty门回退11927次、事件未就绪9972次；始终就绪控制10000次全部命中。计数快照取最大值、不相加，包含运行时/warmup且有观察扰动，不当作未插桩精确占比或性能。下一步只尝试首次owner获取前的有界CPU重试，保留一次对象检查、脏日志/未就绪完整回退、原事务/死亡恢复/取消及5倍/CS±3%。旧F24 AC队列和所有失败保留；详见79。

F25/0121 revision2的有限owner重试已构建并经独立源码/二进制审查，无具体P1/P2；load-before-CAS，零timeout仍1次，其他至多512，原frame与共享格式/恢复不变。精确header两架构恢复/try/ready-body六次通过、针对性负例拒绝、四文件重建/300导出，以及自己的13阶段/11份身份均过。固定AC六轮4.545454545倍速度失败，CS−0.40733198%控制通过；不采用/不跑自己的小时，不重试挑样。后续先核对实际命中/回退细分，并只读审查关键raw调用的取消边界，不据此先扩张保护策略；详见[research80](../research/80-waitall-bounded-owner-retry-20261024.md)。

F25细分诊断完成，owner预算耗尽11231、未就绪9800、成功1016，dirty/fork/same-token零；只限插桩观测，不外推性能。预解析raw ulock wake/sched_yield的Darwin源码及本机两架构取消探针已完成，真实waiter验收P2已修后双架构通过；接续cached普通SetEvent调用链审查，原提交/恢复、未证明分支的完整mask和yield保留。见[research81](../research/81-darwin-cancellation-boundaries-20261024.md)。

F26/0122 revision2限定cached普通SetEvent已构建/精确原生验证，原commit和yield保持；源审P2的阻塞恢复control边界已修，四负例拒绝。实际二进制复审及自己的13阶段/11份运行身份已通过，固定六轮AC4.761904762倍/CS−7.334525939%两项失败，不采用/不跑自己的小时，接续仅真实SetEvent覆盖诊断，见[research82](../research/82-waitall-cached-set-event-20261024.md)。

F26后续真实Set命中及raw errno诊断已完成（20425/22050为ENOENT，另一插桩产物不当正式占比），转入F27/0123晚发布候选。magic7保守提示+64次只读预算，fresh owner内发布/复核、原deadline/恢复/取消与pins不变；限定binary复审、新header8组和公开原生边界/11负例已过，夹具P2亦修并独立复审。自己的13阶段Wine正在执行，性能/小时未开始，不采用，见[research83](../research/83-waitall-late-payload-park-20261024.md)。

F27后续自己的13阶段/11份实际身份通过，固定AC六轮5.0倍/CS+0.6134969%两门通过；该精确64547f41…/7b0cb109…的首个3600秒/8线程小时已声明启动，状态out/waitall-late-park/hour-state-v1.json。完成/资源核对/清理前不计小时通过，不采用、不借旧小时或提升完整M1，见83。

F27自己的连续小时也已过：78检查0失败、许可获取/归还758497967相等、final1/max1，无睡眠；3567有效原生资源快照账平、peak36/fallback0，3份不可用不当0，GUI退出+两次空观察确认。Mac短功能/5倍+CS控制/自己的小时已闭合，默认采用与完整M1仍未声明。当前补充live hint终止回收观测，见[84](../research/84-wine-live-hint-unwind-20261024.md)；Windows/游戏状态不提升。

补充live hint已在双位宽各64轮确认真实登记/终止回收，缺失unwind负例被拒绝。依原research17继续N/U/S矩阵：U/S四次各114检查、N补充四次各18检查均过，源审和负例闭合；全U的2/4/8线程固定90次运行完成，8/15单元超±3%归因未过；WaitAny2/8/64与WaitAll2/8四次各214检查正常（首回执Python3.9校验误报保留/sidecar更正）。继续计量来源与其余原迁移，应用级/完整M1仍未过。详见[85](../research/85-m1-acceptance-matrix-20261024.md)。不切用户引擎、不借旧小时、Windows仍零操作。

原R1独立主题源码准备：[86](../research/86-r-v1-profile-renderer-source-20261024.md)的命令行追加/自动renderer保留旧行为并修字符串边界，双PE完整翻译单元编译/精确重建及限定源审通过。未链接/运行/采用，不替代U±3%或游戏验收；用户名/GSBASE按固定上游已有机制核对，原v0补丁保留。

86后续：参数追加双位宽各23检查、未迁移实验基线五项语义负例、D3D9新双位宽/旧实验基线各16检查和4096像素读回，以及普通CLI失败后的真实回收通过。完整图形、ABI、游戏与U±3%仍待；按原依赖继续GS intrinsic/Fiber/回调及媒体，不默认采用或操作Windows。

[87](../research/87-r-v1-gs-boundary-20261024.md)继续原GS/FS主题：私有新组合下两位宽各108检查、主/新线程和窗口/异常/APC中的Fiber/LastError一致性通过；错误读数双负例第7项拒绝/退出121，清理与身份时钟确认。限定独立源审无具体P1/P2；所有异步信号/宿主QoS及完整ABI仍未计完成。原v0保留，新整体GSBASE机制不叠旧槽布局。继续媒体主题及U性能归因，不默认采用、不解除游戏门禁，Windows/Actions不动。

[88](../research/88-r-v1-winmm-metadata-20261024.md)原音频迁移继续：WinMM元数据/启动次序与MMDevice通知就绪及有效角色依赖已修，双PE组件/链接及四次cold wave/instance各39检查通过；真实SIGINT异常清理通过。格式策略等价性、全部通知/卸载与音频载荷仍待，不默认采用。原生夹具最终两宿主各93场景及连续部分失败负例通过，末次限定源审闭合，仍只作精确函数体与依赖替身证据。[89](../research/89-u-cohort-offline-attribution-20261024.md)只分析已有90回执：10/15配对方向变化，原8/15超±3%仍失败；下一计量须先验证真实线程CPU来源，不重跑队列或改调度追门槛。

[90](../research/90-darwin-thread-cpu-source-20261024.md)的只读线程来源实验保留真实失败：libproc15/Mach+显式单位子检查区分busy/sleep，但Rosetta线程clock输出量级异常，组合未过；过程CPU替身被拒绝。未接入Wine、未改正式门槛。下一计量按kernel64身份和宿主调用边界准备；原媒体同时复用已含DMO修复且摘要相同的真实新base组件做受影响运行，不能借旧v0或重建未变化组件充当推进。

## 最新接续（2026-10-23）：F22 功能通过，性能失败

真实 Wine 诊断报告198674帧原取消状态ENABLE、DISABLE零；请求QoS均21，不证明有效调度。永久关闭POSIX取消未采用。F22/0118保留原取消/事务/死亡恢复/Mach计数，只为普通事件追加256KiB保守提示桶；独立审查发现的借用alert槽类型变化P2已闭合。精确magic7 header的两架构原生恢复/提示/真实ulock ABA、五个x86负对照、自己的11阶段及九份身份核对通过；新单事件生命周期两位宽各2179检查/128线程回收/64终止与重新唤醒通过。详见[research78](../research/78-waitall-empty-wake-design-20261023.md)。

固定六轮v4结果为3.607142857倍、CS−9.209572%，两项失败，不采用/不跑自己的小时。原记录和门槛保持，完整M1仍未通过。资源观察记录新文件实际分配blocks与总RSS，不把目录残留或不对齐RSS差值当活映射/新增驻留归因。下一步核对真实固定开销及可证明等价的实现；不继续盲加候选、不削弱取消/原子性以追数字。Windows仍busy/不能重启，本轮零操作；原HY顺序和最终目标不变。

随后F23/0119从F21仅加入普通事件最多64次只读预等待轮询，原事务/取消/共享header和Mach不变；独立限定源审无P1/P2，构建/300导出/重建及自己的13阶段、11份身份核对通过。但固定六轮v4为4.50倍/CS+33.2061%，仍两项失败，不采用/无自己的小时。保留Highball调度yield；先核对帧内取消路径是否存在可证明等价的减开销方式，未知取消点不假设安全。

F24/0120是更小的cached/ready单事件CPU路径，整帧type替换已否决。完整慢路径仍DISABLE，ready尝试任何kernel wake/末引用释放/失败升级之前也DISABLE；原owner事务实际获取和短control保护保留。r1的提前TLV解析P2在r2通过native record退休字段闭合，独立及父代理反汇编确认；精确header和提取body/frame的两架构原生夹具、针对性负例、构建/导出/重建，以及自己的13阶段/11份身份核对均过。独立AC/LPM0六轮v4为4.434782609倍/CS+11.0273327%，两项失败，不采用/无自己的小时，不拼旧电池样本。下一步先观察实际命中/回退原因，不能由源码推断快路径已被负载有效使用。用户已接电开盖。见[research79](../research/79-waitall-ready-only-cancellation-scope-20261023.md)。

## 当前接续（2026-10-23）：先保留真实失败，再推进引擎

F20原功能第5阶段PE64生命周期child_ready超时，原5000ms和失败回执保留；补跑原未执行6阶段全过，9份运行身份匹配不等于9份通过。短诊断4×64轮未复现，双方512轮来宾零失败但日志超4MiB，按runner拒绝，只作离线诊断。原超时仍未定位，F20不跑性能/小时、不采用。

原运行器只检测duration睡眠，已修正所有模式的正反时钟间断拒绝及自有清理，避免旧诊断中的睡眠/调时误判为同步错误或误收通过；旧字节不改。原5倍/CS±3%及F7/F8各自小时证据保持。独立审查后又闭合启动/清理和超时输出两个P2，用私有GUI内核退出证明防止迟到启动；6个模拟故障分支和最新真实超时清理通过，旧未确认回执保留。F21/0117保留F19原control/取消边界、只复用本帧native data，源码复审/重建/组件构建及自己的11阶段/9份身份核对已过；固定6轮v4完整结束，4.50倍/CS+41.1765%均失败，不采用或跑自己的小时。原生成本诊断提示取消toggle比线程查询贵，但未证明真实Wine归因；下一步用保留原guard的诊断overlay收实际取消状态/请求QoS。线程生命周期取消策略仍仅提案，不能把epoch注册/foreign callback当线程归属。不盲改调度、削弱原子性或堆叠无实测收益的局部候选。Windows仍busy/零操作，HY顺序和最终游戏目标不变。

## 前一接续（2026-10-21）：F20 本机数据复用

用户要求继续夜间工作，不恢复定时。F17/F19的v4固定12次结束：4.2083倍/CS−17.1218%和4.3913倍/CS+4.9340%，均失败，不采用、不跑未通过性能候选的小时。F20/0116仅复用上游相同native tid/data，header/恢复/原子性不改，构建和限定独立复审通过，实际Wine验证进行中；通过后做固定同条件性能，不放宽5倍/±3%。源码未确认CLI QoS或身份错误，不盲改宿主策略。Windows仍busy/零操作，HY顺序与目标保持。

## 先前：F19 原事务内的单入口提交

用户明确继续、不因小项收工。F17/F18原门槛12次比较结束，两者5倍/CS±3%均未达，不采用、不借小时。F19/0115保持0113原O2架构，count1专用提交、多对象/恢复/租约不变；限定独立复审、原生死亡/负例、自己的11阶段Wine及native/两PE核对通过。现在固定12次v4夹具比较F17/F19各三对，旧v3/F8-v4结果完整保留，5倍/±3%不变，无附加CPU门禁或自动重试。通过者才做自己的连续小时，所有候选非默认。Windows仍busy/零操作，原HY顺序与目标不改，详见77。

## 先前接续：F18 编译配置与原门槛比较

用户已隐藏Codex；额外quiet/CPU准备条件两次失败，保留为未采用的准备方案，不能继续扩大原计划门槛。原5倍/CS±3%不变，背景如实观察。F18仅对F17的两个同源本机单元启用O3/ThinLTO，300导出相同、限定复审及自己的11阶段功能/native与两PE核对通过，非默认。现在固定12轮并列比较F17/F18各自三对；性能通过者再做自己的一小时，不借旧结果，不重试挑样。详见77。Windows仍busy/本轮零操作，HY顺序不变。

## 2026-10-20 当前推进：WaitAll 性能收敛

按用户“继续干”，继续原02的Mac并发/性能验收。F7/F8分别通过的小时及功能保留；其余实现/夹具实验没有达成5倍门槛，均不默认采用。F13三对2.6579倍、控制+9.6491%；F14三对4.6364倍、控制−7.5949%，均未通过。详细原始结果见[77](../research/77-waitall-mac-runtime-20261018.md)，不拼接旧AC13/15，不放宽5倍和CS±3%。

下一项F15仅缓存本次持锁提交中已pin槽的地址，原原子提交/恢复/通知不改；私有组件构建和native正反用例通过，11阶段Wine实际功能及pair核对也过；正式三对4.5455倍失败/控制−1.4634%通过，拒绝采用、无自己的小时。接续F16只优化native frame重复thread_data查找，11阶段功能及pair通过，但正式4.3043倍/控制−13.4585%失败，仍不采用。F17只组合0107/0111/0112机械优化，组件、11阶段功能及精确pair均过，自己的性能/小时未开始。新fixture用真实页保护注入payload写入中断，避免测试依赖某一种查址次数。源码审查、Mac功能、连续压力、Windows内核与游戏评级分别记；未通过不得提升。Windows暂不能重启，保持busy，不占机时。HY1→HY2→HY3→HY4/HY5与最终目标保留。

新正式比较需更安静的Mac背景条件：测后观察到Codex/WindowServer高CPU和约7.19GB交换，尚非已确认因果。已请用户方便时⌘H隐藏Codex而非退出（CUA禁止控制自身，未绕过），F17源码/11阶段功能已完成；固定三次5秒探针仍有Codex47–59%、WindowServer44–45%及pageout+72，低背景条件未过，不启动新性能cohort。十份旧失败完整保留。Windows无需操作，性能门槛及原计划不变。

用户随后确认已隐藏Codex；新探针的Codex已降到24–28%，但WindowServer约45%、pageout+24，额外quiet条件仍失败。旧失败保留，采用77中运行前声明的独立background-matched队列：固定六轮，实际监控/匹配双方背景CPU，pageout保留；原5倍/CS±3%不变，背景不匹配亦拒绝。源码和EXE不变，不默认采用、不连接Windows。

## 2026-10-18 WaitAll Mac运行验收（进行中）

最新：电池供电可以做正式性能，采用独立预声明同条件队列，不拼接旧AC13/15。F8 v3三对完成，单事件4.5909倍未达5、CS+2.1019%通过控制；机械TLS候选F9三对4.5909倍、CS−5.0895%，新v4只读stop夹具F8三对4.6818倍、CS+10.4962%，后两者控制失败，全部保留。旧AC13/15及v2归档原字节未变，自身续测仍须同条件，不作为阻止电池工作的理由。取舍：增加独立三对机时换取不依赖接电的可比较证据；电源切换/睡眠则该轮拒绝，门槛不变。F7/F8各一小时和F8剩余功能均已过，不重跑；F9只有短功能，不能借小时。只读未就绪候选F10实际11阶段短功能通过，但三对性能仍4.5909倍（控制+1.6209%通过），无主要收益，保持非默认/无自己的小时。现继续更小的0104分支：复用函数内native数据、优化本线程控制计数，原事务不改；独立信号/生命周期审查及11阶段短功能已过，固定三对比较4.5909倍且控制−14.4611%未过。候选不采用，转为单独的原F8分段诊断，先取得热点证据，诊断不计性能验收。通知分支0108 revision2也已完成native guard及11阶段Wine短功能，但固定三对只有2.5897倍（控制−0.1002%通过），实际更慢，不采用。接续从原F8审查提交者直接finish和带版本的phase原子确认，减少重复取门；目前仅设计，未修改/运行/采用。性能验收和完整M1仍未通过。

按用户本轮授权完成完整Wine11.18构建，在独立签名GUI/XPC和私有空瓶中实际运行。0103保留原架构与原子提交，优化OFD正常路径，并修复实测线程终止遗留的native缓存锁、调用引用、映射请求和泵等待节点清理。最终源码限定复审无剩余P1/P2、匹配四组件构建通过；PE32/64基础各825检查、生命周期各64轮/5780检查、八线程短压和45秒预检通过。

F7第三次连续小时压力已通过：78检查零失败，guest3600019ms、宿主活动3607.786s，无检测到的睡眠，约6.54亿次获取/归还相等；真实节点峰值36/fallback0。两位宽四子进程竞争也通过，原版同用例亦通过，不声称复现旧版失败。前两轮822秒/249.961秒合盖中断分别保留，不拼接为通过。固定v2三轮单事件signal→peer-return p50候选2.2µs/server10.4µs/旧非原子1.3µs，RTT4.4/20.8/2.3µs，均4.727倍未达5；私有CS控制+24.08%未达±3归因要求，全部原始轮次保留，v1的4.79倍失败不覆盖。另导出非默认0104本地准入候选：保留全局事务/死亡证明/提交/通知，SC每线程发布与fork扫描减少共享计数开销；构建、两位宽基础/64轮生命周期及短压通过，在独立bundle id/空瓶运行另一小时，原F7不替换。0104连续小时也已通过；v3保持门槛固定延长控制，因用户5分钟后合盖仅完成13/15轮，剩余两轮同协议续测，不能判完整性能验收。两根实验进程已清零/桥接卸载，私有候选未采用；F7追加PE32八线程竞争已通过。取舍及证据边界见[77](../research/77-waitall-mac-runtime-20261018.md)。

0103未选为默认，用户环境/游戏门禁不变，Windows仍busy且本轮0操作/0Actions。先完成本次Mac证据，再接原02和HY1→HY2→HY3→HY4/HY5，不能以实验组件验收代替完整M1或本地游戏会话。

## 2026-10-18 WaitAll协调源码修复（上一阶段）

按用户“Windows暂不能重启，先修WaitAll”推进原02。非默认0102移除逐对象暂取/回滚，保留16字节共享槽/Mach/ulock/inproc接口，统一等待、释放/查询、事件、server信号/abandon和槽复用；加入可恢复提交、线程代际、退出及fork隔离。协议963→964由当前工具生成，15个变更文件/完整候选链20文件精确重建；server/native及双PE ntdll最终构建0错误0警告，限定源码复审未再发现P1/P2。**源码修复完成，不等于运行、Windows和性能验收完成。**正常状态操作新增2次fcntl及局部准入，状态更新暂时串行，另有128MiB+64KiB稀疏映射，实际RSS/延迟未测。候选保持未选中，不切用户引擎/瓶子或提升游戏裁定。收益、代价、验收及回退见[research76](../research/76-r-v1-waitall-coordination-20261018.md)。原HY顺序/目标保留；Windows busy、准备2309/测试3600/无pending未变，未新增或运行测试、未触发Actions。

接续平台构建也已完成：Wine启动器、wow64/wow64cpu、win32u和winemac.drv共9产物链接。新增范围30条未修改基线winemac源码警告单独保留，未运行或扩成完整引擎通过，详见76补充。

## 2026-10-18 同步源候选（历史，续修见76）

R v1独立候选0100/0101已接macOS msync及same-binary host loader，协议由962生成963（非CX1810），16文件精确重建；server/native ntdll/两PE模块已编译链接，未执行/安装。源修包括真实初始化/映射/分配失败、稳定原子页表、共享ref与alert索引、WaitAll abandoned/owner回滚/期限和登记清理。独立审查仍确认旧WaitAll暂取与并发Release会使semaphore count>max的P2，**未修、阻止默认采用**；不能钳位/丢许可/禁用WaitAll冒充修复。需统一状态协调及线程死亡恢复，原M3为候选机制，不计M1/M3完成。稳定表2/8MiB每原生进程代价、验收及回退见research75/evidence；无Windows/新测试或游戏门禁提升。用户暂不能重启，Windows busy/余准备2309测试3600无pending保持。

## 2026-10-18 D盘就绪、重启暂缓（最新）

用户确认D盘清理完成；原pin/公钥LAN原生查询确认约205.7GiB空闲/NTFS，当前内存约5.6GiB空闲。Hyper-V预检检测既有CBS RebootPending，未调用启用命令/未更改功能。用户暂不能重启，人工交接按明确未执行结果及119.806秒本地间隔关闭，原生两批合计6.397秒；690秒预约全额保留，现余准备2309/测试3600、无pending、busy=true。只待用户明确可重启/已重启再恢复Windows，不叠加未完成组件操作；Mac继续原02同步后端迁移。见research74及windows-disk-ready-restart-20261018.json。

> 2026-09-27 起执行。按 00 的阶段 P0→P1 推进，每项完成后在这里改状态。✔ = 已完成并实测；◐ = 部分完成；○ = 未开始。

## 2026-10-18 HY1人工确认与HY2预算接续

Mac侧已推进R v1组件bootstrap：独立同版本GCC两种PE C++前端构建及Wine C++17检测通过，原C保留；server/ntdll/wined3d/winegstreamer及两种PE架构Wine libc++/C++ABI最终构建通过。源码/脚本实质问题经独立复审修正，未运行/安装新引擎、未升级游戏裁定；证据见engine/porting及engine-r-v1-bootstrap-20261018.json。接续为同步/macOS loader/WoW64成组迁移；HY2仍等待用户明确磁盘就绪后再预约独立VM准备。

最新见research73：四批均真实关闭，余准备2999秒/测试3600、无pending；同原pin内网通道和Windows正常Job资源查询成功，尚非kernel/完整watchdog验收。资源不足以按当前方案创建VM：Hyper-V未安装，C/D空闲约27.3/5.0GiB。用户选择清理空间，已置busy保护其使用；就绪前仅推进Mac。R v1现有四项源码迁移及WinMM语义差异记录在engine/porting；旧源码准备结果不作新引擎运行通过。

用户已确认恢复后HYP“已登录，画面和按钮正常”，补本轮实际显示/按钮/登录状态证据；不再请求同一项。新验证码挑战、完整更新与游戏会话仍独立留项，不由已登录推定。HY2下一依赖仍为明确请求主体/模拟附件真实状态→context捕获/锁定/释放→权限检查，K2不能替代整组。

用户明确批准准备新增60分钟并结算旧31秒超额，已实际原子记账。首批180秒原pin SFTP在8.162秒超时，无native任务/VM/驱动/桌面动作，已真实关闭；余准备3389秒、测试3600、无pending。见14最新节；已询问电源/地址变化，答复前继续Mac引擎主题工作，保留原顺序、不重复连接或旧基线。Windows独立环境/原生控制仍未验收，自动化仍关闭。

## 2026-10-18 全面源码恢复及自建引擎接续（检查点72）

用户已明确全面恢复，A/B/C/D及所有配套源码/验证材料从修复快照344148a恢复到主线；恢复前ref和原分支保留。主线release App/CLI/Bridge构建与签名检查通过，实际UI重开及既有Steam保留见research72。之前“等恢复指令”条目均为历史，不再阻塞源码推进。内核实验候选已恢复，Windows原生验收/默认配方/游戏裁定仍各自独立；Windows准备0和旧pending不自动结算/扩额。

重读00/01/02/05/09/13/14后，保持HY1→HY2→HY3→HY4/HY5及柚子社全系/三款国服Windows本地目标。HY1余项聚焦登录/验证码/更新和恢复后入口，不重跑无变化模型/Win32/WMA/mixer基线。自研R v0已在用，02“当前Highball”是旧状态；按原v0 Steam通过后的安排，现在推进R v1主题队列/固定源码输入，P-3余项沿用带符号引擎。Engine A仍按00/P3的2027年6–8月与平台闸门推进，不新增Epic或远控调度平台。

R v1首步已有源码交付：固定Wine11.18实际commit、清点5配方/21补丁主题与依赖，首个preflight补丁源码迁移及zero-fuzz字节核对通过；见engine/porting。仅源码准备、未构建或运行v1，不升级游戏裁定或原生验收状态。

## 2026-10-18 K2源码修复与真实Wine定向验证（检查点71）

[research71](../research/71-k2-owned-reference-runtime-20261018.md)：0017–0020补真实指定process主令牌的引用/释放、manager归属/对象身份、失败回滚和公共DDK声明；109模型、6破坏变体、14文件重建通过。最终32/64真实Wine各420项0失败（别名/零到一、两线程并发、明确夹具异常、关闭所有child句柄后引用保活），两架构门禁及混配spawn前拒绝/0spawn、真实服务/进程/job清理通过。核心与验证夹具复审问题已修，旧弱证据/失败均保留。native协议1810必须配套模块/EnginePolicy精确pair，不部署正常引擎，不解除门禁。已发现隔离源码缺口有修复，不将本机通过等同原生Windows契约、HY2完成或真实三游戏可玩。

原HY1→HY2→HY3→HY4/HY5保持。Q1–Q5/ADR007/K1/K3已有61–69证据；本轮K2源缺口补齐。接续按[分组恢复范围](../QUARANTINE_RESTORE_CANDIDATES.md)保留用户“等指令恢复”；真正Windows kernel仍依赖独立环境及既有预算pending/准备0的人类决定，不转用测试额度、不自动改账或回连。常用App/引擎/存档/下载/账本保持，无Actions或定时；已有游戏/Win32/WMA/mixer基线不重复。

## 2026-10-17 K2契约与提示证据纠正（检查点70）

[research70](../research/70-k2-contract-and-refusal-evidence-20261017.md)：不能由历史某个访问替换提案被拒推断整个K2禁止；用户新提示仅通用文案、无错误码，当前近期工具均成功，确切分类未知。K2释放半边0017已实际实现/32与64模块链接及反汇编确认、3项精确委托模型通过；取得接口仍未实现，K2不计完成。只读自身公开API观察排除零权打开路线，固定Wine测试也期望拒绝；当前token伪句柄限当前进程且不可复制，不代替指定目标。没有修改访问检查、恢复0010或新增私有访问通道。继续原对象引用/真实归属核对，普通API权限边界、隔离、预算/门禁不动。

## 2026-10-17 K1/K3 实际运行与失败清理（持续检查点69）

隔离源码4e226f6及[research69](../research/69-kernel-object-runtime-and-failure-repairs-20261017.md)：两项新确认P2由0015/0016修复（CLOSE借用对象未配对释放；IOCTL OOM别名重复释放/旧输入泄漏），精确函数故障负对照及修后3/12路径通过。最终32/64实际Wine通用对象/回调/关闭竞争各1560项，共3120项0失败；服务及本批进程/job真实清理，模块重编译和队列6文件重建匹配。正常路径/公开ABI不变，未替换原生server、不涉及token或K2运行，不冒称Windows kernel。退休0010旧候选README已纠正。只在隔离分支，主线未恢复/Windows与Actions0；K2既有平台拒绝、独立Windows对照和原预算pending保持。原HY顺序及目标不变，不将源码/本机证据记为整批完成。

## 2026-10-17 特殊快捷方式与完整创建（持续检查点68）

[research68](../research/68-shortcut-entry-runtime-20261017.md)：在aab2970相同release源码下，Unicode/CP936链接及保存项各真实启动/重开，6次实际guest参数/cwd/env/退出37一致；产品完整创建win7_64/revision2正例及本批清理通过。没有重建无变化产品，不冒称UI点击/Windows Shell/kernel/游戏。恢复候选的固定文件摘要、组间依赖及真实未完成项见[恢复范围](../QUARANTINE_RESTORE_CANDIDATES.md)；源码仍隔离，下一实际发布需用户明确恢复A范围，不能自动整包合并。原HY顺序、K2既有拒绝、独立Windows及原机时pending保持；已通过不无变化复跑。

## 2026-10-17 创建与手动安装停止交接（持续检查点67）

隔离源码aab2970与[research67](../research/67-creation-and-manual-installer-20261017.md)补齐四个新瓶子入口的预约前登记/初始化取消/刷新与安装交接，手动EXE/MSI接入完整DWORD和共享停止。真实负例Kill0后regedit/winecfg两次复活且创建CLI0；最终同门控后0次后续spawn、创建CLI1且无成功输出，清理通过。19项Swift/3组、5项手动服务实际Wine、release/严格签名通过；只读复审两项P2（停止至删除锁区间、全局install忙标记）均已修，范围内无新P1/P2。不是GUI点击/TCC/原生kernel/游戏验收。常用App/账本保持、Windows/Actions=0、隔离未恢复、定时关。继续原HY1特殊快捷方式参数与guest cwd的实际证据，不在此检查点结束任务。

## 2026-10-17 安装退出与共享停止（持续推进）

检查点源码3f55e9c及[research66](../research/66-installer-exit-and-shared-stop-20261017.md)：完整DWORD判定/打包来源、MSI最小引号、诊断归属、共享取消/锁内最后检查、GUI刷新与自动启动交接及XPC输出解除均有实际修复。38定向Swift/15命令/8原生XPC/24采集器/10配方/2种Stop通过；不提升Windows内核或游戏评级。继续原A03/L6的新瓶子初始化、创建到安装和手动安装入口，不在组件检查点结束工作。主线未恢复、原预算及定时关闭保持。

## 2026-10-16 断线/重连/多目录隔离收尾（前次交付）

源码c9a1931与[research65](../research/65-quarantine-observation-closure-20261016.md)：CLI退出后解除观察并保留程序、GUI跨连接独立容量、多资料根冷启动三项P2已修。3自有子进程/5原生XPC/4多目录AppKit项及真实产品GUI→Wine断线/新命令/ps通过，复审范围无剩余P1/P2；无警告release/严格签名完成，三组件与真实运行字节相同，未重跑无变化基线。精确私有LS路径缺席与首次清理误判分开保留。原命令/GUI派生/性能关键循环保留，未替换常用App或恢复隔离；K2此前工具拒绝未实现、Windows独立kernel/预算结算、隐私/正式签名/游戏验收仍待。没有Windows、Actions或定时恢复；原HY顺序和接续点保持，整批不能计全部完成。

## 2026-10-16 真实产品运行续修（前次交付）

隔离源码提交731267a，初次交付时未推送/未恢复；[research64](../research/64-product-runtime-repairs-20261016.md)记录已修复跨资料根进程归属、真实停止/启动竞态及旧0008首次waveOutOpen锁循环。18项定向测试和release构建/签名通过；真实产品GUI→Wine的参数/cwd/env/退出37、ps归属、正常及启动期停止/重开均有实际回执，PE32/64各40次GDI绘制/像素匹配与静音音频缓冲完成，候选模块实际加载。三项P2独立审查发现均已修复，复审范围无剩余P1/P2。停止软期限并非硬上限（实测正常13.18秒/启动期6.76秒），窗口发布不等同无遮挡视觉、静音不等同音质、原生PPID不等同TCC；真实游戏/隐私及正式签名仍待。生产App/安装引擎/存档/Windows账本不改、定时仍关。K2此前工具拒绝及Windows独立kernel/机时未闭合，整批不能计完成；所选实现恢复仍待明确指令，原HY顺序/原神下载/既有游戏验收保留。

## 2026-10-16 保留原能力的隔离续修（前次交付）

用户要求尽可能坚持原代码、性能和效果优先。已在隔离分支实施ADR-007 CLI→认证XPC→GUI→既有WineRunner，原29条命令/参数/cwd/进度/输出/退出码/等待保留；控制命令有独立容量，断线不重放。候选初稿10项审查缺口及真实冷启动路径别名故障均实际修复；15项命令测试、1项路径身份、23项原生XPC和2项真实CLI冷/暖夹具通过，release打包/三组件runtime签名通过，独立复审无P1/P2发现。见[research63](../research/63-quarantine-xpc-repairs-20261016.md)，源码bb096da。夹具不是产品Wine/TCC/Windows kernel/游戏验收；这些仍待，K2工具阻断未重试/未计完成。常用App/引擎/账本不改、实现未恢复，原HY顺序/原神下载和既有游戏验收保留，定时仍关。当前剩余范围不能再概括成“整批没有问题”。


## 2026-10-15 隔离内核续修（当前优先）

用户指出上轮仅交付Q1–Q5不足。已补修K1/K3（1a919a8）：递归锁/稳定句柄/错误及异常清理、对象头对齐；313断言与6破坏变体、100双线程交错及旧ASan负对照、i386/x64模块链接、6文件补丁重建通过，见[research62](../research/62-quarantine-kernel-repairs-20261015.md)。K2替换被工具自动安全审查阻断，未改措辞或转交重试，原0010撤出候选保留拒绝稿；撤回不是忠实实现，整批不能标完成。XPC/原生对照仍未完成；主线实现、常用App/引擎/账本不动，无Windows或扩额，自动化关。原HY顺序、原神下载及61接续点保留。

## 2026-10-15 隔离修复交付及接续点（前次部分交付）

用户已授权修复research60确认的问题，未解除隔离或授权Windows新增机时。修复在独立分支`codex/quarantine-fixes-20261014`，预算1aa7639、快捷方式/扫描02b62e3、资源/打包bccd03e；Q1–Q5及相关边界修复和验证见[research61](../research/61-quarantine-fixes-20261014.md)。18预算组、32 Swift项、31打包检查及独立复核通过，最终隔离包release构建/严格签名成功；真实App/引擎/游戏/账本未改，原隔离ref保持。内核生命周期/主体/异常、ADR007与native验证仍未闭合，不记为全部问题或游戏兼容完成。

原队列保留HY1当前首装/标准与Retina/常用按钮及入口环境证据；特殊参数/guest cwd、登录验证码/完整更新和长期尚待。HY2有原生参考构建/Win32对照，没有kernel运行结果；HY3及三款本地会话未完成，原神下载保留。恢复所选HY1组后完成受影响回归，再推进HY2→HY3→HY4/HY5；不整包合并、不重做已通过基线、不扩建支持平台。内核候选不启用；Windows准备0/测试3600/原pending不变，research59追加提案尚未执行，自动化继续关闭。以下各检查点按历史保留，以本节和61为当前状态。

## 2026-10-14 代码隔离（当前优先指令）

用户要求北京时间2026-10-13 14:00之后的代码全部隔离、等指令恢复。024ab36/11a7167/84c4498/eecba4f保留在codex/quarantine-after-20261013-1400；主线代码还原374980e，原较新本机构建产物已保留到私有隔离目录，旧App恢复并保持关闭。详见[隔离索引](../QUARANTINE.md)。后续开发、Windows准备和验收暂缓；不得根据下文早期继续授权自动合并或恢复隔离内容。目标/原HY顺序保留，用户新指令决定接续范围。

用户随后授权深入审查，结果见[research60](../research/60-quarantine-code-review-20261014.md)。已确认4项恢复前功能/集成问题及1项P3异常处理缺口；内核候选有改善但生命周期/主体及native条件仍缺。方向未实质换路，支持工具偏重、验证债务及ADR007旧偏差须纠正。只交付审查与离线证据，未恢复或修复实现，当前仍等待用户新指令。

## 2026-10-11 原队列恢复（当前）

2026-10-12继续授权：[research/51](../research/51-hy1-working-directory-20261012.md)收尾HY1显式工作目录的跨入口传递，纠正try?静默丢失和绝对盘符/点映射，Spawn准备失败检查补齐；CLI/App构建、帮助和debug打包完成。真实guest cwd/入口与视觉仍待验，当前Wine窗口工具timeout，下载状态已询问，答复前保留当前会话。目标/原HY順序保持，定时PAUSED、Windows预算pending不改变；未使用新测试/Windows/Actions或子代理。

2026-10-12用户要求关闭定时发送：现有cider heartbeat已设PAUSED并实读确认，不自动恢复/替换定时方案；此前ACTIVE描述按历史保留。项目目标/原HY順序保持。当前代码ab09122已推送；总体审查27、近期静态自审49/50与构建证据有效，尚不能宣称完整运行验收。下一关键工作是控制HY1必要收尾范围、完成真实入口/首装验收后推进HY2原生kernel/context依据；HY3及三游戏会话仍待，安装辅助代码不计为游戏本体兼容进度。

2026-10-12后续：[research/50](../research/50-hy1-install-detection-20261012.md)修正安装检测的空条件、缺失DWORD当零、目录当文件和文本子串当注册表键四类静态缺口；校验复用于数据接纳、49整图预检及直接检测。CLI/App及debug打包签名成功，没有安装或测试验收，完整退出状态链仍待；路径/注册表支持边界、取舍和回退见50。继续原HY順序，不提升阶段或门禁；账本本机实读仍准备0/测试3600/原pending。

2026-10-12：[research/49](../research/49-hy1-install-preparation-20261012.md)继续HY1安装可靠性：RecipeInstaller已接入整图预检/明确循环失败，静态错误在本安装器下载或前缀修改前报告；共用PEHeader及显式退出码准备/有界读取接口已实现。CLI/App构建与debug app签名成功，没有测试/运行验收/Windows操作；准备接口没有默认调用、伴随工具没有bundled，原退出码忽略问题仍未闭合。取舍/对抗性静态审查/回退见49。原HY順序和阶段缺口保持，45的超额预约仍pending；Mac锁屏不妨碍可执行的源码工作。

持续Mac交付：research/47补自动环境档案的真实选择记录并在spawn前重算，research/48新增完整Windows退出码候选/解码器（x64/i686编译，未运行/未接入默认安装）；App/CLI及debug app打包通过。首次安装的退出状态忽略缺陷仍待完整链修复，不能低字节猜MSI结果。用户要求不停推进/锁屏后继续，已有同一heartbeat改每小时推进Mac；Windows窗口/预算/未结算阻断保持，不复跑旧基线或在未验证时提升HY阶段。原HY順序保持。

Mac执行检查：[research/46](../research/46-hy1-shortcut-arguments-20261011.md)按原HY順序修正快捷方式参数尾解析（空参数/Tab/反斜杠引号/NUL），App/CLI构建及debug app打包签名通过、旧包保留。源码/自审不等同真实运行；HY1仍待特殊参数/Retina/完整入口及首次安装显示，HY2原生kernel/context、HY3闭环和三款会话仍未完成。没有Windows操作/Actions或额外代理，45的过额预约保持pending。

19:41最新检查点：[research/45](../research/45-rdp-public-and-control-handoff-20261011.md)已按用户空闲消息解除busy，公网严格SSH真实认证/标记通过、专用账户启用原生读回。桌面/输入未验收，截图展示/返回内容不一致并最终0x204；已结束隧道/客户端，无项目/VM/驱动/主动锁屏。300秒外层观察330.987秒，真实回执被拒，预约pending、准备0/测试3600；不能继续Windows或改账，Mac工作不依赖此项可继续。用户新增Mac锁屏后继续后台工作、控制结束不主动锁屏要求已记入45/14；最终Windows解锁仍待证据，原HY順序保持。

最新：用户批准同一笔+5分钟准备并明确主账号正在使用Windows。追加已记账，准备上限4500秒/测试3600秒，余准备300秒/测试3600秒、无pending，新额度未用。Mac确认专用凭据绑定完成；user_busy=true阻断新Windows预约，包括在场例外，等用户明确空闲再使用这笔限于首次桌面/截图/输入验收的额度。没有重连、Windows请求或重复增加授权；原HY順序保持。

专用账户用户已报告启用，最后人工预约已结算；准备0秒/测试3600秒，无pending。Mac新凭据用户名已填，密码/添加/保存交人类，未重连。追加5分钟准备仅待批准提案；不能先执行Windows操作。RDP屏幕/真实输入、native watchdog、独立kernel仍未验收，原HY順序不变。

用户明确请求专用管理员账户：CiderReference已在Windows创建并核对管理员/RDP成员，但保持禁用等待用户设置密码；不声称它支持多路桌面。见plan/14新节。最后60秒准备人工密码交接预约c5b7763d-dca0-4ab5-a87d-a2c52411049c pending，余准备0/测试3600，尚未执行启用或重连；先收用户读回并真实结算，原HY顺序保持。

最新状态：用户保存新身份后网络认证证据已通过（同时间4624类型3/NTLM/目标SID匹配、RCM1149），桌面连接立即报0x5被另一个连接断开；屏幕/点击仍未验收。正在核对ToDesk/其他连接/本机操作是否争用，不凭错误码指定程序。240秒预约已实际关闭/结算，余准备120秒/测试3600秒、无pending。下一重连须有争用条件的新信息，HY顺序不变。

最新RDP认证检查：窗口读取恢复后，本轮真实“凭据无效”对应两条Windows4625/SubStatus0xc0000064，提交的名称未匹配Windows账户；先纠正账户身份，尚未验证正确账户密码或桌面。本轮240秒准备已真实关闭/结算，余准备360秒/测试3600秒、无pending。Mac空白添加凭据表单交人类按真实微软账户填写；不在身份未纠正前重连、不放宽NLA，HY顺序保持。

18:06后新检查点：用户重启Codex后窗口读取仍失败，本机崩溃报告确认SkyComputerUseService的SIGTRAP/Swift数组断言；不是新Windows认证结果。先请人类退出并重新打开Windows App到电脑列表，检查脱离凭据页后的读取。未开Windows连接或消耗追加额度，准备600秒/测试3600秒、无pending；HY顺序保持，详见research/44末节。

最新授权：用户已在Mac Windows App保存并绑定凭据，明确批准Windows准备再增加10分钟；追加授权已记录，原扣费不动，余准备600秒/测试3600秒，无pending。CUA读取凭据管理页时native pipe断开，重建会话未恢复；当前未消耗新增Windows额度。需恢复客户端窗口读取后，先核对实际用户名/认证失败，再验收RDP屏幕；不能用后续超时弹窗否定先前人工报告的凭据无效。原HY顺序不变，详见research/44最新节。

最新接入：[research/44](../research/44-windows-trusted-channel-20261011.md)确认LAN严格pin/公钥远程命令、SFTP与Windows三份SHA256一致、临时文件清理；Public有效True/Block/True。Mac Windows App窗口定位失败，需人工打开主窗口，RDP/native watchdog/独立kernel未验收。余准备660秒/测试3600秒，无pending；原HY顺序保持。采集器补实际MSI服务映像与有效FW诊断，Mac仅解析通过。以下旧网络检查点按历史保留，以账本和44为准。

当前用户来源输出为独立工作站、只应用本地GPO、PartOfDomain=False；下一方案为未配置的localhost/Public明确创建AllowInboundRules=True，备份原值/保护状态后刷新回读，Windows未执行。来源查询已结算，新180秒准备pending，余准备960秒/测试3600秒；见research/43当前末节。SSH/无人值守/游戏仍未接通或验收，HY顺序保持。

Windows本地修正回执：Public有效AllowInboundRules仍False，前120秒准备已结算；覆盖来源尚未确认，下一60秒只读来源预约pending，余准备1380秒/测试3600秒。见research/43最新节；未重复失败探测或绕过策略，HY顺序保持。

接入最新检查点：[research/43末节](../research/43-windows-tun-and-lan-diagnostic-20261011.md)已取得Windows服务/监听/规则及物理回程快照，当前主要嫌疑为AllowInboundRules总开关。仅当前接口配置的受保护修正已准备/解析，待人工执行及有效状态回读，尚无可信SSH或无人值守环境。前只读预约已结算，新120秒预约pending，余准备1440秒/测试3600秒；以下旧额度是历史检查点，以账本和该节为准。HY顺序不变。

用户确认本轮柚子社问题已经处理，明确要求回到原待办。恢复 **HY1 → HY2 → HY3 → HY4/HY5**，从保留的检查点继续；不重建EWDK或重复已通过的Win32/WMA/mixer基线。柚子社视频有效帧、重复冷启动与长期可靠性作为后续质量回归保留，不再占用当前优先级。

HY1先补齐现有r2启动器的1×/2×显示及入口验收；用户确认当前正常、没有下载/更新并允许必要测试。HY2继续忠实token/context依赖与独立Windows内核参考环境，已有原生构建/Win32对照有效但不能替代kernel结果。Windows代理新增信息为Clash Verge，TUN具体配置待核对；不重复旧端口探测或改全局代理。预算仍准备1920秒、测试3600秒，无pending。Goal工具仍返回原Goal的paused状态且没有active恢复接口，聊天按本次恢复指令推进、现有heartbeat同步恢复原队列，不另建重复Goal。

后续检查点：[research/41](../research/41-hy1-retina-and-access-resumption-20261011.md)记录r2 Retina开启的完整截图与恢复关闭/96DPI重开，以及GUI→launcher→HYP/CEF实际三项环境继承。静态显示通过，真实Retina点击/完整入口仍待；原队列继续。Windows首页确认Verge2.2.2/Mihomo1.19.3/服务模式，TUN页待回传；180秒只读准备预约pending，余准备1740秒/测试3600秒。[research/42](../research/42-token-locking-dependency-audit-20261011.md)共享token锁提案的哈希/关键链已由父代理抽查，尚非运行时或kernel验收。

接入新快照：[research/43](../research/43-windows-tun-and-lan-diagnostic-20261011.md)已取得真实TUN参数（GVisor、auto-route on、strict-route off等），不认定为根因。新Mac局域网/ARP路径线索下首次pin准备仍未收到宿主密钥，无认证/Windows任务；120秒预约已结算，代理未改。当前60秒只读服务/监听/FW/回程JSON交接pending，余准备1560秒/测试3600秒，先收新证据再决定修正，不重装或重复旧拨号。

## 2026-10-11 柚子社快速跳过卡死（本轮已验收，历史过程）

用户要求先记录并搁置原HY1–HY5推进及Windows接入/参考环境待办，优先修复《魔女的夜宴》按住Control快速跳过一段时间后卡死、只能退出的问题。原目标保留，原路线待用户后续恢复；此修复直接服务柚子社全系目标。当前《千恋＊万花》有相同故障仅为用户推测，分别复现/验收，不能标为已确认同一根因。

冻结检查点：HY1已有r2坐标/用户顶部交互证据，显示比例与完整入口回归待做；HY2原生exe/sys构建及同一EXE Win32对照已完成，kernel/KMDF/token-context运行时仍待做；HY3许可闭环、HY4/HY5本地游戏会话未完成。WindowsSSH已安装/本机响应与MacDIRECT有证据，公网TCP拨号超时；原生限时执行器尚未部署，Mac隔离9项夹具通过。Windows额度保留准备1920秒/测试3600秒，无pending，修复本机游戏时不占用Windows主力机。

当前优先项：柚子社稳定性及Steam/Cider共有启动路径。已修复魔女Control快进卡死，继续完成启动反馈及Steam间歇失效定位，然后单独核对千恋＊万花、视频有效帧和可靠退出/重启。原队列保留检查点，Steam登录前缀不复制启动。

首轮诊断：用户确认Mac鼠标正常、卡死窗口已退出；旧游戏日志为空。新独立瓶子无法使用现有Steam客户端，未取得故事场景，已清理；Wine宿主窗口自动化仍超时。已请求用户在原环境复现并保留挂起进程，后续取全线程等待/调用栈。根因和修复尚未完成，见 [research/39](../research/39-yuzusoft-control-skip-hang-20261011.md)。

后续启动阻塞已恢复到真实游戏进程：中文AppID2458530目标正确，旧Steam正常退出请求未处理；存档备份后重启原瓶子，自动登录与游戏跟踪记录恢复。诊断级seh日志过密，暂停快进复现，先依据用户当前游戏状态恢复正常日志环境；原Control卡死尚未修复。不得把这一临时重启恢复计为柚子社稳定性验收。

最新完成：真实挂起栈及媒体状态确认WMA DMO耗尽时遗留INCOMPLETE，qasf在stream_cs内空转、游戏主线程停止媒体被阻塞。Cider0007修正状态清理；本机增量候选`cider-cx26.3-r1-wma1-x86_64`只替换32/64 WineGStreamer PE，其他引擎文件与原r1哈希一致。原引擎/前缀快照保留，原瓶子切换、普通日志恢复。两种架构各32项空输出及真实WMA→PCM/耗尽检查均退出0，用户长时间Control快进确认不再卡死。此项✔，不扩大为全部柚子社或全部视频正确性。

| 当前项 | 已取得证据 | 剩余工作 | 状态 |
|---|---|---|---|
| 魔女Control快速跳过 | 真挂起栈/零长度遗留标志、原r1独立失败、新引擎32/64输出与耗尽通过、用户长按Control确认可用 | 持续观察后续版本与场景 | ✔ |
| Cider启动反馈 | 真正app进程确认、120秒提示和重复请求抑制；并发复核四项已修正；魔女正常退出后再次启动、千恋启动时资料库/详情反馈与真实进程对应 | 超时/并发故障注入、长期回归 | ◐ |
| Steam与Cider间歇启动失败 | PE64音频枚举/pipe fatal现场；0008及32/64检查通过；用户Steam入口报告、Cider魔女交互/两次正常退出/一次同客户端重开通过 | 多次冷启动、长期可靠性与其他版本/游戏 | ◐ |
| 两款独立Control/交互/退出重开 | 魔女2458530/build11913959、千恋1144400/build9212004用户分别确认画面/声音/按钮/Control可用；各两次正常退出和一次同客户端暖重开，四次退出码0、云上传OK | 持续观察后续场景/版本，不覆盖其他游戏 | ✔（本轮范围） |
| 视频DMO与长期可靠性 | 引擎共用修正；通用图32次seek/Run/Pause/Stop无阻塞；两款上述游戏场景通过 | 目标解码器有效帧、重复冷启动/长期会话；不能用通用图替代像素证据 | ◐ |

具体收益：消除已确认的WMA空转/媒体停止锁死；代价：本机候选新增两个编译模块及原瓶子一次停止/升级。验收已包括真实数据耗尽及用户场景；回退由切换前缀快照/原r1承担。独立对抗性审查通过机制，提出的内容/架构检查已补齐WMA部分；视频像素、长期Steam稳定性继续保留缺口。记录与限制见 [research/39](../research/39-yuzusoft-control-skip-hang-20261011.md) 和元数据证据。

启动反馈评审纳入当前执行：扫描缓存不能作新启动确认、消息需代际归属、整瓶停止需清理pending、超时需基于观察。四项及停止回执覆盖已实施/复核，运行反例待验证。Steam取证已在独立无账户Sleep夹具验证同位数i386附加/栈/脱离，继续只依据真实失效现场决定内核运行配置修正。

后续Steam现场已取得：当前客户端为PE64；主线程等回复，IPC线程在mixerOpen的捕获格式首项11025Hz/mono8bit枚举，继而pipe fatal。0008将真实wave格式查询延后到需要mask的接口，并修正元数据完成发布；旧单/并发mixer均20秒超时，新32/64并发/mapper/部分input metadata/真实output及HWAVE caps均退出0。原瓶子已切换组合r1-wma1-mm1，WMA两架构回归退出0，Steam自动登录/IPC恢复。游戏入口仍未观察到新进程，当前需用户检查Steam实际弹窗/启动选项；这项保持◐，不得以音频修正覆盖剩余启动证据。新限度与回退见 [research/40](../research/40-steam-audio-enumeration-stall-20261011.md)。

13:10后入口复测：用户报告Steam游戏可启动/操作/有声音；该次生命周期未被扫描独立捕获。剩余等待已取得KickingOtherSession/ShowInterstitials日志，属于Steam确认阶段，不能归作音频阻塞。CUA实际Cider启动于13:11:57被Steam接受，13:12:07游戏创建、13:12:08Completed，Cider正确显示“已开始运行/运行中”，原Steam实例未重启。当前等待这轮真实画面/声音/Control及正常退出回执，再核对重新启动；长期与其他游戏范围仍为◐。不自动结束另一设备会话，详见research/40最新节。

后续用户确认“正常，已退出”：魔女画面/按钮/声音、Control及正常退出通过，13:36:25退出码0、13:36:28云上传OK。Cider状态返回可运行；原Steam实例未重启。13:37:02再次请求，13:37:09新游戏创建、13:37:10Completed，Cider显示运行中；重开实际窗口/交互回执待返回。下一顺序为收齐这一回执→单独核对千恋Control/退出重开→视频有效帧及后续可靠性，不恢复已搁置的HY/Windows队列，不把24分18秒进程存活当作持续快进时长。

暖重开已验收：用户“重开正常，已退出”，13:39:29退出码0、13:39:38云上传OK，同一Steam实例保持。魔女本轮交互/快进/两次正常退出/一次暖重开通过，长期仍◐。已依序启动千恋App1144400/build9212004，13:40:05新游戏、13:40:06Completed且Cider反馈正确；当前等千恋独立剧情Control/交互/退出回执，不能把它预先写成修复通过。

本轮最终验收：千恋用户“千恋正常，已退出”，13:42:25退出码0、13:42:29云上传OK；再次Cider启动13:43:04→新游戏13:43:08→Completed13:43:11，用户再次确认正常退出，13:43:57退出码0、13:44:01云上传OK。两款交互/Control/各两次退出和一次暖重开均通过，同一Steam实例保持、两款现已退出。当前继续视频DMO有效帧与后续可靠性，原HY/Windows队列不恢复。范围见research/40，按键时长未测量，不据此宣称千恋旧版同根因或所有游戏已兼容。

## 2026-10-06 目标与执行修订（原阶段已恢复，检查点保留）

- 最终目标包含柚子社全系，以及原神、星穹铁道、绝区零 Windows 国服的本地适配。三款分别验收登录、可操作场景、图形/音视频/输入、更新和重新启动，细则见 `09-hoyoverse-games.md`。
- 工程和产品约束允许依据证据复议；每次具体取舍记收益、代价、证据、验收与回退。允许考虑的候选路线不会自动变为已采用方案。
- 默认主代理自己完成调研与代码；仅超大任务使用子代理，先开 1–2 个范围明确的独立项。主代理复核整合，实质变更做对抗性审查。
- 原神下载完成由用户确认。已只读确认：米哈游瓶子内有 `YuanShen.exe`、`YuanShen_Data`、`HoYoKProtect.sys`，本地 `config.ini` 为 `7.1.0`、`channel=1`、`sub_channel=1`、`cps=mihoyo`。这次没有校验全部游戏包或运行游戏，游戏可玩性尚未验证。

| # | 下一项 | 交付与验收 | 状态 |
|---|---|---|---|
| HY0 | 三款安装与环境基线 | 按游戏记录渠道、版本、引擎、安装状态；原神为第一份实际安装基线 | ◐（原神 7.1.0：7777 个清单项存在且大小一致，主程序 MD5 符合本地清单，Wine 路径 FOUND；完整资产哈希/另外两款待做） |
| HY1 | 米哈游启动器的显示与重启 | 先完成 L5 顶部遮挡、L6 真正停止/重启，复核 L3 所有入口的 profile 生效；登录交互单独验收 | ◐（r2坐标/1×既往交互、Retina完整截图与off→on→off起停；GUI/bootstrap/HYP及五个helper实际env匹配；快捷方式参数解析已修正/构建，真实特殊参数、Retina点击/完整入口回归仍待） |
| HY2 | 通用 Windows API 与驱动契约 | 按具体契约复核 K1；实现、Windows 对照、引擎补丁和失败行为各有证据 | ◐（原生exe/sys均0警告/0错误；原始JSONL/EXE哈希已核对；同一二进制在隔离r2的5快照/25 Win32检查一致；kernel执行、token/context运行时修复待做） |
| HY3 | 适配验证与启动许可的闭环 | 当前门禁、版本环境 Verdict、未来验证通过后的正常启动使用同一证据；详细缺口见 09 | ◐（已说明下载完成与运行支持分别判断；固定 deny 与版本环境证据的真正闭环待实现，见 research/26） |
| HY4 | 原神本地端到端验收 | 忠实兼容验证通过后，从官方启动器登录并进入可操作场景，验证图形/音视频/输入、更新和重启 | ○ |
| HY5 | 星穹铁道、绝区零逐款验收 | 各自建立版本环境证据并完成同等验收 | ○ |

## 2026-10-07 接管审查与 Dock 修复

- 已实施：通用宿主 LSUIElement、备用图标、幂等迁移、引擎级跨进程锁与原子链接替换；真实窗口由 Wine 保留前台晋升能力。7 个已安装引擎已迁移；GUI/CLI 的实际 launch 路径覆盖已有瓶子。无新引擎构建/Actions。
- 完整审查与拟议修正见 [research/27](../research/27-current-code-review-20261007.md)。额外可靠性问题在用户随后授权后正式纳入本表并开始实施；首次审查的“未改代码”是历史状态，当前状态以上述修正表为准。
- HY2 继续交付了 [权限上下文对照规格](../research/28-security-context-baseline-20261007.md)。Windows 对照尚未执行，不能标为 API 修复或游戏可玩。
- Dock/裸 Wine 的自动化读取仍 timeout；元数据/源码、进程观察与视觉验收分别记录。逐程序 shim、Game Mode/TCC 与广泛应用验收未完成。

## 2026-10-07 评审修正正式纳入执行（用户已授权现在实施）

原目标保持：柚子社全系 + 三款 Windows 国服本地会话；原阶段仍按 HY1 → HY2 → HY3 → HY4/HY5。以下是这些目标的可靠性前置修正，不新增 Epic 或其他产品路线。评审发现来自 research/27；实现与取舍记录见 research/29。

状态定义：下表的 ◐ 表示代码已实施并进入构建/整合，尚未完成故障注入和全量应用验收；不会把实现、编译或报告写成实际游戏可玩。

| 评审编号 | 纳入原计划 | 已实施内容 | 余下验收 | 状态 |
|---|---|---|---|---|
| A01 | A2/A7 导入与引擎 | ID/相对路径/锚点验证，安全解包，导入不执行未知 loader | 不可信归档、链接/越界拒绝 | ◐ |
| A02 | A2/补丁管理 | 补丁目标/备份/撤销路径拒绝链接和越界 | 外部哨兵文件不变 | ◐ |
| A03 | 补丁管理/L6 | 原文件先完整备份，持久化事务、回滚与恢复，未恢复启动阻断，提交序号 | 崩溃/磁盘错误；完整撤销顺序 | ◐ |
| A04 | A6 配方/CAS | 固定缓存文件、每次哈希、普通文件验证，流程内复用再验证 | 篡改/目录/FIFO/取消 | ◐ |
| A05 | A2 导入/复制 | 所有副本在初始配置中禁止 Steam，首轮启动项隔离，子进程也拒绝 Steam | 仅以无账户合成启动项验收；绝不运行登录副本 | ◐ |
| A06 | A2 瓶子身份 | UUID + 排他目录创建，只清理本次所有的目录 | 人为碰撞和失败保持 | ◐ |
| A07 | A2/L6 停止/快照 | 停止错误传播，静止后复制，跨入口锁，完整快照才发布 | 停止失败与活跃前缀反例 | ◐ |
| A08 | A2/A7 发布/替换 | 完成暂存后原子交换；旧引擎/备份保留，替换前拒绝活跃 loader/server | 复制/校验/提交失败、启动窗口 | ◐ |
| A09 | A2/L6 配置并发 | 锁内重读/只提交变更；升级、同步切换与生命周期进入同一事务 | GUI/CLI 交错与失败重试 | ◐ |
| A10 | D0/H0 红线校验 | 完成最终覆盖后按最终 target 检查全部 profiles | 创建顺序/覆盖顺序交换 | ◐ |
| A11 | H0/HY3 引擎门禁 | 绑定 r1/r2 实际策略模块及加载链哈希；未知链不执行 | 独立普通父子程序、签名能力通道 | ◐ |
| A12 | A5/L6 会话审计 | spawn 前打开审计目标，spawn 后失败保留 SessionHandle 并提示真实状态 | I/O 失败分阶段注入 | ◐ |
| A13 | D0/L3 数据快照 | UI/catalog/runtime/recipe 同一快照，刷新序号避免迟到覆盖，Data 事件刷新 | 热更新 env/helper/recipe 一致性 | ◐ |
| A14 | L3 Profile | 默认米哈游路径范围、确定性匹配，裸通用名称不自动套档案 | 自定义目录和同名程序 | ◐ |
| A15 | A5 诊断脱敏 | 容错解码、结构化字段/参数/URL 等脱敏，坏 JSON 不原样导出 | 非 UTF-8/截断/未知秘密人工复核 | ◐ |
| A16 | A5/L7 日志预算 | FileHandle 只读头尾，每文件最多 4 MiB | 大文件资源预算；msync 原因仍独立调查 | ◐ |
| A17 | E1/K1 证据维护 | 真实补丁表校正；unreachable 绑定当前审计模型，不作永久断言 | 模式/构建的 Windows 对照与元数据更新 | ◐ |

这些修正收敛后继续 HY1 的真实交互/缩放/Retina验收，再按 research/28 推进 HY2 权限上下文与 KMDF 生命周期。HY3 的正式版本环境证据到正常启动许可仍待实现；当前门禁不放宽。

## 2026-10-07 HY1 身份候选与恢复边界复核

- 逐程序宿主身份实际生成且 HYP 完成主/辅助进程替换；完整路径与唯一ID的 AX 读取仍 timeout，候选源码已回退，见 research/30。未完成视觉、点击或 Retina 验收，不发布新引擎。
- A02/A03/A07 补强：启动与复制共用 PatchState；复制已完成补丁历史，未完成/损坏事务禁止复制；元数据拒绝链接且有界读取/写入，旧记录次序不明确时不猜测撤销。编译/静态状态与故障注入验收分开，仍为◐。
- 根据用户授权写入 `docs/PROJECT_MEMORY.md`，AGENTS 指向接管入口；目标、红线、经验、证据边界与失败方案持续更新。
- HY2 真实 Windows/WDK 参考输出仍缺，未启动新的工作流；保持原顺序与游戏门禁。

## 2026-10-07 用户视觉证据与 Windows 参考接入

- 用户完整截图显示 HYP 顶部/下沿内容完整，Dock 无此前一排灰色占位图标；用户确认拖动可用、缩放不可用。完整按钮/显示比例交互仍待验收，不能缩放先与官方 Windows 版固定尺寸/窗口样式对照，详见 [research/31](../research/31-hy1-user-evidence-and-windows-reference-20261007.md)。
- 用户提供 Windows 参考机并手动接通/打开 PowerShell，实际读取 Windows 10.0.26200.9457、PowerShell5.1.26100.9444、AMD64环境值。复杂输入仍丢字符，已请求复制执行固定提交/哈希校验的只读采集脚本；SDK/WDK/compiler及契约结果仍缺。
- HY2 矩阵 rev2 区分合法 KernelMode 成功、UserMode 检查和输出义务，明确当前 token/context 生命周期为空桩，先处理依赖组；不把当前模型限制写成所有未来架构永久不可能。未改内核二进制、未放宽门禁。

后续：用户已完成固定提交/哈希校验的环境采集，取得SDK26100 Include目录、VS2022 BuildTools17.14/MSVC14.44清单。所查目录缺WDK头文件；推荐独立VS2022 EWDK候选以补齐匹配工具组，尚未下载/启用。目录版本不是QFE，构建不是契约通过，详见 [research/32](../research/32-windows-reference-toolchain-20261007.md)。

获取更新：用户已确认25H2 EWDK的获取/使用，官方ISO约18.63GiB，下载进行中、尚未启用。主令牌引用/释放的上游复用顺序已复核（[research/33](../research/33-token-dependency-reuse-20261007.md)）；context依赖与Windows输出齐备前不改权限返回或游戏许可。

HY1更新：用户将Windows缩放回答明确纠正为“不能改变大小”，与Mac当前行为一致；不强制增加缩放能力。Windows启动器版本未独立记录，按钮/最小化恢复/显示比例和其他程序范围仍待验收，见research/31。

EWDK文件已完成：长度/SHA256和内部版本、WDK头文件、x64构建入口均已记录；远程1000字符传输仍丢10字，哈希失败后未执行。当前需用户将ISO放到Windows并运行LaunchBuildEnv.cmd amd64，确认实际工具；详见 [research/34](../research/34-ewdk-ready-and-input-integrity-20261007.md)。文件交付不等于Windows构建或驱动契约通过。

2026-10-10更新：用户已完成Windows端一致哈希及EWDK启动；截图确认CMD、Platform=x64和镜像内Hostx64/x64的cl文件路径，明确路径调用MSBuild回传17.14.10.27608。初始化/工具版本前置已取得，编译/链接和权限上下文契约参考仍待完成。`where cl`打印匹配后5分钟未返回，根因未定；不再重复全PATH扫描，简单命令每次一行，详见research/34与[初始化字段记录](../research/evidence/ewdk-windows-initialization-20261010.json)。原顺序仍为HY1交互收尾→HY2独立参考工程/依赖实现→HY3许可闭环，未新增测试或调整游戏许可。

## 2026-10-11 Windows 占用与调度修订

用户确认Windows主力机可用窗口为每天09:00–17:00 UTC+8，且与Mac不同局域网；要求累计机时和无人值守安排。当前聊天每天09:00 heartbeat已创建。后续准备最多60分钟、测试最多60分钟累计使用，不每日重置，单批最多10分钟，失败/重试/启动/清理计入，额度用尽停止Windows工作。用户有公网IP但服务未定，优先核对Windows OpenSSH/RDP，Tailscale为备选；连接、屏幕工具可用性和Windows本机watchdog尚未验证，定时任务接通前仅推进Mac。预算、持久账本、连接取舍和验收见 [plan/14](14-windows-test-access.md)。这不改变原顺序，也不承诺两小时足以完成所有内核契约或三款游戏。

后续：Windows独立OpenSSH安装/配置实际成功（脚本体19.92秒，含微软签名/监听核对），Mac官方Windows App及CUA连接配置已准备。最新路由器截图已确认TCP2222映射正确且WAN匹配公网入口；用户Windows回环查询返回真实SSH标识。外网仍没有取得宿主密钥，未认证、未运行参考程序或RDP会话，Windows日志已确认所有接口监听2222，Mac核心日志已确认本次DIRECT公网拨号超时，下一步核对Windows TUN/回程与入站路径，再闭合认证/桌面能力和Windowswatchdog。剩余准备32分钟、测试60分钟；不能把接入工具或回环版本响应当作HY2内核API或三游戏验收，见plan/14后续记录。

## 原队列下一步（早期冻结记录；当前状态以顶部恢复检查点为准）

本轮白天自动化仅推进Mac：plan/14普通CLI限时执行器已实现、交叉构建并完成隔离r2的9项新夹具检查；实验瓶子已停止。Windows原生/嵌套Job/失联/窗口边界和部署仍待接入后验收，未启用无人值守远程任务；没有复跑权限基线、探测公网、触发Actions或使用Windows机时。详见 [research/38](../research/38-windows-cli-deadline-runner-20261011.md)。它是HY2参考准备的一部分，不能替代原生kernel证据。

1. HY1：设置、最小化恢复和拖动后完整已有用户确认；五项入口修正见research/36，继续1×/2×、窗口版本记录和完整入口回归后再一般发布r2。
2. HY2/K1：Win32原始结果/哈希及同一EXE隔离r2对照已完成（research/37）；补齐可加载自有参考驱动的原生环境，获取Se*/Ps*/context数据，再按research/28、33的依赖组和KMDF生命周期实现/留证。
3. HY3：验证证据、宿主预检与引擎策略一致；目前固定 deny 尚未打通。通过后才进行 HY4 原神本地会话，再逐款推进 HY5。

原神当前已确认的障碍是 Cider 自己的兼容门禁；安装路径和关键文件可访问。原“找不到游戏文件”的弹窗/错误码尚未复现，不能将其直接归因为 1260，详见 research/26。

本轮实际源码、对抗性审查、构建边界与新取舍见 [research/36](../research/36-hy1-fixes-and-windows-reference-20261010.md)，原路径审查见 [research/35](../research/35-hy1-launch-audit-20261010.md)。运行时内核实现和游戏门禁尚未改变；代码、原生参考输出与游戏会话各自验收。未触发Actions；原顺序及最终目标保持。

Windows原生更新：用户已尝试r1，客户端编译遇到FIELD_OFFSET有/无符号比较警告（C4018/C2220）并正确停止；驱动及采集未执行。r2已作类型修正，保留边界检查和严格警告，原生重建及API输出仍待回传，见research/36。

后续实际结果：原生r2构建和Win32原始结果已核对；同一EXE在独立r2的5个快照/25个权限检查完全一致。新建实验瓶子发现URL目录尾斜杠误拒，已修复并通过实际创建/运行；详见 [research/37](../research/37-native-win32-and-cider-comparison-20261010.md)。Win32和内核结果分开，未调整保真度矩阵或游戏许可。

## 已完成（截至 2026-09-27 深夜）

对 CrossOver 的对等矩阵（05 §15）：P0 共 29 项，完成 16、部分完成 10；全部 55 项，完成 19、部分完成 10，明确不做 2 项（#43、#55 Epic）。


- ✔ CiderKit 骨架：Core / Schema / Store / Runtime / Bottle / PE / Integration；ciderctl；27 个单元测试。
- ✔ 引擎安装、瓶子创建（64 位 WoW64、区域、字体替换、Shell 文件夹隔离）、换引擎前做 APFS 快照。
- ✔ Steam in bottle：登录、中文界面、商店页、下载；msync 下运行（瓶子级 `SyncMode`）。
- ✔ Cider.app GUI MVP：
  - 资料库（Steam 游戏、开始菜单程序、真实图标与封面）；
  - 实时运行状态、逐个应用停止；
  - 游戏详情；补丁拖放（备份 + 撤销、.zip、.exe 安装器）。
- ✔ 千恋＊万花：从 Cider 经 Steam 启动，云存档同步。

## P0 地基（进行中）

| # | 项 | 状态 | 验收 |
|---|---|---|---|
| E0 | 引擎构建工具链：bison/pkgconf/gettext、mingw-w64 gcc 15.2、x86_64 依赖配方（02）；`engine/toolchain.sh`、`engine/deps.sh` | ✔ | `engine/toolchain.sh` 可从零复现；`x86_64-w64-mingw32-gcc`、`i686-w64-mingw32-gcc` 可用 |
| E1 | Engine R v0 `cider-cx26`：CX 26.3 + Highball 补丁 + Cider 0001–0002，带符号构建（02） | ✔（冒烟 5/5；在复制的 Steam 瓶子里 Steam 登录/商店正常，千恋＊万花可玩；翻译与引擎层预检已验证） | 02 的 v0 验收 1–5 |
| E2 | ~~host-identity 补丁~~：CX 树按 exe 名建 preloader 硬链接（Dock 显示程序名），与“统一身份”冲突；改随 ADR-007 的逐游戏 shim（先做 T4） | — | `lsappinfo` 只看到一个 Cider 引擎身份 |
| E3 | P-3：Kirikiri 标题画面主线程热点（带符号 profile → 修复） | ◐（已定位并消除 GDI 回退，总 CPU 120–150% → 100–115%；剩余为游戏每帧读回与自身合成，见 02 P-3） | 主线程 ≤40% |
| E4 | 对话框字体与 CJK 回退：MS Shell Dlg → 区域的无衬线 UI 字体，常见拉丁字体配 SystemLink；前缀修订版 2，旧瓶子自动升级（`bottle upgrade`） | ✔（Steam 引导程序待下次更新时目测） | Steam 引导程序中文可见 |
| Q0 | 冒烟脚本 `scripts/smoke.sh`（wineboot、cmd ver、syswow64、DYLD 检查） | ✔（7 项：另含 Direct3D 11 与 DirectShow WMV） | 本机全绿 |
| Q1 | P-1 门禁：msync 下 Steam UI 冷启动 20 次 | ◐（`scripts/steam-coldstart.sh` 已写，需屏幕解锁时跑） | 20/20 截图非纯色 |
| D0 | profile/recipe/verdict schema（06）+ 第一批数据：Steam、柚子社 Kirikiri 系列 | ◐（CiderData：Game/Verdict/Profile + 红线 lint，`data/` 随 App 打包；Recipe 未做） | schema 校验 + 红线 lint 通过 |
| H0 | R3 H0：政策、lint、预检、路线卡、国服官方云入口 | ◐（Preflight 内置门控名单 + `WineRunner.launch` 拦截 + 进程扫描兜底 + 路线卡与国服云入口；引擎层 `cider/0001` 拒绝 NtCreateUserProcess 待 v0 引擎验证） | 伪安装预检 50 次拉起 exe 0 次 |
| C0 | CI 工作流（engine-build、app、data），等 GitHub 仓库就绪后启用 | ◐（`.github/workflows/ci.yml`、`engine.yml` 已写） | 工作流文件就位，本机 act 或首次推送验证 |

## P1 → 0.1

| # | 项 | 状态 |
|---|---|---|
| A1 | 对等矩阵 P0（05 §15）：运行命令/另存启动器、带选项运行、打开 C:、winecfg/regedit/taskmgr、模拟重启、结束全部 | ✔ |
| A2 | 瓶子管理：新建/复制/重命名/删除、快照列表与回滚、导出/导入 `.ciderbottle`、从 CrossOver/Whisky 导入 | ✔ |
| A3 | 按瓶子与按程序设置：图形后端、msync、Retina/DPI、winver、DLL override、环境变量 | ◐（瓶子级区域/Windows 版本/引擎/同步/高分辨率模式已完成；按程序覆盖未做） |
| A4 | 未收录安装：识别安装器类型，安装后自动出现在资料库 | ✔（版本资源解析、Inno/NSIS/InstallShield/Burn/7z 识别、语言不符时建议新建对应区域瓶子；`ciderctl inspect`） |
| A5 | 诊断：`.ciderlog`、支持包、Metal HUD 开关 | ◐（诊断包：日志/配置/系统信息，自动去除用户名；`ciderctl diag`；HUD 未做） |
| A6 | 应用目录：Recipe + Verdict 浏览、一键安装（CAS 下载、sha256、镜像） | ◐（Recipe v1 子集 + 执行器 + 安装页目录；Steam/VC++ 已实测，EA/战网/米哈游启动器未实测；Epic 配方已下架，见 00「不做清单」第 5 条；镜像未做） |
| A7 | 首次运行引导：Rosetta 检测、引擎下载、GPTK 的 D3DMetal 导入 | ✔（引导页：Rosetta 安装、按引擎索引下载并校验引擎（GitHub Release）、推荐安装 Steam；`ciderctl engine download`） |
| G1 | D3DMetal 导入器（用户自带 GPTK） | ◐（导入、签名与架构记录、逐文件哈希、界面入口；运行时接入待有 GPTK 后实测） |
| G2 | DXMT 作为组件（0003 补丁 + 组件目录） | ◐（DXMT 已内置进 v0 引擎并实测：`tests/graphics/d3d11-triangle.c` FL 11_0、600 帧 124 fps、0 次呈现失败；作为独立组件覆盖未做） |
| M1 | GStreamer 内置 + 视频冒烟（Kirikiri/WMV 开场动画） | ✔（`engine/bundle-gstreamer.sh`：32 个插件 62 MB，仅 x86_64；`tests/media/dshow-play.c` 实测 MPEG-1 与 WMV 经 DirectShow 播完） |
| L1 | 其他启动器：EA、Battle.net、米哈游启动器（带预检）；Epic 不做 | ◐（**米哈游启动器国服已端到端实测**：下载→安装→启动→界面完整渲染，见 L2；EA/战网未实测；Epic 配方已删除，05 §15 #55） |
| L2 | 米哈游启动器（国服）实测 | ◐（2026-09-28，bottle-ca8f + `cider-cx26.3-r1-x86_64`：安装与渲染通过；初次白屏由 Highball 0007 + `DXMT_ALLOW_CROSS_PROCESS_SWAPCHAIN` 的 profile 热修复测通过。2026-10-06 用户确认原神下载完成，登录/验证码/更新完整流程仍待验收；顶部遮挡和可靠重启见 L5/L6，游戏本体未验收） |
| L3 | Profile 在启动路径生效 | ◐（`9558ecf` 已改为 `BottleStore` 持有 `CompatDB` 并传给所有 `runner(for:)`；`WineRunner` 按 exe 名注入 env，显式 `--env` 优先。CLI 恢复渲染有历史证据，应用/快捷入口/启动器子进程的完整复测纳入 HY1） |
| L5 | 部分自绘客户区被宿主 visible 裁切 | ◐（真实 HYP client.top=82、r1 visible.top=112；本机 r2 的 0003–0005 修复后 visible/Cocoa.top=82，跨进程 DXMT 根内原点 (0,0)。动态 NC 同步 P2 已补代码；点击/缩放/Retina 完整验收待做。米哈游瓶子已快照后切换，r2 未一般发布，见 research/26） |
| L6 | 瓶内程序的「已在运行」与可靠终止 | ◐（AppLifecycle + 精确 prefix/显式 helper 归属 + 出生时间/当前宿主原子身份信号 + 观察退出；应用内瓶子操作串行、配方可取消。40 项本地检查通过；实机 HYP 重复启动主 PID 不变，重启旧主/辅助进程退出后产生新主 PID。外部 CLI 并发锁、裸 Wine 窗口自动化与完整渲染待验收，见 research/25） |
| L7 | 长期运行的 msync 与日志资源预算 | ○（历史启动器日志 30.76 GB，末段 node memory pool exhausted；需独立复现对象回收/池耗尽与日志增长，不能把旧日志直接作为本次白屏根因。保留原始日志，见 research/25） |
| L4 | Wine 程序的 macOS 应用身份（`org.cider.winehost`） | ◐（真实 Unix loader + 0006 保留 bundle；2026-10-07 通用宿主改为 agent，避免服务/辅助进程默认占 Dock，补幂等迁移与锁/原子替换。7 个引擎已迁移；AX/截图 timeout、逐程序身份/Game Mode/TCC 与完整视觉仍待验收，见 research/27、05 APP-14/T4） |
| K1 | K 线 ①：内核 API 保真度矩阵与逐契约修复 | ◐（历史矩阵标签按模式复核；KernelMode 权限 TRUE 有微软契约依据，不能统一改失败。2026-10-07 权限上下文 Windows 对照规格已写，见 research/28；Windows 输出、运行时 API/KMDF 实现仍待做） |

| R1 | 0.1 打包：签名、公证、DMG、Sparkle（需要 Developer ID） | ○ |

## 等用户处理的事

- ~~GitHub 仓库~~：已建立 https://github.com/CervantesHallo/Cider，CI 通过；引擎以 GitHub Release 发布。
- Developer ID：签名公证 DMG（R1）。
- 可选：从 Apple 下载 Game Porting Toolkit，用来验证 D3DMetal（G1）。

## 约定

- 每项做完：实测 → 更新本表 → 必要时更新对应计划文档。
- 启动器、下载、审计矩阵、API 修复与游戏本体分别记进度；API 矩阵写了目标处置不代表引擎已经按该方式执行。
- 需要用户动手的事（账号、密码、购买、系统设置），做到那一步再请用户处理，其余自主推进。
