"""
Local NLP Sentiment Analyzer using lexicon keyword polarity matching.
Analyzes ticket text tone and returns Positive, Neutral, or Negative sentiment with compound score.
"""

from typing import Tuple, Dict, Any

# Lexicon dictionary for sentiment polarity
POSITIVE_WORDS = {
    "great", "good", "excellent", "working", "thanks", "thank", "resolved", "request",
    "please", "help", "kindly", "new", "provision", "upgrade", "appreciation", "smooth"
}

NEGATIVE_WORDS = {
    "failing", "failed", "crash", "crashed", "crashing", "error", "broken", "disappointed",
    "unusable", "urgent", "frustrated", "severe", "down", "disrupted", "corrupt", "corrupted",
    "cannot", "can't", "unable", "lockout", "locked", "slow", "freeze", "freezing",
    "denied", "threat", "phishing", "ransomware", "sparking", "swollen", "damaged"
}

INTENSIFIERS = {"very", "extremely", "violently", "repeatedly", "completely", "urgently", "constantly"}


def analyze_sentiment(title: str, description: str) -> Tuple[str, float]:
    """
    Perform local NLP sentiment analysis on ticket text.
    Returns: (sentiment_label, compound_score)
    Where sentiment_label is 'Positive', 'Neutral', or 'Negative',
    and compound_score ranges from -1.0 to +1.0.
    """
    text = f"{title} {description}".lower()
    words = text.split()

    pos_score = 0.0
    neg_score = 0.0

    for i, word in enumerate(words):
        # Strip punctuation
        clean_word = "".join(c for c in word if c.isalnum())
        if not clean_word:
            continue

        intensity_multiplier = 1.0
        if i > 0 and words[i - 1] in INTENSIFIERS:
            intensity_multiplier = 1.5

        if clean_word in POSITIVE_WORDS:
            pos_score += 1.0 * intensity_multiplier
        elif clean_word in NEGATIVE_WORDS:
            neg_score += 1.0 * intensity_multiplier

    total = pos_score + neg_score
    if total == 0:
        return "Neutral", 0.0

    # Calculate net compound score normalized between -1.0 and +1.0
    compound = (pos_score - neg_score) / (total + 1.0)

    if compound < -0.15:
        return "Negative", round(compound, 4)
    elif compound > 0.15:
        return "Positive", round(compound, 4)
    else:
        return "Neutral", round(compound, 4)
