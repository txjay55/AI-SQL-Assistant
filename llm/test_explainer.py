from langchain_ollama import ChatOllama
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

from safety import validate_sql
from executor import execute_query
from explainer import explain_results

question = "Which customer placed the most orders?"

sql_query = """
SELECT customer_name, COUNT(order_id) AS order_count
FROM customers
GROUP BY customer_name
ORDER BY order_count DESC
LIMIT 1
"""

results = """
customer_name    order_count
John Smith       17
"""

answer = explain_results(
    question,
    sql_query,
    results
)

print("\nAI Explanation:\n")
print(answer)