import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from network import impact, load_graph, ranking, summary

FAILED, AFFECTED, NORMAL = "#FF9A5C", "#FFD166", "#8FA6B0"

st.set_page_config(page_title="INFRA-SHIELD AI", page_icon="🛡️", layout="wide")
graph = load_graph()

st.title("INFRA-SHIELD AI")
st.write("See how one infrastructure outage could spread through a city.")

failed = st.selectbox("Simulated outage", list(graph))
hit = impact(graph, failed)


def network_map():
    fig = go.Figure()
    for a, b in graph.edges:
        active = a == failed or a in hit
        fig.add_annotation(
            x=graph.nodes[b]["x"], y=graph.nodes[b]["y"], ax=graph.nodes[a]["x"], ay=graph.nodes[a]["y"],
            xref="x", yref="y", axref="x", ayref="y", text="", showarrow=True, arrowhead=2,
            arrowwidth=2 if active else 1, arrowcolor="#D99A00" if active else NORMAL, standoff=12, startstandoff=12,
        )
    groups = [("Failed", FAILED, [failed]), ("Affected", AFFECTED, list(hit)),
              ("Unaffected", NORMAL, [n for n in graph if n != failed and n not in hit])]
    for label, color, names in groups:
        fig.add_scatter(
            x=[graph.nodes[n]["x"] for n in names], y=[graph.nodes[n]["y"] for n in names],
            mode="markers+text", name=label, text=names, textposition="top center",
            customdata=[graph.nodes[n]["sector"] for n in names],
            hovertemplate="%{text}<br>%{customdata}<extra></extra>",
            marker=dict(size=22, color=color, line=dict(width=1, color="#10303D")),
        )
    fig.update_xaxes(visible=False, range=[-0.5, 4.5])
    fig.update_yaxes(visible=False, range=[4.5, -0.6])
    fig.update_layout(height=500, margin=dict(l=0, r=0, t=30, b=0), legend=dict(orientation="h", y=1.08))
    return fig


left, right = st.columns([2, 1])
left.plotly_chart(network_map())
right.metric("Other assets affected", f"{len(hit)} of {len(graph) - 1}")
right.subheader("Impact summary")
right.write(summary(graph, failed))
if hit:
    right.dataframe(pd.DataFrame(sorted(hit.items(), key=lambda r: r[1]), columns=["Asset", "Steps away"]), hide_index=True)

st.subheader("Most critical assets")
names, counts = zip(*[r for r in ranking(graph) if r[1]])
bar = go.Figure(go.Bar(x=counts, y=names, orientation="h", text=counts,
                       marker_color=[FAILED if n == failed else "#6FA3FF" for n in names]))
bar.update_yaxes(autorange="reversed")
bar.update_xaxes(title="Other assets affected if this one fails", dtick=2)
bar.update_layout(height=360, margin=dict(l=0, r=0, t=10, b=0))
st.plotly_chart(bar)

st.caption("Synthetic data, not a real city. Assumes no backup supply, so losing any one supplier affects "
           "everything that depends on it. Summaries use a fixed template, not an AI model.")
