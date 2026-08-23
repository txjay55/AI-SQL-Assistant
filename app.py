import streamlit as st
import sqlparse

from llm.sql_engine import generate_sql
from llm.safety import validate_sql
from llm.executor import execute_query
from llm.explainer import explain_results


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="AI SQL Assistant",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown(
    """
<style>

.stApp {
    background-color: #0e1117;
}

.main {
    padding-top: 1rem;
}

/* Hero */

.hero {
    padding: 1rem 0 1.5rem 0;
}

.hero-title {
    font-size: 2.6rem;
    font-weight: 700;
    color: #ffffff;
    margin-bottom: 0.3rem;
}

.hero-subtitle {
    font-size: 1rem;
    color: #9ca3af;
}


/* Statistics cards */

.stat-card {
    background-color: #161b22;
    border: 1px solid #30363d;
    border-radius: 12px;
    padding: 1.2rem;
    min-height: 110px;
}

.stat-label {
    color: #8b949e;
    font-size: 0.9rem;
}

.stat-value {
    color: #ffffff;
    font-size: 1.8rem;
    font-weight: 700;
    margin-top: 0.3rem;
}


/* Section titles */

.section-title {
    font-size: 1.25rem;
    font-weight: 650;
    color: #ffffff;
    margin-top: 1.5rem;
    margin-bottom: 0.7rem;
}


/* SQL header */

.sql-header {
    background-color: #161b22;
    border: 1px solid #30363d;
    border-bottom: none;
    border-radius: 10px 10px 0 0;
    padding: 0.7rem 1rem;
    color: #c9d1d9;
    font-size: 0.9rem;
    font-weight: 600;
}


/* Approval box */

.approval-box {
    background-color: #211f1a;
    border: 1px solid #57534e;
    border-radius: 10px;
    padding: 1rem;
    margin: 1rem 0;
    color: #d6d3d1;
}


/* Sidebar */

[data-testid="stSidebar"] {
    background-color: #0b0f14;
    border-right: 1px solid #21262d;
}


/* Buttons */

.stButton > button {
    border-radius: 8px;
    font-weight: 600;
    min-height: 2.6rem;
}


/* Remove Streamlit branding */

#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

</style>
""",
    unsafe_allow_html=True
)


# ============================================================
# SESSION STATE
# ============================================================

if "query_history" not in st.session_state:
    st.session_state.query_history = []

if "sql_query" not in st.session_state:
    st.session_state.sql_query = None

if "question" not in st.session_state:
    st.session_state.question = None

if "results" not in st.session_state:
    st.session_state.results = None

if "explanation" not in st.session_state:
    st.session_state.explanation = None


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown(
        """
<div style="font-size:1.2rem;font-weight:700;color:white;">
🧠 AI SQL Assistant
</div>
""",
        unsafe_allow_html=True
    )

    st.caption(
        "Natural language → SQL → Database"
    )

    st.divider()

    # Database information

    st.markdown("### 🗄️ Database")

    st.caption("SQLite E-Commerce Database")

    st.write("👤 **5,000** Customers")
    st.write("📦 **1,000** Products")
    st.write("🛒 **40,000** Orders")
    st.write("🧾 **50,000** Order Items")

    st.divider()

    # Query history

    st.markdown("### 📝 Query History")

    if st.session_state.query_history:

        for i, query in enumerate(
            reversed(st.session_state.query_history),
            start=1
        ):

            st.caption(
                f"{i}. {query}"
            )

    else:

        st.caption(
            "No queries yet."
        )

    st.divider()

    st.caption(
        "🔒 Queries are never executed automatically."
    )


# ============================================================
# HERO
# ============================================================

# ============================================================
# HERO
# ============================================================

st.markdown(
    """
<div class="hero">
    <div class="hero-title">
        🧠 AI SQL Assistant
    </div>
</div>
""",
    unsafe_allow_html=True
)

st.caption(
    "Transform natural language into safe, explainable SQL - with human approval before execution. "
    "Generate, review and safely execute SQL with AI."
)


# ============================================================
# DATABASE STATISTICS
# ============================================================

col1, col2, col3, col4 = st.columns(4)


with col1:

    st.markdown(
        """
<div class="stat-card">
    <div class="stat-label">Customers</div>
    <div class="stat-value">5,000</div>
</div>
""",
        unsafe_allow_html=True
    )


with col2:

    st.markdown(
        """
<div class="stat-card">
    <div class="stat-label">Products</div>
    <div class="stat-value">1,000</div>
</div>
""",
        unsafe_allow_html=True
    )


with col3:

    st.markdown(
        """
<div class="stat-card">
    <div class="stat-label">Orders</div>
    <div class="stat-value">40,000</div>
</div>
""",
        unsafe_allow_html=True
    )


with col4:

    st.markdown(
        """
<div class="stat-card">
    <div class="stat-label">Order Items</div>
    <div class="stat-value">50,000</div>
</div>
""",
        unsafe_allow_html=True
    )


st.write("")


# ============================================================
# EXAMPLE QUESTIONS
# ============================================================

st.markdown(
    '<div class="section-title">💡 Try an example</div>',
    unsafe_allow_html=True
)


example_questions = [
    "How many customers are there?",
    "Which products are the most expensive?",
    "Which customers placed the most orders?",
    "What is the total revenue?",
    "Which product category generates the most revenue?"
]


selected_example = st.selectbox(
    "Example questions",
    ["-- Select an example --"] + example_questions,
    label_visibility="collapsed"
)


# ============================================================
# QUESTION INPUT
# ============================================================

default_question = (
    ""
    if selected_example == "-- Select an example --"
    else selected_example
)


question = st.text_area(
    "Your question",
    value=default_question,
    placeholder="Example: Which customers placed the most orders?",
    height=100,
    label_visibility="collapsed"
)


# ============================================================
# GENERATE SQL
# ============================================================

generate_button = st.button(
    "🔍 Generate SQL",
    use_container_width=True
)


if generate_button:

    if not question.strip():

        st.warning(
            "Please enter a question first."
        )

    else:

        # Store question

        st.session_state.question = question


        # Query history

        if question not in st.session_state.query_history:

            st.session_state.query_history.append(
                question
            )


        # Clear old state

        st.session_state.sql_query = None
        st.session_state.results = None
        st.session_state.explanation = None


        # Generate SQL

        with st.spinner(
            "🧠 Retrieving schema and generating SQL..."
        ):

            try:

                sql_query = generate_sql(
                    question
                )

                st.session_state.sql_query = sql_query

            except Exception as e:

                st.error(
                    f"❌ SQL generation failed: {e}"
                )


# ============================================================
# SQL REVIEW
# ============================================================

if st.session_state.sql_query:

    sql_query = st.session_state.sql_query


    st.markdown(
        '<div class="section-title">🔎 SQL Review</div>',
        unsafe_allow_html=True
    )


    # --------------------------------------------------------
    # Safety validation
    # --------------------------------------------------------

    is_safe, message = validate_sql(
        sql_query
    )


    if not is_safe:

        st.error(
            "🚫 Query blocked"
        )

        st.warning(
            message
        )


    else:

        st.success(
            "✅ Safety check passed — SELECT query detected."
        )


        # ----------------------------------------------------
        # Format SQL only for display
        # ----------------------------------------------------

        formatted_sql = sqlparse.format(
            sql_query,
            reindent=True,
            keyword_case="upper"
        )


        # ----------------------------------------------------
        # SQL display
        # ----------------------------------------------------

        st.markdown(
            '<div class="sql-header">Generated SQL</div>',
            unsafe_allow_html=True
        )

        st.code(
            formatted_sql,
            language="sql"
        )


        # ----------------------------------------------------
        # Approval warning
        # ----------------------------------------------------

        st.markdown(
            """
<div class="approval-box">
    ⚠️ <b>Human approval required.</b><br>
    Review the SQL query above before allowing it to
    access the database.
</div>
""",
            unsafe_allow_html=True
        )


        # ----------------------------------------------------
        # Execute
        # ----------------------------------------------------

        execute_button = st.button(
            "▶️ Approve & Execute Query",
            use_container_width=True
        )


        if execute_button:

            with st.spinner(
                "⚙️ Executing approved SQL..."
            ):

                try:

                    # IMPORTANT:
                    # Execute original validated SQL,
                    # not formatted display SQL.

                    results = execute_query(
                        sql_query
                    )

                    st.session_state.results = results

                    st.session_state.explanation = None

                except Exception as e:

                    st.session_state.results = None

                    st.error(
                        f"❌ Query execution failed: {e}"
                    )


# ============================================================
# RESULTS
# ============================================================

if st.session_state.results is not None:

    results = st.session_state.results


    st.markdown(
        '<div class="section-title">📊 Query Results</div>',
        unsafe_allow_html=True
    )


    # --------------------------------------------------------
    # Result metrics
    # --------------------------------------------------------

    result_col1, result_col2 = st.columns(2)


    with result_col1:

        st.metric(
            "Rows Returned",
            len(results)
        )


    with result_col2:

        st.metric(
            "Columns Returned",
            len(results.columns)
        )


    # --------------------------------------------------------
    # Results table
    # --------------------------------------------------------

    st.dataframe(
        results,
        use_container_width=True,
        hide_index=True
    )


    # --------------------------------------------------------
    # CSV download
    # --------------------------------------------------------

    csv_data = results.to_csv(
        index=False
    )


    st.download_button(
        label="⬇️ Download Results as CSV",
        data=csv_data,
        file_name="ai_sql_results.csv",
        mime="text/csv",
        use_container_width=True
    )


    # ========================================================
    # AI EXPLANATION
    # ========================================================

    if st.session_state.explanation is None:

        with st.spinner(
            "🤖 Analyzing the query results..."
        ):

            try:

                explanation = explain_results(
                    st.session_state.question,
                    st.session_state.sql_query,
                    results.to_string(
                        index=False
                    )
                )

                st.session_state.explanation = explanation

            except Exception as e:

                st.session_state.explanation = (
                    f"Unable to generate explanation: {e}"
                )


    st.markdown(
        '<div class="section-title">🤖 AI Explanation</div>',
        unsafe_allow_html=True
    )


    st.info(
        st.session_state.explanation
    )


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "AI SQL Assistant • RAG + FAISS + Llama 3.2 + SQLite • "
    "Human-in-the-loop SQL execution"
)