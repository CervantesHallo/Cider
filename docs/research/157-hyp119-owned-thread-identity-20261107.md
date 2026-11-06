# HYP 取证前置的自有进程身份验证

接续 [152](152-hyp119-main-reconnect-20261106.md) 的角色身份缺口。Wine 初始化会改写 native argv，原 `ProcessScanner` 的空字段处理也无法独立证明该边界。本次在两个同映像自有子进程上验证 guest/native 身份映射。`renderer` 和 `utility` 是 guest 夹具父进程预设的合成标签。

冻结 Wine 导出 `wine_server_call`。对持有的子进程初始线程句柄调用 `get_thread_times`，可取得 native PID。来宾侧核对 guest PID、线程及时间，宿主侧两次核对真实 PID 出生、UID、精确 Wine 可执行文件 inode 和摘要。两次确认通过独占 ACK 文件串联。同步权限的线程句柄须被拒绝，退出后保留的旧绑定须被工具拒绝。Darwin 的 `unix_tid` 是任务内 Mach 端口名，本次没有将它用作宿主采样线程标识。

独立源审先后发现源码校验后重开、别名符号链接、逾期查询、目录换址、相同内容替换地图 inode，以及 guest 首次复制句柄失败后丢失等待句柄等问题。修订版使用已捕获源码、no-follow 描述符、固定目录 fd、map／ACK 身份和绝对期限检查。guest 保留清理专用原句柄。13 项宿主离线检查和 6 项 guest 清理检查通过，x64 PE 两次编译逐字节一致。运行器另修复了 pending 漏项、创建状态未知及定域收尾问题。[源码对与运行器独立复核](/Users/cervantes/Cider/out/hyp119-owned-thread-runtime-20261107/review-bindings.json)

Steam 更新结束并停在未登录窗口后，在新建的「HYP Identity Fixture A」瓶中只运行一次。两阶段 map／ACK 顺序通过，两个子进程的 native 出生及可执行身份前后一致。guest 最终回执的地图、ACK、正常 join 和退出后旧绑定拒绝计数各为 2，CLI 返回 0。两个 native PID 均得到 kernel ESRCH，目标瓶两次完整清单为空。原 Steam 的配置、注册表及游戏清单摘要匹配，用户试用 Steam 仍在独立瓶内。三道运行门已关闭。[实际结果](/Users/cervantes/Cider/out/hyp119-owned-thread-runtime-20261107/run-v1/result.json) · [独立终末复核](/Users/cervantes/Cider/out/hyp119-owned-thread-runtime-20261107/runtime-terminal-review.json)

收益是建立了不依赖 native argv 的受控进程映射证据。代价是固定 Wine server ABI、x64 诊断程序和双阶段握手。回退继续使用保留的 149／152 原件。下一阶段只在相同自有子进程上验证有界的 guest ImagePathName／CommandLine 读取。真实 HYP 的角色、等待栈和根因仍待取证，M1 与游戏验收继续分别跟踪。
