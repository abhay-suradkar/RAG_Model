from app.groq_utils import client


def match_column(
    question,
    schema
):

    columns = list(
        schema.keys()
    )

    prompt = f"""
You are a column matcher.

Available Columns:

{columns}

User Question:

{question}

Return ONLY one column name from Available Columns.

Do not explain.

If no column matches, return:

None
"""

    response = client.chat.completions.create(

        model="llama-3.3-70b-versatile",

        messages=[
            {
                "role":"user",
                "content":prompt
            }
        ]

    )

    return response.choices[0].message.content.strip()