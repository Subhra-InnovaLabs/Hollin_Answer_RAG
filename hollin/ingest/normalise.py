"""Unicode, whitespace, ligatures and safe dehyphenation (Lesson 4)."""
import re, unicodedata

NORMALISER = "normalise v1"
LIGATURES = str.maketrans({"\ufb00": "ff", "\ufb01": "fi", "\ufb02": "fl", "\ufb03": "ffi", "\ufb04": "ffl"})

def normalise(text, vocab=()):
    text = unicodedata.normalize("NFC", text).translate(LIGATURES)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub("[\u00ad\x02\ufffe]", "", text)                       # soft hyphens: the word was whole
    text = re.sub(r"[^\S\n]+", " ", text)                                # tabs, no-break spaces: one space
    text = "".join(c for c in text if c == "\n" or unicodedata.category(c)[0] != "C")
    vocab = set(vocab) | set(re.findall(r"[a-z]+", text.lower()))
    def join(m):
        whole = m.group(1) + m.group(2)
        return whole if whole.lower() in vocab else m.group(1) + "-" + m.group(2)
    text = re.sub(r"(\w+)-[ \n]*\n[ \n]*(\w+)", join, text)             # a hyphen at a line end
    text = re.sub(r"(?<=[a-z,]) ?\n(?=[a-z])", " ", text)               # unwrap lines inside a sentence
    lines = [l.strip() for l in text.splitlines()]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()