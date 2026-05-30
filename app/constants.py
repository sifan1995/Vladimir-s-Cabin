"""
Shared enums and constants.
"""

from enum import StrEnum


class BillStatus(StrEnum):
    ACTIVE = "active"
    CLOSED = "closed"


class RecordType(StrEnum):
    EXPENSE = "expense"
    GAME = "game"


class ExpenseCategory(StrEnum):
    FOOD = "food"
    ACCOMMODATION = "accommodation"
    TRANSPORT = "transport"
    TICKET = "ticket"


class GameType(StrEnum):
    MAHJONG = "mahjong"
    TEXAS_HOLDEM = "texas_holdem"
    GAN_DENG_YAN = "gan_deng_yan"


class ParticipantStatus(StrEnum):
    INCOME = "income"
    EXPENSE = "expense"
