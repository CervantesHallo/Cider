# 独立 HYP 诊断瓶准备

接续 [160](160-hyp119-targeted-stop-20261107.md) 的指定瓶停止和 [161](161-obsolete-pe-object-cleanup-20261107.md) 的空间清理。本项采用全新专用诊断 ID 与 prefix，只从 152 保留的未运行快照准备文件和配置。真实 HYP 执行继续使用独立准入门。

## 已采用的取舍

旧诊断的换入、恢复和整实验 GUI 停止流程不适用于同时运行用户 Steam 的私有环境。采用独立 namespace 后，晚到请求仍指向该专用路径，减少旧 prefix 恢复与未知 actor 的交叉风险。原 149／152 及 D1／D2 记录继续独立保留。

代价包括新 bottle ID／路径这一观测条件、COW 元数据和后续写入空间，以及异常时保留专用目录的成本。结果单独记账。源历史 binding 只有计数，当前字节身份由新的完整清单建立。初始空间要求为 25278944204 字节，包含 20 GiB 余量、2730365900 字节源逻辑体积及 1 GiB 增长和证据预算。

准备验收要求全部源成员前后身份与 SHA 一致、136 个 1.19 静态文件匹配已限定账本、2129 个克隆文件各为独立单链接 inode 且目标摘要相同、207 个下级目录和 4 个原 drive symlink 完整。clonefile 失败即终止准备。配置最后独占发布，仅改变 ID、名字、创建时间和创建者，随后以 Swift 类型读回。任何未知状态都保留原 ID、路径和配置，关闭执行门并停止使用该 namespace，后续清理或复用须另有证据。

## 源审边界

首轮独立审查发现文件检查后替换中间祖先目录可漏检。修正版在文件和链接验证后再次核对全部目录身份及成员集合，并在配置发布前最后完整复核。16 项随附检查和两项祖先替换拒绝回归通过，旧版两个错误接纳控制保留，独立窄复审通过。[修正版源审](/Users/cervantes/Cider/out/hyp119-disposable-prefix-20261107/independent-source-review-v2.json)

四个原 drive symlink 按原字节保留，准备器仅操作链接本身。`c:` 指向本瓶 `drive_c`，原 `d:`／`d::` 映射和 `z:` 全宿主视图继续作为声明的基线条件。准备器没有建立主机文件访问隔离。后续程序入口仍单独限定。

唯一一次实际准备返回 0，用时约 13.72 秒。源前后完整清单摘要相同，2129 个文件、2730365900 字节、207 个下级目录及 4 个链接全部核对通过。新 prefix 的 inode 为 13645458，配置为独立单链接、0600，实际摘要匹配发布回执。Swift `BottleStore` 类型读回通过，配置仅有四个指定字段改变，目标瓶空闲且 server 未运行。[准备结果](/Users/cervantes/Cider/out/hyp119-disposable-prefix-20261107/prepare-v1/result.json) · [父方类型读回](/Users/cervantes/Cider/out/hyp119-disposable-prefix-20261107/parent-typed-readback.json)

独立终末复核逐项检查全部 2340 个源／目标成员及元数据、目录身份、链接和 inode 独立性，并对 12 组文件实际核对摘要。原 Steam 三项保护摘要匹配，共享 GUI／Steam 六项身份键保持，终末空间符合余量要求，三道门关闭。准备过程没有执行 Wine 或启动 CLI，真实 HYP 继续等待独立准入。[独立终末复核](/Users/cervantes/Cider/out/hyp119-disposable-prefix-20261107/terminal-review.json)

接下来先在已有自有夹具瓶验证 guest 观测器的正常启动、ready／ACK 与 done／ACK 生命周期。HYP 的实际角色、失败现场和调用栈继续各自留待验证。
