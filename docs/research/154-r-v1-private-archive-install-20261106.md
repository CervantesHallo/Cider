# R v1 私有归档安装与默认选择验证

[153](153-r-v1-isolated-binary-assembly-20261106.md) 的归档通过打包 CLI 提交给真实 GUI／XPC。测试使用原私有 App 的独立副本、新的资料目录及不同 XPC 标签。39 项 App 内容和模式匹配，副本签名验证返回 0。该副本复用旧测试 App 的私有偏好域，终末核对其摘要保持一致。[App 副本回执](/Users/cervantes/Cider/out/waitall-mac-clean-20261106-archive-install/app-copy-binding.json)

独立源审复现了终末余量、宿主元数据符号链接及 XPC 归属三项问题。修订版在读回和清理后分别复查余量，拒绝链接形式的宿主元数据，验证活动任务的标签、配置路径、程序及参数后才执行定域清理。脱离或不明提交状态保留现场。18 项独立离线用例通过。执行前实际可用 28144300032 字节，要求 26765372752 字节，含 20 GiB 保留。[初版拒绝](/Users/cervantes/Cider/out/waitall-mac-clean-20261106-archive-install/source-review-v1-rejection.json) · [修订版独立准入](/Users/cervantes/Cider/out/waitall-mac-clean-20261106-archive-install/source-review-admission.json)

唯一安装请求返回 0。独立资料目录仅安装同一 ID 的引擎。安装后 4807 个普通文件与冻结摘要一致，其余一项是按产品逻辑更新的 manifest，`source` 精确指向新归档和摘要，其余语义字段保持，包括 `default_eligible=false`。原目录和内部链接核对通过，宿主新增两个精确硬链接、三个相对链接及相关元数据。安装后无瓶子或 Wine 派生审计。[实际安装回执](/Users/cervantes/Cider/out/waitall-mac-clean-20261106-archive-install/install1-v1/result.json)

常规清理确认私有 App 退出、两次空观察、对应 XPC 任务注销及无暂存残留。四项受保护摘要匹配，两道安装执行门关闭。安装收尾后，另用现有私有 App 构建的 CiderCore、CiderSchema 和 CiderStore 对象链接只读探针，在实际安装目录调用 `EngineStore`。默认选择按预期拒绝，显式 ID 查找成功。探针只调用存储接口，无新建瓶子请求。独立终末审查核对布局、抽查字节并复核探针绑定。[只读默认选择探针](/Users/cervantes/Cider/out/waitall-mac-clean-20261106-archive-install/default-engine-probe-binding.json) · [独立终末复核](/Users/cervantes/Cider/out/waitall-mac-clean-20261106-archive-install/install1-v1-terminal-review.json)

当前证据覆盖此非默认归档的私有安装和直接默认选择检查。重复安装、取消和完整 M1 仍有各自的验收。下一项 HYP 取证继续按 [152](152-hyp119-main-reconnect-20261106.md) 处理失败侧角色与调用栈。
