import json
import random
try:
    from wordfreq import top_n_list as get_top_words
except ImportError:
    # Backward compatibility with older wordfreq versions
    from wordfreq import top_list as get_top_words


# CONFIG
EN_COUNT = 10000
DE_COUNT = 10000

EN_ALPHABET = set("abcdefghijklmnopqrstuvwxyz")
DE_ALPHABET = set("abcdefghijklmnopqrstuvwxyzäöüß")

# Letters that are often underrepresented
RARE_EN = set("qxzj")
RARE_DE = set("qxjyäöüß")

# ------------------------
# CLEANING
# ------------------------
def clean_words(words):
    cleaned = []
    for w in words:
        w = w.lower()
        if w.isalpha() and len(w) >= 3:
            cleaned.append(w)
    return list(dict.fromkeys(cleaned))


# ------------------------
# COVERAGE CHECK
# ------------------------
def get_present_letters(words):
    return set("".join(words))


def find_words_with_letter(pool, letter, limit=20):
    return [w for w in pool if letter in w][:limit]


# ------------------------
# SOFT COVERAGE ENFORCEMENT
# ------------------------
def enforce_coverage(base_words, full_pool, alphabet, rare_letters):
    words = base_words[:]
    present = get_present_letters(words)

    missing = alphabet - present

    if not missing:
        return words

    print(f"⚠️ Missing letters: {missing}")

    # We only enforce missing + rare letters (if weak)
    target_letters = missing.union(
        {l for l in rare_letters if l not in present}
    )

    for letter in target_letters:
        candidates = find_words_with_letter(full_pool, letter, limit=50)

        if not candidates:
            continue

        # pick 1–3 words max → avoid distortion
        num_to_add = min(3, len(candidates))
        selected = random.sample(candidates, num_to_add)

        for w in selected:
            if w not in words:
                # replace from the end (least frequent words)
                words[-1] = w

    return words


# ------------------------
# GENERATION
# ------------------------
def generate_language(lang_code, count, alphabet, rare_letters):
    print(f"\n🌍 Generating {lang_code}...")

    # Oversample pool
    pool_raw = get_top_words(lang_code, count * 3)
    pool = clean_words(pool_raw)

    # Base selection
    base_words = pool[:count]

    # Enforce coverage gently
    words = enforce_coverage(base_words, pool, alphabet, rare_letters)

    # Shuffle for typing randomness
    random.shuffle(words)

    print(f"✅ {lang_code}: {len(words)} words")
    return words

# ------------------------
# MAIN
# ------------------------

import argparse

def main():
    parser = argparse.ArgumentParser(description="Generate word lists for typing trainer.")
    parser.add_argument('--format', choices=['json', 'txt'], default='json', help='Output format: json or txt (default: json)')
    parser.add_argument('--output', default=None, help='Output file name (default: lexicon.json or lexicon.txt)')
    args = parser.parse_args()

    english_words = generate_language("en", EN_COUNT, EN_ALPHABET, RARE_EN)
    german_words = generate_language("de", DE_COUNT, DE_ALPHABET, RARE_DE)

    if args.format == 'json':
        # English JSON
        with open("lexicon_english.json", "w", encoding="utf-8") as f:
            json.dump(english_words, f, ensure_ascii=False, indent=2)
        print("lexicon_english.json generated successfully!")
        # German JSON
        with open("lexikon_deutsch.json", "w", encoding="utf-8") as f:
            json.dump(german_words, f, ensure_ascii=False, indent=2)
        print("lexikon_deutsch.json generated successfully!")
    else:
        # English TXT
        quoted_en = ', '.join(f'"{w}"' for w in english_words)
        with open("lexicon_english.txt", "w", encoding="utf-8") as f:
            f.write(quoted_en)
        print("lexicon_english.txt generated successfully!")
        # German TXT
        quoted_de = ', '.join(f'"{w}"' for w in german_words)
        with open("lexikon_deutsch.txt", "w", encoding="utf-8") as f:
            f.write(quoted_de)
        print("lexikon_deutsch.txt generated successfully!")


if __name__ == "__main__":
    main()