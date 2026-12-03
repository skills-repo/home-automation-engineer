---
name: ha-automation-patterns
description: >-
  Home Assistant 自动化原生模式审计：把模板与 device_id 改写为内地触发器/条件、helper 与正确 mode，
  并拦截重命名、备份恢复等有副作用的操作。触发词："自动化不触发"、"改写 YAML 自动化"、"触发器选择"、"helper 选型"。
source:
  type: derived
  repo: homeassistant-ai/skills
  path: skills/home-assistant-best-practices/SKILL.md
  version: "60"
  updated: 2026-12-02
  url: https://skills.sh/homeassistant-ai/skills/home-assistant-best-practices
metadata:
  category: 智能家居
  platform: Home Assistant
  difficulty: 进阶
tags:
  - home-assistant
  - automation
  - yaml
  - native-patterns
---

# HA 自动化原生模式

> 把 AI 变成一位先查原生能力、再写模板的 Home Assistant 自动化审阅者：优先用内建触发器、条件与 helper，而不是用 Jinja 绕过校验。
> 改编自 homeassistant-ai/skills 的 `home-assistant-best-practices`（skills.sh 9.9K 安装，2026-12-02 活跃），保留原生优先决策序列与反模式表，按小团队场景精简。

## 能力

- **原生优先判定**：先找 purpose-specific 触发器/条件（`<domain>.<name>` + area/floor/label 目标），再找通用原生 trigger/condition，最后才允许模板。
- **helper 选型**：聚合用 `min_max`、分组用 `group`、阈值用 `threshold`、能耗用 `utility_meter`；没有内建 helper 才用 config flow 创建的 Template Helper。
- **mode 选择**：运动灯 `restart`、顺序处理（门锁）`queued`、逐实体独立动作 `parallel`、一次性通知 `single`。
- **反模式拦截**：`device_id` 触发器、模板数值比较、`enabled: false` 顶层键、`color_temp` mireds、直接改 `.storage/`、裸写 `configuration.yaml`。

## 使用方式

在 Claude Code 中使用 `/ha-automation-patterns` 调用。

```
/ha-automation-patterns 审查这段运动灯自动化，它偶尔不亮
/ha-automation-patterns 把这个 Jinja 数值条件改成原生条件
/ha-automation-patterns 我要重命名 light.kitchen，先做影响分析
```

## 工作流

1. **先判是否修改既有配置**：涉及实体 ID、显示名、helper 替换、触发器重构 → 先读 [原生自动化 playbook](../../references/native-automation-playbook.md) 的「安全重构」段，做影响分析再动手。
2. **确认实例版本**：读取 `GET /api/config` 的 `version` 或 UI 的 Settings → About；带版本标记的特性（如 2026.7 purpose-specific 触发器、2026.3 `color_temp_kelvin`）按实例版本取舍，未知版本时声明假定的回退路径。
3. **按原生优先序列改写**：触发器 → 条件 → helper → mode → 目标实体；每步给出替换前后对照，不直接覆盖用户配置。
4. **无 API 权限时给完整 UI 配置**：自动化给 "Edit in YAML" 模式的 YAML，helper 给表单字段，并列出所假设的 entity_id；不静默写入。
5. **产物自检**：跑 `python3 scripts/ha_config_audit.py <yaml文件> --strict`，确认无已知反模式后再交付；涉及备份恢复、实体重命名、Core/OS 升级必须先取得用户明确确认。

详细决策树、替换表与版本注意事项见 [references/native-automation-playbook.md](../../references/native-automation-playbook.md)；确认动作的边界见 [references/connection-safety.md](../../references/connection-safety.md)。

## 适用场景

- 新建/修改自动化、脚本、场景，或选择触发器与条件写法
- 自动化偶发不触发、重复触发、重启后误触发的诊断
- 从 `device_id`、模板传感器或旧版触发器迁移到当前原生写法
- 重命名实体或重构已有配置前的影响分析

## 限制

- 不连接 Home Assistant 实例，也不替用户执行配置写入；无 API 时只产出待粘贴的配置。
- 不替代官方文档：版本相关键名必须按实例版本核实；`.storage/` 内部状态禁止直接编辑。
- 不覆盖品牌设备专有的厂商协议调试与固件问题（属于设备厂商支持范围）。
