import streamlit as st
import io
import csv
from collections import defaultdict

from main import ItemGraph, load_transactions


def load_transactions_from_filelike(uploaded_file):
    text = uploaded_file.getvalue().decode('utf-8')
    reader = csv.DictReader(io.StringIO(text))
    grouped = defaultdict(list)
    for row in reader:
        member = row.get("Member_number") or row.get("Member Number") or row.get("MemberNumber")
        date = row.get("Date")
        item = row.get("itemDescription") or row.get("item")
        key = (member, date)
        grouped[key].append(item)
    return list(grouped.values())


st.set_page_config(page_title="Supermarket Explorer", layout="wide")
st.title("Supermarket Item Associations Explorer")
st.write("Interactive explorer for item co-purchases and association queries.")

use_default = st.checkbox("Use included dataset (Supermarket_dataset_PAI.csv)", value=True)
uploaded = st.file_uploader("Or upload CSV (same format)", type=["csv"])

if st.button("Load dataset"):
    if uploaded is not None:
        transactions = load_transactions_from_filelike(uploaded)
    elif use_default:
        transactions = load_transactions("Supermarket_dataset_PAI.csv")
    else:
        st.warning("Select a dataset option or upload a CSV.")
        st.stop()

    st.success(f"Loaded {len(transactions)} transactions")
    graph = ItemGraph()
    for t in transactions:
        graph.add_transaction(t)

    st.session_state['graph'] = graph
    st.session_state['transactions'] = transactions


if 'graph' in st.session_state:
    graph = st.session_state['graph']
    transactions = st.session_state['transactions']

    items = sorted(graph.graph.keys())

    st.sidebar.header("Queries")
    default_index = items.index("whole milk") if "whole milk" in items else 0
    item_sel = st.sidebar.selectbox("Choose item", items, index=default_index)
    k = st.sidebar.slider("Top k associations/pairs", min_value=1, max_value=20, value=5)

    st.header("Selected item")
    st.write(item_sel)

    st.subheader(f"Top {k} associations")
    top_assoc = graph.top_associations(item_sel, k)
    st.table(top_assoc)

    st.subheader("Neighbours (adjacency)")
    st.write(graph.get_neighbours(item_sel))

    st.subheader("BFS / DFS from item")
    col1, col2 = st.columns(2)
    with col1:
        st.write("BFS:")
        st.write(graph.bfs(item_sel))
    with col2:
        st.write("DFS:")
        st.write(graph.dfs(item_sel))

    st.subheader("Top product bundles overall")
    st.table(graph.top_item_pairs(k))

    st.subheader("Co-purchase lookup")
    other_index = items.index("other vegetables") if "other vegetables" in items else 0
    other = st.selectbox("Compare with", items, index=other_index)
    st.write(f"Co-purchased frequency between {item_sel} and {other}: {graph.co_purchased(item_sel, other)}")

    st.sidebar.markdown("**Data summary**")
    st.sidebar.write(f"Transactions: {len(transactions)}")
    st.sidebar.write(f"Unique items: {len(items)}")

    st.sidebar.markdown("---")
    st.sidebar.write("Use the controls above to explore associations.")
