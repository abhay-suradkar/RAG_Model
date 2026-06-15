from groq import Groq
import json

client = Groq(
    api_key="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"
)


def generate_answer(
    context,
    question,
    document_type="text"
):

    if document_type == "table":

        prompt = f"""
You are an intelligent AI assistant.

The provided context contains tabular data.

Answer ONLY from the context.

Do not guess.

If information is missing, reply:
Information not found in the provided context.

Context:
{context}

Question:
{question}

Answer:
"""

    else:

        prompt = f"""
You are a Retrieval-Augmented Generation (RAG) assistant.

You MUST answer ONLY from the provided context.

STRICT RULES:

1. Use ONLY the information present in the context.
2. Do NOT use your own knowledge.
3. Do NOT add examples.
4. Do NOT explain beyond the context.
5. Do NOT complete missing information.
6. If the answer is not completely present, reply exactly:
Information not found in the provided context.
7. Keep the answer concise and faithful to the context.

Context:
--------------------
{context}
--------------------

Question:
{question}

Answer:
"""

    response = client.chat.completions.create(

        model="llama-3.3-70b-versatile",

        temperature=0,

        messages=[
    {
        "role": "system",
        "content": "You are a RAG assistant. Answer ONLY from the provided context. Never use external knowledge."
    },
    {
        "role": "user",
        "content": prompt
    }
]
    )

    return response.choices[0].message.content

def generate_schema(
    header,
    sample_row
):

    prompt = f"""
You are an expert table schema detector.

HEADER:

{header}

SAMPLE ROW:

{sample_row}

Your job is to map every column to its token index.

Rules:

1. Return ONLY valid JSON.

2. Keys must be snake_case.

3. Values must be integer indexes.

4. Index starts from 0.

5. Never skip indexes.

6. Never repeat indexes.

7. Keep indexes continuous.

8. If a value contains spaces
(like "Claire Gute" or "Student 1")
treat it as ONE field.

9. Infer column boundaries from header.

10. Do not explain.

Example:

Header:

Application No
Seat No
Name
Gender
Total

Sample:

110111000001096
100001
MUJAYAT
M
30

Output:

{{
    "application_no":0,
    "seat_no":1,
    "name":2,
    "gender":3,
    "total":4
}}
"""

    response = client.chat.completions.create(

        model="llama-3.3-70b-versatile",

        temperature=0,

        messages=[
            {
                "role":"system",
                "content":"Return ONLY JSON."
            },
            {
                "role":"user",
                "content":prompt
            }
        ]

    )

    return response.choices[0].message.content.strip()