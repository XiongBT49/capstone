from __future__ import annotations


def owner_requirements_case() -> str:
    return """Project id: project_001
Project name: User Specified Construction Project
Project type: user_defined
Location: Macau
Owner intent: Build a compact public service and transport interchange facility in Macau.
Scale hint: to be refined by owner agents
Budget hint: to be refined by owner agents
Schedule hint: to be refined by owner agents
Constraints: ['package brief to be refined by owner agents']
Owner discussion:
- Project Director: The package plan should separate design, construction, and supervision responsibilities.
- Technical Manager: Transit interface, public access, safety expectations, and BIM coordination are central owner concerns.
- Cost Finance Manager: Keep package scopes clear enough for comparable quotation.
- Package Manager: Each package needs role-specific capability, bid content asks, and owner comparison focus.
- Owner Control Manager: Supervision must be independent from construction delivery."""


def company_pool_case() -> str:
    return """Project id: project_001
Project name: User Specified Construction Project
Project type: user_defined
Location: Macau
Owner intent: Build a compact public service and transport interchange facility in Macau.
Scale hint: to be refined by owner agents
Budget hint: to be refined by owner agents
Schedule hint: to be refined by owner agents
Constraints: ['package brief to be refined by owner agents']"""


def contractor_member_case() -> str:
    return """Stage: bid_participation_decision
Round type: initial_opinion
Company: Great Bay Construction Ltd. (contractor)
Package: contractor_package
Agent: Construction Technical Manager, Construction Technical Manager, Construction Technical Department
Responsibilities: ['prepare construction method']
Context: Company discusses whether to bid for a compact public service and transport interchange facility.
Previous message ids to consider: []"""


def roster_contractor_case() -> str:
    return """Company id: contractor_001
Company name: Great Bay Construction Ltd.
Role: contractor
Profile: Main contractor with dense urban construction experience.
Strengths: ['urban site management', 'local subcontractor network']
Weaknesses: ['needs transit interface support']
Capability areas: ['building construction']
Past experience: ['mixed-use facility']
Capacity: large construction team
Risk signals: ['interface risk']
Eligible packages: ['contractor_package']"""


def roster_owner_case() -> str:
    return """Company id: owner_001
Company name: Harbour City Development Owner Ltd.
Role: owner
Profile: Owner organization for urban construction projects.
Strengths: ['clear mandate']
Weaknesses: ['needs coordination']
Capability areas: ['owner package management']
Past experience: ['urban renewal']
Capacity: single owner body
Risk signals: ['public scrutiny']
Eligible packages: ['design_package', 'contractor_package', 'supervision_package']"""


def roster_designer_case() -> str:
    return """Company id: designer_001
Company name: Apex Integrated Design Ltd.
Role: designer
Profile: Design consultant with mixed-use project experience.
Strengths: ['urban design', 'BIM coordination']
Weaknesses: ['limited supervision resources']
Capability areas: ['architecture design']
Past experience: ['station interface design']
Capacity: medium design team
Risk signals: ['interface complexity']
Eligible packages: ['design_package']"""


def owner_evaluation_case() -> str:
    return """Package id: contractor_package
Package name: Main Construction Package
Scope: Construct a compact public service and transport interchange facility.
Required role: contractor
Package capability needs: ['urban construction logistics capability', 'MEP coordination capability', 'safety management capability']
Owner bid content asks: ['construction method', 'resources', 'schedule', 'risk response']
Owner comparison focus: ['delivery confidence', 'technical fit', 'risk control', 'price reasonableness']
Owner decision policy: Select the bidder that best balances delivery confidence, risk control, and affordability.

Owner discussion:
- Project Director: The site is compact and public access must remain safe during works.
- Cost Manager: Price matters, but underpriced bids with weak risk plans could create later claims.
- Technical Manager: Interface coordination and construction sequencing are the key differentiators.

Bids:

bid_id: bid_contractor_package_001
bidder_id: contractor_001
bidder_name: Urban Link Builders Ltd.
bidder_type: company
quotation: 22986082
technical_proposal: Compact site logistics plan with phased public access control.
implementation_plan: 24 month delivery with early utility coordination.
schedule_commitment: Complete main works in 24 months.
owner_control_response: Responds to package requirements through urban construction logistics and safety management capability.
risk_response: Weekly interface meetings and contingency crews.
submission_summary: Lower price, strong schedule, limited specialist depth and lean resources.

---

bid_id: bid_contractor_package_002
bidder_id: contractor_002
bidder_name: InfraLink Builders
bidder_type: company
quotation: 62292647
technical_proposal: Transport-interface construction method with stronger specialist team.
implementation_plan: 28 month delivery with detailed staging and risk workshops.
schedule_commitment: Complete main works in 28 months.
owner_control_response: Responds to package requirements through MEP coordination, construction planning, and quality documentation capability.
risk_response: Dedicated transit interface manager and independent checks.
submission_summary: Higher price, stronger interface risk control."""


def bid_document_case() -> str:
    return """Bidder id: contractor_002
Bidder name: InfraLink Builders
Package id: contractor_package
Package name: Main construction package
Scope: Construct a compact public service and transport interchange facility in Macau.
Required role: contractor
Package capability needs: ['urban construction capability', 'safety management', 'interface coordination']
Owner bid content asks: ['construction method', 'resources', 'schedule', 'risk response']
Pricing asks: Submit a lump-sum MOP quotation as one JSON number.
Bidder context:
- contractor_002: InfraLink Builders (contractor)
  profile: Larger contractor specializing in transport and civil infrastructure.
  strengths: ['self-perform most trades including MEP installation', 'strong project controls', 'established supply chain']
  weaknesses: ['higher overheads', 'less flexible on design changes', 'aggressive change order reputation']
  capabilities: ['large-scale construction management capability', 'integrated design-build coordination for transport facilities', 'quality assurance and safety systems']
  past experience: ['major bus interchange simulation project', 'pedestrian underpass simulation project']
  capacity: Can handle projects up to MOP 240 million, with a workforce of 200 and modern equipment fleet.
  risk signals: ['pricing may be high', 'key management may rotate across projects']
Participation decisions:
- contractor_002: bid; reason: strong fit for construction scope, but needs disciplined risk review and value engineering.
Relevant internal discussion:
- Technical Manager: The compact site is buildable if logistics and utility interfaces are controlled early.
- Commercial Manager: Our overhead is high, so the proposal must justify price through delivery confidence and risk control.
- Executive: Submit a standalone bid with clear value engineering and capability-fit language."""
