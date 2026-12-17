"""Run FeiFei in the terminal (the form the Conversational Interfaces template asks for)."""
from ual_pet_bot import UALPetBot

if __name__ == "__main__":
    chatbot = UALPetBot()
    chatbot.greeting()
    while chatbot.conversation_is_active:
        chatbot.respond()
