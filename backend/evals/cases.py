"""Hand-written synthetic contracts with hand-labelled answers. No real client or contract data.

gold: key -> (value, expected status, words in the contract that prove it)
"""
CASES = [
 dict(id="sub-standard", policy="cedar", combo=False, text="""EXHIBIT C. INSURANCE
1. Commercial General Liability with limits of not less than $2,000,000 each occurrence, $4,000,000 general aggregate and $4,000,000 products/completed operations aggregate.
2. Automobile Liability with a combined single limit of $1,000,000.
3. Workers' Compensation at statutory limits, with Employer's Liability of $1,000,000 each accident.
4. Umbrella liability of $5,000,000 each occurrence.
5. Contractor and Owner shall be named as additional insureds for ongoing and completed operations (CG 20 10 and CG 20 37).
6. A waiver of subrogation in favor of Contractor shall apply to the general liability and workers' compensation policies.""",
  gold={"gl.each_occurrence": (2000000,"advisor","$2,000,000 each occurrence"), "gl.general_aggregate": (4000000,"advisor","$4,000,000 general aggregate"),
        "gl.products_aggregate": (4000000,"gap","$4,000,000 products"), "auto.csl": (1000000,"met","single limit of $1,000,000"),
        "wc.statutory": (True,"met","statutory limits"), "wc.el_each_accident": (1000000,"met","$1,000,000 each accident"),
        "umbrella.each_occurrence": (5000000,"gap","$5,000,000 each occurrence"), "gl.ai_ongoing": (True,"met","additional insureds"),
        "gl.ai_completed": (True,"gap","completed operations (CG 20 10"), "gl.waiver": (True,"met","waiver of subrogation"), "wc.waiver": (True,"gap","waiver of subrogation")}),
 dict(id="combo-allowed", policy="cedar", combo=True, text="""Subcontractor shall maintain general liability insurance of at least $3,000,000 per occurrence. Limits may be satisfied by any combination of primary and excess coverage.
All liability policies shall be primary and noncontributory.
Insurers shall be rated A- VII or better by A.M. Best.""",
  gold={"gl.each_occurrence": (3000000,"met","$3,000,000 per occurrence"), "gl.primary": (True,"met","primary and noncontributory"), "general.am_best": ("A- VII","met","A- VII")}),
 dict(id="msa-consulting", policy="northlight", combo=False, text="""12. Insurance. During the Term, Consultant will carry: (a) commercial general liability, $1 million per occurrence and $2 million in the aggregate; (b) professional liability (errors and omissions), $5 million per claim; (c) cyber liability, $1 million per claim; and (d) workers' compensation as required by statute, with employers' liability of $1 million per accident.
Consultant will provide Client thirty (30) days written notice of cancellation.""",
  gold={"gl.each_occurrence": (1000000,"met","$1 million per occurrence"), "gl.general_aggregate": (2000000,"met","$2 million in the aggregate"),
        "professional.each_claim": (5000000,"gap","$5 million per claim"), "cyber.each_claim": (1000000,"met","cyber liability, $1 million"),
        "wc.statutory": (True,"met","as required by statute"), "wc.el_each_accident": (1000000,"gap","$1 million per accident"), "general.notice_days": (30,"advisor","thirty (30) days")}),
 dict(id="lease", policy="brightway", combo=False, text="""Section 9. Tenant's Insurance. Tenant shall keep in force a policy of commercial general liability insurance with a single occurrence limit of $2,000,000, naming Landlord and its managing agent as additional insureds. Such insurance shall be primary and non-contributory with any insurance carried by Landlord.
Tenant's insurer shall endeavor to give Landlord 30 days notice prior to cancellation.
Landlord shall maintain property insurance on the Building in the amount of $20,000,000.""",
  gold={"gl.each_occurrence": (2000000,"advisor","occurrence limit of $2,000,000"), "gl.ai_ongoing": (True,"met","additional insureds"), "gl.primary": (True,"met","primary and non-contributory"), "general.notice_days": (30,"met","30 days notice")}),
 dict(id="janitorial-clean", policy="brightway", combo=False, text="""Vendor Insurance Minimums
General liability: $1,000,000 each occurrence; $2,000,000 general aggregate; $1,000,000 personal and advertising injury.
Business auto: $1,000,000 combined single limit.
Workers' compensation: statutory. Employers' liability: $500,000 each accident.
Umbrella: $5,000,000 per occurrence.""",
  gold={"gl.each_occurrence": (1000000,"met","$1,000,000 each occurrence"), "gl.general_aggregate": (2000000,"met","$2,000,000 general aggregate"), "gl.personal_injury": (1000000,"met","$1,000,000 personal"),
        "auto.csl": (1000000,"met","$1,000,000 combined"), "wc.statutory": (True,"met","statutory"), "wc.el_each_accident": (500000,"met","$500,000 each accident"), "umbrella.each_occurrence": (5000000,"met","$5,000,000 per occurrence")}),
 dict(id="amended", policy="cedar", combo=False, text="""Article 11. Subcontractor shall carry general liability insurance of $1,000,000 each occurrence.
Article 12. Subcontractor's aggregate limit shall apply on a per-project basis.
AMENDMENT NO. 1. Article 11 is deleted and replaced as follows: Subcontractor shall carry general liability insurance of $5,000,000 each occurrence.""",
  gold={"gl.each_occurrence": (5000000,"gap","insurance of $5,000,000 each occurrence"), "gl.per_project": (True,"met","per-project basis")}),
 dict(id="slash-limits", policy="cedar", combo=False, text="""INSURANCE: CGL 1M/2M/2M (occ/agg/products). Auto $1M CSL. WC per state law, EL $1M. Umbrella $10M.
AI: GC, Owner, Architect, incl. completed ops. WOS on GL, Auto, WC. All carriers A.M. Best A VIII min.""",
  gold={"gl.each_occurrence": (1000000,"met","CGL 1M/2M/2M"), "gl.general_aggregate": (2000000,"met","CGL 1M/2M/2M"), "gl.products_aggregate": (2000000,"met","CGL 1M/2M/2M"),
        "auto.csl": (1000000,"met","Auto $1M CSL"), "wc.statutory": (True,"met","WC per state law"), "wc.el_each_accident": (1000000,"met","EL $1M"), "umbrella.each_occurrence": (10000000,"gap","Umbrella $10M"),
        "gl.ai_ongoing": (True,"met","AI: GC"), "gl.ai_completed": (True,"gap","incl. completed ops"), "gl.waiver": (True,"met","WOS on GL"), "auto.waiver": (True,"advisor","WOS on GL, Auto"), "wc.waiver": (True,"gap","WOS on GL, Auto, WC"), "general.am_best": ("A VIII","met","A VIII")}),
 dict(id="prose-heavy", policy="northlight", combo=False, text="""The Supplier acknowledges that its work may expose the Customer to loss. It shall therefore hold, at its own cost, errors and omissions cover of no less than $2,000,000 for any one claim. The Supplier's insurers shall have no right of recovery against the Customer under the general liability policy.
The Supplier shall also insure any vehicle used at the Customer's premises for at least $1,000,000 per accident.""",
  gold={"professional.each_claim": (2000000,"met","$2,000,000 for any one claim"), "gl.waiver": (True,"met","no right of recovery"), "auto.csl": (1000000,"gap","$1,000,000 per accident")}),
 dict(id="mutual", policy="northlight", combo=False, text="""Each party shall maintain general liability insurance of $1,000,000 per occurrence.
Client shall maintain cyber insurance of $10,000,000 per claim.
Consultant shall maintain cyber insurance of $3,000,000 per claim.
Consultant shall name Client as an additional insured, including for completed operations.""",
  gold={"gl.each_occurrence": (1000000,"met","$1,000,000 per occurrence"), "cyber.each_claim": (3000000,"gap","insurance of $3,000,000"), "gl.ai_ongoing": (True,"met","additional insured"), "gl.ai_completed": (True,"gap","completed operations")}),
 dict(id="outside-list", policy="cedar", combo=False, text="""Subcontractor shall carry general liability insurance of $1,000,000 per occurrence.
Subcontractor shall carry contractor's pollution coverage of $2,000,000 per claim.
No policy shall contain a residential exclusion.
Any deductible above $25,000 requires Contractor's written approval.""",
  gold={"gl.each_occurrence": (1000000,"met","$1,000,000 per occurrence")},
  must_surface=["pollution coverage of $2,000,000", "residential exclusion", "deductible above $25,000"]),
]

# Written after the first engine fixes. One later fix (requirements that live in another
# document) came from reading these results, so this set is no longer unseen either.
SECOND_SET = [
 dict(id="h-warehouse", policy="brightway", combo=True, text="""SCHEDULE D: SERVICE PROVIDER INSURANCE
(i) Commercial General Liability: $5,000,000 per occurrence, $5,000,000 general aggregate.
(ii) Commercial Auto: $2,000,000 each accident.
(iii) Employers Liability: $1,000,000.
Required limits may be met through a combination of primary and umbrella policies.
All policies shall contain a waiver of subrogation in favor of Company.""",
  gold={"gl.each_occurrence": (5000000,"met","$5,000,000 per occurrence"), "gl.general_aggregate": (5000000,"met","$5,000,000 general"), "auto.csl": (2000000,"met","$2,000,000 each accident"), "wc.el_each_accident": (1000000,"met","employers liability: $1,000,000"),
        "gl.waiver": (True,"met","waiver of subrogation"), "auto.waiver": (True,"met","waiver of subrogation"), "wc.waiver": (True,"met","waiver of subrogation")}),
 dict(id="h-saas", policy="northlight", combo=False, text="""8.4 Vendor represents that it holds technology errors and omissions insurance, including network security and privacy coverage, with limits of $3,000,000 per claim and in the aggregate. Vendor's carriers must hold an A.M. Best rating of A or higher. Vendor will notify Customer at least 10 days before any cancellation.""",
  gold={"professional.each_claim": (3000000,"gap","$3,000,000 per claim"), "cyber.each_claim": (3000000,"gap","$3,000,000 per claim"), "general.am_best": ("A","gap","rating of A"), "general.notice_days": (10,"advisor","10 days")}),
 dict(id="h-city", policy="cedar", combo=False, text="""The City requires proof of the following before a permit issues. General liability in the sum of one million dollars ($1,000,000) per occurrence. The City, its officers and employees must be covered as additional insureds. Coverage must apply before any insurance the City carries, which will not contribute. Thirty (30) days' notice of cancellation must be given.""",
  gold={"gl.each_occurrence": (1000000,"met","($1,000,000) per occurrence"), "gl.ai_ongoing": (True,"met","additional insureds"), "gl.primary": (True,"met","will not contribute"), "general.notice_days": (30,"advisor","thirty (30) days")}),
 dict(id="h-flowdown", policy="cedar", combo=False, text="""Subcontractor shall comply with the insurance requirements of the Prime Contract, attached as Exhibit F, and in no event carry less than $1,000,000 each occurrence of general liability insurance.
Workers' compensation: statutory. The workers' compensation policy shall include a waiver of subrogation.""",
  gold={"gl.each_occurrence": (1000000,"met","$1,000,000 each occurrence"), "wc.statutory": (True,"met","statutory"), "wc.waiver": (True,"gap","waiver of subrogation")},
  must_surface=["insurance requirements of the Prime Contract"]),
]
