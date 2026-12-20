"""Dependency data (SQLite) and outage analysis (NetworkX)."""
import sqlite3

import networkx as nx

# name, sector, column, row (column/row only position the node on the map)
ASSETS = [
    ("Substation A", "Power", 0, 1.3), ("Substation B", "Power", 0, 3.3),
    ("Traffic Signals", "Transport", 1, 0), ("Tower North", "Telecom", 1, 0.85),
    ("Treatment Plant", "Water", 1, 2.55), ("Tower South", "Telecom", 1, 4),
    ("Control Room", "Emergency", 2, 0.3), ("Pump North", "Water", 2, 1.7),
    ("Pump South", "Water", 2, 3.15), ("Reservoir North", "Water", 3, 1.7),
    ("Reservoir South", "Water", 3, 3.15), ("Hospital", "Health", 4, 1.25),
    ("Fire Station", "Emergency", 4, 2.2), ("Relief Shelter", "Emergency", 4, 3.15),
]
# supplier, dependent
LINKS = [
    ("Substation A", "Pump North"), ("Substation A", "Tower North"),
    ("Substation A", "Traffic Signals"), ("Substation A", "Hospital"),
    ("Substation B", "Treatment Plant"), ("Substation B", "Pump South"),
    ("Substation B", "Tower South"), ("Treatment Plant", "Pump North"),
    ("Treatment Plant", "Pump South"), ("Pump North", "Reservoir North"),
    ("Pump South", "Reservoir South"), ("Reservoir North", "Hospital"),
    ("Reservoir North", "Fire Station"), ("Reservoir South", "Relief Shelter"),
    ("Tower North", "Control Room"), ("Tower South", "Control Room"),
]


def load_graph():
    """Store the synthetic data in SQLite, then read it back as a directed graph."""
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE assets (name TEXT PRIMARY KEY, sector TEXT, x REAL, y REAL)")
    db.execute("CREATE TABLE links (supplier TEXT, dependent TEXT)")
    db.executemany("INSERT INTO assets VALUES (?, ?, ?, ?)", ASSETS)
    db.executemany("INSERT INTO links VALUES (?, ?)", LINKS)
    graph = nx.DiGraph()
    for name, sector, x, y in db.execute("SELECT * FROM assets"):
        graph.add_node(name, sector=sector, x=x, y=y)
    graph.add_edges_from(db.execute("SELECT supplier, dependent FROM links"))
    db.close()
    return graph


def impact(graph, failed):
    """Affected assets mapped to their number of steps from the failed asset."""
    steps = nx.single_source_shortest_path_length(graph, failed)
    return {name: step for name, step in steps.items() if step > 0}


def ranking(graph):
    """(asset, number of other assets affected), most critical first."""
    return sorted(((n, len(impact(graph, n))) for n in graph), key=lambda r: (-r[1], r[0]))


def summary(graph, failed):
    """Plain-language summary built from a fixed template (no AI model involved)."""
    hit = impact(graph, failed)
    if not hit:
        return f"No other asset in this network depends on {failed}, so the outage stays local."
    others = len(graph) - 1
    direct = ", ".join(n for n, s in hit.items() if s == 1)
    later = ", ".join(n for n, s in hit.items() if s > 1)
    text = f"If {failed} fails, {len(hit)} of {others} other assets could be affected. Directly affected: {direct}."
    if later:
        text += f" The disruption could then reach: {later}."
    return text
