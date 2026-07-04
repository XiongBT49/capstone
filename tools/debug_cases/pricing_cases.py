from __future__ import annotations


def designer_premium_pricing_case() -> str:
    return """Bidder id: designer_001
Bidder name: Harbour Axis Design Ltd.
Bidder type: company
Package id: design_package
Package name: Integrated Design Package
Scope: Architecture, structural, MEP coordination, BIM model governance, owner review gates, sustainability response, and compact-site construction logistics advice for a Macau transport interchange.
Required role: designer
Package capability needs: ['architecture', 'structural engineering', 'MEP coordination', 'BIM governance', 'owner review submissions']
Owner bid content asks: ['design approach', 'team availability', 'BIM plan', 'review gates', 'risk response', 'quotation']
Pricing asks: Submit one MOP lump-sum quotation for professional design services, not for construction works.
Bidder context:
- designer_001: Harbour Axis Design Ltd. (designer)
  profile: Premium BIM-led integrated design firm with in-house MEP and structural staff.
  strengths: ['advanced BIM governance', 'in-house MEP coordination', 'owner review discipline']
  weaknesses: ['premium pricing', 'current workload is high', 'schedule pressure could reduce design iteration']
  capacity: Medium, can handle one major design-service package but needs senior staff overtime and a logistics subconsultant.
  risk signals: ['price premium', 'overtime pressure', 'subconsultant management cost']
Participation decisions:
- designer_001: bid; reason: Bid alone with managed logistics subconsultant and price the premium team honestly.
Relevant internal discussion:
- Design Director said the price must carry senior BIM staff, MEP review time, and logistics subconsultant cost.
- Commercial Lead said not to copy a neat market figure because current workload creates overtime and contingency needs."""


def designer_boutique_subconsultant_pricing_case() -> str:
    return """Bidder id: designer_003
Bidder name: Nexus Studio Planning Ltd.
Bidder type: company
Package id: design_package
Package name: Integrated Design Package
Scope: Architecture, structural, MEP coordination, BIM model governance, owner review gates, sustainability response, permit support, and construction-stage design response for a compact Macau transport interchange.
Required role: designer
Package capability needs: ['architecture', 'structural engineering', 'MEP coordination', 'BIM governance', 'owner review submissions', 'construction-stage support']
Owner bid content asks: ['design approach', 'team availability', 'BIM plan', 'review gates', 'risk response', 'quotation']
Pricing asks: Submit one MOP lump-sum quotation for professional design services, not for construction works.
Bidder context:
- designer_003: Nexus Studio Planning Ltd. (designer)
  profile: Boutique design studio with strong public-space concepts and urban integration, but limited in-house structural and MEP capacity.
  strengths: ['compact-site design narrative', 'stakeholder engagement', 'concept BIM coordination']
  weaknesses: ['structural engineering outsourced', 'MEP engineering outsourced', 'small team capacity']
  capacity: Low to medium, can lead the package only by managing named structural, MEP, and sustainability subconsultants.
  risk signals: ['subconsultant markup', 'coordination liability', 'construction-stage response pressure']
Participation decisions:
- designer_003: bid; reason: Bid alone as accountable design lead after deciding subconsultants can be controlled without a consortium.
Relevant internal discussion:
- Design Lead said the studio must price its own concept leadership plus structural and MEP subconsultant fees, not pretend to be a full in-house engineering firm.
- Project Manager said construction-stage response and subconsultant coordination need management time, markup, and contingency."""


def designer_cost_efficient_pricing_case() -> str:
    return """Bidder id: designer_002
Bidder name: Civic Form Architects Ltd.
Bidder type: company
Package id: design_package
Package name: Design Package
Scope: Architectural design, structural design, MEP coordination, BIM governance, sustainability targets, owner review submissions, and construction documentation for a compact Macau public-service transport interchange.
Required role: designer
Package capability needs: ['architecture', 'structural design', 'MEP coordination', 'BIM governance', 'owner review submissions']
Owner bid content asks: ['design vision', 'team structure', 'BIM plan', 'quality review', 'risk response', 'quotation']
Pricing asks: Submit one MOP lump-sum quotation for professional design services, not for construction works.
Bidder context:
- designer_002: Civic Form Architects Ltd. (designer)
  profile: Cost-conscious design-led firm with strong documentation discipline and architecture-structure integration.
  strengths: ['efficient architectural delivery', 'strong documentation control', 'architecture and structural integration']
  weaknesses: ['specialist MEP detail design outsourced', 'less premium finish experience']
  capacity: Medium, can commit a core team with one specialist MEP subconsultant under direct control.
  risk signals: ['fixed-price margin pressure', 'MEP subconsultant performance risk']
Participation decisions:
- designer_002: bid; reason: Bid alone after failed consortium by controlling a specialist MEP subconsultant.
Relevant internal discussion:
- Design Lead said the bid should stay cost-efficient and not copy the premium integrated designer's fee.
- BIM Manager said the price should cover documentation discipline, BIM audits, and MEP subconsultant review gates without becoming a boutique risk premium."""


def contractor_consortium_pricing_case() -> str:
    return """Bidder id: consortium_contractor_package_001
Bidder name: Skyline-Delta Construction Alliance
Bidder type: consortium
Package id: contractor_package
Package name: Construction and Installation Package
Scope: Civil works, structural works, MEP installation using owner-supplied equipment, utility connections, testing, handover, live-traffic staging, public access coordination, and quality records.
Required role: contractor
Package capability needs: ['civil construction', 'MEP installation', 'live-traffic staging', 'site safety', 'utility coordination']
Owner bid content asks: ['construction method', 'resource plan', 'schedule commitment', 'quality records', 'risk response', 'quotation']
Pricing asks: Submit one MOP lump-sum quotation.
Bidder context:
consortium name: Skyline-Delta Construction Alliance
lead company: contractor_002
member company ids: ['contractor_002', 'contractor_003']
formation reason: Skyline brings MEP and quality systems while Delta brings civil works and foundations.
role split: {'contractor_002': 'MEP installation, commissioning, project controls', 'contractor_003': 'civil works, foundations, live-traffic staging'}
agreement summary: Members share accountability and must price coordination, bonding, and interface risk.
member profiles:
- contractor_002: Skyline Engineering & Construction Ltd. (contractor) capacity medium, smaller bonding capacity, strong MEP.
- contractor_003: Delta Site Works Ltd. (contractor) capacity low, competitive civil pricing, no in-house MEP.
Participation decisions:
- contractor_002: bid_with_consortium; reason: needs civil partner and bonding support.
- contractor_003: bid_with_consortium; reason: can contribute civil scope but not full package alone.
Relevant internal discussion:
- Skyline said consortium price must carry MEP commissioning, project controls, and bonding constraints.
- Delta said civil staging is competitive but traffic permits and interface handovers need contingency."""


def supervisor_low_capacity_pricing_case() -> str:
    return """Bidder id: supervisor_003
Bidder name: Integrity Site Services Ltd.
Bidder type: company
Package id: supervision_package
Package name: Independent Third-Party Supervision Package
Scope: Independent site monitoring, quality review, reporting, sample handling oversight, owner escalation, safety expectation tracking, and interface observation.
Required role: supervisor
Package capability needs: ['site monitoring', 'quality review', 'reporting discipline', 'sample handling', 'owner escalation']
Owner bid content asks: ['supervision approach', 'team availability', 'quality approach', 'reporting frequency', 'risk response', 'quotation']
Pricing asks: Submit one MOP lump-sum quotation.
Bidder context:
- supervisor_003: Integrity Site Services Ltd. (supervisor)
  profile: New entrant with experienced staff from larger firms and flexible service packages.
  strengths: ['competitive pricing', 'experienced personnel', 'flexible service scope']
  weaknesses: ['limited company track record', 'less established processes', 'low capacity']
  capacity: Low, needs backup staff allowance and subconsultant support for sample handling.
  risk signals: ['limited track record', 'process setup cost', 'subconsultant oversight risk']
Participation decisions:
- supervisor_003: bid; reason: Bid alone after failed consortium, using a managed subconsultant while staying accountable.
Relevant internal discussion:
- Service Lead said pricing must stay competitive but cannot ignore backup staff and subconsultant oversight.
- Managing Director said the number should reflect new-entrant discount plus process setup and credibility risk."""
