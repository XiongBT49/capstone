# codedemo_v2

`codedemo_v2` 是一个面向建筑项目招投标过程的组织型多智能体仿真 MVP。系统模拟的重点不是“直接猜谁中标”，而是企业内部成员如何讨论、企业是否投标、是否组成组合体、如何形成投标文件，以及业主如何开标、评标和作出模拟判给。

当前状态更新于 2026-08-02。全部说明文档已集中到 `docs/` 并使用中文文件名；入口见 [文档导航](docs/文档导航.md)，完整目录和文件用途见 [项目文件结构与用途](docs/项目说明/项目文件结构与用途.md)。

## 两套 Validation 入口

正式主实验优先使用30案例紧凑版：

```text
validation/benchmark_ge3_compact/
```

这套数据包只包含 Benchmark 条数大于等于 3 的 30 个案例，并使用紧凑候选池：

| 对象 | 常规数量 |
| --- | ---: |
| 业主单位 | 1 家 |
| 业主内部成员 Agent | Prompt 要求 4–6 人 |
| 设计企业 | 3 家 |
| 供应企业 | 3 家 |
| 施工企业 | 4 家 |
| 监管/顾问企业 | 3 家 |

每个案例实际共有 14–18 家企业，平均 14.17 家，包含业主。原始配置固定约 29 家，紧凑配置把企业级 Agent 运行规模减少约 51.1%。

需要全量覆盖时使用：

```text
validation/full_352_cases/
```

完整版包含全部352个案例、904家企业记录和499条Benchmark，同时保留小候选池：每案例14–18家企业、平均14.01家，预计比原始29家配置减少51.7%的企业级运行量。使用方法见 [完整验证运行说明](docs/使用说明/完整验证运行说明.md)。

“904家企业”表示完整可选企业库，不表示904家都会成为Agent。当前352案例累计使用185家唯一企业，719家没有进入候选池；每家企业的覆盖情况见 `validation/full_352_cases/enterprise_coverage.csv`。

### 入口和数据位置

| 版本 | Windows运行入口 | 实际读取数据 | 覆盖明细 |
| --- | --- | --- | --- |
| 30案例紧凑版 | `validation/benchmark_ge3_compact/run_validation.cmd` | `validation/benchmark_ge3_compact/data/` | `validation/benchmark_ge3_compact/enterprise_coverage.csv` |
| 352案例全量版 | `validation/full_352_cases/run_validation.cmd` | `validation/full_352_cases/data/` | `validation/full_352_cases/enterprise_coverage.csv` |

## 系统结构

```text
项目与企业数据
→ 项目输入和候选企业池
→ 每家企业生成内部成员 Agent
→ 业主细化需求并拆分 Package
→ 企业投标决策
→ 组合体协商与失败重议
→ 投标文件和报价
→ 开标
→ 业主评标
→ 模拟判给
→ Benchmark 对照和最终报告
```

主流程由 `src/workflow.py` 的 LangGraph 状态图控制。每家公司不是单个 Agent，而是由管理、技术、成本、采购、合规等不同成员 Agent 组成。一个项目只有一个明确的业主单位，但业主单位内部有多个成员 Agent 参与需求、评标和判给。

## 数据源和验证包

| 数据源 | 规模 | 用途 |
| --- | --- | --- |
| `data/test_sources/casebank_enterprise_matched/` | 352 个案例、904 家企业、499 条 Benchmark | 主数据、开发、全量数据研究 |
| `validation/benchmark_ge3_compact/data/` | 30 个案例、210 家紧凑企业、155 条 Benchmark | 当前推荐的正式 Validation |
| `validation/full_352_cases/data/` | 352 个案例、904 家企业、499 条 Benchmark | 全量覆盖实验 |

原始 352 个案例中：

- 30 个案例的 Benchmark 条数大于等于 3。
- 322 个案例的 Benchmark 条数少于 3。
- 其中 300 个案例只有 1 条 Benchmark，22 个案例有 2 条。

人工查看用 Excel 位于：

```text
data/exports/
  benchmark案例_3条及以上_完整数据版.xlsx
  benchmark案例_少于3条_完整数据版.xlsx
```

Excel 只用于人工查看；仿真程序直接读取 CSV。

## 环境

当前项目虚拟环境是在 WSL/Linux 下创建的：

```bash
cd /mnt/d/hkura/codedemo_v2
.venv/bin/python --version
```

项目 API 配置保存在 `.env`：

```text
LLM_PROVIDER=deepseek
DEEPSEEK_API_KEY=...
DEEPSEEK_MODEL=deepseek-v4-flash
DEEPSEEK_BASE_URL=https://api.deepseek.com/v1
```

运行参数：

- `--profile smoke`：减少讨论轮次，用于真实 API 小规模调试。
- `--profile full`：完整 MVP 流程，用于正式实验。
- 默认 LLM 并发为 3，可用 `CODEDEMO_LLM_CONCURRENCY` 调整。
- 默认最小调用间隔为 0，可用 `CODEDEMO_LLM_MIN_INTERVAL` 调整。
- Provider 传输层不做盲目重试；运行时分别对 JSON 解析错误和输出契约错误各重试一次，并把每次重试、归一化和任务隔离写入恢复日志。
- 每个工作流阶段完成后保存原子 checkpoint；单 case 失败或进程中断后可从下一未完成阶段继续，而不是从头重放已完成调用。

## 运行 Validation

### 1. 不消耗真实 API 的检查

在 Windows PowerShell 中：

```powershell
cd D:\hkura\codedemo_v2
validation\benchmark_ge3_compact\check_bundle.cmd
```

该命令使用本地 Mock 客户端跑两个案例，只验证数据、流程和输出结构。

在任何付费 smoke 前，也可以先验证“两个契约探针”的微型入口（仍不消耗真实 API）：

```powershell
validation\benchmark_ge3_compact\run_micro_smoke.cmd --local-test-client
```

去掉 `--local-test-client` 会真实调用配置的 LLM；正常为两次调用，若触发 JSON 或契约恢复会增加重试调用，应在确认费用授权后执行。

### 2. 真实 LLM 跑一个案例

```powershell
validation\benchmark_ge3_compact\run_validation.cmd --profile smoke --case-id CASE-0005
```

### 3. 真实 LLM 跑前两个完整案例

```powershell
validation\benchmark_ge3_compact\run_validation.cmd --profile full --max-cases 2
```

### 4. 真实 LLM 跑全部 30 个紧凑案例

```powershell
validation\benchmark_ge3_compact\run_validation.cmd
```

结果写入：

```text
validation/benchmark_ge3_compact/results/batch_<timestamp>/
  batch_manifest.json
  batch_events.jsonl
  cases/case-xxxx/
```

如果批次中有 case 失败，程序会继续尝试后续 case，完成后返回非零退出码。修复外部问题后，使用输出中打印的批次目录续跑：

```powershell
validation\benchmark_ge3_compact\run_validation.cmd --resume-batch validation/benchmark_ge3_compact/results/batch_<timestamp>
```

续跑会保留并跳过 `succeeded` 和 `degraded` case，只处理 `failed`、`interrupted` 和尚未开始的 case。失败 case 会读取其工作流 checkpoint，从下一未完成阶段继续。

也可以只恢复一个失败或中断的 case 目录：

```powershell
validation\benchmark_ge3_compact\run_validation.cmd --resume-run validation/benchmark_ge3_compact/results/batch_<timestamp>/cases/case-xxxx
```

WSL 中也可以直接运行：

```bash
.venv/bin/python validation/benchmark_ge3_compact/run_validation.py \
  --profile full \
  --max-cases 2
```

## 完整352案例 Validation

完整测试已经整理在 `validation/full_352_cases/`，可从 Windows PowerShell 直接运行。正式全量实验前建议按单案例和小批次逐级确认。

```powershell
# 不消耗API的两案例检查
validation\full_352_cases\check_bundle.cmd

# 指定一个案例
validation\full_352_cases\run_validation.cmd --profile smoke --case-id CASE-0005

# 前10个案例
validation\full_352_cases\run_validation.cmd --profile full --max-cases 10

# 全部352案例；API成本非常高
validation\full_352_cases\run_validation.cmd --profile full
```

完整说明见 [完整352案例验证运行说明](docs/使用说明/完整验证运行说明.md)。

## AI 生成模式

不读取真实 case 数据，由 LLM 生成项目和企业输入：

```bash
.venv/bin/python main.py --mode ai --profile smoke
```

指定项目初步想法：

```bash
.venv/bin/python main.py \
  --mode ai \
  --profile smoke \
  --project-idea "在澳门建设一个跨境交通配套公共工程"
```

AI 模式用于流程演示和 Prompt 调试，不用于真实案例 Benchmark 指标。

## Candidate Pool 与 Benchmark 边界

当前配置 `include_benchmark_companies=true`：

- 数据加载器会保证真实 Benchmark 企业进入候选池。
- Agent 只能看到普通企业画像，不知道哪些企业带有 Benchmark 标签。
- 合同金额、真实工期和真实合作结果不会作为 Agent 决策 Prompt 输入。
- 最终报告才进行 Benchmark 对照。

因此当前属于封闭候选集 Validation，适合验证企业选择、组织行为和解释过程；不能直接表述为开放世界企业发现或真实中标预测。

## 每次运行的输出

```text
companies.json
company_agent_rosters.json
tender_process_log.json
agent_discussion_history.json
agent_discussion_history.md
consortiums.json
bid_documents.json
opening_record.json
evaluation_report.json
simulated_award_result.json
project_execution_log.json
final_report.md
case_status.json
llm_calls.jsonl
recovery_events.jsonl
workflow_checkpoint.json
workflow_checkpoint_events.jsonl
progress.log
```

`llm_calls.jsonl` 是逐 API 调用的追加式审计日志：请求前保存完整 system/user 消息和调用参数，响应后保存原始内容、可获得的 request/usage 元数据和耗时；API 异常及 JSON 解析异常也会即时保存。失败 case 另外包含 `error.json` 和按尝试编号保留的 `errors/attempt_<n>.json`。

`case_status.json` 的终态含义：`succeeded` 表示无需恢复路径；`degraded` 表示发生过重试、字段安全归一化或局部任务隔离，但流程完成且结果文件齐全；`failed` 表示本次尝试失败；`interrupted` 表示进程被中断。`recovery_events.jsonl` 记录所有降级依据，checkpoint 文件分别保存最新可恢复状态和追加式阶段历史。

推荐阅读顺序：

1. `final_report.md`
2. `simulated_award_result.json`
3. `evaluation_report.json`
4. `consortiums.json`
5. `agent_discussion_history.md`

`project_execution_log.json` 目前只是招投标结束后的实施阶段交接占位，不是完整项目施工仿真。

## 测试和调试

运行测试：

```bash
.venv/bin/python -m pytest -q
```

最近一次完整验证为 `120 passed`。

单独调试 Prompt：

```bash
.venv/bin/python tools/debug_prompt.py owner-evaluation
.venv/bin/python tools/debug_prompt.py company-bid-document
```

重建紧凑 Validation 数据包：

```powershell
& 'C:\Users\xmtbt\miniconda3\python.exe' scripts\build_compact_validation_bundle.py
```

导出人工查看 Excel：

```powershell
& 'C:\Users\xmtbt\miniconda3\python.exe' scripts\export_benchmark_case_groups.py
```

PPT 生成脚本需要项目根目录下的本地模板 `New HKU TEMP.pptx`。该模板不随 Git 仓库分发；需要生成汇报材料时，请在本地提供同名模板。生成的 PPT、讲稿和预览文件统一写入 `output/汇报材料/`，该目录不纳入 Git。

## 当前 MVP 已实现

- 真实 Case 模式和 AI 生成模式。
- 五类企业角色：业主、设计、供应、施工、监管/顾问。
- 每家公司内部成员 Agent。
- 业主需求细化和四类 Package。
- 投标、不投标、寻求组合体决策。
- 组合体协商及失败后的重新决策。
- 投标文件、报价、开标、评标和模拟判给。
- 全量讨论记录和结构化输出。
- Case 数据加载、紧凑 Validation 包和最终 Benchmark 对照。
- 逐 API 调用审计、case 失败隔离、批次状态清单和断点续跑。

## 当前仍未实现或需加强

- 完整项目实施阶段仿真。
- 数据库和前端界面。
- Provider 网络/限流错误的指数退避策略；当前仅对 JSON 解析和输出契约错误进行一次受控重试。
- Token/费用聚合和跨 case 指标汇总；原始 usage 元数据及调用延迟已经进入逐调用审计日志。
- 多次重复实验与稳定性分析。
- 正式人工评审量表和跨案例统计报告。
