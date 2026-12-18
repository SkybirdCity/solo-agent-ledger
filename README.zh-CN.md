# Solo Agent Ledger

**零依赖双账本 + 任务锁协议：彻底解决多窗口 AI 编程助手“换窗失忆、越聊越卡、并发撞车”。**

[English](README.md) | 简体中文

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB.svg)](pyproject.toml)
[![零第三方依赖](https://img.shields.io/badge/外部依赖-0%20个-2ea44f.svg)](#)
[![Agent Skill](https://img.shields.io/badge/Agent%20Skill-SKILL.md-orange.svg)](SKILL.md)

---

## 为什么做这个小工具？

用 AI 干真实项目时间一长，几乎人人都会碰到三个烦心事：

- 对话窗口聊太久，上下文越来越重、响应变慢；
- 换一个新窗口接手，前面定好的规矩和进度全忘了，得自己当人肉搬运工重新交代；
- 同一个项目同时开两个窗口干活，一不留神互相覆盖文件、甚至撞车部署。

其实管 AI 跟带实体团队一模一样，根本不用折腾重型框架——在项目根目录放死两张极简 Markdown 账本，再配上显式任务锁就全稳了：

```text
你的项目/
├── PROJECT_STATUS.md    # 项目总账本：线上现状、不可碰的红线、已完成节点、下一步
├── TEAM_SYNC.md         # 多窗口互通板：当前执勤窗口、任务锁表、阶段交接记录
├── AGENTS.ledger.md     # 直接贴进 AGENTS.md / CLAUDE.md 的 4 条极简规矩
└── .solo-ledger.json    # 本地原子状态文件（用于 CLI 拦截并发锁冲突）
```

---

## 快速上手（纯 Python 标准库，零外部依赖）

```bash
git clone https://github.com/SkybirdCity/solo-agent-ledger.git
cd solo-agent-ledger
pip install -e .
```

### 1. 一键初始化双账本（支持中文 / 英文模板）

```bash
solo-ledger --root /path/to/your-project init --name "我的项目" --owner 阶段1 --lang zh
```

把生成的 `AGENTS.ledger.md` 里那 4 条规则粘贴进项目的 `AGENTS.md` 或 `CLAUDE.md` 即可生效。

### 2. 日常加锁、交接与体检

```bash
# 批量改代码或发版前先拿锁（其他窗口再拿同名锁会直接报错拦截）
solo-ledger lock deploy --owner 阶段1 --note "线上发版"

# 任意窗口随时查当前状态与持锁人
solo-ledger status

# 干完立刻释放锁
solo-ledger unlock deploy --owner 阶段1

# 窗口聊重了果断新开接班，留清交接记录
solo-ledger handoff --from 阶段1 --to 阶段2 --note "第一阶段上线完成"

# 体检：检查是否漏建账本或有忘记释放的锁
solo-ledger doctor
```

每次 `lock` / `unlock` / `handoff` 都会自动同步刷新 `TEAM_SYNC.md` 里的表格，人眼和 AI 都能直接读懂。

### 3. 运行自测

```bash
python3 -m unittest discover -s tests -v
```

---

## 开源协议

MIT License © [Skybird City](https://skybirdcity.com)
