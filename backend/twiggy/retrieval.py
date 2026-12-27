"""Pure name matching. No product IDs, prices, eligibility or tool permissions here."""

import re
import unicodedata
from functools import lru_cache

WORDS = {
    "golgappe": "pani puri",
    "golgappa": "pani puri",
    "puchka": "pani puri",
    "phuchka": "pani puri",
    "biriyani": "biryani",
    "biryaniyan": "biryani",
    "biryanis": "biryani",
    "briyani": "biryani",
    "chawal": "rice",
    "chaawal": "rice",
    "daal": "dal",
    "idly": "idli",
    "idlis": "idli",
    "dosai": "dosa",
    "dosas": "dosa",
    "makhni": "makhani",
    "kadhai": "kadai",
    "prawns": "prawn",
    "curried": "curry",
    "murgh": "chicken",
    "murg": "chicken",
    "gobi": "cauliflower",
    "aloo": "aloo",
    "chhole": "chole",
    "mithai": "desserts",
    "sweets": "desserts",
    "आज": "today",
    "दोपहर": "lunch",
    "सुबह": "breakfast",
    "शाम": "evening",
    "रात": "dinner",
    "लिए": "for",
    "लिये": "for",
    "में": "mein",
    "सलाद": "salad",
    "चाट": "chaat",
    "पापड़ी": "papdi",
    "पानी": "pani",
    "पुरी": "puri",
    "थाली": "thali",
    "गुलाब": "gulab",
    "जामुन": "jamun",
    "टिक्का": "tikka",
    "फ्राइड": "fried",
    "राइस": "rice",
    "पाव": "pav",
    "भाजी": "bhaji",
    "नूडल्स": "noodles",
    "रसमलाई": "rasmalai",
    "खिचड़ी": "khichdi",
    "खिचडी": "khichdi",
    "राजमा": "rajma",
    "पिज्जा": "pizza",
    "बर्गर": "burger",
    "मिठाइयाँ": "desserts",
    "चावल": "rice",
    "पनीर": "paneer",
    "अभी": "abhi",
    "सिर्फ": "sirf",
    "दाल": "dal",
    "मसाला": "masala",
    "डोसा": "dosa",
    "इडली": "idli",
    "बिरयानी": "biryani",
    "चिकन": "chicken",
    "मिठाई": "desserts",
    "सब्जी": "sabzi",
    "शाकाहारी": "veg",
    "जैन": "jain",
    "अंडा": "egg",
    "दिखाओ": "dikhao",
    "दिखाइए": "dikhao",
    "दिखाएँ": "dikhao",
    "दिखाएं": "dikhao",
    "दिखाइये": "dikhao",
    "मुझे": "mujhe",
    "बिना": "bina",
    "चाहिए": "chahiye",
    "वाला": "wala",
    "खाना": "khana",
    "खाने": "khane",
    "विकल्प": "options",
    "और": "aur",
    "तीखा": "teekha",
    "कम": "kam",
    "से": "se",
    "के": "ke",
    "अंदर": "andar",
    "तक": "upto",
    "रुपये": "rupees",
    "मिनट": "minutes",
    "दूध": "doodh",
    "मूंगफली": "moongphali",
    "मूँगफली": "moongphali",
    "नहीं": "nahi",
    "सोया": "soy",
    "इसे": "it",
    "दो": "do",
    "एक": "ek",
    "तीन": "teen",
    "कर": "kar",
    "पहला": "pehla",
    "दूसरा": "doosra",
    "जोड़ो": "add",
    "हटाओ": "hatao",
}


def transliterate(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)
    text = text.replace("।", ".").replace("॥", ".")
    return re.sub(r"[\u0900-\u097f]+", lambda m: WORDS.get(m[0], m[0]), text)


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).casefold()
    text = re.sub(r"\bgol[ -]gapp[ae]\b", "pani puri", text)
    return " ".join(WORDS.get(w, w) for w in re.split(r"[\s_.,!?/()–-]+", text) if w)


# Keep the original spellings in request spans, including mixed proper
# names. Apply these aliases at the catalogue matching boundary only.
_DISH_ALIASES = {
    "पराठा": "paratha",
    "पराठे": "paratha",
    "छोले": "chole",
    "वड़ा": "vada",
    "उपमा": "upma",
}


@lru_cache(maxsize=4096)
def tokens(text: str) -> tuple[str, ...]:
    return tuple(_DISH_ALIASES.get(w, w) for w in normalize(text).split())


def near(a: str, b: str) -> bool:
    """A single insertion, deletion, substitution or adjacent swap in a longer word."""
    # Four-letter menu words are too short for generic edit distance.
    # Only allow a repeated keystroke in the typed token, never a missing
    # letter, a substitution, or the inverse (e.g. a different dish).
    if len(a) == 5 and len(b) == 4 and a.isascii() and a.isalpha():
        return any(a[i] == a[i - 1] and a[:i] + a[i + 1 :] == b for i in range(1, 5))
    if (
        min(len(a), len(b)) < 5
        or abs(len(a) - len(b)) > 1
        or not (a.isalpha() and b.isalpha())
    ):
        return False
    if len(a) > len(b):
        a, b = b, a
    i = next((i for i, c in enumerate(a) if c != b[i]), len(a))
    if len(a) != len(b):
        return a[i:] == b[i + 1 :]
    return a[i + 1 :] == b[i + 1 :] or (
        a[i : i + 2][::-1] == b[i : i + 2] and a[i + 2 :] == b[i + 2 :]
    )


def relevance(query: str, name: str, restaurant: str, *, fuzzy: bool = True) -> int:
    q = tokens(query)
    dish = tokens(name)
    if not q:
        return 0
    if q == dish:
        return 5
    if set(q) <= set(dish):
        return 4 if " ".join(q) in " ".join(dish) else 3
    venue = tokens(restaurant)
    if q == venue or (len(q) >= 2 and set(q) <= set(venue)):
        return 3
    if fuzzy and all(w in dish or any(near(w, d) for d in dish) for w in q):
        return 1
    return 0
