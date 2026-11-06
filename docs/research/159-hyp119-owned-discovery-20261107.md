# 自有进程发现与角色分类前置验证

接续 [158](158-hyp119-owned-role-read-20261107.md)。Phase C 复用同一空闲自有夹具瓶，增加固定 1 MiB 的同 Wine server 进程快照、完整映像路径检查及新打开线程的归属核对。上限为 128 个进程、1024 个线程和 16 个同名候选。只有父进程预先持有的两个自有子进程 ID 会被重新打开和读取内存。[编译与离线回执](/Users/cervantes/Cider/out/hyp119-owned-discovery-fixture-20261107/compile-receipt-v1.json)

快照布局取自当前冻结 Wine，解析核对记录长度、偏移、对齐、名字区间、唯一 PID／TID 和控制进程成员关系。参数分词沿用已冻结的 Windows 分词函数，仍要求夹具的 `--child` 前缀、nonce 和合成角色白名单。63 项 guest 离线检查包含分词、畸形快照、同名错误目录和权限／清理控制。host 增加受限计数及三个布尔字段，16 项离线检查通过。x64 重建字节一致，源审和运行准入均已独立通过。[独立源审](/Users/cervantes/Cider/out/hyp119-owned-discovery-runtime-20261107/review-bindings.json)

唯一实际运行的两次快照均为 8 个进程、35 个线程、3 个同名候选、5808 字节。同名候选包括控制进程与两个自有子进程。两子进程的完整路径、打开线程归属和既有角色字段核对均通过。地图、ACK、join 与退出后旧绑定拒绝计数各为 2，CLI 返回 0。两个 native PID 最终均为 ESRCH，目标瓶两次完整清单为空，无需指定瓶停止。原 Steam 三项保护摘要匹配，用户 Steam 仍在独立试用瓶。三道门关闭，独立终末复核通过。[实际结果](/Users/cervantes/Cider/out/hyp119-owned-discovery-runtime-20261107/run-v1/result.json) · [独立终末复核](/Users/cervantes/Cider/out/hyp119-owned-discovery-runtime-20261107/runtime-terminal-review.json)

实际读取仅覆盖两个已知自有子进程。错误目录同名进程和畸形快照仍只有离线控制，原始快照和命令字符串未保留，无法独立重放其载荷。新增快照及读取步骤占用观测预算，Wine 特定布局与夹具语法也限制适用范围。真实 HYP 的候选选择、参数角色和失败根因仍待单独验证。

下一项先验证共享 GUI 与用户 Steam 存活时的生产 `kill -b` 指定瓶停止。现有 A／B／C 均自然退出，尚未覆盖该路径。真实 HYP 观测拟采用全新专用诊断瓶，取消旧 prefix 的换入与恢复。该取舍仍待执行准入，收益、代价、峰值预算与未知 actor 的原路径保留规则须先独立审查。
