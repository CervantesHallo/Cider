# R v1 全新 Steam 与《魔女的夜宴》试用准备

用户要求保留原 Steam 瓶、游戏和存档，在现有 R v1 性能试用瓶全新安装 Steam，并在需要登录时通知。按 [97](97-storage-cleanup-and-coordinator-checkpoint-20261025.md) 的清理边界，确认 [154](154-r-v1-private-archive-install-20261106.md) 的安装验证环境已经退出且无瓶子。只清理了其中可从归档重建的验证引擎，实测可用空间从约 24.24 GiB 增至 26.20 GiB。保留两份逐字节相同的归档、原始回执、安装后 manifest、四个核心文件和宿主元数据。154 的该安装目录自此作为历史证据使用。[清理回执](/Users/cervantes/Cider/out/r-v1-steam-galgame-20261106/storage-cleanup.json)

通过原私有 App 的 GUI／XPC 在指定 clean R v1 试用瓶提交一次 `launcher.steam`。试用瓶起初没有 Steam，安装命令返回 0，目标 `steam.exe` 已存在。原 Steam 瓶配置、注册表和游戏清单摘要复核一致。采用同一试用瓶正常启动 Steam 客户端，首轮更新由 Steam 自己完成。[安装回执](/Users/cervantes/Cider/out/r-v1-steam-galgame-20261106/steam-install.json) · [启动回执](/Users/cervantes/Cider/out/r-v1-steam-galgame-20261106/steam-launch.json)

按原《魔女的夜宴》中文版 Steam AppID `2458530` 的清单大小选择 90 个游戏文件，共 3203561766 字节。以 APFS 独立 inode 克隆到试用瓶，并逐文件核对源和副本摘要。目标目录保留游戏和插件文件，六个额外补丁归档、Steam 账户资料、存档及原 Steam 清单留在原处。90 项与清单字节数一致，具体 Steam depot 内容仍由新客户端校验。独立复核确认路径、清理范围及抽查摘要。[游戏文件回执](/Users/cervantes/Cider/out/r-v1-steam-galgame-20261106/game-content-reused.json)

首次 32 位客户端更新在下载进度到达总量后报告更新主机耗尽并退出。复核实际缓存，SteamGlobal 请求的 19 个包均已写入且 SHA-256 匹配同版清单。确认试用瓶内原进程已经退出后，使用同一正常入口重开一次，沿用原缓存。Steam 自身完成解包和安装，然后启动 64 位客户端的独立更新阶段。[首次更新原件](/Users/cervantes/Cider/out/r-v1-steam-galgame-20261106/steam-first-bootstrap.log) · [缓存核对](/Users/cervantes/Cider/out/r-v1-steam-galgame-20261106/steam-cache-verified.json) · [重开回执](/Users/cervantes/Cider/out/r-v1-steam-galgame-20261106/steam-cache-retry.json)

64 位客户端更新至 build `1792618285` 并通过自身安装校验。默认启动记录了 BrowserReady，但只观察到空标题的 500×500 初始化窗口。试用瓶单独启用已有的 `WINEMAC_EXPERIMENTAL_REMOTE_RENDERER=1` 后，父进程和 browser 的两张受身份绑定图像仍为全黑，原件保留。[默认窗口基线](/Users/cervantes/Cider/out/r-v1-steam-galgame-20261106/win64-default-window-baseline/result.json) · [实验渲染窗口取证](/Users/cervantes/Cider/out/r-v1-steam-galgame-20261106/renderer-optin-window-check-v2/result.json)

Steam 官方将禁用客户端 UI 的 GPU 加速列为 WebHelper 渲染异常的排障方式，并说明会影响 UI 性能。确认当前客户端保留精确参数后，试用瓶的最后一次单变量对照追加 `-cef-disable-gpu`，其余核心、同步和渲染环境保持。随后观察到标题「登录 Steam」的 700×440 窗口，原生出生身份晚于此次启动。当前证据为窗口元数据，账号登录、游戏运行和重复启动可靠性继续分别验收。该配置下出现登录窗口仍不足以单独确定根因。[Steam 官方说明](https://help.steampowered.com/en/faqs/view/6C3E-9504-CC20-AF49) · [独立终末复核](/Users/cervantes/Cider/out/r-v1-steam-galgame-20261106/steam-cpu-ui-runtime-review-v1.json)

用户随后表示先休息并延后登录。客户端留在未登录状态，专用原生试用入口已静态更新为同一精确 Steam 启动配置，等待用户主动使用。游戏文件已就位，Steam depot 校验仍待登录后的操作。[登录窗口读回](/Users/cervantes/Cider/out/r-v1-steam-galgame-20261106/login-window-parent-readback.json) · [试用入口更新](/Users/cervantes/Cider/out/r-v1-steam-galgame-20261106/steam-entry-installed.json)

为满足下一项独立身份测试的峰值预算，另行清理了 153 的可重建组装暂存树，实测再释放约 1.98 GiB。完整成员锁、manifest、provenance、精确核心副本和两份合格归档均保留。153 的重绑定账本路径在重建之前只表达历史现场，当前工作引擎及原冻结树继续保留。[第二项清理回执](/Users/cervantes/Cider/out/r-v1-steam-galgame-20261106/storage-cleanup-stage153.json)
