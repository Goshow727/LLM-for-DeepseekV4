class Memory:
    def __init__(self):
        self._history = []

    def add_message(self, role: str, content) -> None:
        self._history.append({"role": role, "content": content})

    def get_history(self) -> list:
        return self._history
