from langchain_ollama import ChatOllama
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS


# Load embeddings
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)


# Load FAISS
vectorstore = FAISS.load_local(
    "rag/vectorstore",
    embeddings,
    allow_dangerous_deserialization=True
)


# Create retriever
retriever = vectorstore.as_retriever(
    search_kwargs={"k": 4}
)


# Load LLM
llm = ChatOllama(
    model="llama3.2:3b",
    temperature=0
)


def generate_sql(question: str) -> str:

    documents = retriever.invoke(question)

    context = "\n\n".join(
        document.page_content
        for document in documents
    )

    prompt = f"""
You are an expert SQLite SQL generator.

Convert the user's natural language question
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

    response = llm.invoke(prompt)

    return response.content.strip()