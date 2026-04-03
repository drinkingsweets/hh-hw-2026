from __future__ import annotations

from dataclasses import dataclass

from app.users import User, LocalUser, ForeignUser


LOCAL_PHONE_PREFIX = "+7"


@dataclass(slots=True)
class ActiveCall:
    caller: User
    receiver: User

    @property
    def is_cross_border(self) -> bool:
        return type(self.caller) is not type(self.receiver)


class Switchboard:
    def __init__(self) -> None:
        self._active_calls: list[ActiveCall] = []
        self._cross_border_calls_count: int = 0

    def _make_user(self, user_id: int, name: str, phone: str) -> User:
        if phone.startswith(LOCAL_PHONE_PREFIX):
            return LocalUser(id=user_id, fullname=name, phone=phone)

        return ForeignUser(id=user_id, fullname=name, phone=phone)

    def _validate_id(self, value: str, field: str) -> int:
        try:
            user_id = int(value)
        except ValueError:
            raise ValueError(f"{field} must be an integer, got '{value}'")
        if user_id <= 0:
            raise ValueError(f"{field} must be a positive integer, got {user_id}")
        return user_id

    def _validate_name(self, value: str, field: str) -> str:
        if not value:
            raise ValueError(f"{field} cannot be empty")
        parts = value.split()
        if len(parts) < 2:
            raise ValueError(f"{field} must contain both first and last name, got '{value}'")
        if not all(part.isalpha() for part in parts):
            raise ValueError(f"{field} must contain only letters, got '{value}'")
        return value

    def _validate_phone(self, value: str, field: str) -> str:
        if not value:
            raise ValueError(f"{field} cannot be empty")
        if not value.startswith("+"):
            raise ValueError(f"{field} must start with '+', got '{value}'")
        digits = value[1:]
        if not digits.isdigit():
            raise ValueError(f"{field} must contain only digits after '+', got '{value}'")
        if value.startswith("+7") and len(digits) != 11:
            raise ValueError(f"{field} local phone must contain 11 digits after '+', got '{value}'")
        return value

    def register_call(self, raw_call: str) -> ActiveCall:
        '''
        Метод должен принимать только 1 строку и возвращать класс ActiveCall.
        На входе строка должна быть вида "caller_id,caller_name,caller_phone,reciever_id,reciever_name,reciever_phone"

        Например: "1001,Иван Петров,+71234567890,1085,Адам Яковлев,+71255556666"
        '''
        if not isinstance(raw_call, str) or not raw_call.strip():
            raise ValueError("raw_call must be a non-empty string")

        parts = raw_call.split(",")
        if len(parts) != 6:
            raise ValueError(f"raw_call must have 6 comma-separated parts, got {len(parts)}")

        caller_id_raw, caller_name, caller_phone = parts[0].strip(), parts[1].strip(), parts[2].strip()
        receiver_id_raw, receiver_name, receiver_phone = parts[3].strip(), parts[4].strip(), parts[5].strip()

        caller_id = self._validate_id(caller_id_raw, "caller_id")
        receiver_id = self._validate_id(receiver_id_raw, "receiver_id")
        self._validate_name(caller_name, "caller_name")
        self._validate_name(receiver_name, "receiver_name")
        self._validate_phone(caller_phone, "caller_phone")
        self._validate_phone(receiver_phone, "receiver_phone")

        caller = self._make_user(caller_id, caller_name, caller_phone)
        receiver = self._make_user(receiver_id, receiver_name, receiver_phone)

        active_call = ActiveCall(caller=caller, receiver=receiver)
        self._active_calls.append(active_call)

        if active_call.is_cross_border:
            self._cross_border_calls_count += 1

        return active_call

    def get_active_calls_count(self) -> int:
        return len(self._active_calls)

    def get_cross_border_calls_count(self) -> int:
        return self._cross_border_calls_count
