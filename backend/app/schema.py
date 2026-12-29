"""The fixed list of things a contract can ask for. Extractors may only emit these keys."""
from dataclasses import dataclass, field, asdict

# key -> (kind, label)
KEYS = {
    "gl.each_occurrence": ("limit", "General liability, each occurrence"),
    "gl.general_aggregate": ("limit", "General liability, general aggregate"),
    "gl.products_aggregate": ("limit", "General liability, products/completed operations aggregate"),
    "gl.personal_injury": ("limit", "General liability, personal and advertising injury"),
    "gl.ai_ongoing": ("endorsement", "Additional insured, ongoing operations"),
    "gl.ai_completed": ("endorsement", "Additional insured, completed operations"),
    "gl.waiver": ("endorsement", "Waiver of subrogation, general liability"),
    "gl.primary": ("endorsement", "Primary and noncontributory, general liability"),
    "gl.per_project": ("endorsement", "Aggregate applies per project"),
    "auto.csl": ("limit", "Commercial auto, combined single limit"),
    "auto.waiver": ("endorsement", "Waiver of subrogation, auto"),
    "wc.statutory": ("endorsement", "Workers' compensation, statutory"),
    "wc.el_each_accident": ("limit", "Employers' liability, each accident"),
    "wc.waiver": ("endorsement", "Waiver of subrogation, workers' compensation"),
    "umbrella.each_occurrence": ("limit", "Umbrella/excess, each occurrence"),
    "professional.each_claim": ("limit", "Professional liability, each claim"),
    "cyber.each_claim": ("limit", "Cyber liability, each claim"),
    "general.notice_days": ("days", "Notice of cancellation, days"),
    "general.am_best": ("rating", "Insurer AM Best rating"),
}


@dataclass
class Requirement:
    key: str
    value: object          # int for limits/days, True for endorsements, "A- VII" for ratings
    quote: str             # exact words in the contract


@dataclass
class Extraction:
    requirements: list
    combination_allowed: bool = False   # contract lets umbrella top up primary limits
    rejected: list = field(default_factory=list)  # output that failed grounding
    conflicts: dict = field(default_factory=dict)  # key -> second value found


@dataclass
class Finding:
    key: str
    label: str
    required: object
    have: object
    status: str            # met | gap | advisor
    reason: str
    quote: str

    def dict(self):
        return asdict(self)
