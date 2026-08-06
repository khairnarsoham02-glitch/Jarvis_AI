class CommandRouter:

    def route(self, command: str):

        command = command.lower().strip()

        exit_phrases = [
            "stop", "exit", "quit", "goodbye",
            "बंद हो", "थांब", "आता बस", "बाय"
        ]

        if command in exit_phrases:
            return "system_exit"

        online_keywords = [
            "search", "latest", "today", "weather", "news",
            "current", "live", "who won", "price",
            "हवामान", "बातम्या", "शोध", "आज काय"
        ]

        for keyword in online_keywords:
            if keyword in command:
                return "online"

        automation_keywords = [
            "open", "close", "launch", "start", "shutdown", "restart",
            "screenshot", "create folder", "create file",
            "उघड", "खोल", "बंद कर", "बंद करा", "चालू कर",
            "band", "bandh", "khol", "khool", "ughad", "chalu", "suru"
        ]

        for keyword in automation_keywords:
            if keyword in command:
                return "automation"

        return "offline"


router = CommandRouter()