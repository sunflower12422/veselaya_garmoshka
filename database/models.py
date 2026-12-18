from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Player:
    id: int
    first_name: str
    username: str | None = None
    games_played: int = 0


@dataclass
class Game:
    id: int
    player1: int
    player2: int
    current_round: int = 1
    total_rounds: int = 8
    history: list = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)