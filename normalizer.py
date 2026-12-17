import re, unicodedata
LEET = {'0':'o','1':'i','3':'e','4':'a','5':'s','7':'t','@':'a','$':'s','!':'i','|':'i','+':'t'}
ZW = re.compile(r'[\u200b-\u200f\u2060\ufeff]')
EDGE = re.compile(r'^([^\w@$]*)(.*?)([^\w@$]*)$', re.S)

def _unleet_core(core):
    """Map leetspeak only when the token mixes letters and symbols/digits.
    Pure numbers (phone numbers, prices) are left alone."""
    if not re.search(r'[A-Za-z]', core):
        return core
    out = []
    for i, ch in enumerate(core):
        if ch in LEET:
            prev_l = i > 0 and core[i-1].isalpha()
            next_l = i + 1 < len(core) and core[i+1].isalpha()
            # digits/@/$ inside a word-with-letters always map; "!", "|", "+"
            # map only BETWEEN letters, so a trailing "!" is never an "i"
            if ch in '013457@$' or (prev_l and next_l):
                out.append(LEET[ch]); continue
        out.append(ch)
    return ''.join(out)

def normalize(text):
    t = unicodedata.normalize('NFKD', ZW.sub('', text))
    t = ''.join(c for c in t if not unicodedata.combining(c))
    t = re.sub(r'\b(?:[A-Za-z][ .\-_*]){2,}[A-Za-z]\b',
               lambda m: re.sub(r'[ .\-_*]', '', m.group(0)), t)
    toks = []
    for tok in t.split():
        lead, core, trail = EDGE.match(tok).groups()   # trailing "!" stays punctuation (bug fix)
        toks.append(lead + _unleet_core(core) + trail)
    t = ' '.join(toks)
    t = re.sub(r'(.)\1{2,}', r'\1\1', t)               # "freeeee" -> "free"
    return t.lower()

if __name__ == "__main__":
    for s in ["C0ngratulati0ns!", "Fr33 pr!ze, cl@im n0w!!!", "W I N  a  f.r.e.e cash", "call 08452810075 now!", "Urg3nt!"]:
        print(repr(s), '->', repr(normalize(s)))
