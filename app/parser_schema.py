
import json
import re


def validate_schema(
    llm_schema,
    header,
    sample_row
):

    # ---------------- Parse ----------------

    if isinstance(llm_schema, str):

        llm_schema = re.sub(
            r"```[a-zA-Z]*",
            "",
            llm_schema
        )

        llm_schema = llm_schema.replace(
            "```",
            ""
        ).strip()

        try:

            llm_schema = json.loads(
                llm_schema
            )

        except:

            return None

    if not isinstance(
        llm_schema,
        dict
    ):

        return None

    # ---------------- Convert indexes ----------------

    schema = {}

    try:

        for key, value in llm_schema.items():

            schema[
                str(key).strip().lower()
            ] = int(value)

    except:

        return None

    # ---------------- Duplicate index ----------------

    indexes = list(
        schema.values()
    )

    if len(indexes) != len(set(indexes)):

        return None

    # ---------------- Continuous index ----------------

    indexes = sorted(indexes)

    for i, value in enumerate(indexes):

        if i != value:

            return None

    # ---------------- Row tokenize ----------------

    row_values = sample_row.split()

    if len(row_values) == 0:

        return None

    # ---------------- Highest index ----------------

    max_index = max(
        schema.values()
    )

    if max_index >= len(row_values):

        return None

    # ---------------- Header consistency ----------------

    header_words = set(

        re.sub(
            r"[^a-zA-Z0-9 ]",
            " ",
            header.lower()
        ).split()

    )

    matched = 0

    for column in schema.keys():

        column_words = column.replace(
            "_",
            " "
        ).split()

        for word in column_words:

            if word in header_words:

                matched += 1

                break

    if len(schema) >= 4:

        ratio = matched / len(schema)

        if ratio < 0.40:

            return None

    return schema


def match_column(
    question,
    schema
):

    question = re.sub(

        r"[^a-zA-Z0-9 ]",

        " ",

        question.lower()

    )

    question_words = set(
        question.split()
    )

    best_column = None

    best_score = -1

    for column in schema.keys():

        column_words = set(

            column.replace(
                "_",
                " "
            ).lower().split()

        )

        overlap = len(

            question_words &
            column_words

        )

        if overlap > best_score:

            best_score = overlap

            best_column = column

    if best_score <= 0:

        return None

    return best_column
