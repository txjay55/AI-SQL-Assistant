from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS


# Load embedding model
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
    search_kwargs={"k": 2}
)


questions = [
    "Which tables contain customer information?",
    "How is revenue calculated?",
    "How are orders connected to products?"
]


for question in questions:

    print("\n" + "=" * 60)
    print("QUESTION:", question)
    print("=" * 60)

    documents = retriever.invoke(question)

    for i, document in enumerate(documents, start=1):

        print(f"\n--- Result {i} ---")
        print("Metadata:", document.metadata)
        print(document.page_content)