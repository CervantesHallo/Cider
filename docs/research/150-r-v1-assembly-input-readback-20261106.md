# R v1 组装输入读回与单文件变换

147 将 4808 个冻结输出分为七组，本次先核普通 Wine 组的 1738 个候选。只读核对器固定原来源映射、输入账本和前置协议，逐文件读回大小、模式和 SHA-256。核对路径从冻结映射推导，并拒绝符号链接。独立源审发现，父目录复验与候选文件末端复验的顺序会漏掉一次并发替换。修订后先复验规范父目录，再核叶文件和已打开父目录的身份。10 项随附检查和 4 个独立临时用例通过。[147 来源映射](147-r-v1-assembly-origins-20261103.md) · [核对器复审](/Users/cervantes/Cider/out/r-v1-package-inputs-20261106/wine-install-readback-source-review-v2.md)

实际扫描读回 1648083626 字节。1737 个候选匹配冻结输出的大小、模式和摘要。唯一余项是匹配固定前置输入的 `winegstreamer.so`。扫描完整且直接复制检查退出码为 1，因为该文件需要变换。无差异、缺失或读取错误。独立复核重算了 1737 项规范账本，并跨类别抽查当前源与冻结目标。[实际读回](/Users/cervantes/Cider/out/r-v1-package-inputs-20261106/wine-install-readback-v1.json)

在 HYP 诊断已清理且实际空进程清单通过后，从 257336 字节、0755 的固定当前输入制作独立私有副本。指定工具按原审查方案执行 RPATH 变更、ad hoc 签名和严格验签。五条实际命令均退出 0。变换产物为 277632 字节、0755，SHA-256 为 `b028b32a2271a818fa66eeebacb08b35b39a89342870005740a5c98fe1f37802`，与冻结账本一致。原输入摘要和 inode 核对通过，执行协议已封存，准入已关闭。此证据绑定本轮实际输入和工具，历史输入及历史操作仍待证明。[单文件实际变换独立复核](/Users/cervantes/Cider/out/r-v1-package-inputs-20261103/prospective-transform-runtime-review-20261106.md)

保留 Mono、外部组件和框架三组共 2959 个输出。2969 个候选中有 2963 个精确匹配，覆盖全部 2959 个输出。六个差异均有匹配的替代项，四个框架各有两个匹配候选。核对器保留全部匹配项及两份账本摘要，来源选择仍需写入组装配方。独立源审复现了载荷读取前替换成硬链接的窗口，修订版在同一文件描述符上核定初始身份及链接数，反例读取载荷次数为零。独立终末复核重算两份账本并抽查实际文件。[保留复制读回](/Users/cervantes/Cider/out/r-v1-package-inputs-20261106/retained-copy-readback-v1.json) · [独立终末复核](/Users/cervantes/Cider/out/r-v1-package-inputs-20261106/retained-and-pre-sign-readback-runtime-review-v1.md)

签名组以只读方式核对了 32 个当前前置输入，共 7656496 字节，均匹配历史摘要。冻结账本中对应的签名后输出为 8301504 字节。签名后字节的重新生成仍待独立验证。[签名前输入读回](/Users/cervantes/Cider/out/r-v1-package-inputs-20261106/native-signing-input-readback-v1.json)

托管媒体组已读回 76 个当前框架源，共 121185184 字节，全部取得实际摘要，无读取失败。每个来源的大小和摘要均与冻结目标不同，模式相同。另有一份生成描述符。独立终末复核按冻结映射逐项核定来源并抽查四类实际文件。媒体变换和描述符生成仍待验证。[媒体输入清单](/Users/cervantes/Cider/out/r-v1-package-inputs-20261106/managed-media-input-readback-v1.json) · [独立终末复核](/Users/cervantes/Cider/out/r-v1-package-inputs-20261106/managed-media-input-runtime-review-v1.md)

现有直接复制与单文件重现证据覆盖 4697 个输出。剩余 111 个输出为 32 个签名产物、77 个托管媒体文件和 2 个生成元数据文件。正式组装仍需明确多候选选择、生成步骤和执行时复验。
