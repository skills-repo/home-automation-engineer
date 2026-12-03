---
name: ha-mcp-control
description: >-
  通过 Home Assistant MCP 查询实时状态、按名称或区域控制灯/风扇等设备：先列 schema，再最小范围调用，并复核状态。
  触发词："MCP 控制灯"、"查家里状态"、"关掉卧室灯"、"HA MCP 配置"。
source:
  type: derived
  repo: aahl/skills
  path: skills/mcp-hass/SKILL.md
  version: 1.0.0
  updated: 2026-09-15
  url: https://skills.sh/aahl/skills/mcp-hass
metadata:
  category: 智能家居
  platform: Home Assistant MCP
  difficulty: 入门
tags:
  - home-assistant
  - mcp
  - mcporter
  - device-control
---

# HA MCP 设备控制

> 把 AI 变成一位只按已声明 schema 调用的智能家居控制者：先读工具清单，按名称/区域最小范围操作，调用后再读一次状态。
> 改编自 aahl/skills 的 `mcp-hass`（skills.sh 3.3K 安装，2026-09-15 活跃），保留其 mcporter 配置与调用序列，补充状态复核和敏感设备确认边界。

## 能力

- **连接前置检查**：实例需在 Settings → Devices & services 添加 Model Context Protocol 集成；配置 `HASS_BASE_URL` 与 `HASS_ACCESS_TOKEN` 后才注册 mcporter 端点。
- **schema 发现**：调用前执行 `npx -y mcporter list home-assistant --schema --all-parameters`，不臆测参数名。
- **最小范围控制**：`GetLiveContext` 读状态；`HassTurnOn/Off`、`HassLightSet`、`HassFanSetSpeed` 按 `name` 或 `area` + `domain` 定位，不扩大到全屋。
- **结果复核**：服务调用成功不等于物理动作完成；再查一次目标实体状态，`unknown`/`unavailable` 视为无数据而非关闭。

## 使用方式

在 Claude Code 中使用 `/ha-mcp-control` 调用。

```
/ha-mcp-control 查一下客厅当前状态
/ha-mcp-control 把卧室灯调到 50%
/ha-mcp-control 关掉书房区域的灯
```

## 工作流

1. **确认 MCP 可用**：未配置时提示用户在 HA UI 添加 Model Context Protocol 集成，并设置 `HASS_BASE_URL` / `HASS_ACCESS_TOKEN`；不擅自开启新集成或扩大 token 权限。
2. **注册 mcporter 端点**（仅在用户已提供配置时）：
   ```bash
   npx -y mcporter config add home-assistant --transport http \
     --url "${HASS_BASE_URL:-http://homeassistant.local:8123}/api/mcp" \
     --header "Authorization=Bearer ${HASS_ACCESS_TOKEN}"
   ```
3. **读 schema**：`npx -y mcporter list home-assistant --schema --all-parameters`。
4. **读状态再操作**：`npx -y mcporter call home-assistant.GetLiveContext`；按名称或 `area`+`domain` 调用对应动作；`brightness` 为 0–100 百分比，`percentage` 为风扇速度百分比。
5. **复核并汇报**：再次读取目标状态；锁、报警面板、车库门、涉及物理出入的 cover 与安全自动化，必须逐项确认后才调用。

完整工具选择与风险分级见 [references/connection-safety.md](../../references/connection-safety.md)。

## 适用场景

- 自然语言查询实时状态、按名称或区域控制灯与风扇
- 已配置 HA MCP 集成、希望避免手写 REST 调用的场景
- 需要在调用前确认工具参数形态的 Agent 会话

## 限制

- 需要 HA 实例已启用 MCP 集成并具备有效 token；本技能不创建凭据、不公开 HA 到公网。
- 不负责新增集成、OAuth 授权或权限扩展；这些属于独立的用户授权设置。
- 厂商专有设备能力（如某些空调协议）取决于实例暴露的工具，不在本技能内硬编码。
- 不用于无人确认的锁/报警/车库门操作。
