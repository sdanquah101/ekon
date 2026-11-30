"""Shared parsers for the startup list: country from headline demonym, US$ amount from headline."""
import re

DEMONYM = {
    "Nigeria": r"Nigeria(?:'s|’s|n)?", "Kenya": r"Kenya(?:'s|’s|n)?", "South Africa": r"(?:SA(?:'s|’s)?|South Africa(?:'s|’s|n)?)",
    "Egypt": r"Egypt(?:'s|’s|ian)?", "Ghana": r"Ghana(?:'s|’s|ian)?", "Rwanda": r"Rwanda(?:'s|’s|n)?",
    "Tunisia": r"Tunisia(?:'s|’s|n)?", "Morocco": r"Morocc(?:o(?:'s|’s)?|an)", "Uganda": r"Uganda(?:'s|’s|n)?",
    "Tanzania": r"Tanzania(?:'s|’s|n)?", "Ethiopia": r"Ethiopia(?:'s|’s|n)?", "Senegal": r"Senegal(?:'s|’s|ese)?",
    "Cote d'Ivoire": r"(?:Ivorian|C[oô]te d['’]Ivoire(?:'s|’s)?|Ivory Coast)", "Cameroon": r"Cameroon(?:'s|’s|ian)?",
    "Zambia": r"Zambia(?:'s|’s|n)?", "Zimbabwe": r"Zimbabwe(?:'s|’s|an)?", "Algeria": r"Algeria(?:'s|’s|n)?",
    "Botswana": r"Botswana(?:'s|’s)?", "Namibia": r"Namibia(?:'s|’s|n)?", "Malawi": r"Malawi(?:'s|’s|an)?",
    "Mozambique": r"Mozambi(?:que(?:'s|’s)?|can)", "Benin": r"Benin(?:'s|’s|ese)?", "Togo": r"Tog(?:o(?:'s|’s)?|olese)",
    "DR Congo": r"(?:DRC(?:'s|’s)?|Congolese)", "Sudan": r"Sudan(?:'s|’s|ese)?", "Somalia": r"Somali(?:a(?:'s|’s)?|land)?",
    "Mauritius": r"Mauriti(?:us(?:'s|’s)?|an)", "Madagascar": r"(?:Madagascar(?:'s|’s)?|Malagasy)",
    "Sierra Leone": r"Sierra Leone(?:'s|’s|an)?", "Liberia": r"Liberia(?:'s|’s|n)?", "Gambia": r"Gambia(?:'s|’s|n)?",
    "Mali": r"Mali(?:'s|’s|an)?", "Burkina Faso": r"Burkin(?:a Faso(?:'s|’s)?|abe)", "Niger": r"Niger(?:'s|’s|ien)",
    "Angola": r"Angola(?:'s|’s|n)?", "Libya": r"Libya(?:'s|’s|n)?", "Gabon": r"Gabon(?:'s|’s|ese)?",
    "Burundi": r"Burundi(?:'s|’s|an)?", "Pan-African": r"(?:Pan-African|African)",
}
FUND = re.compile(r"\b(rais|secur|clos|bag|land|net|scor|snag|receiv|gets?\b|fund|invest|back|grant|round|pre-seed|seed|series|capital|financ|\$|€|£)", re.I)
AMT = re.compile(r"(?:US)?\$\s?(\d+(?:[.,]\d+)?)\s?(k|m|bn|million|billion)?\b", re.I)


def country(t):
    for c, pat in DEMONYM.items():
        if re.search(r"\b" + pat + r"\b", t):
            return c
    return ""


def amount_usd(t):
    m = AMT.search(t)
    if not m:
        return None
    v = float(m.group(1).replace(",", ""))
    u = (m.group(2) or "").lower()
    return v * {"k": 1e3, "m": 1e6, "million": 1e6, "bn": 1e9, "billion": 1e9}.get(u, 1)




# firm-name extraction from headlines (same rules as 18_startup_lists.py)
PREFIX = re.compile(r"^(?:Nigeria-founded|Tanzania-founded|Tunisia-born|Ivory Coast-based|DRC-based|SA-based|Africa-focused|Pan-African|"
                    r"[A-Z][\w’']*(?:\s[A-Z][\w’']*)?(?:'s|’s)|SA|Ivory Coast(?:'s|’s)?|[A-Z][a-z]+(?:an|ian|ese|n))\s", re.U)
DESCR = re.compile(r"^(?:(?:[\w&/-]+\s){0,5}?(?:startup|start-up|platform|marketplace|company|fintech|manager|app|"
                   r"insurtech|provider|tech))\s+", re.I)
VERB = re.compile(r"\s(?:raises?|secures?|closes?|bags?|lands?|nets?|announces?|tops up|receives?|gets?|wins?)\b", re.I)


def firm_from_title(t):
    s = PREFIX.sub("", t, count=1)
    for _ in range(2):  # "fintech startup Kwara" -> "startup Kwara" -> "Kwara"
        s = DESCR.sub("", s, count=1)
    m = VERB.search(s)
    return s[:m.start()].strip(" ,") if m else ""


