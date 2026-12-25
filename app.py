import streamlit as st

st.set_page_config(page_title="AetherVec Thesis Portal", layout="wide")
st.title("AetherVec — Semantic Thesis Search")

query = st.text_input("Ask a research question:")
col1, col2 = st.columns(2)
with col1:
    dept = st.selectbox("Department", ["All", "CS", "EE", "ME"])
with col2:
    min_year = st.number_input("Minimum Year", min_value=2015, max_value=2026, value=2020)

if st.button("Search") and query.strip():
    where = {"year": {"gte": int(min_year)}}
    if dept != "All":
        where = {"year": {"$gte": int(min_year)}}
    st.info(f"Querying AetherVec with filters: {where}")
    # Wire to search_theses(query, embedder, engine, chunk_store, where=where)
    st.write("Connect your loaded `engine`, `embedder`, and `chunk_store` here to render ranked theses.")