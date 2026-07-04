# 飞书表格导入版：项目数据收集表

本文档用于把项目数据需求快速放入飞书表格 / 飞书多维表格。

使用方式：

1. 在飞书中新建一个表格或多维表格。
2. 每个小节对应一个 sheet / 数据表。
3. 复制代码块中的内容，粘贴到飞书表格第一行。
4. 飞书会自动按照制表符拆成多列。

## 1. 数据收集总览

```tsv
数据类别	建议表名	当前是否优先	进入系统后的作用	对仿真结果的影响
项目案例与项目约束	project_info	是	形成项目起点、业主需求和招标包拆分	决定项目背景、预算/工期压力、风险重点
企业基本资料	companies	是	形成设计方、供应商、承包商、监管方等企业池	决定哪些企业有资格参与不同 package
企业能力、经验、短板	company_capabilities	是	构造企业画像和行为差异	决定是否投标、是否需要组合体、评标理由是否清楚
企业内部岗位/成员	company_members	建议	生成企业内部 subagent	决定内部讨论视角，例如成本、技术、合规、项目管理
招标包范围和要求	tender_packages	是	定义 design / supplier / contractor / supervision package	决定投标文件回应什么、业主评标看什么
投标文件样例	bid_examples	后续	优化 agent 生成的技术方案、报价和风险应对	让生成的投标文件更像真实投标文本
评标参考样例	evaluation_references	后续	支撑业主 agent 比较不同投标人	让中标理由更有依据，不只是简单按低价选择
组合体案例	consortium_examples	后续但重要	支撑企业合作、互补和联合投标逻辑	决定什么时候单独投标、什么时候组成 JV / consortium
```

## 2. project_info：项目案例与项目约束

```tsv
project_id	project_name	project_type	location	owner_intent	scale_hint	budget_hint	schedule_hint	constraints	data_source	source_url	notes
project_001	澳门公共交通换乘空间改造项目	公共建筑改造 / 交通设施	Macau	改造公共服务交通换乘空间	中型 / 紧凑型公共设施	预算有限 / 质量优先	工期紧 / 分阶段施工	BIM 审查；可持续要求；公共通行不中断	人工整理 / 模拟数据		示例行，可替换
```

字段说明：

```tsv
字段名	含义	是否必填	说明
project_id	项目编号	是	用于区分不同仿真案例
project_name	项目名称	是	用于展示和报告
project_type	项目类型	是	影响招标包拆分和企业需求
location	项目地点	是	影响项目约束和企业经验匹配
owner_intent	业主初步意图	是	作为仿真起点
scale_hint	规模提示	建议	影响报价和资源判断
budget_hint	预算提示	建议	影响评标倾向
schedule_hint	工期提示	建议	影响投标风险
constraints	主要约束	是	多个内容可用分号分隔
data_source	数据来源	建议	官网 / 招标文件 / 新闻 / 人工整理 / 模拟数据
source_url	来源链接	建议	真实数据建议保留链接
notes	备注	可选	记录缺失信息或待核查内容
```

## 3. companies：企业基础信息

```tsv
company_id	company_name	company_role	profile	eligible_packages	capacity	data_source	source_url	notes
contractor_001	Precision Build Contractors Ltd.	contractor	成本控制强、现场执行效率高，但 BIM 文档能力一般	contractor_package	high	模拟数据		示例行，可替换
```

字段说明：

```tsv
字段名	含义	是否必填	说明
company_id	企业编号	是	系统内部识别企业
company_name	企业名称	是	用于展示和报告
company_role	企业类型	是	owner / designer / supplier / contractor / supervisor
profile	企业总体画像	是	简短描述企业特点、定位和主要能力
eligible_packages	可参与招标包	是	多个 package 可用分号分隔
capacity	资源容量	建议	high / medium / low，或文字说明当前负荷
data_source	数据来源	建议	官网 / 企业名录 / 人工整理 / 模拟数据
source_url	来源链接	建议	用于后续核查
notes	备注	可选	记录资质缺失、信息不完整等
```

## 4. company_capabilities：企业能力、经验与风险

```tsv
company_id	strengths	weaknesses	qualifications	capability_areas	past_project_experience	risk_signals	commercial_position	quality_documentation	bim_capability	sustainability_capability	notes
contractor_001	成本控制；现场组织；质量记录	BIM 文档经验不足；可持续经验较少	施工相关资质	施工管理；进度控制	紧凑型公共设施改造；交通节点施工	当前项目负荷高	低价竞争 / 成本控制型	中	一般	一般	示例行，可替换
```

字段说明：

```tsv
字段名	含义	是否必填	说明
company_id	企业编号	是	关联 companies 表
strengths	企业优势	是	多个内容用分号分隔
weaknesses	企业短板	是	必须体现差异，不要所有企业都写得很强
qualifications	资质	建议	保留原始资质名称
capability_areas	能力领域	建议	如施工管理、BIM、供应链、监管、可持续等
past_project_experience	过往项目经验	建议	尽量写具体项目类型
risk_signals	风险信号	建议	如资源紧张、价格波动、关键人员不足
commercial_position	商业定位	建议	低价竞争 / 高质量高价 / 谨慎保守等
quality_documentation	质量文件能力	建议	强 / 中 / 弱，或文字说明
bim_capability	BIM 能力	建议	强 / 一般 / 缺少专职 BIM
sustainability_capability	可持续能力	建议	有经验 / 一般 / 缺少专项经验
notes	备注	可选	记录来源差异或待核查点
```

## 5. company_members：企业内部成员 / subagent 模板

```tsv
company_role	department	position	responsibilities	decision_authority	communication_style	personal_profile	notes
contractor	项目管理部	项目经理	工期控制；现场协调；风险上报	final	谨慎、现场风险敏感	在压力下优先关注现场风险和接口问题	示例行，可替换
```

字段说明：

```tsv
字段名	含义	是否必填	说明
company_role	企业类型	是	designer / supplier / contractor / supervisor / owner
department	部门	是	如项目管理部、成本部、技术部、合规部
position	岗位	是	如项目经理、成本经理、BIM 协调负责人
responsibilities	职责	是	多个职责用分号分隔
decision_authority	决策权限	建议	final / advisor / reviewer
communication_style	沟通风格	建议	用于形成不同 subagent 的发言风格
personal_profile	角色画像	建议	描述该角色关注什么、如何判断风险
notes	备注	可选	可说明适用于哪类企业
```

## 6. tender_packages：招标包范围和要求

```tsv
package_id	package_type	package_name	scope	required_company_role	qualification_requirements	proposal_requirements	pricing_requirements	evaluation_criteria	owner_decision_policy	notes
contractor_package	contractor	Contractor Package	施工安装、现场准备、接口协调、测试移交	contractor	施工组织；质量记录；交通接口控制	团队安排；施工方法；价格依据；风险应对	总价报价；分项报价；风险缓冲说明	能力适配；价格合理性；风险控制	综合比较价格、能力、风险和交付信心	示例行，可替换
```

字段说明：

```tsv
字段名	含义	是否必填	说明
package_id	招标包编号	是	如 design_package / supplier_package / contractor_package / supervision_package
package_type	包类型	是	design / supplier / contractor / supervision
package_name	包名称	是	展示名称
scope	工作范围	是	决定投标文件内容
required_company_role	需要的企业类型	是	用于筛选候选企业
qualification_requirements	能力要求	是	多个内容用分号分隔
proposal_requirements	投标内容要求	是	多个内容用分号分隔
pricing_requirements	报价要求	建议	说明总价、分项、风险缓冲等
evaluation_criteria	评标关注点	是	多个内容用分号分隔
owner_decision_policy	业主决策原则	建议	说明业主如何权衡价格、能力、风险
notes	备注	可选	记录特殊条件
```

## 7. bid_examples：投标文件样例

```tsv
package_id	bidder_id	bidder_type	technical_proposal	implementation_plan	quotation	quotation_breakdown	schedule_commitment	compliance_statement	risk_response	submission_summary	source_url	notes
contractor_package	contractor_001	company	施工组织、BIM 协调、接口计划	分阶段施工、资源安排、质量控制	4100000	现场准备；结构；MEP；管理费；风险缓冲	40 weeks	满足 BIM 审查节点和质量文件要求	交通接口；材料波动；现场安全	报价依据和方案优势总结		示例行，可替换
```

## 8. evaluation_references：评标参考样例

```tsv
package_id	evaluation_focus	technical_view	cost_view	risk_view	owner_control_view	recommended_reason_template	source_url	notes
supervision_package	独立性；BIM 检查；可持续检查；报告纪律	能否覆盖现场监管和 BIM 审查	低价是否可信、是否缺少必要服务	履约风险、接口风险、质量风险	审查节点、升级机制、文件纪律	价格较高但能力覆盖完整，风险控制更强		示例行，可替换
```

## 9. consortium_examples：组合体案例

```tsv
consortium_name	package_id	lead_company_id	member_company_ids	formation_reason	role_split	agreement_summary	status	source_url	notes
Pacific-GreenCheck Supervision Alliance	supervision_package	supervisor_002	supervisor_002;supervisor_003	一个企业强现场监管，另一个企业强 BIM 和可持续检查	Pacific 负责现场监管；GreenCheck 负责 BIM 和可持续	共享投标责任，按专业分工交付	formed		示例行，可替换
```

字段说明：

```tsv
字段名	含义	是否必填	说明
consortium_name	组合体名称	是	用于展示
package_id	对应招标包	是	关联 tender_packages
lead_company_id	牵头方	是	关联 companies
member_company_ids	成员方	是	多个企业编号用分号分隔
formation_reason	形成原因	是	说明互补逻辑，不要只写“合作投标”
role_split	分工	是	说明每家企业负责什么
agreement_summary	协议摘要	建议	说明责任、交付、风险分担
status	是否形成	建议	formed / not_formed，可记录失败案例
source_url	来源链接	建议	真实案例建议保留来源
notes	备注	可选	记录补充说明
```

## 10. 当前 demo 结果展示表

```tsv
结果文件	对应的数据类型	可以给同学展示什么
result/run_20260610_071707_646777/companies.json	企业基础信息、能力、经验、风险	展示不同企业画像如何影响投标行为
result/run_20260610_071707_646777/company_agent_rosters.json	企业内部成员 / subagent	展示一个企业内部有哪些角色参与讨论
result/run_20260610_071707_646777/agent_discussion_history.md	内部讨论过程	展示 subagent 如何从不同岗位角度提出意见
result/run_20260610_071707_646777/consortiums.json	组合体信息	展示企业为什么合作、谁牵头、如何分工
result/run_20260610_071707_646777/bid_documents.json	投标文件	展示企业或组合体如何形成报价、方案和风险回应
result/run_20260610_071707_646777/opening_record.json	开标记录	展示每个 package 收到哪些投标、报价是多少
result/run_20260610_071707_646777/evaluation_report.json	评标报告	展示业主如何比较技术、价格、风险和合规性
result/run_20260610_071707_646777/simulated_award_result.json	中标结果	展示每个 package 最终选择谁以及为什么选择
result/run_20260610_071707_646777/final_report.md	汇总报告	最适合作为课堂展示材料，能快速看到项目、流程、投标和中标结果
```

## 11. 组员分工表

```tsv
组员分工	负责表格	产出要求
项目资料组	project_info; tender_packages	每个项目写清楚地点、类型、规模、预算/工期压力和主要约束
企业资料组	companies; company_capabilities	每家企业不要只写简介，要写优势、短板、经验和风险
组织行为组	company_members; consortium_examples	整理企业内部岗位模板和企业合作案例
投标评标组	bid_examples; evaluation_references	收集投标文件表达、报价结构、评标理由和推荐中标理由
```

