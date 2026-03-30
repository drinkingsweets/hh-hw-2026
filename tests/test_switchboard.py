import pytest

from app.switchboard import Switchboard, ActiveCall
from app.users import ForeignUser, LocalUser


def test_register_call_creates_local_and_foreign_users() -> None:
    switchboard = Switchboard()

    active_call = switchboard.register_call(
        "1,Ivan Ivanov,+79990000000,2,John Smith,+15551234567"
    )

    assert isinstance(active_call.caller, LocalUser)
    assert isinstance(active_call.receiver, ForeignUser)
    assert active_call.caller.id == 1
    assert active_call.receiver.id == 2


def test_register_call_counts_active_calls() -> None:
    switchboard = Switchboard()

    switchboard.register_call(
        "1,Ivan Ivanov,+79990000000,2,Petr Petrov,+78880000000"
    )
    switchboard.register_call(
        "3,John Smith,+15551234567,4,Jane Doe,+33123456789"
    )

    assert switchboard.get_active_calls_count() == 2


def test_register_call_counts_calls_between_local_and_foreign_users() -> None:
    switchboard = Switchboard()

    switchboard.register_call(
        "1,Ivan Ivanov,+79990000000,2,John Smith,+15551234567"
    )
    switchboard.register_call(
        "3,Petr Petrov,+78880000000,4,Maria Petrova,+79991112233"
    )
    switchboard.register_call(
        "5,Jane Doe,+33123456789,6,Alex Doe,+442012345678"
    )

    assert switchboard.get_active_calls_count() == 3
    assert switchboard.get_cross_border_calls_count() == 1


def test_register_call_returns_active_call_instance() -> None:
    switchboard = Switchboard()
    result = switchboard.register_call(
        "10,Алексей Смирнов,+79001234567,20,Pierre Dupont,+33612345678"
    )
    assert isinstance(result, ActiveCall)


def test_register_call_two_local_users() -> None:
    switchboard = Switchboard()
    call = switchboard.register_call(
        "1,Анна Кузнецова,+79161112233,2,Борис Иванов,+74951234567"
    )
    assert isinstance(call.caller, LocalUser)
    assert isinstance(call.receiver, LocalUser)
    assert not call.is_cross_border


def test_register_call_two_foreign_users() -> None:
    switchboard = Switchboard()
    call = switchboard.register_call(
        "3,John Smith,+15551234567,4,Jane Doe,+33123456789"
    )
    assert isinstance(call.caller, ForeignUser)
    assert isinstance(call.receiver, ForeignUser)
    assert not call.is_cross_border


def test_register_call_foreign_caller_local_receiver() -> None:
    switchboard = Switchboard()
    call = switchboard.register_call(
        "5,Hans Müller,+4930123456,6,Мария Петрова,+79991112233"
    )
    assert isinstance(call.caller, ForeignUser)
    assert isinstance(call.receiver, LocalUser)
    assert call.is_cross_border


def test_user_fields_are_parsed_correctly() -> None:
    switchboard = Switchboard()
    call = switchboard.register_call(
        "42,Иван Петров,+79876543210,99,Bob Marley,+18765551234"
    )
    assert call.caller.id == 42
    assert call.caller.fullname == "Иван Петров"
    assert call.caller.phone == "+79876543210"
    assert call.receiver.id == 99
    assert call.receiver.fullname == "Bob Marley"
    assert call.receiver.phone == "+18765551234"


def test_empty_switchboard_returns_zero_counts() -> None:
    switchboard = Switchboard()
    assert switchboard.get_active_calls_count() == 0
    assert switchboard.get_cross_border_calls_count() == 0


def test_cross_border_count_stays_zero_when_no_cross_border_calls() -> None:
    switchboard = Switchboard()
    switchboard.register_call("1,Ольга,+79001111111,2,Дмитрий,+79002222222")
    switchboard.register_call("3,Сергей,+79003333333,4,Татьяна,+79004444444")
    assert switchboard.get_active_calls_count() == 2
    assert switchboard.get_cross_border_calls_count() == 0


def test_all_calls_are_cross_border() -> None:
    switchboard = Switchboard()
    switchboard.register_call("1,A,+79000000001,2,B,+12025550100")
    switchboard.register_call("3,C,+79000000002,4,D,+441234567890")
    switchboard.register_call("5,E,+33612345678,6,F,+79000000003")
    assert switchboard.get_active_calls_count() == 3
    assert switchboard.get_cross_border_calls_count() == 3


def test_counts_increment_correctly_after_each_call() -> None:
    switchboard = Switchboard()

    switchboard.register_call("1,A,+79000000001,2,B,+79000000002")  # local-local
    assert switchboard.get_active_calls_count() == 1
    assert switchboard.get_cross_border_calls_count() == 0

    switchboard.register_call("3,C,+79000000003,4,D,+15550001234")  # local-foreign
    assert switchboard.get_active_calls_count() == 2
    assert switchboard.get_cross_border_calls_count() == 1

    switchboard.register_call("5,E,+33100000001,6,F,+15550009876")  # foreign-foreign
    assert switchboard.get_active_calls_count() == 3
    assert switchboard.get_cross_border_calls_count() == 1