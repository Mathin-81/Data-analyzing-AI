!pip install streamlit pyngrok pandas spacy rapidfuzz
!python -m spacy download en_core_web_sm
import pandas as pd
import spacy
from rapidfuzz import process

operations = {
    "mean": pd.Series.mean,
    "average": pd.Series.mean,
    "sum": pd.Series.sum,
    "total": pd.Series.sum,
    "min": pd.Series.min,
    "maximum": pd.Series.max,
    "max": pd.Series.max,
    "count": pd.Series.count
}

nlp = spacy.load("en_core_web_sm")

def find_column(query, columns):
    match, score, _ = process.extractOne(query, columns)
    return match if score > 70 else None

def parse_query(query, columns):
    doc = nlp(query.lower())
    operation = None
    column = None
    for token in doc:
        if token.text in operations:
            operation = operations[token.text]
            break
    column_query = " ".join([token.text for token in doc if token.text not in operations])
    if column_query:
        column = find_column(column_query, columns)
    return operation, column

def execute_query(df, query):
    op, col = parse_query(query, df.columns.tolist())
    if not op:
        return "Couldn't detect operation. Try mean, sum, min, max."
    if not col:
        return "Could not detect any column in your query."
    try:
        result = op(df[col])
        return f"{op.__name__.capitalize()} of '{col}': {result}"
    except:
        return f"Cannot perform {op.__name__} on '{col}'"
%%writefile app.py
import streamlit as st
import pandas as pd
import spacy
from rapidfuzz import process

operations = {
    "mean": pd.Series.mean,
    "average": pd.Series.mean,
    "sum": pd.Series.sum,
    "total": pd.Series.sum,
    "min": pd.Series.min,
    "maximum": pd.Series.max,
    "max": pd.Series.max,
    "count": pd.Series.count
}

nlp = spacy.load("en_core_web_sm")

def find_column(query, columns):
    match, score, _ = process.extractOne(query, columns)
    return match if score > 70 else None

def parse_query(query, columns):
    doc = nlp(query.lower())
    operation = None
    column = None
    for token in doc:
        if token.text in operations:
            operation = operations[token.text]
            break
    column_query = " ".join([token.text for token in doc if token.text not in operations])
    if column_query:
        column = find_column(column_query, columns)
    return operation, column

def execute_query(df, query):
    op, col = parse_query(query, df.columns.tolist())
    if not op:
        return "Couldn't detect operation. Try mean, sum, min, max."
    if not col:
        return "Could not detect any column in your query."
    try:
        result = op(df[col])
        return f"{op.__name__.capitalize()} of '{col}': {result}"
    except:
        return f"Cannot perform {op.__name__} on '{col}'"

st.title("📊 AI-Based Data Analysis Assistant")

uploaded_file = st.file_uploader("Upload your dataset (CSV)", type=["csv"])
if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
    st.write("### Dataset Preview", df.head())
    query = st.text_input("Ask a question (e.g., 'average rating', 'maximum salary')")
    if st.button("Analyze"):
        if query.strip():
            result = execute_query(df, query)
            st.success(result)
        else:
            st.warning("Please enter a query.")
from pyngrok import ngrok

public_url = ngrok.connect(8501)
print("Streamlit App URL:", public_url)

!streamlit run app.py --server.port 8501 &>/dev/null&
