from dataclasses import dataclass

@dataclass
class UserData:
    attempts: int = 0
    last_text: str | None = None

class UserStorage:
    def __init__(self):
        self._data: dict[int, UserData] = {}

    def get_user(self, user_id: int) -> UserData:
        if user_id not in self._data:
            self._data[user_id] = UserData()
        return self._data[user_id]

    def increment_attempts(self, user_id: int):
        user = self.get_user(user_id)
        user.attempts += 1

    def set_last_text(self, user_id: int, text: str):
        user = self.get_user(user_id)
        user.last_text = text

    def is_limit_reached(self, user_id: int, limit: int) -> bool:
        return self.get_user(user_id).attempts >= limit
