# Steam 更新终末与非等待子进程回收

接续 [166](166-steam-update-preparation-20261113.md)。Steam 两项缺陷、真实 HYP、完整 M1 和性能仍未完成。

## 已验证事实

官方更新准备 v2 的 bootstrap 新增内容依次记录下载完成、展开、提交更新、清理、“更新完成，正在启动 Steam”和 Shutdown。之后的受控快照没有到达客户端窗口元数据。父方在私有 Wine 进程已为空后中断剩余 watcher；主进程实际 exit 130，没有 result.json，不能记为控制器通过。原 finally 实际完成指定瓶停止、两次空观察和引擎配置复原，独立终末审查逐项核对了命令终末及原三项保护摘要。

该轮 Wine 日志末尾包含一条 `nested exception on signal stack`。它没有独立时间戳；不能据此确定与更新退出的顺序、原始异常、模块或根因。当前日志也不能证明所有原生 PID 已消失：初始 root 曾仍为私有 GUI 的已退出子进程。没有对该 PID 进行等待或信号操作，也未获得合格的退出码读取。

更新后四项客户端文件内容已重新固定，不能与旧版本混为同一对照。随后一次新启动的 CEF 日志报告 BuildID `1794424036`，旧记录为 `1792618285`。这次采样因首次观察到精确路径 `C:\Program Files (x86)\Common Files\Steam\SteamServiceTmp.exe` 而被严格角色检查拒绝，发现该服务后即进入收尾；result 为 false，复原及保护核对为 true。它既不证明新客户端失败，也不证明黑窗已修。

## 单独完成的回收修正

源检查发现成功返回且调用方不等待退出的会话遗漏了直接子进程回收。新增 `Spawn.reapInBackground` 复用现有串行回收器，并在命令行 Steam 启动／安装、普通非等待运行、GUI 启动／重启、瓶子工具／命令及临时 Steam shutdown 请求返回后转交所有权。等待运行、安装器及低层 launch API 继续保留原有等待所有权。无新增信号、启动环境或预检策略变化。

收益是收集这些直接子进程的退出，减少 GUI 存活期间的僵尸进程；代价是这些本来就不等待的调用不保留退出结果。验收包括真实原生探针 exit 0、相关五项测试全部通过、GUI 与 CiderCommands 调试构建 exit 0、源码策略及 diff 检查通过，并完成独立源审和运行证据审查。没有发布或替换任何 App。

测试包含真实 attached exit 37 与后台子进程最终 ECHILD；短睡眠测试存在宿主调度时序限制，kill(pid, 0) 单独不能区分存活进程与僵尸。非法 selector 的拒绝由显式源码 guard 保证。该修正不覆盖 spawn 后至返回句柄前的既有取消／错误缺口，也不是 Steam updater、黑屏或库按钮的已验证修复。回退可撤销这次六文件修改，不触碰瓶、游戏或存档。

## 下一步

为新客户端首启动登记上述已观察的精确临时服务路径，保留其他角色和清理约束，并将客户端观察预算单独改为 120 秒；候选须经独立审查后才运行。继续从 derived-image 像素及窗口证据定位黑窗，之后复现库内启动／安装按钮，再接回 HYP 原顺序。不重复下载更新、不复跑已完成的生命周期任务。

主要原始材料位于 `out/steam-bugs-20261111/steam-update-preparation-v2/`（执行原件、终末日志、独立中断审查和父方核验）、`steam-client-after-update-preparation-v1.json`、`stage-runtime-v8/run-c0e9de9930c546479a2c9e1e024b5d5a/`，以及 `out/nonwait-reaper-20261113/`（原生探针、五项测试、App 构建和独立审查）；具体内容摘要见 [证据索引](evidence/steam-update-terminal-reaping-20261113.json)。历史材料和补丁输入未改写。
