# Agent 框架两页 PPT 内容稿

本文档用于把当前项目中的 agent 框架压缩成两页 PPT。建议第一页讲“企业如何被组织成多智能体”，第二页讲“这些 agent 如何在招投标流程中协作并产生结果”。

## 第 1 页：组织型 Agent 架构

English slide title: Company as an Internal Agent Team

中文说明标题：企业不是单个 Agent，而是内部成员 Agent 团队

页面核心信息：
- 系统中的每家公司都不是一个单独 agent，而是一个企业内部成员团队。
- 每个成员 agent 对应企业里的具体岗位，不是抽象部门。
- 不同岗位关注点不同：市场、技术、成本、资源、合规、管理层分别从不同角度判断项目。
- 管理层 agent 不直接替代全部判断，而是在内部讨论后汇总意见并形成企业决策。
- 当前承包商流程已经具备这种 subagent 架构，并已扩展到业主、设计、供应、承包、监管五类企业。

PPT English text:
Each company is modeled as an internal agent team.
Role agents discuss the project, and the management agent turns their views into a company decision.

中文演讲稿：
这一页先讲我们怎么表示一家公司。不是一个 agent 直接代表整家公司，而是把公司拆成几个岗位 agent，比如业务、技术、成本、资源和管理层。
这些岗位会先各自表达看法，再由管理层汇总，最后形成公司层面的投标、不投标或者找组合体的决定。

建议页面布局：
- 左侧：五类企业
- 中间：企业内部成员 agent 团队
- 右侧：企业级决策输出

Mermaid 框架图（PPT 中等复杂度版，图内英文）：

```mermaid
flowchart LR
    Project["Tender Simulation"]

    subgraph Types["Company Types"]
        Owner["Owner"]
        Designer["Designer"]
        Supplier["Supplier"]
        Contractor["Contractor"]
        Supervisor["Supervisor"]
    end

    subgraph Team["Inside Each Company"]
        Business["Business<br/>Opportunity"]
        Technical["Technical<br/>Feasibility"]
        Cost["Cost<br/>Price & Margin"]
        Risk["Resource / Compliance<br/>Capacity & Risk"]
        Management["Management<br/>Final Decision"]
    end

    Project --> Types
    Types --> Team

    Business --> Management
    Technical --> Management
    Cost --> Management
    Risk --> Management

    Management --> Output["Company Output<br/>Bid / No Bid / Consortium"]
```

讲解备注：
这一页要讲清楚“组织型”的含义。传统单 agent 方案会让一家公司直接给结论，但真实企业不会这样决策。比如承包商面对一个施工包时，市场成员可能认为项目值得争取，技术成员可能担心现场接口复杂，成本成员可能担心报价覆盖不了风险，资源成员可能认为团队不足，最后管理层才形成投标或退出判断。我们当前的 agent 框架就是要把这种内部协作和分歧表达出来。

可用于 PPT 的一句话：
> 本项目的核心不是让一个 agent 代表一家公司，而是让一家公司内部的多个岗位 agent 共同讨论并形成企业决策。

## 第 2 页：Agent 协作如何驱动招投标结果

English slide title: Agent Collaboration Across the Tender Process

中文说明标题：Agent 讨论贯穿投标、组合体、评标和定标

页面核心信息：
- Agent 不只是生成文本，而是参与招投标关键决策。
- 企业内部 agent 先讨论是否投标，以及是否需要组合体合作。
- 如果企业能力不足，可以进入企业间组合体协商。
- 投标主体生成投标文件后，业主方内部 agent 进行开标观察、评标讨论和最终定标。
- 所有讨论都会被保存，用于解释最终结果为什么形成。

PPT English text:
Agents cover the full tendering chain, from bid decisions to consortium negotiation and owner-side evaluation.
The final award result is traceable back to discussion history and evaluation reasoning.

中文演讲稿：
这一页讲的是 agent 怎么真正推动结果。企业内部先讨论要不要投标，要不要找合作方；如果要投标，就生成投标文件。
后面业主方也会用自己的 agent 去评标和定标，所以最后的结果不是一个孤立答案，而是能回溯到前面的讨论过程。

建议页面布局：
- 上方：阶段流程
- 下方：每个阶段由哪些 agent 参与、产生什么结果

Mermaid 框架图（PPT 中等复杂度版，图内英文）：

```mermaid
flowchart TB
    subgraph OwnerLane["Owner-side Agents"]
        A["Project Idea"] --> B["Refine Requirements"]
        B --> C["Tender Packages"]
        H["Evaluate Bids"] --> I["Package Award"]
    end

    subgraph BidderLane["Company Agent Teams"]
        D["Internal Discussion"] --> E{"Bid Decision"}
        E -->|Bid| F["Bid Document"]
        E -->|No Bid| X["Exit Reason"]
        E -->|Consortium| G["Negotiation"]
        G --> F
    end

    C --> D
    F --> H

    D -.-> M["Discussion Memory"]
    G -.-> M
    H -.-> M
    M -.-> I
```

讲解备注：
这一页要讲 agent 框架怎样真正影响结果。企业内部 agent 的讨论决定了是否投标；组合体协商决定了企业是否联合参与；业主方 agent 的评标讨论决定了最终中标主体。最终结果不是一个孤立答案，而是可以回溯到前面的讨论记录。例如，某个承包商没有投标，可以从内部讨论看到是因为资源不足或风险过高；某个高价投标人被选中，可以从业主评标讨论看到它在技术和履约能力上更可靠。

可用于 PPT 的一句话：
> Agent 框架的作用不是只生成投标结果，而是把“企业内部讨论 - 企业间协作 - 业主评标决策”连成一条可追溯的决策链。

## 两页 PPT 讲解顺序建议

1. 先讲第一页：我们如何表示一家企业。
   - 重点解释“公司 = 内部成员 agent 团队”。
   - 用承包商举例最容易理解。

2. 再讲第二页：这些 agent 如何推动招投标结果。
   - 重点解释“agent 讨论会改变投标、组合体和评标结果”。
   - 强调所有关键结果都能回溯到讨论记录。

## 如果只能展示一张图

如果 PPT 只能放一张图，建议放第二页的流程图。因为它同时体现：
- 业主方 agent
- 企业内部 agent
- 组合体协商
- 开标评标
- 模拟定标
- 讨论记录可追溯

第一页的组织图更适合解释“企业内部怎么建模”，第二页的流程图更适合解释“系统整体怎么产出结果”。

## 图压缩建议

- PPT 里建议只放 Mermaid 图，不放页面核心信息的全部文字。
- 第 1 页图适合横向铺满页面，右下角放一句话：“Company = role agents + management decision”。
- 第 2 页图节点更多，建议横向铺满页面并把字体调小到 12 到 14 号。
- 导入 draw.io 后可以把节点字体调到 14 到 16 号，线条保留默认即可。
- 如果第 2 页仍然太大，可以删除 `Exit Reason` 和 `Discussion Memory` 两个节点，保留主流程和组合体协商。
