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
        self._active_calls_count: int = 0
        self._cross_border_calls_count: int = 0

    def _make_user(self, user_id: int, name: str, phone: str) -> User:
        if phone.startswith(LOCAL_PHONE_PREFIX):
            return LocalUser(id=user_id, fullname=name, phone=phone)

        return ForeignUser(id=user_id, fullname=name, phone=phone)

    def register_call(self, raw_call: str) -> ActiveCall:
        '''
        Метод должен принимать только 1 строку и возвращать класс ActiveCall.
        На входе строка должна быть вида "caller_id,caller_name,caller_phone,reciever_id,reciever_name,reciever_phone"

        Например: "1001,Иван Петров,+71234567890,1085,Адам Яковлев,+71255556666"
        '''
        parts = raw_call.split(",")

        caller_id, caller_name, caller_phone = int(parts[0]), parts[1], parts[2]
        receiver_id, receiver_name, receiver_phone = int(parts[3]), parts[4], parts[5]

        caller = self._make_user(caller_id, caller_name, caller_phone)
        receiver = self._make_user(receiver_id, receiver_name, receiver_phone)

        active_call = ActiveCall(caller=caller, receiver=receiver)
        self._active_calls.append(active_call)
        self._active_calls_count += 1

        if active_call.is_cross_border:
            self._cross_border_calls_count += 1

        return active_call

    def get_active_calls_count(self) -> int:
        return self._active_calls_count

    def get_cross_border_calls_count(self) -> int:
        return self._cross_border_calls_count
