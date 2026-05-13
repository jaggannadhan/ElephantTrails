RISKY_KEYWORDS: tuple[str, ...] = (
    "pesticide",
    "chemical",
    "dosage",
    "spray",
    "poison",
    "fertilizer amount",
    "urea quantity",
    "fungicide",
    "insecticide",
    "medicine",
)


def has_risky_content(*texts: str | None) -> bool:
    haystack = " ".join(t for t in texts if t).lower()
    if not haystack:
        return False
    return any(k in haystack for k in RISKY_KEYWORDS)
