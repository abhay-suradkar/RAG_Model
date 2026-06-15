from app.parser_schema import match_column


def structured_answer(
    question,
    row,
    schema
):

    matched_column = match_column(
        question,
        schema
    )

    if matched_column is None:
        return row

    indexes = schema

    current_index = indexes.get(
        matched_column
    )

    if current_index is None:
        return row

    row_values = row.split()

    # next column index

    next_indexes = [

        value

        for key, value in indexes.items()

        if value > current_index

    ]

    if next_indexes:

        end_index = min(next_indexes)

    else:

        end_index = len(row_values)

    if current_index >= len(row_values):

        return row

    value = " ".join(

        row_values[

            current_index:end_index

        ]

    )

    return value.strip()