# 项目数据需求说明：组员数据收集用

本文档用于向组员说明：当前“面向建筑合作过程的组织型多智能体行为仿真系统”需要哪些数据、这些数据在系统中怎么使用，以及 CSV / Excel 可以怎样组织。

当前 demo 不是用真实数据直接预测谁中标，而是用数据构造企业画像、项目需求、招标包、投标行为和评标依据，让 agent 能够模拟“企业内部如何讨论、企业之间如何合作、业主如何评标”。

## 0. 给组员展示的一页总览

| 我们要收集的数据 | 对应 CSV / Excel 表 | 进入系统后的作用 | 对结果的影响 |
| --- | --- | --- | --- |
| 项目案例与项目约束 | `project_info` | 形成项目起点、业主需求和招标包拆分 | 决定项目背景、预算/工期压力、风险重点 |
| 企业基本资料 | `companies` | 形成设计方、供应商、承包商、监管方等企业池 | 决定哪些企业有资格参与不同 package |
| 企业能力、经验、短板 | `company_capabilities` | 构造企业画像和行为差异 | 决定是否投标、是否需要组合体、评标理由是否清楚 |
| 企业内部岗位/成员 | `company_members` | 生成企业内部 subagent | 决定内部讨论视角，例如成本、技术、合规、项目管理 |
| 招标包范围和要求 | `tender_packages` | 定义 design / supplier / contractor / supervision package | 决定投标文件该回应什么、业主评标看什么 |
| 投标文件样例 | `bid_examples` | 优化 agent 生成的技术方案、报价和风险应对 | 让生成的投标文件更像真实投标文本 |
| 评标参考样例 | `evaluation_references` | 支撑业主 agent 比较不同投标人 | 让中标理由更有依据，不只是简单按低价选择 |
| 组合体案例 | `consortium_examples` | 支撑企业合作、互补和联合投标逻辑 | 决定什么时候单独投标、什么时候组成 JV/consortium |

> 当前代码库里暂时没有真实 CSV / Excel 数据表。现有 demo 主要使用生成的结构化数据运行，并把运行结果保存为 JSON / Markdown。组员收集的数据后续可以整理成上表这些 CSV / Excel，再接入到企业池、项目输入和招标包输入中。

## 1. 数据使用总览

| 数据类别 | 系统中对应对象 | 主要用途 | 当前优先级 |
| --- | --- | --- | --- |
| 项目信息 | ProjectIdea / OwnerRequirements | 作为仿真起点，生成业主需求和 package 拆分 | 高 |
| 企业基础信息 | Company | 生成五类企业画像，影响是否投标、是否组组合体、投标内容和评标结果 | 高 |
| 企业能力与经验 | Company | 区分企业优势、短板、容量和风险 | 高 |
| 企业内部成员信息 | MemberAgent | 生成 subagent，让企业内部形成多岗位讨论 | 中 |
| 招标包信息 | TenderPackage | 定义每个 package 的范围、要求、评标关注点 | 高 |
| 投标文件信息 | BidDocument | 表示企业或组合体提交的方案、报价、工期和风险应对 | 中 |
| 开标与评标信息 | OpeningRecord / EvaluationReport | 支持业主比较投标人并形成模拟定标结果 | 中 |
| 组合体信息 | Consortium | 表示企业之间的合作投标关系和责任分工 | 中 |
| 讨论记录数据 | DiscussionMessage | 保存 agent 决策过程，是解释结果的核心数据 | 系统生成 |

## 2. 建议 Excel / CSV Sheet

建议一个 Excel 文件中至少包含以下 sheet；如果用 CSV，可以拆成多个 CSV 文件。

| Sheet 名称 | 收集对象 | 是否必须 | 说明 |
| --- | --- | --- | --- |
| `project_info` | 项目基本信息 | 必须 | 描述项目初步想法、地点、规模、预算、工期、约束 |
| `companies` | 企业基础信息 | 必须 | 描述业主、设计方、供应商、承包商、监管服务方 |
| `company_capabilities` | 企业能力和风险 | 必须 | 用于形成企业画像、优劣势和投标判断 |
| `company_members` | 企业内部成员 | 可选但建议 | 用于生成或校正 subagent |
| `tender_packages` | 招标包信息 | 必须 | 描述设计、供应、承包、监管服务 package |
| `bid_examples` | 投标文件样例 | 可选 | 用于后续优化投标文件生成 |
| `evaluation_references` | 评标参考信息 | 可选 | 用于后续优化业主评标逻辑 |
| `consortium_examples` | 组合体案例 | 可选 | 用于后续优化组合体形成机制 |

## 3. 项目信息数据

项目数据用于给系统一个仿真起点。它不需要一开始就是完整招标文件，而是要让业主 agent 有足够信息继续细化需求。

| 字段名 | 含义 | 示例 | 用途 |
| --- | --- | --- | --- |
| `project_id` | 项目编号 | `project_001` | 区分不同仿真案例 |
| `project_name` | 项目名称 | 澳门公共交通换乘空间改造项目 | 用于报告和上下文 |
| `project_type` | 项目类型 | 公共建筑改造 / 交通设施 / 城市更新 | 影响 package 和企业需求 |
| `location` | 项目地点 | Macau | 影响项目约束和企业经验 |
| `owner_intent` | 业主初步意图 | 改造公共服务交通换乘空间 | 仿真起点 |
| `scale_hint` | 规模提示 | 小型 / 中型 / 大型 / 紧凑型公共设施 | 影响报价和资源判断 |
| `budget_hint` | 预算提示 | 预算有限 / 质量优先 / 价格敏感 | 影响评标倾向 |
| `schedule_hint` | 工期提示 | 工期紧 / 分阶段施工 / 夜间施工限制 | 影响投标风险 |
| `constraints` | 主要约束 | BIM 审查、可持续要求、公共通行不中断 | 影响业主需求和企业决策 |

## 4. 企业基础信息数据

企业数据是当前 demo 最核心的数据。系统通过企业画像判断企业是否适合某个 package、是否可能独立投标、是否需要组合体。

| 字段名 | 含义 | 示例 | 用途 |
| --- | --- | --- | --- |
| `company_id` | 企业编号 | `contractor_001` | 系统内部识别企业 |
| `company_name` | 企业名称 | Precision Build Contractors Ltd. | 展示和报告 |
| `company_role` | 企业类型 | `owner` / `designer` / `supplier` / `contractor` / `supervisor` | 决定参与哪个 package |
| `profile` | 企业总体画像 | 成本控制强、现场执行效率高，但 BIM 文档能力一般 | 影响 agent 讨论和投标策略 |
| `eligible_packages` | 可参与招标包 | `contractor_package` | 判断候选企业 |
| `capacity` | 资源容量 | high / medium / low / 当前项目较多 | 判断是否投标和报价风险 |
| `data_source` | 数据来源 | 官网 / 企业名录 / 人工整理 / 模拟数据 | 方便追溯 |
| `source_url` | 来源链接 | 企业官网 URL | 后续核查 |
| `notes` | 备注 | 信息不完整、需补充资质或项目经验 | 数据质量说明 |

## 5. 企业能力与经验数据

这部分最好单独整理，因为它直接影响企业的行为差异。如果数据不够，agent 容易生成相似企业，讨论和评标也会变得不明显。

| 字段名 | 含义 | 示例 | 用途 |
| --- | --- | --- | --- |
| `company_id` | 企业编号 | `contractor_001` | 关联企业基础信息 |
| `strengths` | 企业优势 | 成本控制、现场组织、质量记录 | 支持投标理由 |
| `weaknesses` | 企业短板 | BIM 文档经验不足、可持续经验较少 | 触发风险讨论或组合体 |
| `capability_areas` | 能力领域 | construction management capability; programme control capability | 判断 package 适配性 |
| `past_project_experience` | 过往项目经验 | 紧凑型公共设施改造、交通节点施工 | 支持可信投标 |
| `risk_signals` | 风险信号 | 当前项目负荷高、关键人员紧张 | 影响 no-bid 或报价风险 |
| `commercial_position` | 商业定位 | 低价竞争 / 高质量高价 / 谨慎保守 | 影响报价和投标策略 |
| `quality_documentation` | 质量文件能力 | 强 / 中 / 弱 | 影响供应、承包、监管评估 |
| `bim_capability` | BIM 能力 | 强 / 一般 / 缺少专职 BIM | 影响设计、承包、监管 package |
| `sustainability_capability` | 可持续能力 | 有经验 / 一般 / 缺少专项经验 | 影响设计和监管评估 |

## 6. 企业内部成员数据

当前系统可以自动生成企业内部成员 agent，但如果我们希望 subagent 更接近真实企业组织，就可以收集或人工整理成员角色模板。

| 字段名 | 含义 | 示例 | 用途 |
| --- | --- | --- | --- |
| `company_role` | 企业类型 | contractor | 用于不同类型企业成员模板 |
| `department` | 部门 | 项目管理部 / 成本部 / 技术部 / 合规部 | 形成内部讨论结构 |
| `position` | 岗位 | 项目经理 / 成本经理 / BIM 协调负责人 | 决定发言视角 |
| `responsibilities` | 职责 | 工期控制、现场协调、风险上报 | 决定讨论重点 |
| `decision_authority` | 决策权限 | final / advisor / reviewer | 决定是否能汇总决策 |
| `communication_style` | 沟通风格 | 谨慎、成本敏感、技术导向 | 增强 agent 差异 |
| `personal_profile` | 角色画像 | 在压力下优先关注现场风险和接口问题 | 让 subagent 更像具体成员 |

## 7. 招标包数据

招标包数据决定系统按什么工作内容组织竞争。当前 demo 默认使用四类 package。

| 字段名 | 含义 | 示例 | 用途 |
| --- | --- | --- | --- |
| `package_id` | 招标包编号 | `contractor_package` | 系统识别 package |
| `package_type` | 包类型 | design / supplier / contractor / supervision | 决定投标重点 |
| `package_name` | 包名称 | Contractor Package | 展示 |
| `scope` | 工作范围 | 施工安装、现场准备、接口协调、测试移交 | 影响投标文件 |
| `required_company_role` | 需要的企业类型 | contractor | 筛选候选企业 |
| `qualification_requirements` | 能力要求 | 施工组织、质量记录、交通接口控制 | 判断企业适配性 |
| `proposal_requirements` | 投标内容要求 | 团队安排、施工方法、价格依据、风险应对 | 影响投标文件 |
| `pricing_requirements` | 报价要求 | 总价报价、分项报价、风险缓冲说明 | 影响报价生成 |
| `evaluation_criteria` | 评标关注点 | 能力适配、价格合理性、风险控制 | 影响业主评标 |
| `owner_decision_policy` | 业主决策原则 | 综合比较价格、能力、风险和交付信心 | 影响最终定标理由 |

## 8. 投标文件样例数据

当前投标文件主要由 agent 生成。后续如果收集真实或模拟样例，可以用来优化投标文件质量。

| 字段名 | 含义 | 示例 | 用途 |
| --- | --- | --- | --- |
| `package_id` | 对应招标包 | `contractor_package` | 关联 package |
| `bidder_id` | 投标主体编号 | `contractor_002` | 关联企业或组合体 |
| `bidder_type` | 投标主体类型 | company / consortium | 区分单独投标和组合体 |
| `technical_proposal` | 技术方案 | 施工组织、BIM 协调、接口计划 | 影响评标 |
| `implementation_plan` | 实施计划 | 分阶段施工、资源安排、质量控制 | 影响履约能力判断 |
| `quotation` | 报价 | 4100000 | 开标和评标核心字段 |
| `quotation_breakdown` | 报价拆分 | 现场准备、结构、MEP、管理费、风险缓冲 | 判断报价可信度 |
| `schedule_commitment` | 工期承诺 | 40 weeks / 分阶段移交 | 影响工期风险 |
| `compliance_statement` | 合规或业主控制回应 | 满足 BIM 审查节点和质量文件要求 | 影响业主控制判断 |
| `risk_response` | 风险应对 | 交通接口、材料波动、现场安全 | 影响评标 |
| `submission_summary` | 投标摘要 | 报价依据和方案优势总结 | 用于 final report |

## 9. 评标参考数据

评标数据不是用来硬编码评分，而是帮助业主 agent 更有依据地比较投标人。

| 字段名 | 含义 | 示例 | 用途 |
| --- | --- | --- | --- |
| `package_id` | 招标包编号 | `supervision_package` | 关联 package |
| `evaluation_focus` | 评标重点 | 独立性、BIM 检查、可持续检查、报告纪律 | 指导评标讨论 |
| `technical_view` | 技术评价角度 | 能否覆盖现场监管和 BIM 审查 | 生成评标意见 |
| `cost_view` | 成本评价角度 | 低价是否可信、是否缺少必要服务 | 解释非最低价中标 |
| `risk_view` | 风险评价角度 | 履约风险、接口风险、质量风险 | 影响推荐中标人 |
| `owner_control_view` | 业主控制角度 | 审查节点、升级机制、文件纪律 | 影响业主选择 |
| `recommended_reason_template` | 推荐理由样例 | 价格较高但能力覆盖完整，风险控制更强 | 优化评标表达 |

## 10. 组合体案例数据

组合体数据用于帮助系统学习企业为什么合作、怎么分工、什么时候不应该合作。

| 字段名 | 含义 | 示例 | 用途 |
| --- | --- | --- | --- |
| `consortium_name` | 组合体名称 | Pacific-GreenCheck Supervision Alliance | 展示 |
| `package_id` | 对应招标包 | `supervision_package` | 关联 package |
| `lead_company_id` | 牵头方 | `supervisor_002` | 判断责任主体 |
| `member_company_ids` | 成员方 | `supervisor_002; supervisor_003` | 表示合作关系 |
| `formation_reason` | 形成原因 | 一个企业强现场监管，另一个企业强 BIM 和可持续检查 | 解释组合体价值 |
| `role_split` | 分工 | Pacific 负责现场监管，GreenCheck 负责 BIM 和可持续 | 影响投标文件 |
| `agreement_summary` | 协议摘要 | 共享投标责任，按专业分工交付 | 影响评标 |
| `status` | 是否形成 | formed / not_formed | 支持失败案例 |

## 11. 当前最需要同学优先收集的数据

| 优先级 | 数据 | 为什么重要 | 建议数量 |
| --- | --- | --- | --- |
| 1 | 企业基础信息和企业画像 | 当前系统最依赖企业差异来产生不同决策 | 每类企业至少 3 家 |
| 2 | 企业能力、短板、风险和经验 | 决定是否投标、是否组组合体、评标理由是否清楚 | 每家企业 5-10 条能力/风险描述 |
| 3 | 项目案例和项目约束 | 决定 package 拆分和业主需求是否丰富 | 5-10 个项目案例 |
| 4 | 招标包范围和评标重点 | 决定每个 package 的投标和评标逻辑 | 每类 package 3-5 个样例 |
| 5 | 组合体案例 | 帮助系统生成更合理的合作关系 | 3-5 个正例和失败例 |
| 6 | 投标文件和评标表达样例 | 提升 final report 和结果展示质量 | 每类 package 2-3 个样例 |

## 12. 数据整理注意事项

| 注意事项 | 说明 |
| --- | --- |
| 不要只收企业名称 | 系统更需要企业画像、能力、短板、经验和风险 |
| 不要所有企业都写得很强 | 要有强项、弱项和差异，否则 agent 决策会趋同 |
| 每类企业都要有多个竞争者 | 设计、供应、承包、监管服务方都至少需要 3 家 |
| 能力描述要和角色匹配 | 承包商强调施工组织，供应商强调交付和质保，监管方强调独立监督 |
| 组合体要体现互补 | 不是把所有公司合并，而是补足具体能力短板 |
| 保留来源 | 真实数据要记录来源 URL 或来源说明，方便核查 |
| 可以先用半结构化文本 | 早期不必追求复杂数据库，CSV/Excel 中清楚记录即可 |

## 13. 推荐文件命名

| 文件名 | 内容 |
| --- | --- |
| `project_info.csv` | 项目案例和项目初步想法 |
| `companies.csv` | 企业基础信息 |
| `company_capabilities.csv` | 企业能力、短板、经验、风险 |
| `company_members.csv` | 企业内部成员或岗位模板 |
| `tender_packages.csv` | 招标包范围、要求和评标重点 |
| `bid_examples.csv` | 投标文件样例 |
| `evaluation_references.csv` | 评标参考和推荐理由样例 |
| `consortium_examples.csv` | 组合体案例 |

## 14. 当前 demo 运行结果里已经体现的数据

当前 demo 虽然还没有从 CSV / Excel 自动读取数据，但运行结果中已经能看到这些数据如何被使用。以 `result/run_20260610_071707_646777/` 为例：

| 结果文件 | 对应的数据类型 | 可以给同学展示什么 |
| --- | --- | --- |
| `companies.json` | 企业基础信息、能力、经验、风险 | 展示不同企业画像如何影响投标行为 |
| `company_agent_rosters.json` | 企业内部成员 / subagent | 展示一个企业内部有哪些角色参与讨论 |
| `agent_discussion_history.md` | 内部讨论过程 | 展示 subagent 如何从不同岗位角度提出意见 |
| `consortiums.json` | 组合体信息 | 展示企业为什么合作、谁牵头、如何分工 |
| `bid_documents.json` | 投标文件 | 展示企业或组合体如何形成报价、方案和风险回应 |
| `opening_record.json` | 开标记录 | 展示每个 package 收到哪些投标、报价是多少 |
| `evaluation_report.json` | 评标报告 | 展示业主如何比较技术、价格、风险和合规性 |
| `simulated_award_result.json` | 中标结果 | 展示每个 package 最终选择谁以及为什么选择 |
| `final_report.md` | 汇总报告 | 最适合作为课堂展示材料，能快速看到项目、流程、投标和中标结果 |

## 15. 数据收集和当前系统字段的关系

| CSV / Excel 表 | 主要映射到系统对象 | 当前是否建议优先做 | 说明 |
| --- | --- | --- | --- |
| `project_info` | `ProjectIdea`, `OwnerRequirements` | 是 | 没有项目输入，后续的业主需求、招标包和评标重点都缺少起点 |
| `companies` | `Company` | 是 | 当前 demo 最依赖企业差异；企业画像越清楚，模拟结果越有解释力 |
| `company_capabilities` | `Company` | 是 | 建议和 `companies` 配套整理，重点记录优势、短板、经验、风险 |
| `company_members` | `MemberAgent` | 建议 | 可以先做岗位模板，不一定收集真实人员姓名 |
| `tender_packages` | `TenderPackage` | 是 | 用于固定每类 package 的范围、资格要求、报价要求和评标重点 |
| `bid_examples` | `BidDocument` | 后续 | 目前可先少量收集，用于改善投标文本质量 |
| `evaluation_references` | `EvaluationReport` | 后续 | 可收集评标表达、推荐理由和非最低价中标理由 |
| `consortium_examples` | `Consortium` | 后续但重要 | 对合作过程仿真很关键，建议至少收集正例和失败例各几条 |

## 16. 给组员的分工建议

| 组员分工 | 负责表格 | 产出要求 |
| --- | --- | --- |
| 项目资料组 | `project_info`, `tender_packages` | 每个项目写清楚地点、类型、规模、预算/工期压力和主要约束 |
| 企业资料组 | `companies`, `company_capabilities` | 每家企业不要只写简介，要写优势、短板、经验和风险 |
| 组织行为组 | `company_members`, `consortium_examples` | 整理企业内部岗位模板和企业合作案例 |
| 投标评标组 | `bid_examples`, `evaluation_references` | 收集投标文件表达、报价结构、评标理由和推荐中标理由 |
