"""Reading level check for Heat Shield (Flesch-Kincaid grade level).

ChiEAC rule 7: worker pages should be easy to read (brief C3: 8th grade or lower).
Formula: 0.39 x (words per sentence) + 11.8 x (syllables per word) - 15.59
Source: Kincaid et al. (1975), the formula used by Microsoft Word's readability check.
The syllable count is an estimate (counts vowel groups), like most free tools.
"""

import re


def _syllables(word):
    word = word.lower()
    groups = re.findall(r"[aeiouy]+", word)
    count = len(groups)
    if word.endswith("e") and not word.endswith(("le", "ee")) and count > 1:
        count -= 1                      # silent e, as in "shade"
    return max(count, 1)


def grade_level(text):
    """Flesch-Kincaid grade level of English text."""
    sentences = [s for s in re.split(r"[.!?:]+", text) if s.strip()]
    words = re.findall(r"[A-Za-z']+", text)
    if not words:
        return 0.0
    syllables = sum(_syllables(w) for w in words)
    return 0.39 * len(words) / len(sentences) + 11.8 * syllables / len(words) - 15.59