"""
similarity.py
-------------
NLP preprocessing and TF-IDF + cosine similarity scoring for resumes.
"""

import re

import nltk
from nltk.corpus import stopwords
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def _ensure_nltk_data():
    """Download NLTK stopwords once if they are not already available."""
    try:
        nltk.data.find("corpora/stopwords")
    except LookupError:
        nltk.download("stopwords", quiet=True)


def _load_stop_words():
    """Load English stop words from NLTK, with a small built-in fallback."""
    fallback = {
        "a", "an", "the", "and", "or", "but", "in", "on", "at", "to", "for",
        "of", "with", "by", "from", "is", "are", "was", "were", "be", "been",
        "being", "have", "has", "had", "do", "does", "did", "will", "would",
        "could", "should", "may", "might", "shall", "can", "this", "that",
        "these", "those", "i", "you", "he", "she", "it", "we", "they", "my",
        "your", "his", "her", "its", "our", "their", "me", "him", "us", "them",
        "as", "if", "then", "than", "so", "not", "no", "yes", "all", "any",
        "both", "each", "few", "more", "most", "other", "some", "such", "only",
        "own", "same", "too", "very", "just", "about", "into", "through",
        "during", "before", "after", "above", "below", "up", "down", "out",
        "over", "under", "again", "further", "once", "here", "there", "when",
        "where", "why", "how", "what", "which", "who", "whom", "while",
    }

    try:
        return set(stopwords.words("english"))
    except LookupError:
        return fallback


# Prepare stop words when this module is imported
_ensure_nltk_data()
STOP_WORDS = _load_stop_words()


def preprocess_text(text):
    """
    Clean and normalize text for similarity comparison.

    Steps:
        1. Convert to lowercase
        2. Remove punctuation and special characters
        3. Tokenize into words
        4. Remove common English stop words

    Args:
        text (str): Raw text from resume or job description.

    Returns:
        str: Preprocessed text ready for TF-IDF vectorization.
    """
    if not text:
        return ""

    # Step 1: lowercase
    text = text.lower()

    # Step 2: keep letters and numbers, replace other chars with space
    text = re.sub(r"[^a-z0-9\s]", " ", text)

    # Step 3: tokenize (split on whitespace)
    tokens = text.split()

    # Step 4: remove stop words and very short tokens
    filtered_tokens = [word for word in tokens if word not in STOP_WORDS and len(word) > 1]

    return " ".join(filtered_tokens)


def calculate_similarity(job_description, resume_texts):
    """
    Compare the job description with each resume using TF-IDF and cosine similarity.

    TF-IDF (Term Frequency - Inverse Document Frequency) converts text into numeric
    vectors that highlight important words. Cosine similarity measures how close
    two vectors are (0 = no match, 1 = perfect match).

    Args:
        job_description (str): Preprocessed job description text.
        resume_texts (list[str]): List of preprocessed resume texts.

    Returns:
        list[float]: Similarity scores as percentages (0 to 100) for each resume.
    """
    if not resume_texts:
        return []

    # Combine job description and resumes so TF-IDF learns from all documents
    all_documents = [job_description] + resume_texts

    vectorizer = TfidfVectorizer()
    tfidf_matrix = vectorizer.fit_transform(all_documents)

    # First row = job description, remaining rows = resumes
    job_vector = tfidf_matrix[0:1]
    resume_vectors = tfidf_matrix[1:]

    similarities = cosine_similarity(job_vector, resume_vectors)[0]

    # Convert cosine score (0-1) to percentage (0-100)
    return [round(float(score) * 100, 2) for score in similarities]


def get_recommendation(percentage):
    """
    Map a match percentage to a human-readable recommendation label.

    Args:
        percentage (float): Match score between 0 and 100.

    Returns:
        str: Recommendation category.
    """
    if percentage >= 90:
        return "Excellent Match"
    if percentage >= 80:
        return "Good Match"
    if percentage >= 70:
        return "Average Match"
    return "Needs Improvement"


def rank_resumes(filenames, scores):
    """
    Combine filenames with scores, sort highest to lowest, and assign ranks.

    Args:
        filenames (list[str]): Original uploaded filenames.
        scores (list[float]): Match percentages for each resume.

    Returns:
        list[dict]: Ranked results with rank, filename, score, and recommendation.
    """
    results = []
    for filename, score in zip(filenames, scores):
        results.append(
            {
                "filename": filename,
                "score": score,
                "recommendation": get_recommendation(score),
            }
        )

    # Sort by score descending (highest match first)
    results.sort(key=lambda item: item["score"], reverse=True)

    # Add rank numbers after sorting
    for index, item in enumerate(results, start=1):
        item["rank"] = index

    return results
