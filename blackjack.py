import random
from typing import List, Tuple, Optional
from card_counter import CardCounter
from models import Card, Hand, Player
from card_api import draw_card
import logging

logging.basicConfig(filename='blackjack.log', level=logging.INFO)

class Blackjack:
    def __init__(self, num_decks: int = 6):
        self.num_decks = num_decks
        self.card_counter = CardCounter(num_decks)
        self.deck = self._initialize_deck()
        self.minimum_cards = int(num_decks * 52 * 0.25)  # Reshuffle at 25% remaining

    def _initialize_deck(self) -> List[Card]:
        deck = []
        for _ in range(self.num_decks):
            for suit in ['Hearts', 'Diamonds', 'Clubs', 'Spades']:
                for value in range(2, 11):
                    deck.append(Card(str(value), suit, value))
                for face in ['J', 'Q', 'K']:
                    deck.append(Card(face, suit, 10))
                deck.append(Card('A', suit, 11))
        random.shuffle(deck)
        return deck

    def deal_card(self) -> Card:
        if len(self.deck) < self.minimum_cards:
            self.deck = self._initialize_deck()
            self.card_counter.reset()
        
        card = draw_card(self.deck)
        self.card_counter.update(card)
        return card

    def play_hand(self, player: Player, bet: float) -> Tuple[float, bool]:
        player_hand = Hand([self.deal_card(), self.deal_card()])
        dealer_hand = Hand([self.deal_card(), self.deal_card()])
        
        # Handle blackjacks
        if self._is_blackjack(player_hand):
            if not self._is_blackjack(dealer_hand):
                return bet * 1.5, True
            return 0, False

        # Player's turn
        while self._should_hit(player_hand, dealer_hand.cards[0], player.strategy):
            player_hand.add_card(self.deal_card())
            if player_hand.get_value() > 21:
                return -bet, False

        # Dealer's turn
        while dealer_hand.get_value() < 17:
            dealer_hand.add_card(self.deal_card())
            if dealer_hand.get_value() > 21:
                return bet, True

        # Compare hands
        player_value = player_hand.get_value()
        dealer_value = dealer_hand.get_value()
        
        if player_value > dealer_value:
            return bet, True
        elif player_value < dealer_value:
            return -bet, False
        return 0, False

    @staticmethod
    def _is_blackjack(hand: Hand) -> bool:
        return len(hand.cards) == 2 and hand.get_value() == 21

    def _should_hit(self, player_hand: Hand, dealer_up_card: Card, strategy: str) -> bool:
        if strategy == "basic":
            return self._basic_strategy(player_hand, dealer_up_card)
        elif strategy == "counting":
            return self._counting_strategy(player_hand, dealer_up_card)
        return self._basic_strategy(player_hand, dealer_up_card)

    def _basic_strategy(self, player_hand: Hand, dealer_up_card: Card) -> bool:
        player_value = player_hand.get_value()
        dealer_value = dealer_up_card.value
        
        if player_value <= 11:
            return True
        if player_value == 12 and dealer_value in [4, 5, 6]:
            return False
        if 12 <= player_value <= 16 and dealer_value >= 7:
            return True
        return player_value <= 16

    def _counting_strategy(self, player_hand: Hand, dealer_up_card: Card) -> bool:
        true_count = self.card_counter.get_true_count()
        basic_decision = self._basic_strategy(player_hand, dealer_up_card)
        
        if true_count >= 2 and player_hand.get_value() == 16:
            return False
        if true_count <= -2 and player_hand.get_value() == 12:
            return True
            
        return basic_decision