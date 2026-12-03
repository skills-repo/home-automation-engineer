# Home Automation Engineer — 家庭自动化工程师

把 AI 变成一位**先查原生能力、再限权操作**的 Home Assistant 搭档：自动化原生模式审查、`hab` CLI 受控配置、MCP 设备控制、REST 只读诊断，写操作带确认闸门与回滚路径。

采用 [superpower 架构](../skills-repo-admin/rules/superpower-architecture.md)（Level A 完整型）：路由层 + 深层 playbook + 细粒度子技能 + 确定性脚本 + 模板资源，按需加载，避免把整本方法论塞进上下文。

## 能力一览

| 子技能 | 类型 | 来源 | 说明 |
|--------|------|------|------|
| `ha-automation-patterns` | derived | homeassistant-ai/skills（9.9K installs） | 原生触发器/条件/helper/mode 决策树、反模式拦截、实体重命名影响分析 |
| `hab-config-cli` | derived | aahl/skills@hass-builder（1.8K installs） | `hab` guide/schema → 只读盘点 → `--plan`/`--dry-run` → 确认 → 验证 |
| `ha-mcp-control` | derived | aahl/skills@mcp-hass（3.3K installs） | MCP schema 发现、按名称/区域控制设备、调用后回读状态 |
| `ha-rest-inspection` | derived | anotb/homeassistant-skill（ClawHub 32.1K downloads） | REST/WebSocket 只读诊断：版本、注册表、自动化定义、能耗统计 |

4/4 全部 `derived`（100% ≥ 75%）；来自 3 个独立活跃作者源，上游真实路径经 `git/trees/HEAD?recursive=1` 实测，来源与授权见决策记录。

## 目录结构

```
home-automation-engineer/
├── SKILL.md                  # L1 路由层
├── references/               # L2 深层 playbook（4 篇）
│   ├── native-automation-playbook.md
│   ├── connection-safety.md
│   ├── integration-review.md
│   └── dashboards-blueprints-backups.md
├── skills/                   # L3 细粒度子技能（4 个）
│   ├── ha-automation-patterns/
│   ├── hab-config-cli/
│   ├── ha-mcp-control/
│   └── ha-rest-inspection/
├── scripts/                  # L4 确定性脚本
│   ├── ha_config_audit.py
│   └── ha_read.py
├── assets/                   # L5 模板
│   ├── automation-template.yaml
│   └── safety-checklist.md
├── AGENTS.md
└── LICENSE
```

## 安装

```bash
# 整库安装（推荐）：拿到路由层 + 全部 references/scripts/assets
npx skills add skills-repo/home-automation-engineer

# 单技能安装：只要某一个细粒度能力
npx skills add skills-repo/home-automation-engineer@ha-automation-patterns
npx skills add skills-repo/home-automation-engineer@hab-config-cli
npx skills add skills-repo/home-automation-engineer@ha-mcp-control
npx skills add skills-repo/home-automation-engineer@ha-rest-inspection
```

> 注：若根 SKILL.md 造成 `@<skill>` 语法被遮蔽（D115），单技能请改用子路径 URL：
> `npx skills add https://github.com/skills-repo/home-automation-engineer/tree/main/skills/ha-automation-patterns`

## 快速开始

1. 用 `/ha-rest-inspection` 读实例版本与实体清单（只读取，不改状态）。
2. 从 [assets/automation-template.yaml](assets/automation-template.yaml) 复制自动化起点，按 `/ha-automation-patterns` 的原生优先序列改写。
3. 运行 `python3 scripts/ha_config_audit.py automations.yaml --strict`，确认 10 类已知反模式零命中。
4. 涉及写操作时先复制 [assets/safety-checklist.md](assets/safety-checklist.md)，逐项确认后再执行；MCP 控制走 `/ha-mcp-control`，批量配置走 `/hab-config-cli`。

## 边界

- 面向个人与小团队的 Home Assistant 配置与诊断，不替代官方集成开发文档。
- 不创建凭据、不扩大 token 权限、不把 HA 暴露到公网；锁/报警/车库门/备份/重启/固件烧录必须逐项确认。
- 不覆盖嵌入式固件、厂商协议调试与非 HA 生态的智能家居产品；系统运维见 `system-maintenance`。

## License

MIT
