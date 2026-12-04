
import os
from typing import List, Optional
import psycopg2
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.vectorstores import FAISS
from langchain_core.tools import BaseTool, tool, create_retriever_tool
from langchain.agents import create_agent

DOCS_DIR = "/app/docs"


@tool
def search_books_database(query: str) -> str:
    """Search the PostgreSQL books database by title or author."""
    try:
        conn = psycopg2.connect(
            host=os.environ["POSTGRES_HOST"],
            port=os.environ.get("POSTGRES_PORT", "5432"),
            database=os.environ["POSTGRES_DB"],
            user=os.environ["POSTGRES_USER"],
            password=os.environ["POSTGRES_PASSWORD"],
        )
        cur = conn.cursor()
        cur.execute(
            "SELECT title, author, pages_num, review FROM books WHERE title ILIKE %s OR author ILIKE %s;",
            (f"%{query}%", f"%{query}%"),
        )
        rows = cur.fetchall()
        cur.close()
        conn.close()
        if not rows:
            return "No matching books found in the database."
        return "\n".join(
            [f"- '{r[0]}' by {r[1]} ({r[2]} pages): {r[3]}" for r in rows]
        )
    except Exception as e:
        return f"Database lookup error: {e}"


def build_document_retriever_tool(docs_folder: str = DOCS_DIR) -> Optional[BaseTool]:
    """Loads local PDF/TXT files and wraps the FAISS retriever as a LangChain Tool."""
    os.makedirs(docs_folder, exist_ok=True)
    documents = []

    for filename in os.listdir(docs_folder):
        filepath = os.path.join(docs_folder, filename)
        if filename.endswith(".pdf"):
            documents.extend(PyPDFLoader(filepath).load())
        elif filename.endswith(".txt"):
            documents.extend(TextLoader(filepath).load())

    if not documents:
        return None

    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
    chunks = splitter.split_documents(documents)

    vectorstore = FAISS.from_documents(chunks, OpenAIEmbeddings())
    retriever = vectorstore.as_retriever(search_kwargs={"k": 4})

    return create_retriever_tool(
        retriever=retriever,
        name="search_local_documents",
        description=(
            "Searches and returns relevant excerpts from uploaded local PDF and TXT documents. "
            "Always use this tool when answering questions about uploaded documents or files."
        ),
    )


def create_rag_agent(
    docs_folder: str = DOCS_DIR,
    extra_tools: Optional[List[BaseTool]] = None,
):
    """Creates a LangChain tool-calling agent with the retriever tool and custom tools."""
    tools: List[BaseTool] = [search_books_database]

    if extra_tools:
        tools.extend(extra_tools)

    retriever_tool = build_document_retriever_tool(docs_folder)
    if retriever_tool is not None:
        tools.append(retriever_tool)

    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    return create_agent(
        model=llm,
        tools=tools,
        system_prompt=(
            "You are a helpful AI assistant. You have access to tools for searching uploaded "
            "local documents and querying the books database. Use the appropriate tool(s) to "
            "gather facts before answering."
        ),
    )


def ask_agent(
    question: str,
    chat_history: Optional[List[dict]] = None,
    docs_folder: str = DOCS_DIR,
    extra_tools: Optional[List[BaseTool]] = None,
) -> str:
    """Entry point invoked by Streamlit or Flask with optional conversation memory."""
    agent = create_rag_agent(docs_folder=docs_folder, extra_tools=extra_tools)

    messages = list(chat_history) if chat_history else [{"role": "user", "content": question}]
    if chat_history and chat_history[-1].get("content") != question:
        messages.append({"role": "user", "content": question})

    result = agent.invoke({"messages": messages})
    return result["messages"][-1].content





#================================================================================================================
# import os
# from typing import List, Optional
# import psycopg2
# from langchain_community.document_loaders import PyPDFLoader, TextLoader
# from langchain_text_splitters import RecursiveCharacterTextSplitter
# from langchain_openai import OpenAIEmbeddings, ChatOpenAI
# from langchain_community.vectorstores import FAISS
# from langchain_core.tools import BaseTool, tool, create_retriever_tool
# from langchain.agents import create_agent

# DOCS_DIR = "/app/docs"


# @tool
# def search_books_database(query: str) -> str:
#     """Search the PostgreSQL books database by title or author."""
#     try:
#         conn = psycopg2.connect(
#             host=os.environ["POSTGRES_HOST"],
#             port=os.environ.get("POSTGRES_PORT", "5432"),
#             database=os.environ["POSTGRES_DB"],
#             user=os.environ["POSTGRES_USER"],
#             password=os.environ["POSTGRES_PASSWORD"],
#         )
#         cur = conn.cursor()
#         cur.execute(
#             "SELECT title, author, pages_num, review FROM books WHERE title ILIKE %s OR author ILIKE %s;",
#             (f"%{query}%", f"%{query}%"),
#         )
#         rows = cur.fetchall()
#         cur.close()
#         conn.close()
#         if not rows:
#             return "No matching books found in the database."
#         return "\n".join(
#             [f"- '{r}' by {r} ({r} pages): {r}" for r in rows]
#         )
#     except Exception as e:
#         return f"Database lookup error: {e}"


# def build_document_retriever_tool(docs_folder: str = DOCS_DIR) -> Optional[BaseTool]:
#     """Loads local PDF/TXT files and wraps the FAISS retriever as a LangChain Tool."""
#     os.makedirs(docs_folder, exist_ok=True)
#     documents = []

#     for filename in os.listdir(docs_folder):
#         filepath = os.path.join(docs_folder, filename)
#         if filename.endswith(".pdf"):
#             documents.extend(PyPDFLoader(filepath).load())
#         elif filename.endswith(".txt"):
#             documents.extend(TextLoader(filepath).load())

#     if not documents:
#         return None

#     splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
#     chunks = splitter.split_documents(documents)

#     vectorstore = FAISS.from_documents(chunks, OpenAIEmbeddings())
#     retriever = vectorstore.as_retriever(search_kwargs={"k": 4})

#     return create_retriever_tool(
#         retriever=retriever,
#         name="search_local_documents",
#         description=(
#             "Searches and returns relevant excerpts from uploaded local PDF and TXT documents. "
#             "Always use this tool when answering questions about uploaded documents or files."
#         ),
#     )


# def create_rag_agent(
#     docs_folder: str = DOCS_DIR,
#     extra_tools: Optional[List[BaseTool]] = None,
# ):
#     """Creates a LangChain tool-calling agent with the retriever tool and custom tools."""
#     tools: List[BaseTool] = [search_books_database]

#     if extra_tools:
#         tools.extend(extra_tools)

#     retriever_tool = build_document_retriever_tool(docs_folder)
#     if retriever_tool is not None:
#         tools.append(retriever_tool)

#     llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

#     return create_agent(
#         model=llm,
#         tools=tools,
#         system_prompt=(
#             "You are a helpful AI assistant. You have access to tools for searching uploaded "
#             "local documents and querying the books database. Use the appropriate tool(s) to "
#             "gather facts before answering."
#         ),
#     )


# def ask_agent(
#     question: str,
#     docs_folder: str = DOCS_DIR,
#     extra_tools: Optional[List[BaseTool]] = None,
# ) -> str:
#     """Entry point invoked by Streamlit or Flask."""
#     agent = create_rag_agent(docs_folder=docs_folder, extra_tools=extra_tools)
#     result = agent.invoke({"messages": [{"role": "user", "content": question}]})
#     return result["messages"][-1].content
