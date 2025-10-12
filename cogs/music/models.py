from dataclasses import dataclass
from enum import StrEnum

import discord


class LoopMode(StrEnum):
    OFF = "off"
    ONE = "one"
    ALL = "all"


@dataclass
class Song:
    title: str
    url: str
    requester: discord.Member
    duration: int | None = None

    def __post_init__(self):
        if self.title is None:
            self.title = "Unknown"
