# R v1 冻结二进制组装来源

[150](150-r-v1-assembly-input-readback-20261106.md) 完成普通 Wine 与保留组件的字节读回。本次从三份已完成的账本重算 4696 条直接复制选择，共 2018478432 字节。四个框架均选择项目保留的预览副本，工具链缓存中同字节的副本各保留为备选。若首选来源失效，须明确重选并复验。六个摘要不匹配的 PE 备选均未选入。独立复核重算全部选择和三份账本，未重复读载荷。[直接复制提案](/Users/cervantes/Cider/out/r-v1-package-inputs-20261106/direct-copy-selection-proposal-v1.json) · [独立复核](/Users/cervantes/Cider/out/r-v1-package-inputs-20261106/metadata-and-direct-selection-review-v1.md)

按 [147](147-r-v1-assembly-origins-20261103.md) 的留存二进制路线，从曾实际运行的私有安装逐文件读回余下 111 项。32 个签名产物、77 个托管媒体输出和两份元数据的大小、模式和 SHA-256 均匹配冻结账本，共 72863944 字节。各文件与冻结树使用不同 inode。109 项只有一个链接，另两项各自绑定私有安装内的精确 Wine host 硬链接。独立复核核对全部 111 项的身份及布局，并对 8 项在两侧实际抽查载荷。签名及媒体变换的生成证据仍单列。[实际读回](/Users/cervantes/Cider/out/r-v1-package-inputs-20261106/retained-binary-copy-readback-v1.json) · [独立终末复核](/Users/cervantes/Cider/out/r-v1-package-inputs-20261106/retained-binary-copy-independent-review-v1.json)

`provenance/assembly.json` 与暂存树外的最终组装回执完全一致。从旧组装回执、最终签名核对和冻结账本投影，也在内存生成了相同的 4529 字节。`manifest.json` 的来源摘要引用该回执，私有安装中有同字节副本。仓库通用生成器的来源字段和序列化与该 manifest 不同，历史精确生成器仍未找到。同 ID 冻结复制可沿用两份元数据，另行生成的元数据须使用新绑定。[元数据独立复核](/Users/cervantes/Cider/out/r-v1-package-inputs-20261106/metadata-and-direct-selection-review-v1.md)

合并 4696 个直接选择、111 个留存文件，以及 [150](150-r-v1-assembly-input-readback-20261106.md) 实际重现并保存的 `winegstreamer.so`，冻结账本中 4808 个普通文件、2091620008 字节均已有明确候选。原私有安装仅作为逐文件来源。下一项是核定独立输出的复制接口，将 488 个目录和 12 个内部链接与锁绑定，并在执行时复验源和目的地。新暂存及归档验收尚待执行。完整源重建、M1 和游戏验收仍分别跟踪。
