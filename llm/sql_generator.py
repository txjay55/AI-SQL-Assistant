from langchain_ollama import ChatOllama
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

from safety import validate_sql
from executor import execute_query
from explainer import explain_results


# -----------------------------
# 1. Load the embedding model
# -----------------------------

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)


# -----------------------------
# 2. Load FAISS
# -----------------------------

vectorstore = FAISS.load_local(
    "rag/vectorstore",
    embeddings,
    allow_dangerous_deserialization=True
)


# -----------------------------
# 3. Create retriever
# -----------------------------

retriever = vectorstore.as_retriever(
    search_kwargs={"k": 4}
)


# -----------------------------
# 4. Load LLM
# -----------------------------

llm = ChatOllama(
    model="llama3.2:3b",
    temperature=0
)


# -----------------------------
# 5. User question
# -----------------------------

question = input("\nAsk your SQL question: ")


# -----------------------------
# 6. Retrieve relevant schema
# -----------------------------

documents = retriever.invoke(question)

context = "\n\n".join(
    document.page_content
    for document in documents
)


# -----------------------------
# 7. Create SQL prompt
# -----------------------------

prompt = f"""
You are an expert SQLite SQL generator.

Your job is to convert the user's natural language question
into a correct SQL SELECT query.

DATABASE SCHEMA:
{context}

USER QUESTION:
{question}

RULES:

1. Generate ONLY a SELECT query.
2. Do not generate INSERT, UPDATE, DELETE, DROP, ALTER,
   TRUNCATE, or any other modification query.
3. Use only tables and columns present in the provided schema.
4. Return ONLY the SQL query.
5. Always include meaningful column aliases.
6. If the question asks for a person's name, return the person's name,
   not only their ID.
7. For ranking questions, include the relevant descriptive column
   and the calculated metric.
8. Do not use markdown or code fences.
9. The database is SQLite.

SQL:
"""


# -----------------------------
# 8. Generate SQL
# -----------------------------

response = llm.invoke(prompt)

sql_query = response.content.strip()

print("\nGenerated SQL:\n")
print(sql_query)


# -----------------------------
# 9. Safety validation
# -----------------------------

is_safe, message = validate_sql(sql_query)

print("\nSafety Check:")
print(message)


# -----------------------------
# 10. Block unsafe query
# -----------------------------

if not is_safe:

    print("\n❌ Query blocked.")


# -----------------------------
# 11. Ask for user permission
# -----------------------------

else:

    print("\n✅ Query passed safety validation.")

    print("\n⚠️ The query has NOT been executed yet.")

    approval = input(
        "\nDo you want to execute this query? (yes/no): "
    ).strip().lower()


    # -----------------------------
    # 12. Execute only after approval
    # -----------------------------

    if approval in ["yes", "y"]:

        print("\nExecuting query...\n")

        results = execute_query(sql_query)

        print("\nResults:")
        print(results.to_string(index=False))


        # -----------------------------
        # 13. Explain results using LLM
        # -----------------------------

        explanation = explain_results(
            question,
            sql_query,
            results.to_string(index=False)
        )

        print("\nAI Explanation:")
        print(explanation)


    # -----------------------------
    # 14. Cancel execution
    # -----------------------------

    else:

        print("\n❌ Query execution cancelled.")