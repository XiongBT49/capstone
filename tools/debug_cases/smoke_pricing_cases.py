from __future__ import annotations


def supplier_trader_pricing_case() -> str:
    return """Bidder id: supplier_002
Bidder name: Harbour Equipment Trading Co.
Bidder type: company
Package id: supplier_package
Package name: Public Interface Equipment Supply Package
Scope: Supply public-service counters, passenger information displays, access-control devices, spare parts, manuals, warranty support, delivery documentation, and technical support.
Required role: supplier
Package capability needs: ['equipment supply', 'delivery logistics', 'quality documentation', 'warranty support']
Owner bid content asks: ['product fit', 'delivery plan', 'documentation', 'warranty', 'risk response', 'quotation']
Pricing asks: Submit one MOP lump-sum quotation for the full 24-month supervision service period.
Bidder context:
- supplier_002: Harbour Equipment Trading Co. (supplier)
  profile: Trading company using cost-effective sourcing and flexible procurement.
  strengths: ['cost-effective sourcing', 'flexible procurement options', 'local logistics network']
  weaknesses: ['less specialized public transport equipment', 'weaker quality documentation', 'limited after-sales technical support']
  capacity: Can manage multiple supply orders but relies on OEM documents and external technical support.
  risk signals: ['quality consistency risk', 'limited after-sales support', 'OEM dependency']
Participation decisions:
- supplier_002: bid; reason: Bid competitively by using trading margins and local logistics, but disclose support limitations.
Relevant internal discussion:
- Procurement Lead said the bid should not copy the premium specialist supplier because our avoided cost is in-house specialist support.
- Commercial Manager said the quotation must still carry OEM documentation, freight, spare parts, and capped after-sales response."""


def contractor_large_solo_pricing_case() -> str:
    return """Bidder id: contractor_003
Bidder name: Skyline Contractors Ltd.
Bidder type: company
Package id: contractor_package
Package name: Construction and Installation Package
Scope: Civil works, structural works, MEP installation using owner-supplied equipment, utility connections, testing, handover, live-traffic staging, public access coordination, and quality records.
Required role: contractor
Package capability needs: ['civil construction', 'MEP installation', 'live-traffic staging', 'site safety', 'utility coordination']
Owner bid content asks: ['construction method', 'resource plan', 'schedule commitment', 'quality records', 'risk response', 'quotation']
Pricing asks: Submit one MOP lump-sum quotation.
Bidder context:
- contractor_003: Skyline Contractors Ltd. (contractor)
  profile: Large contractor with broad in-house capability and strong safety and quality systems.
  strengths: ['self-performing trades', 'large workforce', 'strong safety system', 'quality system']
  weaknesses: ['higher price point', 'less flexible for a compact small project']
  capacity: Can mobilize large workforce and equipment, suitable for main contractor role.
  risk signals: ['corporate overhead may be uncompetitive', 'small-project attention risk']
Participation decisions:
- contractor_003: bid; reason: Bid alone using in-house capability and a sharpened margin to stay competitive.
Relevant internal discussion:
- Operations Director said the price must reflect full self-performance, safety systems, and live-traffic staging without joint-venture management cost.
- Commercial Lead said we can avoid consortium coordination and shared bonding cost, but cannot ignore corporate overhead and compact-site disruption."""


def supervisor_joint_venture_pricing_case() -> str:
    return """Bidder id: consortium_supervision_package_001
Bidder name: Precision-Guardian Supervision JV
Bidder type: consortium
Package id: supervision_package
Package name: Independent Third-Party Supervision Package
Scope: 24-month independent site monitoring, quality review, reporting, sample handling oversight, owner escalation, safety expectation tracking, payment review, and interface observation for the full project duration.
Required role: supervisor
Package capability needs: ['site monitoring', 'quality review', 'reporting discipline', 'sample handling', 'owner escalation']
Owner bid content asks: ['24-month supervision approach', 'team availability for full duration', 'quality approach', 'reporting frequency', 'risk response', 'quotation']
Pricing asks: Submit one MOP lump-sum quotation.
Bidder context:
consortium name: Precision-Guardian Supervision JV
lead company: supervisor_002
member company ids: ['supervisor_002', 'supervisor_003']
formation reason: Precision adds documentation and owner reporting while Guardian adds resident site attention and safety checks.
role split: {'supervisor_002': 'documentation, reporting, owner escalation, payment review', 'supervisor_003': 'resident monitoring, quality inspections, safety tracking, sample handling'}
agreement summary: Members share liability, coordinate weekly, and may use specialist MEP review support if needed.
member profiles:
- supervisor_002: Precision Monitoring Services, cost-effective documentation-led supervision with smaller team and MEP gap.
- supervisor_003: Guardian Site Services, boutique safety-focused supervision with limited formal reporting systems.
Participation decisions:
- supervisor_002: bid_with_consortium; reason: needs resident coverage and safety partner.
- supervisor_003: bid_with_consortium; reason: needs reporting discipline and owner interface support.
Relevant internal discussion:
- Precision said the quotation must carry reporting discipline, payment review time, and possible specialist MEP review.
- Guardian said the bid must price resident coverage and safety inspections, but stay below a comprehensive solo supervision firm."""


def supervisor_no_month_count_pricing_case() -> str:
    return """Bidder id: supervisor_001
Bidder name: Integrity Supervision Services Ltd.
Bidder type: company
Package id: supervision_package
Package name: Independent Third-Party Supervision Package
Scope: Independent third-party supervision of construction and installation, including site monitoring, quality review, safety expectation tracking, reporting discipline, sample handling, owner escalation, and interface observation for the full project duration.
Required role: supervisor
Package capability needs: ['site monitoring', 'quality review', 'reporting discipline', 'sample handling', 'owner escalation']
Owner bid content asks: ['full project-duration supervision approach', 'team availability', 'quality approach', 'reporting frequency', 'risk response', 'quotation']
Pricing asks: Submit one MOP lump-sum quotation for the full project-duration supervision service. No month count is stated by the owner.
Bidder context:
- supervisor_001: Integrity Supervision Services Ltd. (supervisor)
  profile: Comprehensive supervision firm with strong independence, quality review, reporting discipline, and owner escalation.
  strengths: ['resident site monitoring', 'quality review', 'reporting discipline', 'owner escalation']
  weaknesses: ['sample handling uses owner-approved testing provider', 'higher staff cost than lean firms']
  capacity: Can cover the full project-duration supervision package with resident staff and backup inspectors.
  risk signals: ['workload spikes during testing', 'sample handling turnaround risk']
Participation decisions:
- supervisor_001: bid; reason: Bid alone with testing provider support under single-point supervision accountability.
Visible competing bidder profiles:
- supervisor_002: lean supervision bidder with lighter resident coverage and lower reporting depth.
Relevant internal discussion:
- Quality Lead said the proposal must keep the full project-duration service boundary and price staffing depth, not a shorter assumed service period.
- Commercial Lead said payment milestones can follow reporting deliverables, but we should not invent a month count that the owner did not state."""


def supplier_niche_integrator_pricing_case() -> str:
    return """Bidder id: supplier_003
Bidder name: Apex Equipment Solutions Ltd.
Bidder type: company
Package id: supplier_package
Package name: Public Interface Equipment Supply Package
Scope: Supply ticketing, passenger displays, access control, security equipment, public address interfaces, spare parts, delivery documentation, warranty, and technical support.
Required role: supplier
Package capability needs: ['public interface equipment', 'system integration', 'quality documentation', 'warranty support']
Owner bid content asks: ['product fit', 'delivery plan', 'technical integration', 'documentation', 'warranty', 'quotation']
Pricing asks: Submit one MOP lump-sum quotation.
Bidder context:
- supplier_003: Apex Equipment Solutions Ltd. (supplier)
  profile: Niche high-end public interface systems supplier with strong technical integration support.
  strengths: ['ticketing and displays', 'security integration', 'technical support', 'quality documentation']
  weaknesses: ['limited public address product range', 'smaller logistics network', 'premium pricing']
  capacity: Can cover the full interface package only by managing a PA subcontractor and logistics partner.
  risk signals: ['subcontracted PA interface', 'premium technical support cost', 'logistics partner dependency']
Participation decisions:
- supplier_003: bid; reason: Bid alone as accountable integrator with subcontracted PA system and logistics partner.
Relevant internal discussion:
- Technical Lead said the price must carry integration testing, wiring interface checks, and warranty response visits.
- Commercial Manager said we should not copy a full-range supplier's package price because our cost base has premium systems plus subcontract and logistics management."""


def supplier_full_range_pricing_case() -> str:
    return """Bidder id: supplier_001
Bidder name: Civic Systems Supply Ltd.
Bidder type: company
Package id: supplier_package
Package name: Public Interface Equipment Supply Package
Scope: Supply ticketing machines, passenger information displays, public address equipment, access-control devices, spare parts, manuals, warranty, after-sales support, delivery documentation, and contractor interface information.
Required role: supplier
Package capability needs: ['full product coverage', 'regional stock', 'delivery logistics', 'quality documentation', 'maintainability support']
Owner bid content asks: ['product fit', 'delivery plan', 'documentation', 'warranty', 'risk response', 'quotation']
Pricing asks: Submit one MOP lump-sum quotation.
Bidder context:
- supplier_001: Civic Systems Supply Ltd. (supplier)
  profile: Full-range supplier of public interface equipment and MEP components with logistics and after-sales support.
  strengths: ['comprehensive product range', 'regional warehouse stock', 'quality documentation', 'maintainability support', 'after-sales support']
  weaknesses: ['higher unit cost for specialized items', 'limited local stock']
  capacity: Can handle the full equipment package for one interchange project.
  risk signals: ['imported item lead times', 'price premium concern', 'regional warehouse dependency']
Participation decisions:
- supplier_001: bid; reason: Bid as single accountable supplier using broad product coverage and regional stock.
Relevant internal discussion:
- Supply Chain Lead said the price should carry regional warehouse reservation, imported item lead-time premium, and spare-parts stock.
- Service Lead said warranty and maintainability support require real allowance, not the same price as a niche integrator or trading company."""


def contractor_subcontracted_jv_pricing_case() -> str:
    return """Bidder id: consortium_contractor_package_001
Bidder name: Bayline-Pioneer Transit JV
Bidder type: consortium
Package id: contractor_package
Package name: Construction and Installation Package
Scope: Civil works, structural works, MEP installation using owner-supplied equipment, BIM coordination, utility connections, testing, handover, live-traffic staging, public access coordination, and quality records.
Required role: contractor
Package capability needs: ['civil construction', 'MEP installation', 'BIM coordination', 'live-traffic staging', 'site safety', 'utility coordination']
Owner bid content asks: ['construction method', 'resource plan', 'schedule commitment', 'quality records', 'risk response', 'quotation']
Pricing asks: Submit one MOP lump-sum quotation.
Bidder context:
consortium name: Bayline-Pioneer Transit JV
lead company: contractor_001
member company ids: ['contractor_001', 'contractor_003']
formation reason: Bayline brings traffic staging and owner coordination while Pioneer brings civil and structural strength; both need a jointly managed MEP/BIM specialist.
role split: {'contractor_001': 'lead project management, MEP/BIM subcontract management, owner-supplied equipment integration', 'contractor_003': 'civil works, structural works, live-traffic staging, site logistics'}
agreement summary: Members share liability and must price joint management, duplicated coordination, specialist MEP/BIM subcontract, insurance, and interface handovers.
member profiles:
- contractor_001: Bayline Construction Ltd., mid-sized contractor with staging strength, moderate bond capacity, and limited in-house MEP.
- contractor_003: Pioneer Civil Works Ltd., civil specialist with competitive structural works but smaller project management team.
Participation decisions:
- contractor_001: bid_with_consortium; reason: needs civil depth and shared risk to bid.
- contractor_003: bid_with_consortium; reason: needs MEP/BIM and owner interface support to cover the full package.
Relevant internal discussion:
- Bayline said the quotation must carry MEP/BIM subcontract cost, integration management, and bond pressure.
- Pioneer said civil pricing is competitive, but live-traffic staging and shared liability need contingency and cannot copy a solo contractor's overhead basis."""
