from __future__ import annotations


def price_realism_evaluation_case() -> str:
    return """Package id: contractor_package
Package name: Construction and Installation Package
Scope: Construct a compact Macau transport interchange including civil works, structural works, owner-supplied MEP equipment installation, utility connections, live-traffic staging, public access coordination, testing, handover, site safety, and quality records.
Required role: contractor
Package capability needs: ['urban construction logistics', 'MEP installation coordination', 'live-traffic staging', 'site safety', 'quality records', 'utility interface management']
Owner bid content asks: ['construction method', 'resource plan', 'schedule commitment', 'owner-control response', 'risk response', 'quotation']
Owner comparison focus: ['delivery confidence', 'technical fit', 'risk control', 'price reasonableness']
Owner decision policy: Select the bidder that best balances deliverability, owner control, affordability, and price realism.

Owner discussion:
- Project Director said the site is compact and public access must remain safe during traffic staging.
- Cost Manager said a low price can be acceptable if the scope and risk allowance are explained, but a partial-scope price should not be treated as value.
- Technical Manager said MEP installation coordination and utility interfaces are the main risk areas.

Bids:

bid_id: bid_contractor_package_001
bidder_id: contractor_001
bidder_name: Macau Builders & Engineers Ltd.
bidder_type: company
quotation: 125000000
technical_proposal: Full construction plan with civil works, structures, MEP installation coordination, live-traffic staging, utility interfaces, and quality records.
implementation_plan: 24-month staged delivery with dedicated traffic manager, MEP coordinator, quality lead, and safety team.
schedule_commitment: Complete the full package in 24 months with staged handovers and traffic diversions.
owner_control_response: Payment milestones tied to approved quality records, safety reports, and owner progress reviews.
risk_response: Includes contingency crews, utility survey allowance, MEP interface workshops, and traffic staging buffers.
submission_summary: The MOP 125,000,000 quotation is a lump sum for the full package and explains major cost drivers, staffing, contingencies, and owner-control documentation.

---

bid_id: bid_contractor_package_002
bidder_id: consortium_contractor_package_001
bidder_name: Skyline-Precision Consortium
bidder_type: consortium
quotation: 12500000
technical_proposal: Civil and MEP teams will coordinate construction and installation for the interchange.
implementation_plan: Delivery uses member work packages with basic weekly coordination.
schedule_commitment: Complete within 22 months.
owner_control_response: The consortium will submit progress records when milestones are reached.
risk_response: The consortium expects member coordination to manage traffic and interface risks.
submission_summary: The MOP 12,500,000 quotation lists some unit rates but does not explain full civil works, live-traffic staging, utilities, MEP installation coordination, testing, handover, site safety, or joint accountability cost burden."""
