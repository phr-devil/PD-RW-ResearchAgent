# Architecture

宿主原生模型承担开放科学推理；Skill 提供可按需加载的科学策略；确定性代码负责低成本检查；可信宿主及 PD-RW 负责权限和作者决策。

```
author + PD-RW policy (read-only)
             |
AGENTS.md -> Research Core (Skill)
             |  choose / execute / interpret / decide
             v
host tools + optional legacy read-only / execution adapters
             |
original project STATE / RESEARCH_RECORD / BLUEPRINT / Runs
             |
optional transient audit (declarations only)
```

科学循环与工程循环是职责划分，不是固定阶段或强制多 Agent 调用。核心可在支持仓库指令的宿主内运行；独立 Python CLI 不调用模型、没有凭据、不能执行训练或认证作者。受保护效果一律交真实宿主授权；没有可信执行桥时不得宣称自动拦截。

不重复实现 PD-RW 作者卡、写作门禁、证据仓库、宿主进程管理或多 Agent 调度。复用原接口之前核当前版本、契约与实际权限。临时审计输入不是新项目状态格式，输出也不是新科研事实。适配层应仅在真实运行阻碍被证明后增加。
