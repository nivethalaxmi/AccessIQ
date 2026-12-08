import streamlit as st

from access import USERS
from audit import log, recent
from chain import answer
from guard import is_attack
from rag_core import read_file, add_document

###st.title("AccessIQ: Role-Based Company Assistant")###
st.markdown("""
<style>#MainMenu, footer {visibility: hidden;}</style>
<div style="background:#0A2540; padding:20px 24px; border-radius:8px; margin-bottom:20px;">
  <h2 style="color:white; margin:0;">AccessIQ</h2>
  <p style="color:#C9D6EA; margin:0;">Secure Company Knowledge Assistant</p>
</div>
""", unsafe_allow_html=True)
if "user" not in st.session_state:
    name = st.text_input("Username").strip().lower()
    password = st.text_input("Password", type="password")
    if st.button("Login"):
        if name in USERS and USERS[name]["password"] == password:
            st.session_state.user = name
            st.rerun()
        else:
            st.error("Wrong username or password")
    st.stop()

user = st.session_state.user
role = USERS[user]["role"]
st.sidebar.write(f"Logged in: **{user}** ({role})")
if st.sidebar.button("Logout"):
    del st.session_state.user
    st.rerun()

if role == "manager":
    st.sidebar.header("Company upload")
    level = st.sidebar.selectbox("Who can see it", ["public", "hr_policy", "it_policy", "finance"])
    company_file = st.sidebar.file_uploader("Company document", type=["txt", "pdf"])
    if st.sidebar.button("Add to company documents") and company_file:
        if add_document(read_file(company_file), company_file.name, {"level": level, "owner": "company"}):
            st.sidebar.success("Added")
        else:
            st.sidebar.error("No text found in this file")
    if st.sidebar.checkbox("Show audit log"):
        st.subheader("Audit log")
        st.dataframe(recent())

mine = st.file_uploader("Upload your own document (only you can use it)", type=["txt", "pdf"])
if mine and st.button("Add my document"):
    if add_document(read_file(mine), mine.name, {"level": "private", "owner": user}):
        st.success("Added")
    else:
        st.error("No text found in this file")

question = st.text_input("Ask a question")
if st.button("Ask") and question:
    if is_attack(question):
        log(user, question, "BLOCKED")
        st.error("Sorry, I cannot do that. This request was blocked.")
    else:
        try:
            result = answer(question, user)
        except Exception as error:
            st.error(f"The AI service failed: {error}")
        else:
            log(user, question, result["route"])
            st.write(result["answer"])
            st.caption(f"Route used: {result['route']}")
            if result["sources"]:
                st.caption("Searched in: " + ", ".join(result["sources"]))
