# HYP 1.19 正常主窗的同实例重连对照

[149](149-hyp119-safety-recovery-20261106.md) 取得了无主窗实例的两个只读 CDP 观察窗。第二窗能发现并附加 target，Runtime、Log、Network 和 Page 启用均超时。本次固定一次启动，新增正常主窗的第二连接作为方法对照。无主窗且再现同样四域超时时，候选流程只观察已绑定 HYPHelper 的角色参数。

独立源审发现，同名主窗可来自其他进程，重连期间新增的上下文也可被误计入原启动门。修订版要求主窗标题、PID、出生时间和 Wine 可执行路径均匹配，先冻结原观测的 Wine 日志再重连。两个重连分支均在实际 GET 前重查本地时限。可选角色读取发生中断时，方法记录中断并进入原有清理。15 项随附离线检查及最后一轮 4 项独立边界检查通过。原 reader、门适配器及独立 50 秒恢复保留。[独立源审](/Users/cervantes/Cider/out/waitall-mac-clean-20261106-hyp119-reconnect/reconnect-source-review-v3.md)

现场检查通过后，唯一一次启动于约 75.63 秒观察到绑定的 1280×720 主窗。ScreenCaptureKit 单窗图像显示启动器首页及游戏卡片，两个 renderer context 在重连前已记录。追加观测阶段在窗口清单后约 0.485 秒开始，约 1.00 秒启动第二个 reader。两次连接的启动器 PID 和原生身份一致，各收到六项命令应答，页面检查可用。该次正常实例说明既有六项方法可在换连接后再次获得应答。两个 reader 分别标记 target，原件没有跨连接的页面 ID 对照。

本次启动窗记录 90 个请求标签，全部有完成事件，其中 89 个有开始事件。`DOMContentLoaded` 约在启动后 20.20 秒，`load` 与 frame stopped 约在 29.93 秒。149 的失败窗在 16.73 秒记录 `DOMContentLoaded`，至观测结束未记录另外两项。失败窗未见响应或终态的 35 个标签对应 33 个清洗键，本次正常启动中都能找到相同方法、资源类型及清洗地址的已完成记录。重复键只能成组比较。这些事件说明两次观察的差异，请求实际状态与无主窗的因果关系仍待验证。

常规清理确认 reader、Wine 及私有 GUI 退出，两次空观察通过。父进程另行确认私有运行时范围内的清单为空。原 1.18 静态文件、配置、0600 模式和注册表恢复，四个核心与四个受保护文件摘要一致。执行协议封存，三道门关闭。独立终末审查复核了窗口身份、图像、两次应答和清理。[批次原件](/Users/cervantes/Cider/out/waitall-mac-clean-20261106-hyp119-reconnect/diagnostic1-v1/result.json) · [独立终末审查](/Users/cervantes/Cider/out/waitall-mac-clean-20261106-hyp119-reconnect/reconnect-runtime-review-v1.md)

唯一试验未复现隐藏主窗，失败侧 HYPHelper 角色仍待采集。随后用两个自行启动的本机 Python 短进程验证了 Darwin 参数布局。常规非空首参数完整保留，空首参数会使现有解析错位并读进一项合成环境字段。两个夹具均已退出。后续须先核定目标 helper 的非空首参数布局或采用可区分该边界的取证，才能据此绑定失败侧角色和审查有界栈采集。完整 M1 和逐款游戏验收继续分别跟踪。[本机参数布局夹具](/Users/cervantes/Cider/out/waitall-mac-clean-20261106-hyp119-reconnect/parent-synthetic-procargs-v1.json)
