---
name: home-automation-engineer
description: >-
  家庭自动化 / Home Assistant 技能库：把 AI 变成先查原生能力、再限权操作的智能家居搭档，覆盖自动化原生模式审查、hab CLI 受控配置、MCP 设备控制与 REST 只读诊断。
  用触发器/helper/mode 决策树消除模板反模式，用确认闸门保护锁、报警、备份与固件操作。
  触发词："Home Assistant"、"HA 自动化"、"智能家居"、"MCP 控灯"、"hab CLI"、"HA 诊断"、"实体排查"。
agent_created: true
metadata:
  version: 1.0.0
  category: 智能家居
  difficulty: 进阶
  architecture: superpower
---

# 家庭自动化工程师

> 把 AI 助手变成一位先查原生能力、再限权操作的 Home Assistant 搭档：自动化写得住、设备控得准、写操作有确认与回滚。

本技能采用 **superpower 架构**：`SKILL.md` 只做路由，深层 playbook 放在 `references/` 中**按需加载**，细粒度能力放在 `skills/` 子技能，确定性检查交给 `scripts/`，可复用模板放在 `assets/`。

## 何时使用

- 新建或修复 Home Assistant 自动化、脚本、场景、helper，诊断「偶尔不触发 / 重启后误触发」
- 用 `hab` CLI 盘点实体、批量创建配置、校验 ESPHome，或解析 `--json` 输出
- 通过 MCP 按名称/区域查状态、控制灯与风扇，并在调用后回读验证
- 用 REST/WebSocket 只读检查版本、实体注册表、自动化定义、能耗统计与诊断
- 重命名实体、改备份、升级 Core/OS 前做影响分析与回滚规划
- 不适用：嵌入式固件开发、厂商设备协议调试、非 HA 生态的智能家居产品

## 能力索引（超级技能路由）

本技能采用渐进式加载。`SKILL.md` 仅作路由，**按需**读取下列 `references/` 的 playbook；要落地具体产出 → 直接调 `skills/` 对应子技能。

| 任务 | 读取 / 调用 | 关键词（grep 线索） |
|------|------------|---------------------|
| 触发器/条件/helper/mode 决策树、版本闸门、安全重构 | [references/native-automation-playbook.md](references/native-automation-playbook.md) | 原生触发器, purpose-specific, numeric_state, helper, mode, device_id, 安全重构 |
| MCP / CLI / REST 通道选择、token hygiene、确认闸门 | [references/connection-safety.md](references/connection-safety.md) | MCP, mcporter, hab, --json, token, 确认, lock, garage, 隐私 |
| 集成代码审查：薄封装、config flow、quality scale、测试 | [references/integration-review.md](references/integration-review.md) | integration, quality_scale, config flow, entity platform, conftest, hassfest |
| 仪表盘卡片、Blueprint selector、备份/恢复决策 | [references/dashboards-blueprints-backups.md](references/dashboards-blueprints-backups.md) | Lovelace, card, blueprint, !input, selector, backup, restore |
| 自动化原生模式审查与既有配置影响分析 | [skills/ha-automation-patterns/SKILL.md](skills/ha-automation-patterns/SKILL.md) | HA 自动化, YAML, 触发器, 不触发, 改写模板, 重命名实体 |
| hab CLI 盘点/创建/预览/验证 | [skills/hab-config-cli/SKILL.md](skills/hab-config-cli/SKILL.md) | hab, CLI, ESPHome, --plan, --dry-run, 批量创建, entity list |
| MCP 状态查询与设备控制 | [skills/ha-mcp-control/SKILL.md](skills/ha-mcp-control/SKILL.md) | MCP 控灯, GetLiveContext, HassTurnOn, brightness, area, 回读状态 |
| REST 只读诊断与注册表/能耗查询 | [skills/ha-rest-inspection/SKILL.md](skills/ha-rest-inspection/SKILL.md) | HA 诊断, REST, /api/states, 实体清单, 能耗统计, 只读, token |

> 路由规则：方法论和边界问题读 `references/`，具体交付直接调 `skills/`；确定性扫描跑 `scripts/`，新文档从 `assets/` 复制。

## 内置脚本（确定性、可重复执行）

- [scripts/ha_config_audit.py](scripts/ha_config_audit.py) — 离线扫描 HA YAML 的 10 类已知反模式，支持 `--json` / `--strict`（有问题退出 1）。
- [scripts/ha_read.py](scripts/ha_read.py) — 只读 REST 查询器：GET allowlist、拒绝重定向、2 MB 上限、不打印 token。

运行示例：

```bash
python3 scripts/ha_config_audit.py automations.yaml --strict
python3 scripts/ha_config_audit.py config/ --json
python3 scripts/ha_read.py get /api/config
python3 scripts/ha_read.py action-schema light.turn_on
python3 scripts/ha_config_audit.py --help
```

## 模板资源

- [assets/automation-template.yaml](assets/automation-template.yaml) — 原生触发器 + mode + 数值条件的自动化起点。
- [assets/safety-checklist.md](assets/safety-checklist.md) — 写操作前的确认闸门、凭据隐私与回滚验证清单。

## 核心原则（始终遵循）

1. **原生优先**：purpose-specific 触发器 → 通用原生条件 → 内建 helper → Template Helper → 受管 YAML → Jinja 模板，逐级下探。
2. **先只读后写入**：先盘点现状与版本，再 `--plan` / `--dry-run` 预览，确认后才执行，最后回读验证。
3. **凭据不外泄**：token 只从环境读取，不打印、不入仓、不入聊天；本地 HTTP 视为 token 明文暴露。
4. **高风险逐项确认**：锁、报警、车库门、备份删除/恢复、重启升级、ESPHome 烧录、`--force` 均需单独确认。
5. **渐进式加载**：先读路由表与对应 `references/`，不预载全部 playbook，不凭记忆猜命令参数。
6. **明确边界**：本库只做配置与方法论，不创建凭据、不替用户拍板高风险动作；集成源码审查见 `integration-review`，嵌入式/厂商协议不在范围。

## 与其他技能协作

- 系统级巡检与清理 → `system-maintenance`
- 云端资源与 CLI → `alibabacloud-cli-guidance` / `infrastructure-engineer`
- 安全凭据与审计 → `security-guardian`
- 浏览器 UI 操作（无 API 时用 HA Web UI）→ `ai-fullstack-engineer/skills/browser-ops`
