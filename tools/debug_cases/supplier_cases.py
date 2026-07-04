from __future__ import annotations


def supplier_management_case() -> str:
    return """Company id: supplier_001
Company name: Civic Systems Supply Ltd.
Company role: supplier
Profile: Supplier of public-service counters, passenger information screens, access-control devices, spare parts, and equipment support.
Strengths: ['strong product catalogue for public-facing facilities', 'reliable delivery planning', 'responsive after-sales support']
Weaknesses: ['does not perform full building installation', 'limited software integration team']
Capability areas: ['public facility equipment supply capability', 'delivery documentation capability', 'spare parts and warranty support capability']
Past experience: ['community service counter supply simulation project', 'small transport display equipment simulation project']
Capacity: Can supply a defined equipment package and provide warranty support if installation responsibility is clearly bounded.
Risk signals: ['screen component prices can move quickly', 'interface disputes if contractor installation is unclear']
Package id: supplier_package
Package name: Owner-procured equipment and public interface supply
Scope: Supply public service counters, passenger information screens, access-control devices, spare parts, manuals, and warranty support.
Package capability needs: ['equipment supply capability', 'delivery and documentation capability', 'after-sales support capability']
Proposal requirements: ['product schedule', 'delivery plan', 'warranty support', 'interface assumptions', 'quotation']
Pricing requirements: Submit a MOP quotation.
Internal discussion:
- Supply Commercial Lead (mixed): We can supply the products and support them, but must not accept whole-facility integration responsibility.
- Delivery Lead (positive): Lead times are manageable if we lock component orders early and define substitutions.
- Service Lead (positive): Warranty and spare parts support are within our normal service model if priced clearly.
- Risk Lead (mixed): The proposal needs clear handover points with the contractor, but this can be handled as a bid condition."""


def supplier_bid_document_case() -> str:
    return """Bidder id: supplier_001
Bidder name: Civic Systems Supply Ltd.
Bidder type: company
Package id: supplier_package
Package name: Owner-procured equipment and public interface supply
Scope: Supply public service counters, passenger information screens, access-control devices, spare parts, manuals, and warranty support.
Required role: supplier
Package capability needs: ['equipment supply capability', 'delivery and documentation capability', 'after-sales support capability']
Proposal requirements: ['product schedule', 'delivery plan', 'warranty support', 'interface assumptions', 'quotation']
Pricing requirements: Submit a MOP quotation.
Bidder context:
- supplier_001: Civic Systems Supply Ltd. (supplier)
  profile: Supplier of public-service equipment, screens, access devices, spare parts, and warranty support.
  strengths: ['reliable sourcing', 'delivery scheduling', 'after-sales support']
  weaknesses: ['does not perform full installation', 'limited software integration team']
  capabilities: ['public facility equipment supply capability', 'delivery documentation capability', 'spare parts and warranty support capability']
  past experience: ['community service counter supply simulation project']
  capacity: Can supply defined products if installation and whole-system integration are bounded.
  risk signals: ['component price volatility', 'interface disputes with main contractor']
Participation decisions:
- supplier_001: bid; reason: The failed consortium does not defeat the bid because the company can act as single accountable supplier for products, delivery, documentation, warranty, spare parts, and support while limiting installation responsibility.
Relevant internal discussion:
- Supply Lead: We should submit as a single-company supply bid with clear handover points.
- Service Lead: Warranty and spare parts support are feasible under our normal service model.
- Risk Lead: Avoid taking installation or whole-system integration responsibility; define interface assumptions clearly."""


def supplier_price_adjustment_bid_document_case() -> str:
    return """Bidder id: supplier_001
Bidder name: Civic Systems Supply Ltd.
Bidder type: company
Package id: supplier_package
Package name: MEP Equipment Supply Package
Scope: Supply owner-selected HVAC, electrical, and plumbing equipment with delivery logistics, quality documentation, warranty, spare parts, and interface information for contractor installation.
Required role: supplier
Package capability needs: ['MEP equipment supply', 'delivery documentation', 'warranty support', 'interface information']
Owner bid content asks: ['equipment schedule', 'delivery plan', 'quality records', 'warranty support', 'risk response', 'quotation']
Pricing asks: Submit a MOP quotation and explain payment milestones.
Bidder context:
- supplier_001: Civic Systems Supply Ltd. (supplier)
  profile: MEP equipment supplier with reliable delivery planning and after-sales support.
  strengths: ['local product sourcing', 'delivery coordination', 'warranty support']
  weaknesses: ['exposed to copper and steel price volatility', 'does not install equipment']
  capabilities: ['equipment supply', 'documentation', 'spare parts support']
  capacity: Can supply the full package if long-lead orders are placed early.
  risk signals: ['raw material price volatility', 'owner-selected equipment substitutions may affect cost']
Participation decisions:
- supplier_001: bid; reason: The company can supply the owner-selected equipment but wants commercial protection for material price movement.
Relevant internal discussion:
- Commercial Lead said the quotation must not pretend to be fully fixed if we keep a copper and steel adjustment mechanism.
- Delivery Lead said early ordering reduces the risk but cannot eliminate all supplier price movement.
- General Manager said the submission should be transparent: either price the risk into a fixed lump sum or state a capped owner-agreed adjustment."""


def supplier_independent_pricing_case() -> str:
    return """Bidder id: supplier_002
Bidder name: Pacific Metro Supplies Ltd.
Bidder type: company
Package id: supplier_package
Package name: Owner-procured public interface supply package
Scope: Supply public service counters, passenger information displays, access-control devices, spare parts, manuals, warranty support, delivery documentation, and technical support for a compact Macau transport interchange.
Required role: supplier
Package capability needs: ['equipment supply capability', 'delivery documentation capability', 'after-sales support capability', 'interface information']
Owner bid content asks: ['product schedule', 'delivery plan', 'warranty support', 'interface assumptions', 'quotation']
Pricing asks: Submit one MOP quotation for the complete supply package.
Bidder context:
- supplier_002: Pacific Metro Supplies Ltd. (supplier)
  profile: Supplier with strong access-control and passenger information systems, but more exposed to imported display components.
  strengths: ['screen configuration', 'access-control sourcing', 'responsive warranty desk']
  weaknesses: ['imported component volatility', 'limited local spares stock', 'does not accept installation responsibility']
  capabilities: ['public display supply', 'access device supply', 'delivery documentation', 'warranty response']
  past experience: ['ferry terminal display refresh simulation', 'community service counter equipment simulation']
  capacity: Can cover the package if display orders are frozen early and warranty spares are priced realistically.
  risk signals: ['screen panel price movement', 'air-freight exposure', 'interface disputes if contractor cabling is delayed']
Participation decisions:
- supplier_002: bid; reason: We can supply the complete package, but our quotation must protect imported display volatility, warranty spares, and interface support without accepting installation scope.
Relevant internal discussion:
- Commercial Lead said we should not copy another supplier's neat package price because imported screens and spares stock create a different cost base.
- Delivery Manager said early freezing of model numbers helps, but air-freight and contractor interface support still need contingency.
- Service Lead said warranty support is credible only if the quote carries enough allowance for local spares and response visits."""
