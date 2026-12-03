import os
import requests
import streamlit as st

DEFAULT_URL = os.getenv("OBSERVABILITY_API_URL", "http://127.0.0.1:8000").rstrip("/")
st.set_page_config(page_title="LLM Observability", page_icon="📈", layout="wide")
st.title("📈 LLM Observability Platform")
st.caption("Monitor LLM execution volume, latency, token usage, estimated spend, and quality.")
with st.sidebar:
    api_url = st.text_input("API base URL", DEFAULT_URL).rstrip("/")
    st.caption("Start the FastAPI service before refreshing.")
try:
    m = requests.get(f"{api_url}/metrics", timeout=5); m.raise_for_status()
    t = requests.get(f"{api_url}/traces?limit=100", timeout=5); t.raise_for_status()
    metrics, traces = m.json(), t.json()["items"]
except requests.RequestException as exc:
    st.error("Cannot reach the observability API. Start FastAPI and verify the API URL.")
    st.code(str(exc)); st.stop()
a,b,c,d = st.columns(4)
a.metric("Total requests", f'{metrics["total_requests"]:,}')
b.metric("Error rate", f'{metrics["error_rate"]:.1%}')
c.metric("Average latency", f'{metrics["average_latency_ms"]:.1f} ms')
d.metric("Estimated cost", f'${metrics["estimated_cost_usd"]:.5f}')
e,f,g = st.columns(3)
e.metric("Total tokens", f'{metrics["total_tokens"]:,}')
f.metric("Failed requests", f'{metrics["failed_requests"]:,}')
q = metrics["average_quality_score"]
g.metric("Average quality", "N/A" if q is None else f"{q:.1%}")
st.subheader("Recent executions")
if traces:
    st.dataframe([{"ID":x["id"],"Application":x["application"],"Model":x["model"],
        "Status":x["status"],"Latency (ms)":round(x["latency_ms"],2),"Tokens":x["total_tokens"],
        "Estimated cost (USD)":round(x["estimated_cost_usd"],7),"Quality":x["quality_score"],
        "Created at":x["created_at"]} for x in traces], use_container_width=True, hide_index=True)
else:
    st.info("No traces yet. Run `python scripts/seed_demo.py` to insert sample records.")
st.caption("Cost is an estimate based on configured token rates, not a billing statement.")
