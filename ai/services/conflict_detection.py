import re
from datetime import date, datetime
from typing import List, Optional, Tuple

from ai.models.requirement import ConflictItem

_BUDGET_RE = re.compile(
    r"(?P<prefix>\$|₹|€|£|\bUSD\b|\bINR\b|\bRs\.?|\bEUR\b|\bGBP\b)\s*"
    r"(?P<amount>\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)\s*(?P<suffix>[kKmM])?\b",
    re.IGNORECASE,
)

_CURRENCY_MAP = {
    "$": "USD",
    "usd": "USD",
    "₹": "INR",
    "inr": "INR",
    "rs": "INR",
    "rs.": "INR",
    "€": "EUR",
    "eur": "EUR",
    "£": "GBP",
    "gbp": "GBP",
}

_MONTH_DATE_RE = re.compile(
    r"\b(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|"
    r"Jul(?:y)?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)"
    r"\s+\d{1,2}(?:st|nd|rd|th)?(?:,?\s+\d{4})?\b",
    re.IGNORECASE,
)

_DAY_MONTH_DATE_RE = re.compile(
    r"\b\d{1,2}(?:st|nd|rd|th)?\s+"
    r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|"
    r"Jul(?:y)?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)"
    r"(?:,?\s+\d{4})?\b",
    re.IGNORECASE,
)

_ISO_DATE_RE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")

_DURATION_RE = re.compile(r"\b(\d+(?:\.\d+)?)\s*(days?|weeks?|months?)\b", re.IGNORECASE)

_TIMELINE_CONTEXT_RE = re.compile(
    r"\b(deadline|timeline|launch|deliver|delivery|complete|within|schedule|target|date|sprint|eta)\b",
    re.IGNORECASE,
)

_BUDGET_CONTEXT_RE = re.compile(
    r"\b(budget|cost|price|cap|total|fee|spend|funding|approved|quote)\b",
    re.IGNORECASE,
)

_NEGATION_RE = re.compile(
    r"\b(no|not|without|never|exclude|excluded|excluding|do not|don't|prohibit|forbid)\b",
    re.IGNORECASE,
)

_EXPLICIT_CONTRADICTION_PAIRS: List[Tuple[Tuple[str, ...], Tuple[str, ...], str, str]] = [
    (
        ("no third-party integrations", "no third party integrations", "no external integrations"),
        ("stripe", "integrate", "integration", "oauth", "webhook", "api"),
        "Conflicting Integration Scope",
        "One statement prohibits third-party integrations while another requires an external integration.",
    ),
    (
        ("web only", "web-only"),
        ("mobile app", "ios", "android"),
        "Conflicting Platform Scope",
        "One statement restricts delivery to web-only while another requires a mobile application.",
    ),
    (
        ("no authentication", "no login"),
        ("role-based access", "rbac", "sso", "oauth", "login"),
        "Conflicting Authentication Scope",
        "One statement excludes authentication while another requires user login or access control.",
    ),
    (
        ("offline",),
        ("cloud-only", "cloud only"),
        "Conflicting Connectivity Requirement",
        "One statement requires offline support while another specifies cloud-only operation.",
    ),
    (
        ("mvp only",),
        ("full enterprise",),
        "Conflicting Release Scope",
        "One statement scopes delivery to an MVP while another requests a full enterprise build.",
    ),
]

_POLARITY_KEYWORDS = (
    "offline",
    "mobile app",
    "sso",
    "multi-tenant",
    "on-premise",
    "stripe",
    "third-party integrations",
)


def _split_statements(raw_text: str) -> List[str]:
    chunks = re.split(r"[\r\n]+|(?<=[.!?])\s+", raw_text or "")
    return [c.strip(" -•\t") for c in chunks if len(c.strip(" -•\t")) >= 4]


def _normalize_budget(amount_str: str, suffix: Optional[str]) -> float:
    val = float(amount_str.replace(",", ""))
    if suffix:
        s = suffix.lower()
        if s == "k":
            val *= 1_000.0
        elif s == "m":
            val *= 1_000_000.0
    return val


def _parse_date_token(token: str) -> Optional[date]:
    cleaned = re.sub(r"(\d+)(?:st|nd|rd|th)\b", r"\1", token.strip(), flags=re.IGNORECASE)
    cleaned = re.sub(r"\s+", " ", cleaned)
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", cleaned):
        try:
            return date.fromisoformat(cleaned)
        except ValueError:
            return None

    has_year = bool(re.search(r"\b\d{4}\b", cleaned))
    formats = (
        "%B %d, %Y",
        "%B %d %Y",
        "%b %d, %Y",
        "%b %d %Y",
        "%d %B, %Y",
        "%d %B %Y",
        "%d %b, %Y",
        "%d %b %Y",
    )
    if not has_year:
        cleaned_with_year = f"{cleaned}, {date.today().year}"
        for fmt in ("%B %d, %Y", "%b %d, %Y", "%d %B, %Y", "%d %b, %Y"):
            try:
                return datetime.strptime(cleaned_with_year, fmt).date()
            except ValueError:
                continue
        return None

    for fmt in formats:
        try:
            return datetime.strptime(cleaned, fmt).date()
        except ValueError:
            continue
    return None


def _find_statement(statements: List[str], phrase: str) -> Optional[str]:
    p = phrase.lower()
    for stmt in statements:
        if p in stmt.lower():
            return stmt
    return None


def detect_conflicts(raw_text: str) -> List[ConflictItem]:
    """Deterministically detect budget, timeline (dates & durations), and feature contradictions."""
    statements = _split_statements(raw_text)
    conflicts: List[ConflictItem] = []
    seen: set[Tuple[str, str, str]] = set()

    def add_conflict(
        title: str,
        stmt_a: str,
        stmt_b: str,
        explanation: str,
        severity: str = "high",
    ) -> None:
        pair = tuple(sorted([stmt_a.strip().lower(), stmt_b.strip().lower()]))
        key = (title.strip().lower(), pair[0], pair[1])
        if key in seen:
            return
        seen.add(key)
        conflicts.append(
            ConflictItem(
                title=title,
                statement_a=stmt_a,
                statement_b=stmt_b,
                explanation=explanation,
                severity=severity,
            )
        )

    # 1. Budget conflicts (> 5% difference within the same currency)
    budget_mentions: List[Tuple[str, float, str, str]] = []
    for stmt in statements:
        has_budget_ctx = bool(_BUDGET_CONTEXT_RE.search(stmt))
        for m in _BUDGET_RE.finditer(stmt):
            prefix = m.group("prefix").lower()
            currency = _CURRENCY_MAP.get(prefix, prefix.upper())
            amount = _normalize_budget(m.group("amount"), m.group("suffix"))
            if amount <= 0:
                continue
            if has_budget_ctx or m.group("prefix") in ("$", "₹", "€", "£") or currency in ("USD", "INR", "EUR", "GBP"):
                budget_mentions.append((currency, amount, m.group(0), stmt))

    for i in range(len(budget_mentions)):
        cur_a, val_a, raw_a, stmt_a = budget_mentions[i]
        for j in range(i + 1, len(budget_mentions)):
            cur_b, val_b, raw_b, stmt_b = budget_mentions[j]
            if cur_a != cur_b or stmt_a == stmt_b:
                continue
            if abs(val_a - val_b) > max(val_a, val_b) * 0.05:
                add_conflict(
                    title="Conflicting Budget Figures",
                    stmt_a=stmt_a,
                    stmt_b=stmt_b,
                    explanation=f"Different {cur_a} budget figures detected ({raw_a} vs {raw_b}).",
                    severity="critical",
                )

    # 2. Calendar date & duration conflicts (>= 7 days difference)
    date_mentions: List[Tuple[date, str, str]] = []
    duration_mentions: List[Tuple[float, str, str]] = []
    for stmt in statements:
        for pattern in (_ISO_DATE_RE, _MONTH_DATE_RE, _DAY_MONTH_DATE_RE):
            for m in pattern.finditer(stmt):
                parsed = _parse_date_token(m.group(0))
                if parsed is not None:
                    date_mentions.append((parsed, m.group(0), stmt))

        if _TIMELINE_CONTEXT_RE.search(stmt):
            for m in _DURATION_RE.finditer(stmt):
                num = float(m.group(1))
                unit = m.group(2).lower().rstrip("s")
                days = num * (30.0 if unit == "month" else 7.0 if unit == "week" else 1.0)
                duration_mentions.append((days, m.group(0), stmt))

    for i in range(len(date_mentions)):
        d_a, raw_a, stmt_a = date_mentions[i]
        for j in range(i + 1, len(date_mentions)):
            d_b, raw_b, stmt_b = date_mentions[j]
            if stmt_a == stmt_b:
                continue
            if abs((d_a - d_b).days) >= 7:
                add_conflict(
                    title="Conflicting Delivery Timeline",
                    stmt_a=stmt_a,
                    stmt_b=stmt_b,
                    explanation=f"Conflicting delivery dates found ({raw_a} vs {raw_b}).",
                    severity="high",
                )

    for i in range(len(duration_mentions)):
        days_a, raw_a, stmt_a = duration_mentions[i]
        for j in range(i + 1, len(duration_mentions)):
            days_b, raw_b, stmt_b = duration_mentions[j]
            if stmt_a == stmt_b:
                continue
            if abs(days_a - days_b) >= 7:
                add_conflict(
                    title="Conflicting Delivery Timeline",
                    stmt_a=stmt_a,
                    stmt_b=stmt_b,
                    explanation=f"Conflicting timeline durations found ({raw_a} vs {raw_b}).",
                    severity="high",
                )

    # 3. Feature inclusion vs exclusion contradictions
    for neg_terms, pos_terms, title, explanation in _EXPLICIT_CONTRADICTION_PAIRS:
        neg_stmt = next((s for t in neg_terms if (s := _find_statement(statements, t))), None)
        if not neg_stmt:
            continue
        pos_stmt = next(
            (
                stmt
                for stmt in statements
                if stmt != neg_stmt
                and any(t in stmt.lower() for t in pos_terms)
                and not _NEGATION_RE.search(stmt)
            ),
            None,
        )
        if pos_stmt:
            add_conflict(
                title=title,
                stmt_a=pos_stmt,
                stmt_b=neg_stmt,
                explanation=explanation,
                severity="high",
            )

    for kw in _POLARITY_KEYWORDS:
        pos_stmt = None
        neg_stmt = None
        for stmt in statements:
            low = stmt.lower()
            if kw in low:
                if _NEGATION_RE.search(low):
                    if neg_stmt is None:
                        neg_stmt = stmt
                else:
                    if pos_stmt is None:
                        pos_stmt = stmt
        if pos_stmt and neg_stmt and pos_stmt != neg_stmt:
            add_conflict(
                title=f'Conflicting Requirement on "{kw}"',
                stmt_a=pos_stmt,
                stmt_b=neg_stmt,
                explanation=f'One source requests "{kw}" while another excludes or negates it.',
                severity="high",
            )

    return conflicts
