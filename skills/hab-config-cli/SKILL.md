---
name: hab-config-cli
description: >-
  用 Home Assistant Builder（hab）CLI 盘点实体、创建自动化/仪表盘/helper 并执行受控运维：先查 guide/schema，再只读、预览、确认、验证。
  触发词："hab 命令"、"CLI 改 Home Assistant"、"批量建实体"、"ESPHome 校验"。
source:
  type: derived
  repo: aahl/skills
  path: skills/hass-builder/SKILL.md
  version: 1.0.0
  updated: 2026-09-15
  url: https://skills.sh/aahl/skills/hass-builder
metadata:
  category: 智能家居
  platform: Home Assistant CLI
  difficulty: 进阶
tags:
  - home-assistant
  - hab
  - cli
  - esphome
---

# Home Assistant Builder CLI

> 把 AI 变成一位不会猜命令参数的 HA 配置工程师：所有写操作都经过 guide/schema 查询、只读盘点、预览与确认四道门。
> 改编自 aahl/skills 的 `hass-builder`（skills.sh 1.8K 安装，2026-09-15 活跃），保留其 `hab` 工作流与风险闸门，按组织安全口径补充验证步骤与中文说明。

## 能力

- **命令自描述**：任何操作前先跑 `hab guide <topic>` 与 `hab schema <command> --json`，不凭记忆拼参数。
- **只读优先与预览**：`list/get/search related` 盘点现状，`--plan` / `--dry-run` 预览变更，再决定是否请求确认。
- **结构化输出**：程序解析一律 `--json`，检查 `success`、`data`、`error.code`、`error.details.suggested_fix`、`warnings`、`partial_result`、`verification_commands`。
- **高风险闸门**：`system restart`、备份恢复/删除、网络配置、集成 reload、ESPHome upload/run/erase-flash、带 `--force` 的删除，必须先取得逐项确认。

## 使用方式

在 Claude Code 中使用 `/hab-config-cli` 调用。

```
/hab-config-cli 盘点所有灯实体并找出没有区域的
/hab-config-cli 用 dry-run 创建厨房运动灯自动化
/hab-config-cli 校验 esphome 配置但不要上传
```

## 工作流

1. **声明安全模式**：回答中先写明本次是「只读 / 仅预览 / 已确认写入」中的哪一种。
2. **建立上下文**：`hab auth status` → `hab capability probe` → 对应 `hab guide <topic>` → `hab schema <command> --json`。首次使用先 `hab guide list` 与 `hab schema overview`。
3. **只读盘点**：`hab entity list --domain light`、`hab entity get light.kitchen --device --related`、`hab search related ...`，不跳过现状读取。
4. **预览再确认**：`hab area create "Kitchen" --plan` 或自动化 `--dry-run`；把预览内容展示给用户，涉及停机/数据丢失/网络/硬件的操作逐项确认，不为便利加 `--force`。
5. **执行与验证**：按 `verification_commands` 或后续 `get/list` 复核结果；ESPHome 的 `build/validate/upload/run/logs` 在 JSON 模式下可能是 NDJSON 流，按事件逐条处理。

大段 YAML/JSON 用 `--file` 或 stdin heredoc，避免引号破坏结构。详见 [references/connection-safety.md](../../references/connection-safety.md) 的工具选择与安全闸门。

## 适用场景

- 批量创建/更新自动化、helper、区域、仪表盘卡片
- 通过 CLI 做实体清单、关系检索与系统健康检查
- 在 CI 或非交互环境用 `--json` 解析 HA 操作结果
- ESPHome 配置校验与上传前的风险确认

## 限制

- 需要可用的 `hab` 与已授权实例；本技能不负责安装 CLI 或创建凭据。
- `--force` 只在用户批准**具体**操作后使用，不用于绕过交互。
- 不替代原生模式审查：生成的自动化仍应由 `/ha-automation-patterns` 过一遍反模式。
- 不处理厂商云账号绑定、固件缺陷与硬件接线问题。
