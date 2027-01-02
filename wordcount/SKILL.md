---
name: wordcount
description: 统计一个文本文件的行数/词数/字符数（纯本地，无网络）。
version: 2026-05-31
scripts: [wordcount.py]
fs_read: [skills/wordcount/, sample.txt, out/]
fs_write: []
network: false
timeout_seconds: 10
---

# Wordcount

## When
需要快速得到某个文本文件的行/词/字符统计时。

## Steps
1. 用 `run_skill_script` 执行 `wordcount.py`，参数是目标文件路径。
2. 把脚本输出作为统计结果汇报。

## Output
- lines / words / chars 三个数字。
