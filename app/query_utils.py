import re

def detect_query_type(question):

    question = question.strip()

    # Agar bada number hai
    if re.search(r"\d{6,}", question):

        return "keyword"

    # Agar 2-5 words ka naam hai
    words = question.split()

    if (
        len(words) >= 2
        and len(words) <= 5
        and all(
            word.replace(".", "").isalpha()
            for word in words
        )
    ):

        return "keyword"

    return "vector"




def extract_search_keyword(question):

    question = question.strip()

    # Agar application number, seat number ya koi unique numeric id hai
    numbers = re.findall(
        r"\d{5,}",
        question
    )

    if numbers:

        return numbers[0]

    # Common question words remove karo
    stop_words = {

        "what",
        "is",
        "the",
        "of",
        "show",
        "give",
        "tell",
        "me",
        "find",
        "get",
        "details",
        "detail",
        "about",
        "for",
        "whose",
        "who",
        "with",
        "and",
        "a",
        "an"

    }

    words = []

    for word in question.split():

        clean_word = re.sub(
            r"[^a-zA-Z]",
            "",
            word
        ).lower()

        if clean_word not in stop_words:

            words.append(
                re.sub(
                    r"[^a-zA-Z0-9]",
                    "",
                    word
                )
            )

    return " ".join(words).strip()