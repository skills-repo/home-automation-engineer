# 原生自动化 Playbook

> 深读对象：触发器 / 条件 / helper / mode 的选择与安全重构。由 `ha-automation-patterns` 在遇到自动化写作或改造时加载。
> 方法论来源：homeassistant-ai/skills `home-assistant-best-practices`（v60，2026-12-02），按组织小团队场景重组。

## 1. 决策顺序（不可倒置）

```
改既有对象？
 ├─ 是 → 进入 §5 安全重构，先影响分析与回滚方案
 └─ 否 → ① purpose-specific 触发器/条件
              ↓ 无匹配
          ② 通用原生 trigger/condition
              ↓ 无匹配
          ③ 内建 helper / integration
              ↓ 无匹配
          ④ Template Helper（config flow 创建）
              ↓ 需要 attributes: 或 trigger-based
          ⑤ 受管 YAML（先备份 → check_config → reload）
              ↓ 仍无解
          ⑥ Jinja 模板（最后手段，写明理由）
```

**版本闸门**：2026.7 起 purpose-specific 触发器/条件是默认构件；2026.3 起 `color_temp` 移除、`color_temp_kelvin` 为唯一参数；2026.5 起 Person/Device Tracker 的 `entered_home` / `left_home` 触发器与 `is_home` 条件移除。读 `GET /api/config` 的 `version` 或 UI → Settings → About；读不到时声明「按当前版本假设」并给出旧版本回退路径。

## 2. 触发器 / 条件替换表

| 反模式 | 原生替换 | 关键原因 |
|---|---|---|
| `trigger: state` 用于 motion / occupancy / door binary_sensor | `motion.detected` / `motion.cleared`、`occupancy.detected`、`door.opened` + `target: {entity_id/area_id: ...}` | purpose-specific 触发器支持 area/floor/label 目标，设备替换后不需维护实体清单 |
| 逐个列出传感器实体 | 一个 purpose-specific 触发器 + `target: {area_id: ...}` | 区域成员变化时自动跟随 |
| 用 `delay` 表达「全区域无人 N 分钟」 | `motion.cleared` + `options: {behavior: all, for: ...}` | `unavailable` / `unknown` 不计入，`all` 在所有目标清空后才触发一次 |
| `{{ states('x') | float > 25 }}` 条件 | `condition: numeric_state` + `above: 25` | 键与阈值在加载期校验；`unavailable` 状态为 false，不会抛错 |
| `{{ is_state('x','on') and is_state('y','on') }}` | `condition: and` + 两条 state 条件 | 可被 UI 编辑与追踪 |
| `{{ now().hour >= 9 }}` | `condition: time` + `after: "09:00:00"` | 原生条件可复用、可审查 |
| `wait_for_trigger` 等待一个可能已成立的条件 | `wait_template` + `timeout` | state 触发器只在跃变时触发；已成立时可能永久等待 |
| `device_id` 出现在 trigger | `entity_id`；ZHA 可用稳定的 `device_ieee` | 设备重新配对后 `device_id` 变化 |
| 按键用集成总线事件（如 `hue_event`） | 有 `event.*` 实体时用 `event.received` + `event_types` 属性 | 实体可重命名且唯一 ID 稳定；总线事件格式随集成而异 |
| 旧 purpose-specific 键 / `behavior: any` | 2026.7 重命名键 / `behavior: each|all` | 旧键不再加载，旧 behavior 触发 repair |

**数值触发器守卫**：`numeric_state` 触发昂贵动作时，在条件中拒绝 `trigger.from_state` 为 `unavailable` / `unknown`；重启或网络抖动会重新武装触发器，导致未越界也执行。

## 3. Helper 选择矩阵

| 需求 | 首选 | 备注 |
|---|---|---|
| 多传感器求和 / 平均 | `min_max` integration | 声明式，处理 unavailable |
| 任意开 / 全部开 二值逻辑 | `group` helper | 避免写模板二元传感器 |
| 变化率 | `derivative` integration | 内建时间窗口 |
| 越阈值（带滞回） | `threshold` helper | 自带 hysteresis |
| 用电量跟踪 | `utility_meter` helper | 周期统计内建 |
| 上述都不匹配 | Template Helper（config flow） | flow 创建的 helper 可在 UI 编辑；`template:` YAML 需 reload 且不可 UI 编辑 |
| 需要 `attributes:` 或 trigger-based 模板 | 受管 YAML | 先备份、check_config、再在 YAML 标签页 reload |

重复的 Jinja 表达式：确认原生构件都不适用后，在 `config/custom_templates/*.jinja` 定义一次并 import。**import 不携带调用方上下文**：`trigger`、`this`、`value_json`、`{% set %}` 变量必须作为参数传入；HA 全局函数（如 `states`）仍可用。

## 4. Automation Mode 速查

| 场景 | mode | 原因 |
|---|---|---|
| 运动灯 + 超时 | `restart` | 再次触发必须重置计时器 |
| 顺序处理（门锁、步进） | `queued` | 不丢弃中间动作 |
| 多实体各自独立动作 | `parallel` | 互不阻塞 |
| 一次性通知 | `single` | 避免重复打扰 |

禁用自动化用 `automation.turn_off`（临时）或实体注册表禁用（永久）；`enabled: false` 不是合法顶层键，会导致加载为 unavailable。

## 5. 安全重构工作流（修改既有对象时必走）

1. **影响分析**：grep 实体 ID 在 dashboards、scripts、scenes、automations、helpers 与 Config Entry `options` 中的引用；显示名覆盖会掩盖真实 ID。
2. **识别 device-sibling**：同一设备的其他实体可能也引用旧 ID；列出替换清单。
3. **Config Entry 盲区**：Min/Max helper 与部分自定义集成把 entity_id 存在 Config Entry 的 `data` 里；实体注册表重命名**不会**更新它们。Options Flow 只显示部分字段，明确告知搜索无法覆盖的盲区。
4. **更新顺序**：先改 Config Entry Options Flow 的成员资格 → 再改实体注册表 → 最后改名显示名；每步记录回滚点。
5. **验证**：check_config、reload、触发一次受控测试、检查 trace；不提供「全量恢复备份」作为单对象回滚手段（会回退无关变更并重启 HA）。
6. **备份闸门**：注册表删除、集成移除、Core/OS 升级前主动提出备份并等待明确答复；备份之后的操作无法被该备份覆盖。

## 6. 受管 YAML 与 UI 边界

- 大多数集成通过 Settings → Devices & Services 配置；只有 YAML-only 集成（如 `command_line`、platform-based `mqtt`、`rest`）才写 `configuration.yaml`。
- 需要写 YAML 时：先复制原文件 → 编辑 → `check_config` → 在 Tools / Developer Tools 的 YAML 标签页执行对应 reload；没有对应 reload 才重启。
- `.storage/` 是 HA 内部状态库：禁止直接编辑；自动化配置在 `automations.yaml`（UI 创建）或配置 API 中，不在 `.storage/`。
- 生成自动化时优先用配置 API（会校验），没有 API 权限时给 UI 编辑器可用的完整 YAML，并明确列出所假设的 entity_id。

## 7. 交付检查清单

- [ ] 实例版本已确认，版本相关键名按版本选择
- [ ] 触发器优先使用 purpose-specific / 原生形式
- [ ] helper 已排除内建方案，模板使用有理由
- [ ] mode 与场景匹配
- [ ] 目标使用 entity_id / area_id，非 device_id
- [ ] 涉及既有对象已完成影响分析与回滚方案
- [ ] `python3 scripts/ha_config_audit.py <file> --strict` 无 error
- [ ] 高风险动作已逐项取得确认
