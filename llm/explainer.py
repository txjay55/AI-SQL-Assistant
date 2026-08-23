from langchain_ollama import ChatOllama


llm = ChatOllama(
    model="llama3.2:3b",
    temperature=0
)


def explain_results(question, sql_query, results):

    prompt = f"""
You are a data analyst.

Explain the SQL query results to the user in simple,
clear language.

USER QUESTION:
{question}

SQL QUERY:
{sql_query}

QUERY RESULTS:
{results}

Rules:
1. Answer the user's original question.
2. Use only the provided results.
3. Do not invent information.
4. Keep the explanation concise.
5. Mention important numbers when relevant.
"""

    response = llm.invoke(prompt)

    return response.content.strip()