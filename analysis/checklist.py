"""Compliance checklist: keyword search, no model calls."""
import re

# ---- Compliance checklist: keyword search of the whole contract, no model calls ----
TYPES = ["General service", "Software / SaaS", "Lease", "Employment"]

CHECKLIST = (  # (item, contract types, patterns); edit here to change what is checked
    ('Term and duration', ('all',),
     ('\\b(initial|contract|lease) (term|period)\\b', '\\bterm of (this|the) (agreement|contract|lease)', '\\b(commence[sd]?|valid|effective)\\b.{0,80}\\b(until|for a period|months?|years?)\\b')),
    ('Termination', ('all',),
     ('\\bterminat(e|es|ed|ion)\\b',)),
    ('Payment terms', ('all',),
     ('\\b(payment|payable|invoice[sd]?|fees?|rent|salary|consideration)\\b',)),
    ('Limit on liability', ('General service', 'Software / SaaS'),
     ('liabilit[^.]{0,120}(shall not exceed|limited to|capped)', '(limitation of liability|liability cap|cap on liability)')),
    ('Indemnity', ('General service', 'Software / SaaS'),
     ('\\bindemnif', '\\bindemnit')),
    ('Confidentiality', ('General service', 'Software / SaaS', 'Employment'),
     ('\\bconfidential', '\\bnon-?disclosure\\b')),
    ('Personal data protection', ('Software / SaaS', 'Employment'),
     ('\\bpersonal data\\b', '\\bdata protection\\b', '\\bDPDP\\b', '\\bpersonal information\\b')),
    ('Data breach notice', ('Software / SaaS',),
     ('\\bbreach\\b[^.]{0,100}\\b(notify|notif|inform|report)', '\\b(notify|inform|report)[^.]{0,100}\\b(data|security) (breach|incident)')),
    ('Service levels', ('Software / SaaS',),
     ('\\bservice levels?\\b', '\\bSLA\\b', '\\buptime\\b', '\\bavailability of\\b')),
    ('Ownership of work and IP', ('General service', 'Software / SaaS', 'Employment'),
     ('\\bintellectual property\\b', '\\bcopyright\\b', '\\bownership of\\b')),
    ('Dispute resolution', ('all',),
     ('\\barbitrat', '\\bdispute', '\\bmediation\\b')),
    ('Governing law or jurisdiction', ('all',),
     ('\\bgoverned by\\b', '\\bgoverning law\\b', '\\bjurisdiction\\b')),
    ('Force majeure', ('General service', 'Software / SaaS', 'Lease'),
     ('\\bforce majeure\\b', '\\bacts? of god\\b')),
    ('How notices are sent', ('all',),
     ('\\bnotices?\\b[^.]{0,100}\\b(in writing|e-?mail|registered post|courier|address)',)),
    ('Security deposit', ('Lease',),
     ('\\b(security )?deposit\\b',)),
    ('Maintenance and repairs', ('Lease',),
     ('\\bmaintenance\\b', '\\brepairs?\\b')),
    ('Working hours and leave', ('Employment',),
     ('\\bworking hours\\b', '\\bleaves?\\b[^.]{0,40}\\b(entitle|days|policy)', '\\bannual leave\\b')),
    ('Notice period', ('Employment', 'Lease'),
     ('\\bnotice period\\b', "\\b(days'?|months?'?) (prior )?(written )?notice\\b")),
)

def check(sections, kind):
    """One row per item that applies to this kind of contract. hits are (section number, matching text)."""
    rows = []
    for name, types, patterns in CHECKLIST:
        if kind not in types and "all" not in types:
            continue
        pattern = re.compile("|".join(patterns), re.I)
        hits = []
        for n, section in enumerate(sections):
            text = " ".join(section.split())
            if m := pattern.search(text):
                start = text.rfind(". ", 0, m.start()) + 2 if ". " in text[:m.start()] else 0
                hits.append((n, text[start:m.end() + 160].strip()))
        rows.append({"name": name, "hits": hits})
    return rows
