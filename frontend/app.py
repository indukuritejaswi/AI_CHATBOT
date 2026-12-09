import streamlit as st
import requests

st.title("AI Chatbot")


user_input = st.text_area("Type your message here...")

if st.button("Send"):
    if user_input:
        res = requests.post("http://localhost:8000/chat", json={"message": user_input})
        
        with st.chat_message("assistant"):
            st.write(res.json()["response"])


        


