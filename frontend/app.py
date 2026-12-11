import streamlit as st
import requests

st.title("AI Chatbot")


user_input = st.text_area("Type your message here...")

if st.button("Send"):
    if user_input:
        res = requests.post(
    "https://ai-chatbot-8zk9.onrender.com/chat",
    json={"message": user_input}
)
        
        if res.status_code == 200:
            ai_response = res.json()["response"]

            with st.chat_message("assistant"):
                st.markdown(ai_response)
        else:
            st.error("Something went wrong. Please try again.")


        


