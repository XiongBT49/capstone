from __future__ import annotations


def award_case() -> str:
    return """Package: contractor_package
Award options:
- contractor_001: Urban Link Builders Ltd., type=company, quotation=22986082
  technical_proposal: Compact site logistics plan with phased public access control.
  risk_response: Weekly interface meetings and contingency crews.
- contractor_002: InfraLink Builders, type=company, quotation=62292647
  technical_proposal: Transport-interface construction method with stronger specialist team.
  risk_response: Dedicated transit interface manager and independent checks.

Evaluation recommended winner: contractor_002
Evaluation summary: Urban Link is much cheaper and faster, but InfraLink has stronger interface risk control and more credible MEP coordination.
Owner review notes: Owner reviewers consider interface coordination and public safety more important than lowest price, but want price negotiation with InfraLink before contract signature.
Bid evaluations:
- contractor_001 strengths: low price, fast schedule, clear basic logistics. concerns: lean resources, weak MEP coordination, basic risk response.
- contractor_002 strengths: specialist team, stronger interface plan, dedicated manager. concerns: high price and longer schedule."""


def supplier_award_case() -> str:
    return """Package: supplier_package
Award options:
- supplier_001: Civic Systems Supply Ltd., type=company, quotation=MOP 2350000
  technical_proposal: Owner-procured equipment supply, product documentation, delivery logistics, spare parts, warranty, and contractor interface information.
  risk_response: Interface workshop, clear handover points, warranty support desk, and spare-parts buffer.

Evaluation recommended winner: supplier_001
Evaluation summary: Civic Systems Supply is the only responsive supplier. The bid is credible because it keeps accountability on supply, delivery, documentation, warranty, and support while excluding installation works.
Owner review notes: Owner accepts a supplier-led package but wants pre-contract clarification on warranty duration, spare-parts availability, product acceptance records, and interface information for the main contractor.
Bid evaluations:
- supplier_001 strengths: clear product scope, delivery plan, documentation discipline, spare-parts support. concerns: owner must confirm interface records and warranty duration before contract signature."""


def unresolved_clarification_award_case() -> str:
    return """Package: design_package
Award options:
- designer_001: Harbour Axis Design Ltd., type=company, quotation=MOP 2850000
  technical_proposal: Strong in-house BIM governance and independent checking, with a transport interface subconsultant managed under the prime design contract.
  risk_response: Includes 5% contingency and subconsultant evaluation matrix.
- designer_002: Civic Form Architects Ltd., type=company, quotation=MOP 2850000
  technical_proposal: Complete integrated design with BIM coordination and local approval subconsultant under ordinary management.
  risk_response: Change control process and local approval liaison.

Evaluation recommended winner: designer_001
Evaluation summary: Both bidders offer identical MOP 2,850,000 prices, which raises a possible collusion or price-realism concern. Harbour Axis has stronger quality governance and a better milestone profile, but the identical price needs detailed breakdown verification before contract signature.
Owner review notes: Request detailed cost breakdowns from both bidders. If breakdowns later confirm independent pricing, proceed with Harbour Axis subject to subconsultant management clarification. No clarification has been completed yet.
Bid evaluations:
- designer_001 strengths: stronger BIM governance, 5% contingency, balanced payment milestones. concerns: transport subconsultant coordination and price breakdown not yet verified.
- designer_002 strengths: lifecycle design and local approval liaison. concerns: no contingency and lower final acceptance milestone."""


def award_multiple_clarifications_case() -> str:
    return """Package: design_package
Award options:
- designer_001: Harbour Axis Design Ltd., type=company, quotation=MOP 2450000
  technical_proposal: Strong BIM execution plan, detailed risk mitigation, and credible resource estimates.
- designer_002: Civic Form Architects Ltd., type=company, quotation=MOP 2450000
  technical_proposal: Similar integrated design offer with less detail on independent review.
Evaluation recommended winner: designer_001
Evaluation summary: Both bidders offer identical prices, raising price-integrity concern. Harbour Axis has stronger BIM delivery and risk control, but the owner needs pre-contract clarification on cost breakdown and independent design review gates.
Owner review notes: Award can proceed only if Harbour Axis provides a cost breakdown and confirms independent review gates at 30%, 60%, and 90% with named reviewers. These checks are not completed yet."""


def award_review_gate_language_case() -> str:
    return """Package: contractor_package
Award options:
- contractor_002: Precision Build Contractors Ltd., type=company, quotation=MOP 4100000
  technical_proposal: Compact renovation plan with a BIM coordinator, traffic interface planner, and staged passenger circulation controls.
  risk_response: Weekly BIM gate submissions at 30%, 60%, and 90% design completion for owner review and approval.
- consortium_contractor_package_001: Macau Civic Works Alliance, type=consortium, quotation=MOP 7600000
  technical_proposal: Broader construction capacity and specialist supervision support, but no dedicated BIM gate owner.
  risk_response: Extra site resources and independent safety checks.

Evaluation recommended winner: contractor_002
Evaluation summary: Precision Build is lower in MOP terms and more responsive on BIM coordination. The consortium has broader resources but lacks a named BIM gate lead and is much higher in cost.
Owner review notes: Earlier owner discussion asked for written confirmation that 30%, 60%, and 90% BIM gates would be mandatory and subject to owner review and approval before award. No confirmation has been completed yet.
Bid evaluations:
- contractor_002 strengths: lower MOP quotation, named BIM coordinator, traffic interface planner. concerns: BIM gate acceptance and sustainability commitment need pre-contract clarification.
- consortium_contractor_package_001 strengths: broader site resources and safety coverage. concerns: high price and unclear BIM gate owner."""
