# 集成实现审查要点

> 深读对象：当用户要**编写或评审 Home Assistant 集成代码**（而非配置自动化）时加载。由 `ha-rest-inspection` 在诊断延伸到源码层时按需加载。
> 来源：home-assistant/core `.claude/skills/ha-integration-knowledge/SKILL.md`（官方，⭐92.7K，2026-12-03 活跃）；仅提炼通用规则，不复制仓库内部链接。

## 1. 定位代码

- 集成实现：`homeassistant/components/<integration_domain>/`
- 集成测试：`tests/components/<integration_domain>/`
- 找范例优先看 platinum / gold quality scale 的集成，不从中等质量实现反推规范。

## 2. 边界：集成应当是薄封装

- 协议解析、设备状态机等领域逻辑放进独立 PyPI 库，不写进集成本体。
- 不在集成里给第三方库的缺陷打补丁；应推动库本身修复。
- 不把 HA 刻意只通过 action 暴露的数据（如天气预报 `weather.get_forecasts`）另加实体。
- 轮询间隔不对用户开放：config flow / config entry 不提供 `scan_interval`、`update_interval` 或频率选项。
- 除 helper 类集成外，不让用户在 config flow 自定义 config entry 名称；名称自动生成，之后可在 UI 改。

## 3. Config Flow 与错误处理

- 已知失败映射为标准错误（`invalid_auth`、`cannot_connect`），不额外打日志。
- 未预期异常用 `_LOGGER.exception()` 记录并映射为 `unknown`。
- 展示给用户的错误不混用已翻译与未翻译文本。
- Options flow 从继承的 `config_entry` 属性读取配置；`async_get_options_flow(config_entry)` 只返回 handler，不负责赋值。`self.config_entry` setter 已于 2025.12 移除；core 内不要用 `OptionsFlowWithConfigEntry`。需要 `runtime_data` 类型时在 options flow 类上声明 `config_entry: <Domain>ConfigEntry`。
- 依赖升级用独立 PR，只包含兼容性调整；依赖新版本才可实现的功能放后续 PR。

## 4. 实体平台

- `async_added_to_hass()` 与 `async_will_remove_from_hass()` 行为必须对称：订阅与退订、定时器与取消一一对应。
- 永不变化的值用 `_attr_*` 类属性，不在每个实例上重复定义。
- 覆写 `available` 时与父类组合：`return super().available and ...`。
- 实体基类（如 `SensorEntity`）已提供稳定 API：不重复声明属性/方法，不针对父类行为变化加防御性 guard。

## 5. Action 定义

- action 名与字段名定义在 `<Prefix>Service` / `<Prefix>ServiceArgument` StrEnum 中（如 `TadoService`）；放 `services.py`，其他模块也用则放 `const.py`，实体平台在 `const.py` 定义并导出。
- 枚举成员只覆盖 **services.yaml 中已注册**的 action 与字段；不为过期条目或旧版平台 action 的描述模板加成员。
- 注册、schema key 与 `call.data` 查找统一用这些成员，不用裸字符串或 `SERVICE_*` / `ATTR_*` 常量；`config_entry_id`、`device_id`、`entity_id` 等共享字段仍用 `homeassistant.const` 常量。
- 只有新增首个 action（新的 services.yaml）的 PR 才要求引入这些枚举；已有 action 的集成不追加强制改造。
- 已有 HA 校验 schema 保证的字段不重复加防御检查；仅当值绕过校验或被不安全转换时才加 guard。校验保证键存在时用 `data["key"]` 而非 `.get("key")`，让错误尽早暴露。

## 6. Quality Scale

1. 看 `manifest.json` 的 `quality_scale` 键确定等级。
2. Bronze 规则对所有有 quality scale 的集成必做；更高层规则只在目标等级≥该层时适用。
3. 逐条看集成目录的 `quality_scale.yaml`：`done` / `exempt`（注释说明原因）/ `todo`。
4. 规则注释描述缺什么或为何豁免，**不写 PR 链接**；hassfest 拒绝 `owner/repo#123` 等引用。拆分后续 PR 时保持 `todo` 并描述缺口，后续 PR 才置 `done` 并移除注释。
5. 具体规则以贡献者文档为准，不从旧实现猜测。

## 7. 测试要求

- 测试通过 Home Assistant 本身交互，不 mock 集成内部细节。
- 共享 mock 定义为 `conftest.py` 中的 fixture（含带 `unique_id` 的 `mock_config_entry`），供各平台复用。
- 大块或复用 mock 数据从 JSON fixture 文件加载（`load_json_object_fixture` / `load_json_array_fixture` 及其 async 变体），不用 `json.dumps()` 内联。
- 快照已覆盖的值不再手工断言。
- 存在 `Platform` 成员或 `ATTR_*` 常量时不用字符串字面量。
- patch 在使用处而非定义处；fixture 复用用 `parametrize(indirect=True)`，不重复 patch。

## 8. 适用边界

本 playbook 服务于 HA 集成代码评审。用户只配置自动化、仪表盘或设备控制时不应加载此文——那属于 `ha-automation-patterns` / `hab-config-cli` / `ha-mcp-control` 的范围。
