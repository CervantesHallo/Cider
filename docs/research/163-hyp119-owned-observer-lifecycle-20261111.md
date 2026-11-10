# 自有夹具的观测器生命周期

接续 [162](162-hyp119-disposable-prefix-20261107.md)。本项在已有无账户夹具瓶验证普通 `run` 启动的角色观测器，从 ready／ACK 到输出完成与退出的生命周期。没有启动真实 HYP，也没有重跑此前的 A–D 验收。

## 已验证的结果

唯一实际运行使用原夹具瓶，控制器返回 0，状态为 `owned-lifecycle-probe-complete`。观测器的 native PID 为 61789，前后 birth、UID、设备、inode 与限定 Wine 二进制摘要相同。ready／ACK1 与已刷新的预期负例 JSON／done／ACK2 发布完成，生命周期约 4.754 秒，随后内核查询为 ESRCH。

预期负例使用参数中的 native PID sentinel 1；没有把 PID 1 当作待查的目标。观测记录为 6 个进程、33 个线程、0 个 HYP 候选，`observationCompleted=false` 符合该控制的预期。普通 CLI 的返回 0 只证明启动提交完成，guest Unix 退出码及 ACK2 被 guest 消费没有独立确认。

收尾仅提交一次指定夹具瓶的 `kill`，返回 0／stopped。7 个已知 native PID 两次均为 ESRCH；最终瓶锁内两次目标空观察及 server 锁空闲通过。共享 GUI 身份不变，准入与终末映射的试用 Steam 集合均为空。原 Steam 当前配置、游戏 manifest 和 user.reg 三项摘要匹配。历史 Nov7 的注册表摘要继续原样保留，不能描述 Nov8 使用后的新字节。三道执行门已关闭。

独立审查核对源绑定、生命周期原始记录与终末状态后通过。父方另行读回目标类型状态、共享身份、保护摘要及剩余空间。[实际结果](/Users/cervantes/Cider/out/hyp119-observer-lifecycle-runtime-20261110/run-v1/result.json) · [父方读回](/Users/cervantes/Cider/out/hyp119-observer-lifecycle-runtime-20261110/parent-terminal-readback.json) · [独立终末审查](/Users/cervantes/Cider/out/hyp119-observer-lifecycle-runtime-20261110/terminal-review.json)

## 源码与方法边界

guest v4 修正为观测 5 秒与总计 20 秒截止的较早者。81 项编译后的 mock 控制和独立边界检查通过。截止检查可以拒绝晚到结果，不能抢占单次同步调用或复合元数据 API 段。host 控制器补足 native 查询前的截止检查、真实 CLI 输出解析夹具、跨安全阶段保留的已知进程集合，以及 journal 路径前后身份核对。元数据采集错误不能跳过唯一一次指定瓶停止。

共享进程比较只在每个角色的精确允许路径、inode 与摘要已通过后，使用 PID／birth／UID／设备／inode／摘要六项键。两个合法硬链接路径的拼写变化不再导致身份误拒；原路径仍保留。该比较不证明全局未知进程不存在，也不推断 Steam 窗口或登录状态。[源审](/Users/cervantes/Cider/out/hyp119-observer-lifecycle-runtime-20261110/review-bindings-steam-set-v1.json)

## 空间恢复与取舍

恢复时旧 `/tmp` 源策略检查环境已缺失部分依赖，原因未确定。新的固定版本环境已建立在 `out/tool-envs`，实际占用 336547840 字节，高于此前 256 MiB 的预估；记录保留该偏差。新控制器的源码策略、语法和聚焦检查完成后才执行。

首次 E 准入因可用空间低于 1 GiB 峰值加 20 GiB 余量而拒绝，未启动 guest。随后仅退休冻结清单中的 15 处项目编译模块缓存：4622 个文件均完成逐文件身份／摘要准入、审计与终末缺失核对，实际空闲空间增加 664997888 字节。SDK 的 385 份静态库、全局 clang 缓存、源文件、Products、当前 lab、游戏及存档在此检查点均保留。

已采用项目缓存恢复的代价是未来重新编译的耗时。项目范围允许记录一个精确系统 Metal 编译服务的存在，不能据此声称服务空闲或已建立未来写入屏障；实际成功运行的两次准入快照均未观察到该服务，因此该例外没有在成功清理中使用。其他编译／SourceKit actor、非空句柄或文件漂移继续拒绝。失败时关闭清理／运行门，保留清单和剩余缓存；恢复由后续正常编译完成，不承诺重建历史缓存字节。[缓存结果](/Users/cervantes/Cider/out/storage-audit-20261110/cache-retirement-project-20261111-v1/result.json) · [独立终末复核](/Users/cervantes/Cider/out/storage-audit-20261110/independent-project-cache-terminal-review.json)

## 接续

正常启动生命周期已取得本项限定证据。真实 HYP 的失败侧角色、调用栈和故障根因仍未验证，完整 M1 与游戏性能没有因此升级。按用户新增优先级，先处理试用 Steam 的缺窗／黑屏和原 Cider 库内启动／下载按钮问题，修后完成独立对抗审查，再接回已准备的专用 HYP 诊断瓶。保护原瓶、游戏与存档，不启动登录瓶副本。

本项摘要与源、二进制及回执绑定见 [证据索引](evidence/hyp119-owned-observer-lifecycle-20261111.json)。
