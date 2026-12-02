# Code-Assistant

面向个人项目构建、测试、审核和维护的 Agent 工作框架。版本：0.3.0。

## 文件结构

```text
AGENTS.md                     共同规约和加载入口
user/PROFILE.md               用户信息、偏好、长期目标
skills/INDEX.md               技能目录与状态
skills/framework-maintain/    框架维护技能
memory/INDEX.md               长期记忆索引
memory/confirmations.md       技能执行中的逐次确认记录
memory/decisions.md           重要决策与依据
knowledge/INDEX.md            用户知识库与来源目录
batch/README.md               周期任务执行规则
batch/tasks.json              周期任务定义与授权范围
batch/runs/README.md          执行记录规范
docs/WORKFLOW.md              项目开发、验证、审核流程
docs/MAINTENANCE.md           版本、复审、迁移和淘汰规则
docs/ADOPTION.md              新项目接入说明
templates/skill/SKILL.md       新技能模板
templates/PROJECT.md          项目事实与命令模板
templates/MEMORY.md           记忆条目模板
templates/KNOWLEDGE.md        知识条目模板
templates/BATCH-RUN.md        周期任务记录模板
scripts/validate_framework.py 框架基础校验，无第三方依赖
CHANGELOG.md                  框架变更记录
```

## 开始使用

1. 让 Agent 阅读 [AGENTS.md](AGENTS.md)，再按任务加载相应文件。
2. 按需补充 [用户档案](user/PROFILE.md)，未知信息保持待补充。
3. 新项目参照 [接入说明](docs/ADOPTION.md)，填写该项目的 `PROJECT.md`。
4. 新技能从 [模板](templates/skill/SKILL.md) 创建到 `skills/<skill-name>/SKILL.md`，登记到 [技能目录](skills/INDEX.md)。
5. 执行 `python scripts/validate_framework.py` 检查结构与任务定义。

本仓库是可版本管理的规则源，不是后台运行服务。技能发现、规则自动加载和调度能力由接入工具提供；未接入的项目不会自动获得这些规则。周期任务初始均为禁用状态，可先显式请求执行单个检查，再根据实际需要接入调度器。

建议后续优先补充真实项目的构建、测试和审核技能，再根据使用记录调整框架；技术栈未知时不预设命令或覆盖率门槛。
