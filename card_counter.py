"""Card counting logic and strategies."""

from typing import List
from models import Card, Hand


class HiLoCounter:
    """Hi-Lo card counting system implementation."""
    
    def __init__(self):
        """Initialize the counter."""
        self.running_count = 0
        self.true_count = 0
        self.cards_seen = 0
    
    def count_card(self, card: Card) -> None:
        """Update count based on card value."""
        count_value = self._get_count_value(card.blackjack_value)
        self.running_count += count_value
        self.cards_seen += 1
    
    def _get_count_value(self, card_value: int) -> int:
        """Get the count value for a card (Hi-Lo system)."""
        if card_value < 7:
            return 1
        elif card_value > 9:
            return -1
        else:
            return 0
    
    def get_true_count(self, decks_remaining: float) -> float:
        """Calculate true count based on decks remaining."""
        if decks_remaining <= 0:
            return 0
        return self.running_count / decks_remaining
    
    def reset(self) -> None:
        """Reset the counter."""
        self.running_count = 0
        self.true_count = 0
        self.cards_seen = 0


class BasicStrategy:
    """Basic blackjack strategy implementation."""
    
    @staticmethod
    def should_hit(player_hand: Hand, dealer_upcard: Card) -> bool:
        """Determine if player should hit based on basic strategy."""
        player_total = player_hand.total_value
        dealer_value = dealer_upcard.blackjack_value
        
        # Handle soft hands (with ace counted as 11)
        if player_hand.cards and any(card.value == 'ACE' for card in player_hand.cards):
            return BasicStrategy._soft_hand_strategy(player_total, dealer_value)
        
        # Handle hard hands
        return BasicStrategy._hard_hand_strategy(player_total, dealer_value)
    
    @staticmethod
    def _soft_hand_strategy(player_total: int, dealer_value: int) -> bool:
        """Strategy for soft hands - CORRECTED basic strategy."""
        if player_total <= 17:
            return True
        elif player_total == 18:
            # Hit A7 vs 9,10,A - Stand vs 2,3,4,5,6,7,8
            return dealer_value >= 9
        elif player_total == 19:
            # Hit A8 vs 6 - Stand vs all others
            return dealer_value == 6
        elif player_total == 20:
            # Always stand on A9 (soft 20)
            return False
        else:
            # A10+ always stand
            return False
    
    @staticmethod
    def _hard_hand_strategy(player_total: int, dealer_value: int) -> bool:
        """Strategy for hard hands - CORRECTED basic strategy."""
        if player_total <= 11:
            return True
        elif player_total == 12:
            # Hit on 12 vs 2,3,7,8,9,10,A - Stand vs 4,5,6
            return dealer_value not in [4, 5, 6]
        elif player_total == 13:
            # Hit on 13 vs 7,8,9,10,A - Stand vs 2,3,4,5,6
            return dealer_value >= 7
        elif player_total == 14:
            # Hit on 14 vs 7,8,9,10,A - Stand vs 2,3,4,5,6
            return dealer_value >= 7
        elif player_total == 15:
            # Hit on 15 vs 7,8,9,10,A - Stand vs 2,3,4,5,6
            return dealer_value >= 7
        elif player_total == 16:
            # Hit on 16 vs 7,8,9,10,A - Stand vs 2,3,4,5,6
            return dealer_value >= 7
        else:
            # 17+ always stand
            return False


class BettingStrategy:
    """Betting strategy based on card count."""
    
    def __init__(self, base_unit: int = 10):
        """Initialize betting strategy."""
        self.base_unit = base_unit
    
    def calculate_bet(self, true_count: float, min_bet: int = 10) -> int:
        """Calculate bet size based on true count."""
        if true_count <= 1:
            return min_bet
        
        # Kelly criterion inspired betting
        bet_multiplier = max(1, int(true_count))
        bet = self.base_unit * bet_multiplier
        
        return max(bet, min_bet)
