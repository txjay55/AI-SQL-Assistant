from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS


# -----------------------------------
# 1. Create meaningful schema chunks
# -----------------------------------

documents = [

    Document(
        page_content="""
        TABLE: customers

        Purpose:
        Stores information about customers.

        Columns:
        customer_id: Unique identifier. Primary key.
        customer_name: Full name of the customer.
        email: Customer email address. Unique.
        city: City where the customer lives.
        """,
        metadata={"table": "customers"}
    ),

    Document(
        page_content="""
        TABLE: products

        Purpose:
        Stores products available for sale.

        Columns:
        product_id: Unique identifier. Primary key.
        product_name: Name of the product.
        category: Product category.
        price: Selling price of the product.
        """,
        metadata={"table": "products"}
    ),

    Document(
        page_content="""
        TABLE: orders

        Purpose:
        Stores customer orders.

        Columns:
        order_id: Unique identifier. Primary key.
        customer_id: Customer who placed the order.
        order_date: Date when the order was placed.

        Relationship:
        orders.customer_id references customers.customer_id.
        """,
        metadata={"table": "orders"}
    ),

    Document(
        page_content="""
        TABLE: order_items

        Purpose:
        Stores products contained in each order.

        Columns:
        order_item_id: Unique identifier. Primary key.
        order_id: Identifies the order.
        product_id: Identifies the purchased product.
        quantity: Number of units purchased.

        Relationships:
        order_items.order_id references orders.order_id.
        order_items.product_id references products.product_id.
        """,
        metadata={"table": "order_items"}
    ),

    Document(
        page_content="""
        TABLE RELATIONSHIPS

        customers.customer_id = orders.customer_id

        orders.order_id = order_items.order_id

        products.product_id = order_items.product_id

        One customer can have many orders.
        One order can contain multiple order items.
        One product can appear in many order items.
        """,
        metadata={"table": "relationships"}
    ),

    Document(
        page_content="""
        BUSINESS LOGIC

        Revenue is calculated as:

        products.price * order_items.quantity

        Total customer spending requires joining:

        customers
        -> orders
        -> order_items
        -> products

        Total product revenue requires joining:

        products
        -> order_items

        Only SELECT queries are allowed.
        Never generate INSERT, UPDATE, DELETE, DROP,
        ALTER, or TRUNCATE statements.

        Database engine: SQLite.
        """,
        metadata={"table": "business_logic"}
    )
]


# -----------------------------------
# 2. Create embeddings
# -----------------------------------

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)


# -----------------------------------
# 3. Create FAISS vector store
# -----------------------------------

vectorstore = FAISS.from_documents(
    documents,
    embeddings
)


# -----------------------------------
# 4. Save vector store
# -----------------------------------

vectorstore.save_local("rag/vectorstore")

print("Vector store recreated with schema chunks!")