import sqlite3
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq

from access import search_filter
from prompts import ROUTER_PROMPT, DOC_PROMPT, DB_PROMPT, GENERAL_PROMPT
from rag_core import hybrid_search

load_dotenv()  # reads GROQ_API_KEY from the .env file
llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0)


def make_chain(system, human):
    return ChatPromptTemplate.from_messages([("system", system), ("human", human)]) | llm


router_chain = make_chain(ROUTER_PROMPT, "{question}")
doc_chain = make_chain(DOC_PROMPT, "Documents:\n{context}\n\nQuestion: {question}")
db_chain = make_chain(DB_PROMPT, "Employee record: {record}\n\nQuestion: {question}")
general_chain = make_chain(GENERAL_PROMPT, "{question}")


def pick_route(question):
    word = router_chain.invoke({"question": question}).content.upper()
    if "DATABASE" in word:
        return "DATABASE"
    if "GENERAL" in word:
        return "GENERAL"
    return "DOCUMENTS"  # safe default


def get_employee(username):
    con = sqlite3.connect("company.db")
    con.row_factory = sqlite3.Row
    row = con.execute(
        "SELECT name, role, casual_leave_left, sick_leave_left, manager "
        "FROM employees WHERE username = ?", (username,)).fetchone()
    con.close()
    return dict(row) if row else {}


def answer(question, username):
    route = pick_route(question)
    sources = []
    if route == "DOCUMENTS":
        context = ""
        for text, info in hybrid_search(question, search_filter(username)):
            context += f"[{info['source']}]\n{text}\n\n"
            if info["source"] not in sources:
                sources.append(info["source"])
        reply = doc_chain.invoke({"context": context, "question": question})
    elif route == "DATABASE":
        reply = db_chain.invoke({"record": get_employee(username), "question": question})
        sources = ["company.db (your record only)"]
    else:
        reply = general_chain.invoke({"question": question})
    return {"answer": reply.content, "route": route, "sources": sources}
