# 本机 Cider 更新与 R v1 性能试用

按用户要求从本机主线增量重建了 App、CLI 和 XPC bridge。Release 构建及签名检查通过。常规 App 发布到 `/Applications/Cider.app`，项目原 `out/Cider.app` 同时由构建入口更新。原 App 存在独立备份，二进制匹配历史保护摘要。[安装回执](/Users/cervantes/Cider/out/r-v1-user-trial-20261106/apps-installed.json) · [原 App 备份](/Users/cervantes/Cider/out/backups/Cider-20261106-211924-L1gquP/Cider.app)

常规 App 继续读取原资料目录，打包 CLI 实际读到两个原有瓶子，磁盘上有九个已安装引擎。两个瓶子的前缀和用户注册表仍存在。首次交接将私有试用窗口放到前台，用户随即发现原来的内容没有显示。已打开常规 App 并读回原资料。此后试用窗口由用户主动从独立入口打开。[常规资料读回](/Users/cervantes/Cider/out/r-v1-user-trial-20261106/regular-profile-readback.json)

clean R v1 的四个核心摘要仍由原私有 App 和准确引擎路径准入。常规 App 保留生产策略。打包 CLI 经原私有 GUI／XPC 显式创建了一个名为「R v1 性能试用」的新瓶，确认为 clean R v1、`zh_CN.UTF-8` 和 64 位前缀，初始化完成。原私有瓶配置和注册表摘要比对通过。试用入口指向该私有 App 和资料目录。[试用瓶回执](/Users/cervantes/Cider/out/r-v1-user-trial-20261106/trial-bottle.json)

首版启动器的 AppleScript 编译资源在执行后发生变化，与签名清单不符。独立审查发现后，使用固定原生启动器替换，签名和实际文件摘要已独立复核。新版本轮止于静态验证，用户调用时才打开私有窗口。[试用入口](</Applications/Cider R v1 性能试用.app>) · [替换回执](/Users/cervantes/Cider/out/r-v1-user-trial-20261106/native-launcher-installed.json)

独立试用的收益是实际运行已验 clean R v1，且原资料保留。成本是用户需要为试用瓶单独选择负载，工程诊断也需避开正在使用的私有运行时。回退可继续使用常规 Cider，原 App 备份已保留。已验证的同步、窗口与媒体场景各有独立证据，完整 M1、游戏性能和失败现场根因仍待检验。HYP 后续先在自有进程夹具核对 guest/native 身份映射，避免依赖会被重写的 native argv。[离线夹具提案](/Users/cervantes/Cider/out/r-v1-user-trial-20261106/hyp-owned-thread-fixture-proposal.json)
