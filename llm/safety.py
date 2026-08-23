import re


def validate_sql(sql: str) -> tuple[bool, str]:
    """
    Validate SQL before it can be executed.

    Returns:
        (True, message)  -> safe
        (False, message) -> blocked
    """

    # Remove leading/trailing whitespace
    sql = sql.strip()

    # Remove markdown code fences if the LLM accidentally adds them
    sql = re.sub(r"^```sql\s*", "", sql, flags=re.IGNORECASE)
    sql = re.sub(r"\s*```$", "", sql)

    sql = sql.strip()

    if not sql:
        return False, "SQL query is empty."

    # Only allow SELECT queries
    if not re.match(r"^SELECT\b", sql, flags=re.IGNORECASE):
        return False, "Only SELECT queries are allowed."

    # Dangerous SQL keywords
    forbidden_keywords = [
        "INSERT",
        "UPDATE",
        "DELETE",
        "DROP",
        "ALTER",
        "TRUNCATE",
        "CREATE",
        "REPLACE",
        "ATTACH",
        "DETACH"
    ]

    for keyword in forbidden_keywords:
        if re.search(
            rf"\b{keyword}\b",
            sql,
            flags=re.IGNORECASE
        ):
            return False, f"Blocked dangerous operation: {keyword}"

    # Prevent multiple SQL statements
    if ";" in sql[:-1]:
        return False, "Multiple SQL statements are not allowed."

    return True, "SQL query is safe."


# -----------------------------------
# Test the validator
# -----------------------------------

if __name__ == "__main__":

    test_queries = [

        "SELECT COUNT(*) FROM customers",

        "SELECT * FROM products",

        "DELETE FROM customers",

        "DROP TABLE customers",

        "UPDATE customers SET city = 'Ahmedabad'",

        "SELECT * FROM customers; DELETE FROM customers"
    ]

    for query in test_queries:

        safe, message = validate_sql(query)

        print("\nQuery:")
        print(query)

        print("Result:", "SAFE" if safe else "BLOCKED")
        print("Message:", message)