# 自有进程 guest 角色字段读取验证

接续 [157](157-hyp119-owned-thread-identity-20261107.md)。Phase B 保留已验证的线程句柄到 native PID 映射，在两个自建 x64 子进程上增加对 guest `ImagePathName` 和 `CommandLine` 的有界读取。父进程预设启动参数作为合成角色真值，子进程自身的 `GetCommandLineW` 只用于启动约定检查。

观测句柄新增 `PROCESS_VM_READ`。无该权限的独立查询句柄须读失败；每个 UTF-16 字符串连终止符最多 8192 字节。读取核对 PEB、参数指针、normalized 标志、长度、溢出、区间、终止符和两次内容一致性，并在前后确认同一活动句柄身份。原字符串、指针和环境不写入回执，结果只保存独立字段匹配、读取稳定性和合成角色。[guest 编译回执](/Users/cervantes/Cider/out/hyp119-owned-role-fixture-20261107/compile-receipt-v1.json)

两次 x64 构建逐字节一致，31 项 guest 离线检查通过。host 沿用 157 已审的描述符、inode、期限和 ACK 流程，仅增加角色证据字段和协议标识，14 项离线检查通过。运行器复用准确的、空闲的原自有夹具瓶，拒绝把用户 Steam 试用瓶作为目标。最终源码和编译产物通过独立准入。[host 等价核对](/Users/cervantes/Cider/out/hyp119-owned-role-host-20261107/host-offline-equivalence-v1.json) · [独立源审](/Users/cervantes/Cider/out/hyp119-owned-role-runtime-20261107/review-bindings.json)

唯一实际运行返回 0。两阶段地图仅 phase 改变，所有角色读取布尔值均为 true，角色与父进程预设一致。权限不足读取被拒绝，解析器负例通过。guest 的地图、ACK、join 和退出后旧绑定拒绝计数各为 2。两次 native 出生、UID、精确 Wine inode 和摘要相同，最终两个 native PID 均为 ESRCH，目标瓶两次完整清单为空。用户 Steam 保持在独立瓶内，原 Steam 三项保护摘要匹配。三道执行门关闭。独立终末复核已接纳本次受控范围。[实际结果](/Users/cervantes/Cider/out/hyp119-owned-role-runtime-20261107/run-v1/result.json) · [独立终末复核](/Users/cervantes/Cider/out/hyp119-owned-role-runtime-20261107/runtime-terminal-review.json)

此证据验证了自有进程中的 guest 字段读取。新增读取权限及固定 x64 布局是代价，后续每个实际观测对象仍需单独绑定。当前解析器只识别夹具的精确启动语法，真实 HYP 的进程发现、Chromium 参数解析和角色归属继续各自验证。下一项先在同一自有夹具测试受限发现与角色分类，再接入失败现场。
