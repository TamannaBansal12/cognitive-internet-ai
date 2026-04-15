import streamlit as st
from packetizer.packetizer import packetize
from graph.graph import process_packets

st.set_page_config(page_title="Cognitive Internet AI", layout="wide")

st.title("🧠 Cognitive Internet AI")

query = st.text_input("Enter your query")

if st.button("Run"):
    if query:
        packets = packetize(query)
        results = process_packets(packets)

        st.subheader("📦 Cognitive Packets")
        st.write(packets)

        st.subheader("⚙️ Agent Results")
        st.write(results)
    else:
        st.warning("Please enter a query")