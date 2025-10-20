import unittest
from blackjack import Blackjack
from models import Player, Card
from card_counter import CardCounter

class TestBlackjack(unittest.TestCase):
    def setUp(self):
        self.game = Blackjack(num_decks=6)
        self.player = Player("Test Player", 1000, "basic")
        
    def test_deck_initialization(self):
        self.assertEqual(len(self.game.deck), 52 * 6)
        
    def test_card_counting(self):
        counter = CardCounter(6)
        counter.update(Card('2', 'Hearts', 2))
        counter.update(Card('K', 'Spades', 10))
        self.assertNotEqual(counter.get_running_count(), 0)
        
    def test_blackjack_payout(self):
        # Simulate blackjack by manipulating the deck
        self.game.deck[0] = Card('A', 'Hearts', 11)
        self.game.deck[1] = Card('K', 'Hearts', 10)
        self.game.deck[2] = Card('7', 'Clubs', 7)  # Dealer cards
        self.game.deck[3] = Card('8', 'Clubs', 8)
        
        winnings, won = self.game.play_hand(self.player, 100)
        self.assertEqual(winnings, 150)
        self.assertTrue(won)
        
    def test_bust_scenario(self):
        # Simulate bust by manipulating the deck
        self.game.deck[0] = Card('10', 'Hearts', 10)
        self.game.deck[1] = Card('9', 'Hearts', 9)
        self.game.deck[2] = Card('7', 'Clubs', 7)  # Dealer cards
        self.game.deck[3] = Card('8', 'Clubs', 8)
        self.game.deck[4] = Card('K', 'Spades', 10)  # Player hits and busts
        
        winnings, won = self.game.play_hand(self.player, 100)
        self.assertEqual(winnings, -100)
        self.assertFalse(won)
        
    def test_strategy_decisions(self):
        # Test basic strategy
        player_hand = [Card('10', 'Hearts', 10), Card('6', 'Hearts', 6)]
        dealer_up = Card('7', 'Clubs', 7)
        self.assertTrue(self.game._should_hit(player_hand, dealer_up, "basic"))
        
        # Test counting strategy
        self.game.card_counter.update(Card('2', 'Hearts', 2))
        self.game.card_counter.update(Card('3', 'Hearts', 3))
        self.game.card_counter.update(Card('4', 'Hearts', 4))
        decision = self.game._should_hit(player_hand, dealer_up, "counting")
        self.assertIsInstance(decision, bool)

if __name__ == '__main__':
    unittest.main()