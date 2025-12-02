import csv
from collections import defaultdict, deque


# ============================================================
# 1. DATA STRUCTURE DESIGN — GRAPH USING ADJACENCY LIST
# ============================================================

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


# ============================================================
# 2. LOAD YOUR SUPERMARKET DATASET (vertical format)
# ============================================================

def load_transactions(csv_path):
    """
    Groups items by (Member_number + Date) to form transactions.
    """
    grouped_transactions = defaultdict(list)

    with open(csv_path, newline='', encoding='utf-8') as file:
        reader = csv.DictReader(file)

        for row in reader:
            member = row["Member_number"]
            date = row["Date"]
            item = row["itemDescription"]

            key = (member, date)   # transaction key
            grouped_transactions[key].append(item)

    return list(grouped_transactions.values())


# ============================================================
# 3. MAIN EXECUTION
# ============================================================

if __name__ == "__main__":
    dataset_path = "Supermarket_dataset_PAI.csv"

    print("Loading dataset...")
    all_transactions = load_transactions(dataset_path)
    print(f"Loaded {len(all_transactions)} transactions.")

    supermarket = ItemGraph()

    print("Building item graph...")
    for t in all_transactions:
        supermarket.add_transaction(t)

    supermarket.visualise()

    # Example queries
    print("BFS from 'whole milk':", supermarket.bfs("whole milk"))
    print("DFS from 'whole milk':", supermarket.dfs("whole milk"))

    print("\nTop items bought with 'whole milk':")
    print(supermarket.top_associations("whole milk"))

    print("\nTop product bundles overall:")
    print(supermarket.top_item_pairs())

    print("\nCo-purchase frequency between 'whole milk' and 'other vegetables':",
          supermarket.co_purchased("whole milk", "other vegetables"))
