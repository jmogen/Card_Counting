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
    """Represents a hand of cards with proper soft/hard total handling."""
    cards: List[Card]
    
    def add_card(self, card: Card) -> None:
        """Add a card to the hand."""
        self.cards.append(card)
    
    @property
    def ace_count(self) -> int:
        """Count number of aces in hand."""
        return sum(1 for card in self.cards if card.value == 'ACE')
    
    @property 
    def is_soft(self) -> bool:
        """Check if hand is soft (contains an ace counted as 11)."""
        if self.ace_count == 0:
            return False
            
        # Calculate total treating one ace as 11 and others as 1
        non_ace_total = sum(card.blackjack_value for card in self.cards if card.value != 'ACE')
        ace_contribution = 11 + (self.ace_count - 1)
        
        return non_ace_total + ace_contribution <= 21
    
    @property
    def total_value(self) -> int:
        """Calculate optimal total hand value with ace handling."""
        if not self.ace_count:
            return sum(card.blackjack_value for card in self.cards)
            
        # Calculate base total treating aces as 1
        non_ace_total = sum(card.blackjack_value for card in self.cards if card.value != 'ACE')
        
        # Try using one ace as 11 if possible
        if non_ace_total + 11 + (self.ace_count - 1) <= 21:
            return non_ace_total + 11 + (self.ace_count - 1)
        
        # Otherwise use all aces as 1
        return non_ace_total + self.ace_count
    
    @property
    def is_bust(self) -> bool:
        """Check if hand is bust (over 21)."""
        return self.total_value > 21
    
    @property
    def is_blackjack(self) -> bool:
        """Check if hand is natural blackjack (A + 10 with exactly 2 cards)."""
        if len(self.cards) != 2:
            return False
        return self.ace_count == 1 and any(card.blackjack_value == 10 for card in self.cards)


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
