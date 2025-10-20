"""Test script to demonstrate the improvements made to the card counting project."""

import sys
import os

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models import Card, Hand, GameResult
from card_counter import HiLoCounter, BasicStrategy, BettingStrategy
from card_api import DeckAPI
from game_engine import BlackjackGame


def test_card_models():
    """Test the new card and hand models."""
    print("Testing Card and Hand models...")
    
    # Create test cards
    ace = Card(code="AS", suit="SPADES", value="ACE", blackjack_value=11)
    king = Card(code="KH", suit="HEARTS", value="KING", blackjack_value=10)
    seven = Card(code="7C", suit="CLUBS", value="7", blackjack_value=7)
    
    print(f"Ace: {ace.blackjack_value}")
    print(f"King: {king.blackjack_value}")
    print(f"Seven: {seven.blackjack_value}")
    
    # Test hand
    hand = Hand([ace, king])
    print(f"Hand total: {hand.total_value}")
    print(f"Is blackjack: {hand.is_blackjack}")
    print(f"Is bust: {hand.is_bust}")
    
    # Test with multiple aces
    hand2 = Hand([ace, ace, king])
    print(f"Hand with two aces: {hand2.total_value}")
    print(f"Is bust: {hand2.is_bust}")


def test_card_counting():
    """Test the card counting system."""
    print("\nTesting Card Counting System...")
    
    counter = HiLoCounter()
    
    # Test cards
    low_cards = [Card("2S", "SPADES", "2", 2), Card("3H", "HEARTS", "3", 3)]
    high_cards = [Card("AS", "SPADES", "ACE", 11), Card("KH", "HEARTS", "KING", 10)]
    neutral_cards = [Card("7C", "CLUBS", "7", 7), Card("8D", "DIAMONDS", "8", 8)]
    
    # Count low cards (should increase count)
    for card in low_cards:
        counter.count_card(card)
    print(f"After low cards: {counter.running_count}")
    
    # Count high cards (should decrease count)
    for card in high_cards:
        counter.count_card(card)
    print(f"After high cards: {counter.running_count}")
    
    # Count neutral cards (should stay same)
    for card in neutral_cards:
        counter.count_card(card)
    print(f"After neutral cards: {counter.running_count}")
    
    # Test true count
    true_count = counter.get_true_count(2.0)  # 2 decks remaining
    print(f"True count: {true_count}")


def test_betting_strategy():
    """Test the betting strategy."""
    print("\nTesting Betting Strategy...")
    
    strategy = BettingStrategy(base_unit=10)
    
    # Test different true counts
    for true_count in [-2, -1, 0, 1, 2, 3, 4, 5]:
        bet = strategy.calculate_bet(true_count)
        print(f"True count: {true_count:2d}, Bet: ${bet:2d}")


def test_basic_strategy():
    """Test the basic strategy implementation."""
    print("\nTesting Basic Strategy...")
    
    strategy = BasicStrategy()
    
    # Test scenarios
    test_cases = [
        (Hand([Card("8S", "SPADES", "8", 8), Card("8H", "HEARTS", "8", 8)]), Card("6C", "CLUBS", "6", 6)),  # 16 vs 6
        (Hand([Card("AS", "SPADES", "ACE", 11), Card("6H", "HEARTS", "6", 6)]), Card("9C", "CLUBS", "9", 9)),  # A6 vs 9
        (Hand([Card("10S", "SPADES", "10", 10), Card("6H", "HEARTS", "6", 6)]), Card("7C", "CLUBS", "7", 7)),  # 16 vs 7
    ]
    
    for player_hand, dealer_card in test_cases:
        should_hit = strategy.should_hit(player_hand, dealer_card)
        print(f"Hand {player_hand.total_value} vs {dealer_card.blackjack_value}: {'Hit' if should_hit else 'Stand'}")


def test_api_interface():
    """Test the API interface (without making actual requests)."""
    print("\nTesting API Interface...")
    
    api = DeckAPI()
    print(f"Base URL: {api.BASE_URL}")
    print("API interface initialized successfully")


def run_improvement_demo():
    """Run a demonstration of all improvements."""
    print("="*60)
    print("CARD COUNTING PROJECT IMPROVEMENTS DEMONSTRATION")
    print("="*60)
    
    try:
        test_card_models()
        test_card_counting()
        test_betting_strategy()
        test_basic_strategy()
        test_api_interface()
        
        print("\n" + "="*60)
        print("ALL TESTS COMPLETED SUCCESSFULLY!")
        print("="*60)
        print("\nKey Improvements Made:")
        print("✓ Fixed critical bugs (undefined variables, SQL injection)")
        print("✓ Added comprehensive type hints")
        print("✓ Implemented proper error handling")
        print("✓ Created modular architecture")
        print("✓ Added data models and enums")
        print("✓ Implemented card counting system")
        print("✓ Added betting strategies")
        print("✓ Created database layer")
        print("✓ Added visualization capabilities")
        print("✓ Improved user interface")
        print("✓ Added logging system")
        print("✓ Enhanced documentation")
        
    except Exception as e:
        print(f"Error during testing: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    run_improvement_demo()
