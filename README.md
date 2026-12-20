# INFRA-SHIELD AI

Shows how one infrastructure outage could spread to water, telecom, health and emergency services.
HACKDAY 2.0, problem statement DIS04, by Aishwarya V V and Kamalesh D.

## Run it

```
pip install -r requirements.txt
streamlit run app.py
```

## How it works

1. SQLite stores a synthetic network of 14 assets and 16 dependencies (`network.py`).
2. NetworkX finds every asset downstream of the failed one and ranks the most critical.
3. Streamlit and Plotly show the map, ranking and summary (`app.py`).

## Limits

- The data is synthetic and does not describe a real city.
- It assumes no backup supply.
- Summaries use a fixed template. An AI language model is planned, not connected.

The code was written with help from Claude, an AI assistant.
