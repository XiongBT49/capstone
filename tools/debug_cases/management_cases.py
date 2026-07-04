from __future__ import annotations


def management_case() -> str:
    return """Company id: contractor_001
Company name: Urban Link Builders Ltd.
Company role: contractor
Profile: General contractor with experience in civil infrastructure and building construction for public transport facilities.
Strengths: ['experienced in site logistics for constrained urban sites', 'in-house structural concrete and steel work teams', 'strong safety management culture']
Weaknesses: ['limited experience with green building requirements', 'overhead cost structure may be high for small projects']
Capability areas: ['construction safety management capability', 'structural and civil works execution capability', 'site coordination and subcontractor management capability']
Past experience: ['bus depot building construction simulation project', 'road and utility trenching simulation project', 'pedestrian footbridge construction simulation project']
Capacity: Can execute full contractor package for a compact interchange building and associated infrastructure.
Risk signals: ['past project overruns due to design changes']
Package id: contractor_package
Package name: Main construction package
Scope: Build a compact public service and transport interchange facility in Macau.
Package capability needs: ['urban construction capability', 'safety management capability', 'interface coordination capability']
Owner bid content asks: ['construction method', 'resources', 'schedule', 'risk response']
Pricing asks: Submit a MOP quotation.
Internal discussion:
- Project Director (mixed): The opportunity is attractive and our urban logistics and structure teams fit the scope, but schedule pressure and prior design-change overruns need a careful risk plan.
- Commercial Manager (mixed): We can price as single accountable bidder if we include specialist subcontractor quotes and owner change-control assumptions.
- Resource Manager (positive): Core site management and structural crews are available, with some external support needed for systems and finishes.
- Risk Manager (mixed): Bidding alone is credible if the proposal is disciplined about interface control, buffers, and subcontractor management."""


def designer_consortium_management_case() -> str:
    return """Company id: designer_003
Company name: Civic Form Architects Ltd.
Company role: designer
Profile: Design studio with strong architectural vision and public-space integration for compact transport facilities.
Strengths: ['public-facing architecture', 'stakeholder engagement', 'sustainability concept design']
Weaknesses: ['limited in-house structural depth', 'limited in-house MEP capacity', 'cannot carry full engineering accountability alone']
Capability areas: ['architectural design capability', 'public realm planning capability', 'owner presentation capability']
Past experience: ['community service building simulation project', 'small transit plaza simulation project']
Capacity: Can lead the concept design, but can only pursue a full design package if an engineering partner shares package responsibility and technical authority.
Risk signals: ['engineering delivery risk', 'commercial exposure if full design liability stays only with this studio']
Package id: design_package
Package name: Integrated design package
Scope: Provide full design for a compact public service and transport interchange facility, including architecture, structure, MEP coordination, BIM, sustainability modelling, and construction-stage design response.
Package capability needs: ['integrated architecture and engineering design capability', 'BIM coordination capability', 'construction-stage response capability']
Owner bid content asks: ['design approach', 'BIM plan', 'engineering coordination plan', 'risk response']
Pricing asks: Submit a MOP fee proposal.
Internal discussion:
- Design Director (positive): The opportunity fits our public-space design ambition, but we should not pretend our studio can carry structural and MEP authority alone.
- Commercial Manager (mixed): A normal subconsultant arrangement leaves too much full-package liability with us; a shared-accountability engineering partner would make the bid credible.
- Project Manager (mixed): We can lead concept, stakeholder workshops, and architectural coordination, but engineering delivery needs a partner with real authority.
- Risk Lead (negative): Bidding alone would expose us to engineering failures beyond our control and could damage reputation."""


def designer_subconsultant_management_case() -> str:
    return """Company id: designer_001
Company name: Harbour Axis Design Ltd.
Company role: designer
Profile: Integrated design coordinator for compact urban public facilities with strong owner-facing design management.
Strengths: ['architectural design leadership', 'BIM coordination management', 'owner review facilitation', 'documentation standards']
Weaknesses: ['limited Macau compliance familiarity', 'limited in-house MEP detailing depth']
Capability areas: ['design leadership', 'interface coordination', 'subconsultant management', 'BIM review governance']
Past experience: ['compact civic hub simulation project', 'urban interchange concept design simulation project']
Capacity: One principal-led team can manage the package if specialist MEP and Macau compliance subconsultants are appointed under Harbour Axis control.
Risk signals: ['subconsultant coordination risk', 'local compliance learning curve']
Package id: design_package
Package name: Integrated design package
Scope: Provide full design for a compact Macau public service and transport interchange, including architecture, MEP coordination, BIM, sustainability, and construction-stage design response.
Package capability needs: ['integrated design leadership', 'MEP coordination', 'BIM coordination', 'Macau compliance response']
Owner bid content asks: ['design approach', 'role plan', 'BIM plan', 'subconsultant control method', 'risk response']
Pricing asks: Submit a MOP fee proposal.
Internal discussion:
- Design Director (positive): We can be the single accountable design lead if named MEP and Macau compliance subconsultants work under our review gates.
- BIM Manager (positive): BIM coordination is our management strength, so the MEP modeller can feed into our standards rather than share bidder identity.
- Commercial Manager (mixed): We need price commitments from subconsultants, but that is normal proposal risk rather than a reason to form a consortium.
- Risk Lead (mixed): The bid must be honest about external specialist scopes, liability flow-down, and weekly interface reviews, but withdrawal would waste a credible design opportunity."""
