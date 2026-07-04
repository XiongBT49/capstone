from __future__ import annotations


def contractor_consortium_bid_document_case() -> str:
    return """Bidder id: consortium_contractor_package_001
Bidder name: Skyline-Precision Consortium
Bidder type: consortium
Package id: contractor_package
Package name: Construction and Installation Package
Scope: Construct a compact Macau transport interchange including civil works, structural works, MEP installation using owner-supplied equipment, construction staging under live-traffic interfaces, utility connections, testing, handover, site safety, and public access coordination.
Required role: contractor
Package capability needs: ['urban construction logistics', 'MEP installation coordination', 'live-traffic staging', 'site safety', 'quality records', 'utility interface management']
Owner bid content asks: ['construction method', 'resource plan', 'schedule commitment', 'payment milestones tied to quality records', 'risk response', 'quotation']
Pricing asks: Submit one lump-sum MOP quotation for the full construction and installation package.
Bidder context:
consortium name: Skyline-Precision Consortium
lead company: contractor_002
member company ids: ['contractor_002', 'contractor_003']
formation reason: Skyline brings MEP installation and project controls while Precision brings civil works, structural quality, and live-traffic staging. Neither company wanted to carry the full package alone.
role split: {'contractor_002': 'Lead bidder, MEP installation coordination, cost control, schedule management, owner reporting', 'contractor_003': 'Civil and structural works, live-traffic staging, utility coordination, site safety records'}
agreement summary: The members share bidder accountability and must cover the complete package, not only their own work packages. Both companies accepted joint quality reporting and price-risk exposure.
member profiles:
- contractor_002: Skyline Construction Group Ltd. (contractor)
  profile: MEP-heavy contractor with strong cost controls and fast mobilization.
  strengths: ['MEP installation coordination', 'project controls', 'quality documentation']
  weaknesses: ['limited Macau live-traffic experience', 'less local civil subcontractor depth']
  capabilities: ['MEP installation', 'schedule management', 'cost control']
  past experience: ['airport terminal fit-out simulation', 'public building MEP simulation']
  capacity: Medium-large team with tight senior manager availability.
  risk signals: ['margin pressure', 'needs local civil partner']
- contractor_003: Precision Civil Works Ltd. (contractor)
  profile: Civil and structural contractor with careful quality records and local traffic staging experience.
  strengths: ['civil works', 'structural quality', 'live-traffic staging']
  weaknesses: ['limited in-house MEP installation', 'small commercial team']
  capabilities: ['civil construction', 'structural works', 'site safety management']
  past experience: ['urban road deck simulation', 'compact depot civil works simulation']
  capacity: Medium team, cannot absorb major unpriced scope changes.
  risk signals: ['MEP dependency', 'claim exposure if package scope is underpriced']
Participation decisions:
- contractor_002: bid_with_consortium; reason: Strong MEP and cost-control fit, but needs a Macau civil and traffic partner to bid credibly.
- contractor_003: bid_with_consortium; reason: Strong civil capability, but needs MEP partner for full-package accountability.
Relevant internal discussion:
- Skyline Commercial Lead said the price must cover full construction, MEP installation coordination, live traffic staging risk, and joint reporting, not only Skyline's MEP work.
- Precision Project Manager said civil staging and safety records need real site resources and cannot be treated as a small add-on.
- Consortium Lead said a low symbolic number would undermine credibility because both companies accepted complete package responsibility."""


def contractor_independent_pricing_case() -> str:
    return """Bidder id: contractor_003
Bidder name: Pinnacle Infrastructure Ltd.
Bidder type: company
Package id: contractor_package
Package name: Construction Package
Scope: Construction of a compact Macau public-service transport interchange including site preparation, utilities, structural works, MEP installation using owner-supplied equipment, finishing, testing, live-traffic staging, public access coordination, and interface with design and supervision packages.
Required role: contractor
Package capability needs: ['urban construction logistics', 'MEP installation coordination', 'live-traffic staging', 'site safety', 'quality records', 'utility interface management']
Owner bid content asks: ['construction method', 'resource plan', 'schedule commitment', 'cost breakdown', 'risk response', 'quotation']
Pricing asks: Submit one lump-sum MOP quotation for the full construction package.
Bidder context:
- contractor_003: Pinnacle Infrastructure Ltd. (contractor)
  profile: Specialist urban interchange contractor with strong MEP coordination and premium delivery discipline.
  strengths: ['direct interchange experience', 'live-traffic staging', 'MEP coordination', 'strict scope control']
  weaknesses: ['premium pricing', 'limited tolerance for owner-driven scope change', 'senior team capacity is tight']
  capabilities: ['urban construction', 'live-traffic staging', 'MEP installation coordination', 'site safety management']
  past experience: ['compact urban bus interchange simulation', 'transit station live-interface works simulation']
  capacity: Medium-large team, but key senior managers are already committed to another handover period.
  risk signals: ['premium cost base', 'will price contingency for night works and traffic permits', 'protects margin aggressively']
Participation decisions:
- contractor_003: bid; reason: We can credibly deliver the full package alone, but our premium specialist team and tight senior capacity mean we should not chase the lowest market price.
Relevant internal discussion:
- Commercial Lead said the bid should not copy a market benchmark; our price must carry night-work logistics, permit uncertainty, and senior manager scarcity.
- Construction Director said we can win on technical reliability, but only if the lump sum protects traffic-staging risk and avoids unpriced scope creep.
- General Manager said the quotation should be competitive enough to stay in the contest while visibly reflecting Pinnacle's specialist premium and contingency."""
