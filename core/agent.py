class JarvisAgent:

    def __init__(self):

        self.name = "JARVIS"
        self.is_running = True

        self.intents = {

            "get_current_time": [
                "time",
                "clock",
                "current time",
                "what time is it"
            ],

            "get_system_info": [
                "computer information",
                "system information",
                "computer details",
                "system details"
            ],

            "greeting": [
                "hello",
                "hi",
                "hey",
                "good morning"
            ]
        }

    def understand(self, user_input):

        command = user_input.lower().strip()

        for intent, keywords in self.intents.items():

            for keyword in keywords:

                if keyword in command:
                    return intent

        return "unknown"