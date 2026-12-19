

from __future__ import annotations

import re
import sys
from collections import Counter

# A word is a sequence of letters/digits that may contain an internal
# apostrophe (for example "don't" or "it's"). Underscores, hyphens and other
# punctuation are not part of a word.
_WORD_PATTERN = re.compile(r"[^\W_]+(?:['\u2019][^\W_]+)*", re.UNICODE)

# Paragraphs are separated by one or more blank lines.
_PARAGRAPH_PATTERN = re.compile(r"\n\s*\n")

# A sentence ends with a run of . ! or ? followed by whitespace, a closing
# quote/bracket, or the end of the text. The lookahead avoids splitting on
# decimal points such as "3.14" and on abbreviations such as "U.S.A. today".
_SENTENCE_BOUNDARY_PATTERN = re.compile(
    r"[.!?]+(?=[\s\"'\u2019\u201d\)\]]|$)"
)


def _extract_words(text: str) -> list[str]:
    """Return the words in *text* with surrounding punctuation removed."""
    return _WORD_PATTERN.findall(text)


def count_specific_word(text: str, word: str) -> int:
    """Count whole-word, case-insensitive occurrences of *word* in *text*.

    Punctuation surrounding the search word is ignored, so ``"cat!"`` searches
    for ``"cat"``. Substrings do not match: ``"cat"`` does not match
    ``"category"``. Returns 0 when there is no match.
    """
    if not text or not word:
        return 0

    search_words = _extract_words(word)
    if len(search_words) != 1:
        # The second argument must be a single word.
        return 0

    target = search_words[0].lower()
    count = 0
    for candidate in _extract_words(text):
        if candidate.lower() == target:
            count += 1
    return count


def identify_most_common_word(text: str) -> str | None:
    """Return the most common word in *text* in lower case.

    Ties are resolved in favour of the word that appears first. An empty
    string (or text containing no words) returns ``None``.
    """
    words = [word.lower() for word in _extract_words(text)]
    if not words:
        return None

    return Counter(words).most_common(1)[0][0]


def calculate_average_word_length(text: str) -> float:
    """Return the average word length in *text*, excluding punctuation.

    Only letters and digits contribute to a word's length, so punctuation such
    as the apostrophe in ``"don't"`` is not counted. An empty string (or text
    with no words) returns ``0.0``.
    """
    words = _extract_words(text)
    if not words:
        return 0.0

    total_characters = sum(
        1 for word in words for character in word if character.isalnum()
    )
    return total_characters / len(words)


def count_paragraphs(text: str) -> int:
    """Count paragraphs, defined as blocks of text separated by blank lines.

    An empty (or whitespace-only) string counts as one paragraph.
    """
    if not text or not text.strip():
        return 1

    count = 0
    for block in _PARAGRAPH_PATTERN.split(text.strip()):
        if block.strip():
            count += 1
    return count


def count_sentences(text: str) -> int:
    """Count sentences ending with '.', '!' or '?'.

    Runs such as ``"..."`` count as a single terminator. An empty (or
    whitespace-only) string counts as one sentence.
    """
    if not text or not text.strip():
        return 1

    count = 0
    for fragment in _SENTENCE_BOUNDARY_PATTERN.split(text):
        if fragment.strip():
            count += 1

    # Non-empty text always contains at least one sentence.
    if count == 0:
        return 1
    return count


def display_report(text: str, word: str) -> None:
    """Print a formatted report of every analysis for *text* and *word*."""
    most_common = identify_most_common_word(text)
    average_length = calculate_average_word_length(text)

    print("\n" + "=" * 48)
    print("TEXT ANALYSIS REPORT")
    print("=" * 48)
    if word:
        print(f"Occurrences of '{word}': {count_specific_word(text, word)}")
    else:
        print("Occurrences of specified word: 0 (no word provided)")
    common_word = most_common if most_common is not None else "None"
    print(f"Most common word: {common_word}")
    print(f"Average word length: {average_length:.2f}")
    print(f"Number of paragraphs: {count_paragraphs(text)}")
    print(f"Number of sentences: {count_sentences(text)}")
    print("=" * 48)


def _read_multiline_text() -> str:
    """Prompt for multi-line text until the user enters END on its own line."""
    print("Enter the text to analyse. Type END on its own line when finished.")
    lines: list[str] = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        if line.strip().upper() == "END":
            break
        lines.append(line)
    return "\n".join(lines)


def main() -> None:
    """Run the text-analysis tool."""
    print("=== Text Analysis Tool ===")

    if sys.stdin.isatty():
        text = _read_multiline_text()
        word = ""
        while not word:
            try:
                word = input("Enter the word to count: ").strip()
            except EOFError:
                break
            if not word:
                print("Please enter a non-empty word.")
    else:
        text = sys.stdin.read()
        word = sys.argv[1] if len(sys.argv) > 1 else ""

    if not text.strip():
        print("\nNo text was provided; results reflect empty input.")

    display_report(text, word)


if __name__ == "__main__":
    main()
