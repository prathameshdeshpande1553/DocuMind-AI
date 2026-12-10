from groq import Groq
from backend.config import GROQ_API_KEY, GROQ_MODEL

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is missing in .env file")

client = Groq(api_key=GROQ_API_KEY)


def generate_answer(question, context):

    prompt = f"""
    You are DocuMind, an Enterprise AI Assistant.

    Answer the user's question using ONLY the
    information provided in the context.

    If the answer is not available in the context,
    clearly say that the information was not found
    in the uploaded documents.

    Context:
    {context}

    Question:
    {question}

    Give a clear and professional answer.
    """

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2
    )

    return response.choices[0].message.content

