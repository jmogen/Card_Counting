"""Data models for the card counting application."""

from dataclasses import dataclass
from typing import List, Optional
from enum import Enum


@dataclass
class Player:
    """Represents a player in the game."""
    strategy: str = "basic"  # can be "basic" or "counting"
    bankroll: float = 1000.0


class GameResult(Enum):
    """Enum for game outcomes."""
    WIN = "win"
    LOSS = "loss"
    DRAW = "draw"


@dataclass
class Card:
    """Represents a playing card."""
    code: str
    suit: str
    value: str
    blackjack_value: int

    def _calculate_blackjack_value(self) -> int:
        """Calculate the blackjack value of the card."""
        if self.value == 'ACE':
            return 11
        elif self.value in ['KING', 'QUEEN', 'JACK', 'J', 'Q', 'K']:  # Handle both formats
            return 10
        elif self.value == '10':
            return 10
        else:
            try:
                return int(self.value)
            except ValueError:
                return self.blackjack_value  # Fall back to provided value


@dataclass
class Hand:
    """Represents a hand of cards."""
    cards: List[Card]
    
    def add_card(self, card: Card) -> None:
        """Add a card to the hand."""
        self.cards.append(card)
    
    @property
    def total_value(self) -> int:
        """Calculate total hand value with ace handling."""
        total = sum(card.blackjack_value for card in self.cards)
        aces = sum(1 for card in self.cards if card.value == 'ACE')
        
        # Adjust for aces (convert 11 to 1 if needed)
        while total > 21 and aces > 0:
            total -= 10
            aces -= 1
        
        return total
    
    @property
    def is_bust(self) -> bool:
        """Check if hand is bust (over 21)."""
        return self.total_value > 21
    
    @property
    def is_blackjack(self) -> bool:
        """Check if hand is blackjack (21 with exactly 2 cards)."""
        return self.total_value == 21 and len(self.cards) == 2


@dataclass
class GameState:
    """Represents the current state of a game."""
    deck_id: str
    deck_count: int
    player_hand: Hand
    dealer_hand: Hand
    money: int
    current_bet: int
    game_number: int


@dataclass
class SimulationResults:
    """Results from a simulation run."""
    games_played: int
    games_won: int
    games_lost: int
    games_drawn: int
    final_money: int
    win_percentage: float
    win_results: List[float]
