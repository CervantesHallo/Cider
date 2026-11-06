# R v1 独立暂存的留存二进制组装

[151](151-r-v1-frozen-binary-inputs-20261106.md) 为冻结包的 4808 个普通文件固定了复制候选。检查阶段按同一锁核定完整复制分区、488 个目录和 12 个内部链接。组装目标固定在新私有运行目录下，并按设备及 inode 检查其父目录祖先。实际反例确认，APFS 的 `/System/Volumes/Data` 路径可以指向同一个受保护暂存目录。[只读合同](/Users/cervantes/Cider/out/r-v1-package-inputs-20261106/frozen-binary-assembly-contract-v1.json) · [合同独立复核](/Users/cervantes/Cider/out/r-v1-package-inputs-20261106/frozen-binary-contract-independent-review-v1.json)

独立对抗审查复现了三项问题。回执可在同步期间被替换，将候选源硬链接到旧暂存中刚替换的文件可绕过初始 inode 快照，已经创建的子目录也可被替换后继续写入。修订版在完成同步后核对回执，在同一源描述符上核链接数和字节摘要，并在组装前后比较冻结暂存文件身份。目标目录记录新建 inode，后续写入及发布复验该身份。组装由内到外同步目录。7 项随附夹具及 2 项独立夹具通过，拒绝版和原件均已封存。[初版拒绝](/Users/cervantes/Cider/out/r-v1-package-inputs-20261106/assembly-source-review-v1-rejection.json) · [修订版独立准入](/Users/cervantes/Cider/out/r-v1-package-inputs-20261106/assembly-source-review-admission.json)

本次只执行一次。准入时可用 33694208000 字节，要求为 24640198312 字节，含 20 GiB 保留。实际复制 2091620008 字节，新树完整读回 4808 个文件、488 个目录和 12 个内部链接。manifest ID、非默认标记及 provenance 引用均匹配。独立终末核对确认所有成员 inode 与原冻结树不同，抽查 12 项候选来源、新树及原树的字节。执行进程返回 0，stdout 与发布回执解析后的 JSON 一致，两道执行门关闭。[组装回执](/Users/cervantes/Cider/out/r-v1-package-inputs-20261106/assembly1-v1/completion.json) · [独立终末核对](/Users/cervantes/Cider/out/r-v1-package-inputs-20261106/assembly1-v1-terminal-review.json)

归档单独准入时可用 31278948352 字节，要求为 26731818320 字节。将锁中的 engine 根路径绑定到新树，成员账本不变，并附上组装证据。沿用 [146](146-r-v1-clean-archive-20261103.md) 的已审归档器，新归档完整流式读回 5309 项，含包根。新归档为 434185456 字节，SHA-256 `3a9830104852d8de2c323a800bf4776bf588f9859ccd6afd635c090cfe1e5198`。独立复核实读两份压缩归档，字节摘要完全相同。发布使用不同 inode，原归档身份保持，临时归档已移除。[新归档](/Users/cervantes/Cider/out/r-v1-package-inputs-20261106/assembly1-v1/archive-from-assembly1-v1.tar.xz) · [独立归档复核](/Users/cervantes/Cider/out/r-v1-package-inputs-20261106/archive-assembly1-v1-terminal-review.json)

本地固定来源和独立输出用于验证同 ID 的冻结字节组装。成本为约 2.1 GB 的新暂存、归档空间及完整读回。任何后续使用仍需核对退出、回执和实际输入，原归档及冻结树可作为回退。下一项是按现有 GUI／XPC 入口验证私有安装及非默认门禁。签名及托管媒体重生成、完整源闭包和 M1 分别跟踪。
