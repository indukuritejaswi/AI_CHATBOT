from fastapi import FastAPI

from backend.chatbot import get_response

app=FastAPI()

@app.post("/chat")
def chat(message: dict):

    user_message = message.get("message")
    ai_response = get_response(user_message)


    return {"response": ai_response}