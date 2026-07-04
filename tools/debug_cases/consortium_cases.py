from __future__ import annotations


def consortium_case() -> str:
    return """Package:
contractor_package: Main Construction Package
Scope: Build a compact public service and transport interchange facility.
Required role: contractor
Package capability needs: ['urban construction capability', 'safety management capability', 'interface coordination capability']
Proposal requirements: ['construction method', 'resources', 'schedule', 'risk response']

Lead company:
- contractor_001: Golden Bridge Construction Ltd. (contractor)
  profile: Construction firm focused on excavation and foundations.
  strengths: ['deep foundation expertise', 'good project management']
  weaknesses: ['less experience with above-ground finishes', 'limited MEP coordination']
  capabilities: ['deep foundation and excavation capability']
  capacity: Medium - can manage one complex project
  risks: ['specialized equipment dependency']

Package participation decisions:
- contractor_001: bid_with_consortium; reason: strong fit for foundations but weak for finishes and MEP.
- contractor_002: bid; reason: strong public-facing construction and MEP coordination, but weaker in deep excavation.

Candidate partners:
- contractor_002: Urban Link Builders Ltd. (contractor)
  profile: Contractor with public facility delivery and MEP coordination strength.
  strengths: ['public-facing finishes', 'MEP coordination', 'local subcontractor network']
  weaknesses: ['limited deep excavation equipment']
  capabilities: ['urban site logistics', 'building services coordination']
  capacity: Medium-large team
  risks: ['subcontractor coordination risk']

Discussion:
- Technical Manager (contractor_001, consortium_need_statement): We can lead foundations, but should not take MEP and public-facing finishes alone.
- Project Director (contractor_002, partner_response): We can cover finishes and MEP if commercial risk and lead authority are clear.
- Commercial Manager (contractor_001, consortium_agreement): A split bid is credible if contractor_001 leads groundworks and contractor_002 leads building services and finishes."""


def same_role_competition_collapse_case() -> str:
    return """Package:
design_package: Integrated Design Package
Scope: Design a compact public-service transport interchange with architecture, structure, MEP coordination, BIM, live-traffic interfaces, and owner review gates.
Required role: designer
Package capability needs: ['integrated design coordination', 'transport interface design', 'MEP coordination', 'BIM coordination']
Proposal requirements: ['design method', 'key staff', 'interface plan', 'risk response']

Lead company:
- designer_001: Harbour Axis Design Ltd. (designer)
  profile: Architecture-led design firm with BIM coordination and public facility experience.
  strengths: ['architecture', 'BIM coordination', 'owner review documentation']
  weaknesses: ['limited transport interchange design']
  capabilities: ['integrated design leadership', 'subconsultant management']
  capacity: Medium
  risks: ['transport interface learning curve']

Package participation decisions:
- designer_001: bid_with_consortium; reason: wants a transport interface partner.
- designer_002: bid_with_consortium; reason: wants a specialist MEP partner.
- designer_003: bid_with_consortium; reason: wants a transport interchange reference partner.

Candidate partners:
- designer_002: Urban Link Design Studio (designer)
  profile: Civil and structural design studio with limited MEP design depth.
  strengths: ['structure', 'urban civil interfaces']
  weaknesses: ['limited MEP coordination']
  capabilities: ['civil design', 'structural design']
  capacity: Medium
  risks: ['needs MEP specialist']

- designer_003: Civic Form Architects (designer)
  profile: Multidisciplinary architecture studio with public facility experience but no transport interchange reference.
  strengths: ['architecture', 'public facility planning']
  weaknesses: ['limited transport interchange reference']
  capabilities: ['design coordination', 'sustainability review']
  capacity: High
  risks: ['transport interface credibility']

Discussion:
- Design Director (designer_001, external_role_negotiation): Harbour Axis proposes a three-company alliance where we lead owner interface, designer_002 owns transport and MEP coordination, and designer_003 leads architecture and sustainability.
- Principal (designer_002, external_role_negotiation): Civic Blueprint is interested in the alliance and can discuss taking transport interfaces, but our profile still shows limited MEP depth and we also wanted a specialist partner.
- Managing Partner (designer_003, external_accountability_confirmation): Urban Form supports the alliance if Civic Blueprint takes engineering delivery, while we lead design vision and sustainability.
- Design Director (designer_001, external_accountability_confirmation): The three-way alliance sounds cooperative, but it would absorb all design competitors and relies on each firm claiming responsibilities that their profiles only partly support."""


def same_role_complementary_consortium_case() -> str:
    return """Package:
supervision_package: Independent Third-Party Supervision Package
Scope: Independent supervision for a compact transport interchange renovation, including resident site monitoring, quality review, reporting, sample handling oversight, owner escalation, and interface observation.
Required role: supervisor
Package capability needs: ['resident site monitoring', 'quality review', 'sample handling', 'owner escalation', 'reporting discipline']
Proposal requirements: ['supervision approach', 'team availability', 'quality approach', 'risk response']

Lead company:
- supervisor_003: Precision Monitoring Ltd. (supervisor)
  profile: Documentation-led supervision firm with strong quality review, sample handling records, and owner reporting, but limited resident site coverage.
  strengths: ['quality review', 'sample handling records', 'reporting discipline', 'owner escalation']
  weaknesses: ['limited full-time site monitoring capacity', 'thin safety inspection bench']
  capabilities: ['quality review capability', 'sample handling capability', 'reporting discipline capability']
  capacity: Small specialist team
  risks: ['coverage gap during peak construction activity']

Package participation decisions:
- supervisor_003: bid_with_consortium; reason: needs resident site monitoring partner.
- supervisor_001: bid; reason: can bid alone, but wants stronger documentation leadership if fee share and authority are clear.
- supervisor_002: bid; reason: can bid alone with a lean service model.

Candidate partners:
- supervisor_001: Pacific Site Supervision Ltd. (supervisor)
  profile: Resident-site supervision firm with strong monitoring, safety tracking, and owner escalation experience.
  strengths: ['resident site monitoring', 'safety tracking', 'interface observation', 'owner escalation']
  weaknesses: ['sample handling documentation is less mature']
  capabilities: ['site monitoring capability', 'safety tracking capability', 'interface observation capability']
  capacity: Available resident team
  risks: ['documentation burden may stretch back office']

- supervisor_002: Civic Oversight Services Ltd. (supervisor)
  profile: Lean supervision firm with flexible staffing and basic quality checks.
  strengths: ['competitive pricing', 'flexible staffing']
  weaknesses: ['less experience with BIM review', 'smaller transport track record']
  capabilities: ['site monitoring capability', 'quality review capability']
  capacity: Medium
  risks: ['training needed for BIM review']

Discussion:
- Director (supervisor_003, external_role_negotiation): Precision needs one resident monitoring partner, not a broad merger. We will lead quality review, sample records, reporting, and owner escalation.
- Operations Lead (supervisor_001, external_role_negotiation): Pacific will abandon its solo bid if it receives resident monitoring authority, a defined fee share, and shared bidder accountability for site observations.
- Director (supervisor_003, external_accountability_confirmation): Precision accepts Pacific as the only partner. Civic stays outside as an independent competitor because it does not fill the resident monitoring gap better than Pacific.
- Operations Lead (supervisor_001, external_accountability_confirmation): Pacific accepts shared bidder accountability with Precision. Precision leads documentation and sample records; Pacific leads resident monitoring and safety tracking."""
