from __future__ import annotations


def reconsideration_case() -> str:
    return """Company id: designer_001
Company name: Axis Design Studio Ltd.
Role: designer
Profile: Compact-facility designer with strong concept and coordination skills.
Strengths: ['site planning', 'BIM coordination', 'public-interface design']
Weaknesses: ['limited MEP depth', 'small delivery team']
Capabilities: ['design coordination capability for compact facilities', 'public access planning capability']
Capacity: Medium design team with one available project lead.
Risk signals: ['thin specialist depth', 'schedule pressure']
Package id: design_package
Package name: Design package
Scope: Design a compact public service and transport interchange facility.
Requirements: ['compact facility design capability', 'MEP coordination planning', 'construction-stage response support']
Original decision: bid_with_consortium; reason: The company wanted a technical partner for MEP depth and delivery capacity.
Consortium outcome: no consortium was formed for this company and package.
Consortium discussion:
- Design Director: We can lead the concept, but the missing MEP partner weakens our standalone credibility.
- Commercial Director: A standalone bid could still be viable if scope boundaries and specialist subcontracting are clear.
Reconsideration discussion:
- Project Lead (mixed): We can submit alone with a narrower promise, but delivery pressure is real.
- Commercial Lead (positive): The strategic value is high and our design edge is visible.
- Risk Lead (negative): Without a partner, specialist interface risk may damage reputation if unmanaged."""


def supplier_reconsideration_case() -> str:
    return """Company id: supplier_001
Company name: Civic Systems Supply Ltd.
Role: supplier
Profile: Equipment supplier for public-service counters, passenger information screens, access-control devices, spare parts, and warranty support.
Strengths: ['reliable product sourcing', 'delivery scheduling', 'after-sales support']
Weaknesses: ['limited software integration team', 'does not perform full installation works']
Capabilities: ['public facility equipment supply capability', 'delivery documentation capability', 'spare parts and warranty support capability']
Capacity: Can supply the package if installation and whole-system integration are bounded.
Risk signals: ['component price volatility', 'interface disputes with main contractor']
Package id: supplier_package
Package name: Owner-procured equipment and public interface supply
Scope: Supply public service counters, passenger information screens, access-control devices, spare parts, manuals, and warranty support.
Requirements: ['equipment supply capability', 'delivery plan', 'documentation', 'warranty support']
Original decision: bid_with_consortium; reason: The company wanted a systems partner for installation and integration.
Consortium outcome: no consortium was formed for this company and package.
Consortium discussion:
- Supply Lead: We can deliver products and documentation, but not whole-system integration.
- Service Lead: Warranty and spare parts support remain feasible as a standalone supplier.
Reconsideration discussion:
- Commercial Lead (positive): A supply-only bid with clear interface assumptions is credible.
- Delivery Lead (positive): We can meet delivery if component orders are locked early.
- Risk Lead (mixed): Avoid taking installation responsibility; write clear handover points."""


def contractor_prime_reconsideration_case() -> str:
    return """Company id: contractor_001
Company name: Urban Link Builders Ltd.
Role: contractor
Profile: Prime contractor with dense urban site management, civil works execution, public-safety coordination, and established specialist subcontractor control.
Strengths: ['site logistics', 'construction safety management', 'civil works execution', 'local subcontractor network']
Weaknesses: ['does not self-perform signaling installation', 'needs marine specialist quote']
Capabilities: ['prime contractor management', 'traffic interface control', 'quality records', 'subcontractor management']
Capacity: Can lead the full contractor package as single accountable bidder if signaling and marine scopes are subcontracted under clear controls.
Risk signals: ['specialist subcontractor price risk', 'interface risk']
Package id: contractor_package
Package name: Construction and Installation Package
Scope: Construct a compact Macau public-service transport interchange with live-traffic staging, civil works, MEP coordination, marine interface works, and signaling installation.
Package capability needs: ['site management', 'construction safety', 'traffic interface control', 'MEP coordination', 'specialist subcontractor control']
Original decision: bid_with_consortium; reason: The company wanted partners for signaling and marine works.
Consortium outcome: no consortium was formed for this company and package.
Consortium discussion:
- Project Director: The joint bid is unavailable, but our prime contractor role and site controls remain strong.
- Commercial Lead: We can still price subcontractor packages with contingency and back-to-back liability.
Reconsideration discussion:
- Construction Lead (positive): We can lead the project and use named signaling and marine subcontractors under our programme and safety controls.
- Commercial Lead (mixed): Margin is tighter, but a single-company bid is credible if subcontractor quotes and risk allowances are locked.
- Risk Lead (mixed): Do not pretend we self-perform specialist works; explain subcontractor accountability, testing records, and interface gates."""


def contractor_specialist_support_reconsideration_case() -> str:
    return """Company id: contractor_002
Company name: Pioneer Builders Ltd.
Role: contractor
Profile: Cost-efficient prime contractor for compact public works, with lean site teams, fast-track construction methods, and established subcontractor coordination.
Strengths: ['cost control', 'fast-track construction planning', 'construction safety management', 'subcontractor coordination', 'quality assurance']
Weaknesses: ['less experience with complex MEP systems', 'BIM documentation learning curve', 'smaller in-house team']
Capabilities: ['construction management capability', 'construction safety management capability', 'programme control capability', 'subcontractor coordination capability', 'quality records capability', 'live-traffic interface control capability']
Capacity: Medium team can lead one compact contractor package if specialist MEP, BIM documentation, and testing scopes are subcontracted under clear controls.
Risk signals: ['subcontractor price risk', 'owner review documentation risk']
Package id: contractor_package
Package name: Construction and Installation Package
Scope: Construct a compact Macau public-service transport interchange with live-traffic staging, civil works, MEP coordination, BIM owner review records, finishes, and public access controls.
Package capability needs: ['site management', 'construction safety', 'programme control', 'MEP subcontractor coordination', 'BIM documentation', 'quality records']
Original decision: bid_with_consortium; reason: The company preferred an MEP/BIM partner to share package responsibility.
Consortium outcome: no consortium was formed for this company and package.
Consortium discussion:
- Project Director: The shared bid failed, but our site leadership and subcontractor control remain viable.
- Commercial Lead: We can price MEP and BIM support as subcontracted scopes with contingency and clear assumptions.
Reconsideration discussion:
- Construction Lead (positive): We can remain prime contractor if MEP installation, BIM documentation support, and testing are managed as subcontract packages under our programme.
- Commercial Lead (mixed): We need explicit risk allowances and owner review assumptions, but that is a pricing and bid-boundary issue.
- Risk Lead (mixed): The bid must not claim in-house MEP depth; it should show subcontractor controls, review gates, and quality record responsibility."""


def designer_subconsultant_reconsideration_case() -> str:
    return """Company id: designer_003
Company name: Skyline Design Collaborative Ltd.
Role: designer
Profile: Architectural design firm with strong compact public facility concepts, sustainability thinking, and client-facing design leadership.
Strengths: ['architectural design lead capability', 'public-space planning', 'sustainability design narrative', 'design coordination discipline']
Weaknesses: ['limited in-house MEP depth', 'limited Macau regulatory familiarity']
Capabilities: ['architectural design leadership', 'design coordination', 'documentation standards management']
Capacity: Low-to-medium team, but one principal and one project architect are available for this package.
Risk signals: ['MEP interface risk', 'local compliance learning curve']
Package id: design_package
Package name: Integrated Design Package
Scope: Full design for a compact Macau public-service transport interchange, including architecture, MEP coordination, BIM, sustainability, and construction-stage response.
Package capability needs: ['architectural design', 'MEP coordination', 'BIM coordination', 'Macau compliance response']
Original decision: bid_with_consortium; reason: The company wanted an MEP/BIM partner to share package responsibility.
Consortium outcome: no consortium was formed for this company and package.
Consortium discussion:
- Lead Architect: Harbour Axis will bid alone, so shared bidder accountability is unavailable.
- Commercial Lead: We can still lead design if MEP and compliance are subconsulted under clear scope and liability.
Reconsideration discussion:
- Senior Architectural Designer (positive): We can proceed as accountable design lead with named MEP and compliance subconsultants.
- Lead Architect (mixed): The bid must explain interface control, subconsultant liability, and weekly design reviews.
- Risk Lead (mixed): This is riskier than a consortium but manageable if the proposal does not pretend we have in-house MEP depth."""
