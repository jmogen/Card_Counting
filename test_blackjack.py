import unittest
from blackjack import Blackjack
from models import Player, Card, Hand
from card_counter import HiLoCounter

class TestBlackjack(unittest.TestCase):
    def setUp(self):
        self.game = Blackjack(num_decks=6)
        self.player = Player(strategy="basic", bankroll=1000.0)
        
    def test_deck_initialization(self):
        self.assertEqual(len(self.game.deck), 52 * 6)
        
    def test_card_counting(self):
        counter = HiLoCounter()
        # Add low cards (should increase count)
        counter.count_card(Card(code='2H', suit='Hearts', value='2', blackjack_value=2))
        counter.count_card(Card(code='3S', suit='Spades', value='3', blackjack_value=3))
        counter.count_card(Card(code='4C', suit='Clubs', value='4', blackjack_value=4))
        # Count should be +3 now
        self.assertEqual(counter.running_count, 3)
        
    def test_blackjack_payout(self):
        # Create a deck where player gets blackjack and dealer doesn't
        self.game.deck = [
            # Initial deal (alternating player-dealer-player-dealer)
            Card(code='AH', suit='Hearts', value='ACE', blackjack_value=11),    # Player first card
            Card(code='7C', suit='Clubs', value='7', blackjack_value=7),        # Dealer first card
            Card(code='KH', suit='Hearts', value='KING', blackjack_value=10),   # Player second card (Blackjack!)
            Card(code='8C', suit='Clubs', value='8', blackjack_value=8)         # Dealer second card
        ] + self.game.deck[4:]  # Keep rest of deck

        # Reset card counter to ensure fresh state
        self.game.card_counter = HiLoCounter()
        
        winnings, won = self.game.play_hand(self.player, 100)
        self.assertEqual(winnings, 150)  # 1.5x payout for blackjack
        self.assertTrue(won)
        
    def test_bust_scenario(self):
        # Create a deck where player will bust (player gets 10+9=19, hits and gets K=10)
        self.game.deck = [
            # Initial deal (alternating player-dealer-player-dealer)
            Card(code='10H', suit='Hearts', value='10', blackjack_value=10),  # Player first card
            Card(code='7C', suit='Clubs', value='7', blackjack_value=7),      # Dealer first card
            Card(code='9H', suit='Hearts', value='9', blackjack_value=9),     # Player second card
            Card(code='8C', suit='Clubs', value='8', blackjack_value=8),      # Dealer second card
            # Hit card that causes bust
            Card(code='KS', suit='Spades', value='KING', blackjack_value=10)  # Player hits and busts
        ] + self.game.deck[5:]  # Keep rest of deck
        
        winnings, won = self.game.play_hand(self.player, 100)
        self.assertEqual(winnings, -100)
        self.assertFalse(won)
        
    def test_strategy_decisions(self):
        # Test basic strategy - player has 16 vs dealer 7, should hit
        cards = [
            Card(code='10H', suit='Hearts', value='10', blackjack_value=10),
            Card(code='6H', suit='Hearts', value='6', blackjack_value=6)
        ]
        player_hand = Hand(cards=cards)
        dealer_up = Card(code='7C', suit='Clubs', value='7', blackjack_value=7)
        # Against 7 up, basic strategy says to hit on 16
        self.assertTrue(self.game._should_hit(player_hand, dealer_up, "basic"))
        
        # Test another scenario - player has 17 vs dealer 7, should stand
        cards = [
            Card(code='10H', suit='Hearts', value='10', blackjack_value=10),
            Card(code='7H', suit='Hearts', value='7', blackjack_value=7)
        ]
        player_hand = Hand(cards=cards)
        self.assertFalse(self.game._should_hit(player_hand, dealer_up, "basic"))
        self.assertTrue(self.game._should_hit(player_hand, dealer_up, "counting"))
        self.game.card_counter.update(Card('3', 'Hearts', 3))
        self.game.card_counter.update(Card('4', 'Hearts', 4))
        decision = self.game._should_hit(player_hand, dealer_up, "counting")
        self.assertIsInstance(decision, bool)

if __name__ == '__main__':
    unittest.main()