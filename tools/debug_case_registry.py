from __future__ import annotations

from tools.debug_cases.award_cases import (
    award_case,
    award_multiple_clarifications_case,
    award_review_gate_language_case,
    supplier_award_case,
    unresolved_clarification_award_case,
)
from tools.debug_cases.bid_document_cases import contractor_consortium_bid_document_case, contractor_independent_pricing_case
from tools.debug_cases.cases import (
    bid_document_case,
    company_pool_case,
    contractor_member_case,
    owner_evaluation_case,
    owner_requirements_case,
    roster_contractor_case,
    roster_designer_case,
    roster_owner_case,
)
from tools.debug_cases.consortium_cases import consortium_case, same_role_competition_collapse_case, same_role_complementary_consortium_case
from tools.debug_cases.designer_member_cases import designer_consortium_outreach_case
from tools.debug_cases.evaluation_cases import price_realism_evaluation_case
from tools.debug_cases.management_cases import designer_consortium_management_case, designer_subconsultant_management_case, management_case
from tools.debug_cases.member_cases import (
    contractor_reconsideration_member_case,
    designer_internal_review_case,
    designer_member_case,
    owner_award_member_case,
    owner_evaluation_member_case,
    owner_short_action_request_case,
    supplier_participation_member_case,
    supplier_internal_review_case,
    supplier_member_case,
    supervisor_internal_review_case,
    supervisor_member_case,
)
from tools.debug_cases.reconsideration_cases import (
    contractor_prime_reconsideration_case,
    contractor_specialist_support_reconsideration_case,
    designer_subconsultant_reconsideration_case,
    reconsideration_case,
    supplier_reconsideration_case,
)
from tools.debug_cases.pricing_cases import (
    designer_boutique_subconsultant_pricing_case,
    designer_cost_efficient_pricing_case,
    contractor_consortium_pricing_case,
    designer_premium_pricing_case,
    supervisor_low_capacity_pricing_case,
)
from tools.debug_cases.smoke_pricing_cases import (
    contractor_subcontracted_jv_pricing_case,
    contractor_large_solo_pricing_case,
    supplier_full_range_pricing_case,
    supplier_niche_integrator_pricing_case,
    supervisor_joint_venture_pricing_case,
    supervisor_no_month_count_pricing_case,
    supplier_trader_pricing_case,
)
from tools.debug_cases.supplier_cases import (
    supplier_bid_document_case,
    supplier_independent_pricing_case,
    supplier_management_case,
    supplier_price_adjustment_bid_document_case,
)

CASES = {
    "company-pool": ("company", "pool.md", "COMPANIES", company_pool_case),
    "contractor-member": ("contractor", "member.md", "AGENT_MESSAGE", contractor_member_case),
    "contractor-reconsideration-member": ("contractor", "member.md", "AGENT_MESSAGE", contractor_reconsideration_member_case),
    "designer-member": ("designer", "member.md", "AGENT_MESSAGE", designer_member_case),
    "designer-internal-review": ("designer", "member.md", "AGENT_MESSAGE", designer_internal_review_case),
    "designer-consortium-outreach-member": ("designer", "member.md", "AGENT_MESSAGE", designer_consortium_outreach_case),
    "owner-member": ("owner", "member.md", "AGENT_MESSAGE", owner_evaluation_member_case),
    "owner-short-action-member": ("owner", "member.md", "AGENT_MESSAGE", owner_short_action_request_case),
    "owner-award-member": ("owner", "member.md", "AGENT_MESSAGE", owner_award_member_case),
    "supplier-member": ("supplier", "member.md", "AGENT_MESSAGE", supplier_member_case),
    "supplier-participation-member": ("supplier", "member.md", "AGENT_MESSAGE", supplier_participation_member_case),
    "supplier-internal-review": ("supplier", "member.md", "AGENT_MESSAGE", supplier_internal_review_case),
    "supervisor-member": ("supervisor", "member.md", "AGENT_MESSAGE", supervisor_member_case),
    "supervisor-internal-review": ("supervisor", "member.md", "AGENT_MESSAGE", supervisor_internal_review_case),
    "management-decision": ("company", "management_decision.md", "MANAGEMENT_DECISION", management_case),
    "designer-consortium-management": ("company", "management_decision.md", "MANAGEMENT_DECISION", designer_consortium_management_case),
    "designer-subconsultant-management": ("company", "management_decision.md", "MANAGEMENT_DECISION", designer_subconsultant_management_case),
    "supplier-management": ("company", "management_decision.md", "MANAGEMENT_DECISION", supplier_management_case),
    "owner-requirements": ("owner", "requirements.md", "OWNER_PACKAGE_BRIEF", owner_requirements_case),
    "roster-contractor": ("company", "roster.md", "ROSTER", roster_contractor_case),
    "roster-designer": ("company", "roster.md", "ROSTER", roster_designer_case),
    "roster-owner": ("company", "roster.md", "ROSTER", roster_owner_case),
    "owner-evaluation": ("owner", "evaluation.md", "EVALUATION", owner_evaluation_case),
    "price-realism-evaluation": ("owner", "evaluation.md", "EVALUATION", price_realism_evaluation_case),
    "company-bid-document": ("company", "bid_document.md", "BID_DOCUMENT", bid_document_case),
    "contractor-consortium-bid-document": ("company", "bid_document.md", "BID_DOCUMENT", contractor_consortium_bid_document_case),
    "contractor-independent-pricing-bid-document": ("company", "bid_document.md", "BID_DOCUMENT", contractor_independent_pricing_case),
    "contractor-consortium-pricing-bid-document": ("company", "bid_document.md", "BID_DOCUMENT", contractor_consortium_pricing_case),
    "contractor-large-solo-pricing-bid-document": ("company", "bid_document.md", "BID_DOCUMENT", contractor_large_solo_pricing_case),
    "contractor-subcontracted-jv-pricing-bid-document": ("company", "bid_document.md", "BID_DOCUMENT", contractor_subcontracted_jv_pricing_case),
    "designer-premium-pricing-bid-document": ("company", "bid_document.md", "BID_DOCUMENT", designer_premium_pricing_case),
    "designer-boutique-subconsultant-pricing-bid-document": (
        "company",
        "bid_document.md",
        "BID_DOCUMENT",
        designer_boutique_subconsultant_pricing_case,
    ),
    "designer-cost-efficient-pricing-bid-document": (
        "company",
        "bid_document.md",
        "BID_DOCUMENT",
        designer_cost_efficient_pricing_case,
    ),
    "supervisor-low-capacity-pricing-bid-document": ("company", "bid_document.md", "BID_DOCUMENT", supervisor_low_capacity_pricing_case),
    "supervisor-jv-pricing-bid-document": ("company", "bid_document.md", "BID_DOCUMENT", supervisor_joint_venture_pricing_case),
    "supervisor-no-month-count-pricing-bid-document": ("company", "bid_document.md", "BID_DOCUMENT", supervisor_no_month_count_pricing_case),
    "supplier-bid-document": ("company", "bid_document.md", "BID_DOCUMENT", supplier_bid_document_case),
    "supplier-independent-pricing-bid-document": ("company", "bid_document.md", "BID_DOCUMENT", supplier_independent_pricing_case),
    "supplier-full-range-pricing-bid-document": ("company", "bid_document.md", "BID_DOCUMENT", supplier_full_range_pricing_case),
    "supplier-niche-integrator-pricing-bid-document": ("company", "bid_document.md", "BID_DOCUMENT", supplier_niche_integrator_pricing_case),
    "supplier-trader-pricing-bid-document": ("company", "bid_document.md", "BID_DOCUMENT", supplier_trader_pricing_case),
    "supplier-price-adjustment-bid-document": ("company", "bid_document.md", "BID_DOCUMENT", supplier_price_adjustment_bid_document_case),
    "consortium": ("company", "consortium.md", "CONSORTIUM", consortium_case),
    "same-role-consortium": ("company", "consortium.md", "CONSORTIUM", same_role_competition_collapse_case),
    "same-role-complementary-consortium": ("company", "consortium.md", "CONSORTIUM", same_role_complementary_consortium_case),
    "reconsideration": ("company", "reconsider_after_consortium.md", "RECONSIDER_AFTER_CONSORTIUM", reconsideration_case),
    "supplier-reconsideration": ("company", "reconsider_after_consortium.md", "RECONSIDER_AFTER_CONSORTIUM", supplier_reconsideration_case),
    "contractor-prime-reconsideration": ("company", "reconsider_after_consortium.md", "RECONSIDER_AFTER_CONSORTIUM", contractor_prime_reconsideration_case),
    "contractor-specialist-support-reconsideration": (
        "company",
        "reconsider_after_consortium.md",
        "RECONSIDER_AFTER_CONSORTIUM",
        contractor_specialist_support_reconsideration_case,
    ),
    "designer-subconsultant-reconsideration": ("company", "reconsider_after_consortium.md", "RECONSIDER_AFTER_CONSORTIUM", designer_subconsultant_reconsideration_case),
    "owner-award": ("owner", "award.md", "AWARD", award_case),
    "supplier-award": ("owner", "award.md", "AWARD", supplier_award_case),
    "unresolved-clarification-award": ("owner", "award.md", "AWARD", unresolved_clarification_award_case),
    "award-multiple-clarifications": ("owner", "award.md", "AWARD", award_multiple_clarifications_case),
    "award-review-gate-language": ("owner", "award.md", "AWARD", award_review_gate_language_case),
}
