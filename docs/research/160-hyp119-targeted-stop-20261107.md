# 共享 Steam 运行时的指定瓶停止验证

接续 [159](159-hyp119-owned-discovery-20261107.md)。A／B／C 的自然退出没有覆盖生产 `kill -b` 路径。本项复用同一无账号夹具瓶，用正常私有 GUI／XPC 启动两个自有子进程，在首张地图发布后保留等待状态，再提交一次指定瓶停止。用户 Steam 和共享 GUI 均单独绑定身份。

等待夹具仅将原 C 的 ACK 等待改为 45 秒、子进程等待改为 75 秒。除这两个常量外，源码和规范化 GCC AST 一致，两次 x64 构建字节一致。控制器保留 60 秒方法预算和独立 50 秒安全收尾，不允许重复停止提交。窗口为地图年龄小于 5 秒、实际停止提交在观测后 10 秒内、停止终末在观测后 30 秒内，自然超时不能记作正向停止结果。[编译回执](/Users/cervantes/Cider/out/hyp119-owned-stop-fixture-20261107/compile-receipt-v1.json)

## 已验证的失败与安全收尾

首版源审发现 server 别名拼写错误、启动请求未知终态误接纳、末端空间检查缺口、局部期限检查缺口、终末写入异常路径、PE 二次打开未重新绑定，以及实际提交前未重查期限。修正版本通过 13 项随附和 18 项独立离线控制后才进行实际运行。[独立源审](/Users/cervantes/Cider/out/hyp119-owned-stop-runtime-20261107/review-bindings.json)

D1 在正式停止前的组合检查被拒绝，方法保持失败。当时的启动 CLI poll 与共享身份返回值未保存，现有资料无法区分拒绝分支。独立安全收尾只提交了一次指定瓶停止，返回完整 `stopped` 和退出码 0，启动请求完整返回 137。9 个已捕获 native PID 均退出，原 prefix inode 的 server 锁释放，持瓶操作锁下两次目标清单为空。原 Steam 三项保护摘要匹配，空间余量满足要求。独立复核仅接纳安全收尾。[D1 终末复核](/Users/cervantes/Cider/out/hyp119-owned-stop-runtime-20261107/review-bindings-runtime-v1.json)

D2 只增加组合条件操作数的一次性记录，保留原短路语义和比较条件。实际记录显示启动 CLI 仍在等待，GUI 所有字段一致，Steam 的 PID、出生时间、UID、device、inode 和 SHA 全部一致。唯一差异是系统返回的可执行路径从 `engine/lib/wine/x86_64-unix/wine` 变为 `CiderWineHost.app/Contents/MacOS/wine`。两路径属于已经限定的精确别名，实际同 inode、双硬链接、同 SHA。原字典比较因此拒绝，D2 方法仍失败，独立安全收尾再次完成。[D2 条件记录](/Users/cervantes/Cider/out/hyp119-owned-stop-runtime-20261107-v2/run-v1/pre-kill-condition.json) · [D2 终末复核](/Users/cervantes/Cider/out/hyp119-owned-stop-runtime-20261107-v2/review-bindings-runtime-v1.json)

D2 证明了本次比较拒绝的字段原因。系统为何换用另一条路径拼写、D1 的拒绝分支，以及 HYP 无主窗的根因仍未确定。

## 已采用的观测修正

后续共享身份比较使用 PID、出生时间、UID、device、inode 和 SHA。每次查询仍须先通过精确路径别名、inode、摘要和存活检查，并分别核对 GUI 与 Steam 的可执行文件类别。每次返回的路径原值继续写入记录。此修正沿用既有 reader 的文件身份设计，避免同一合格硬链接文件仅因路径拼写变化被拒绝。

代价是路径字符串不再作为身份相等的必要条件，精确别名集合仍然受限。验收要求真实等待状态、完整停止和启动终末、已知进程退出、server 锁释放、两次目标空观察，以及共享身份、原保护摘要和空间余量全部通过。回退可关闭后续执行门并继续保留失败记录，生产 App 和引擎字节未因此修改。

D3 完成唯一一次正向等待停止控制，controller 返回 0，方法通过。首张地图年龄 0.022915 秒，从观测到停止终末 13.344 秒，总方法约 18.94 秒，独立安全收尾未使用。停止请求完整返回 0，启动请求完整返回 137。9 个已知 native PID 两轮均为 ESRCH，同一 prefix 的 server 锁释放，持瓶操作锁下两次目标清单为空。逐轮原始路径保留，六项共享身份键稳定，原 Steam 三项保护摘要匹配，终末实际空间仍高于 20 GiB，执行门关闭。父方实际读回和独立终末复核均通过。[D3 实际结果](/Users/cervantes/Cider/out/hyp119-owned-stop-runtime-20261107-v3/run-v1/result.json) · [D3 独立终末复核](/Users/cervantes/Cider/out/hyp119-owned-stop-runtime-20261107-v3/review-bindings-runtime-v1.json)

此验收限于该自有等待夹具的指定瓶停止，没有建立全局队列屏障。真实 HYP 角色观测、原 prefix 恢复和完整 M1 各自待验。下一项准备独立的新 HYP 诊断 prefix，并继续审查 guest 角色观测器。
