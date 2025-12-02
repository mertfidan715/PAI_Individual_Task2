import streamlit as st
from collections import defaultdict, deque
import csv
import io

class ItemGraph:
    def __init__(self):
        # adjacency list: item -> {neighbour: weight}
        self.graph = defaultdict(dict)

    def add_transaction(self, items):
        """Add a list of items purchased together."""
        items = list(set(items))  # remove duplicates
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                a, b = items[i], items[j]

                # Undirected weighted edge
                self.graph[a][b] = self.graph[a].get(b, 0) + 1
                self.graph[b][a] = self.graph[b].get(a, 0) + 1

    def get_neighbours(self, item):
        return self.graph.get(item, {})

    # ---------------- BFS ----------------
    def bfs(self, start):
        visited = set()
        queue = deque([start])
        order = []

        while queue:
            node = queue.popleft()
            if node not in visited:
                visited.add(node)
                order.append(node)

                for neighbour in self.graph[node]:
                    if neighbour not in visited:
                        queue.append(neighbour)
        return order

    # ---------------- DFS ----------------
    def dfs(self, start):
        visited = set()
        order = []

        def explore(node):
            if node not in visited:
                visited.add(node)
                order.append(node)
                for neighbour in self.graph[node]:
                    explore(neighbour)

        explore(start)
        return order

    # ---------------- Queries ----------------
    def top_associations(self, item, k=3):
        neighbours = self.get_neighbours(item)
        return sorted(neighbours.items(), key=lambda x: x[1], reverse=True)[:k]

    def top_item_pairs(self, k=3):
        pairs = []
        for item in self.graph:
            for neighbour, weight in self.graph[item].items():
                if item < neighbour:  # avoid duplicates
                    pairs.append(((item, neighbour), weight))
        return sorted(pairs, key=lambda x: x[1], reverse=True)[:k]

    def co_purchased(self, a, b):
        return self.graph[a].get(b, 0)

    # ---------------- Visualisation ----------------
    def visualise(self):
        print("\n=== ITEM GRAPH ===")
        for item, neighbours in self.graph.items():
            print(f"{item}: {neighbours}")
        print("==================\n")


def load_transactions(csv_path_or_filelike):
    """
    Groups items by (Member_number + Date) to form transactions.
    Accepts a path or a file-like object (StringIO) for flexibility.
    """
    grouped_transactions = defaultdict(list)

    # Support both file path (str) and file-like (StringIO)
    if hasattr(csv_path_or_filelike, 'read'):
        file_obj = csv_path_or_filelike
        reader = csv.DictReader(file_obj)
    else:
        f = open(csv_path_or_filelike, newline='', encoding='utf-8')
        reader = csv.DictReader(f)

    for row in reader:
        member = row["Member_number"]
        date = row["Date"]
        item = row["itemDescription"]

        key = (member, date)   # transaction key
        grouped_transactions[key].append(item)

    try:
        f.close()
    except Exception:
        pass

    return list(grouped_transactions.values())

# --- end copy ---


st.set_page_config(page_title="Supermarket Explorer", layout="wide")
st.title("Supermarket Item Associations Explorer")
st.write("Interactive explorer for item co-purchases and association queries.")

use_default = st.checkbox("Use included dataset (Supermarket_dataset_PAI.csv)", value=True)
uploaded = st.file_uploader("Or upload CSV (same format)", type=["csv"])

if st.button("Load dataset"):
    if uploaded is not None:
        text = uploaded.getvalue().decode('utf-8')
        transactions = []
        reader = csv.DictReader(io.StringIO(text))
        grouped = defaultdict(list)
        for row in reader:
            member = row["Member_number"]
            date = row["Date"]
            item = row["itemDescription"]
            key = (member, date)
            grouped[key].append(item)
        transactions = list(grouped.values())
    elif use_default:
        # use the included CSV file path
        with open("Supermarket_dataset_PAI.csv", newline='', encoding='utf-8') as f:
            transactions = load_transactions(f)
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
