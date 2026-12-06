def process_command(user_input):

    command = user_input.lower().strip()

    if "hello" in command:
        return "Hello! I am JARVIS. How can I help you?"

    elif "your name" in command:
        return "I am JARVIS, your personal AI assistant."

    elif "how are you" in command:
        return "All systems are operational."

    elif "what can you do" in command:
        return "I can understand commands and help you perform tasks."

    elif "exit" in command:
        return "Goodbye! Shutting down."

    else:
        return "I don't understand that command yet."