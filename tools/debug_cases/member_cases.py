from __future__ import annotations


def supervisor_member_case() -> str:
    return """Stage: bid_document_generation
Round type: section_drafting
Company: SiteGuard Supervision Ltd. (supervisor)
Package: supervision_package
Agent: Quality Lead, Quality Lead, Supervision Delivery
Responsibilities: ['prepare quality monitoring approach', 'explain staffing realism']
Context: Prepare the supervision service proposal for a compact public service and transport interchange facility.
Previous message ids to consider: []"""


def supervisor_internal_review_case() -> str:
    return """Stage: bid_document_generation
Round type: internal_review
Company: Site Assurance Partners Ltd. (supervisor)
Package: supervision_package
Agent: Maria Chen, Quality Assurance Manager, Supervision Delivery
Responsibilities: ['review supervision proposal', 'confirm staffing realism', 'protect independent checking']
Context: The company is reviewing its supervision bid document for a compact public service and transport interchange facility. Previous colleagues proposed a lean site monitoring plan, owner-approved testing providers, and weekly quality reporting. The strongest open issue is whether the named supervision leads can cover peak interface periods without relying on contractor quality records.
Previous messages to consider:
msg_000082 Quality Lead: Our proposal should show daily site monitoring, independent checking of critical works, and owner-approved labs for material tests.
msg_000083 Project Manager: Staffing is credible if the two named leads confirm availability for peak handover weeks and if backup coverage is stated clearly."""


def supplier_member_case() -> str:
    return """Stage: bid_participation_decision
Round type: initial_opinion
Company: Civic Systems Supply Ltd. (supplier)
Package: supplier_package
Agent: Maya Lau, Supply Commercial Lead, Product and Delivery
Responsibilities: ['assess product fit', 'explain delivery risk', 'advise bid position']
Context: Company discusses whether to bid for owner-procured public service counters, passenger information screens, access-control devices, and spare parts support for a compact transport interchange facility.
Previous message ids to consider: []"""


def supplier_participation_member_case() -> str:
    return """Stage: bid_participation_decision
Round type: initial_opinion
Company: Delta Logistics Supply Ltd. (supplier)
Package: supplier_package
Agent: James Wong, Commercial Lead, Product and Delivery
Responsibilities: ['assess product fit', 'explain supply chain exposure', 'advise bid position']
Context: Company discusses whether to bid for public service counters, passenger information displays, access-control devices, spare parts, warranties, delivery documents, and technical support for a compact public service and transport interchange facility. The team can supply most systems, but specialist screens and access devices may need sub-supplier commitments, and installation interfaces must remain with the main contractor.
Previous messages to consider: []"""


def supplier_internal_review_case() -> str:
    return """Stage: bid_document_generation
Round type: internal_review
Company: Civic Systems Supply Ltd. (supplier)
Package: supplier_package
Agent: Lisa Nguyen, Supply Delivery Manager, Product and Delivery
Responsibilities: ['review supply proposal', 'explain delivery certainty', 'protect installation interface boundary']
Context: The supplier team is reviewing its bid document for public service counters, passenger information screens, access-control devices, spare parts, warranties, certificates, delivery documentation, and technical support. The open issue is how to show complete supply accountability without accepting main contractor installation responsibility.
Previous messages to consider:
msg_000061 Commercial Lead: We should bid as a supply-only accountable bidder and make the interface boundary explicit.
msg_000062 Technical Lead: The bid document needs delivery milestones, product certificates, warranty support, and a clear handover package for the main contractor."""


def designer_member_case() -> str:
    return """Stage: bid_participation_decision
Round type: initial_opinion
Company: Harbour Axis Design Ltd. (designer)
Package: design_package
Agent: Emily Chan, Design Director, Integrated Design
Responsibilities: ['assess design fit', 'explain workload risk', 'advise bid position']
Context: Company discusses whether to bid for design of a compact public service and transport interchange facility with sustainability targets, BIM coordination, public access, and transit-interface complexity.
Previous message ids to consider: []"""


def designer_internal_review_case() -> str:
    return """Stage: bid_document_generation
Round type: internal_review
Company: Infra Nexus Design Ltd. (designer)
Package: design_package
Agent: Maya Singh, Sustainability Design Lead, Integrated Design
Responsibilities: ['review design proposal', 'protect design feasibility', 'explain sustainability modelling risk']
Context: The design team is reviewing its bid document for a compact public service and transport interchange facility. Previous colleagues proposed BIM coordination, owner review gates, sustainability modelling, and a fast design programme. The open issue is how to show a strong design approach without overpromising analyst availability or geotechnical assumptions.
Previous messages to consider:
msg_000071 Design Director: The proposal should show our urban interchange experience and design governance.
msg_000072 Project Manager: We need a credible schedule and should avoid promising simulation outputs before analyst availability is confirmed."""


def contractor_reconsideration_member_case() -> str:
    return """Stage: consortium_failure_reconsideration
Round type: failed_consortium_reconsideration
Company: Meridian Civil Works Ltd. (contractor)
Package: contractor_package
Agent: David Chen, Construction Director, Project Delivery
Responsibilities: ['judge buildability', 'protect margin', 'advise bid-alone feasibility']
Context: The company originally wanted to bid with a consortium partner for a compact public service and transport interchange facility, but no consortium was formed. The team must decide whether to bid alone or withdraw. Internal constraints include limited specialist capacity, schedule pressure, quality targets, and concern about maintaining margin without shared delivery risk.
Previous messages to consider: []"""


def owner_evaluation_member_case() -> str:
    return """Stage: evaluation
Round type: department_evaluation
Company: Harbour Axis Development Ltd. (owner)
Package: supervision_package
Agent: Alex Chen, Project Director, Project Delivery
Responsibilities: ['evaluate bid fit', 'protect owner accountability', 'compare quality monitoring proposals']
Context: Owner team is evaluating two supervision bids. Integrity Site Supervision Ltd. is cheaper but may have leaner inspection coverage and more reliance on contractor quality records. Pacific Oversight Consultants Ltd. has stronger staffing and independent checking, but the price is much higher. Discuss what the owner-side team should examine before making the package recommendation.
Previous message ids to consider: []"""


def owner_short_action_request_case() -> str:
    return """Stage: evaluation
Round type: comparative_review
Company: Harbour Axis Development Ltd. (owner)
Package: design_package
Agent: Isabela Chen, Project Director, Project Delivery
Responsibilities: ['evaluate bid fit', 'protect owner confidence', 'coordinate colleague checks']
Context: Owner team is comparing CivicForm-HarbourAxis Design JV with Nexus Studio Consultants Ltd. Nexus is materially cheaper but has unclear stage deliverables, subconsultant commitments, and retention of the named BIM lead. Miguel has already suggested a formal clarification request. Respond to colleagues with visible reasoning, not just the action to send a letter.
Previous messages to consider:
msg_000217 Miguel Santos said CivicForm-HarbourAxis looks stronger on integrated accountability, while Nexus needs price and staffing clarification before owner confidence improves. Recommendation: clarify Nexus scope basis.
msg_000218 Isabela Chen said the lower fee may still be acceptable if Nexus proves named staff retention and design-stage deliverables. Recommendation: request one focused clarification."""


def owner_award_member_case() -> str:
    return """Stage: owner_award_decision
Round type: award_risk_review
Company: Harbour Axis Development Ltd. (owner)
Package: design_package
Agent: Maria Chen, Commercial Manager, Commercial Governance
Responsibilities: ['review award risk', 'protect price certainty', 'advise owner decision']
Context: Owner team is deciding whether to award the design package to Praia Grande Engineering Ltd. The evaluation recommends award because the bid has the strongest BIM coordination and sustainability response, but the commercial team is concerned about subconsultant price certainty, integration responsibility, and whether a one-week clarification would improve owner control without undermining the tender process.
Previous messages to consider:
msg_000101 João Silva: I can support the recommended award if the subconsultant commitments are confirmed before notice of award.
msg_000102 Maria Chen: The main concern is whether the design lead fully owns interface risk rather than pushing it to later change control."""
