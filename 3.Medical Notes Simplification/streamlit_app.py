import streamlit as st
from agent import run_agent

st.title("🧠 Medical Note Simplification App")

medical_note = st.text_area("Enter your medical note", height=200)

if st.button("Simplify"): 
    st.write("Button clicked!")
    if medical_note.strip() == "":
        st.warning("Please enter a medical note to simplify.")
    else:
        with st.spinner("Simplifying the medical note..."):
            simplified_note = run_agent(medical_note)
            st.subheader("Simplified Note:")
            st.write(simplified_note)

