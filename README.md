# PD-RW-ResearchAgent

独立的科学问题驱动科研 Agent。目标：在真实资源与授权内尽快形成高价值、可独立支持、可复用的原创科研成果，优先 Q1、可信 Q2+ 投稿潜力，不保证发表或引用。

## 快速开始

1. 在 Codex 或其他支持仓库指令的宿主中打开本仓库；显式选择 PD-RW 并提供真实项目根目录及规则仓库位置。
2. 读取 [AGENTS.md](AGENTS.md) 与 [核心 Skill](skills/research-core/SKILL.md)。续做已有项目时先恢复原始 STATE / RESEARCH_RECORD，不重新选题。
3. Python 3.10+，声明审计和精确证书检查无第三方依赖；旧 Agent 接口需要其原生 Python 3.11+ 环境。可选的声明审计：
   `python -m research_agent audit examples/packet.synthetic.json`
   测试：`python -m unittest discover -s tests -v`（从仓库根目录执行）。
4. 遇到实际科学阻碍才读 [研究策略](skills/research-core/references/science.md)；收敛与独立验证按原 PD-RW 规则。

## 架构

- AGENTS.md：宿主入口、最小规则路由。
- skills/research-core：科学思考、自主研究循环、实验设计与证据决策。
- research_agent：声明审计、数学计算与精确认证、可选旧 Agent 原生读取；不授予权限、不保存第二套状态。
- docs：架构、迁移边界和真实科研验收。
- examples / tests：公开合成示例和确定性回归测试。

PD-RW 的 WORKFLOW.md 是唯一科研规则权威。旧 Agent、Orchestrator、Experience 和 Case-Knowledge 按需外部复用；不修改旧仓库，不复制私有项目。具体见 [架构](docs/ARCHITECTURE.md)、[迁移](docs/MIGRATION.md)、[验收](evals/PROTOCOL.md)。

当前阶段：科研框架、数学认证、旧 Agent 原生读取及 Forge DEV 验证（0.5.0-dev）。真实宿主集成、科学能力对照与新项目实战尚未测量。CLI 通过不代表科学正确性或授权。

## 科研能力与专业工具接入

按需读取 [高水平科研策略](skills/research-core/references/frontier.md) 与 [原生工具复用](skills/research-core/references/tooling.md)。[计算试验](docs/COMPUTATION_PILOT.md) 使用真实 SymPy 和 SciPy/HiGHS；可选依赖不自动安装。后续实战顺序见 [NEXT_DEVELOPMENT](docs/NEXT_DEVELOPMENT.md)。

[精确优化与原生读取试验](docs/NATIVE_PILOT.md)：新增求解器独立有理数证书与旧 Agent 真实源码读取试验。仅公开合成工件；未完成真实项目联调。

[Forge 原生验证试验](docs/FORGE_PILOT.md)：分类及组均值回归的独立指标复算、工件完整性与配对组 bootstrap；需要受信任的原生 Forge 环境和真实本地 DEV 访问授权。

[严格任务区间认证](docs/CERTIFIED_BOUNDS_PILOT.md)：上限饱和与有界后测量误差条件下的精确上下界、端点证书及最坏绝对误差；仅支持明确数学模型，不是物理验证。
