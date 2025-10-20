"""Fixed version of blackjack.py with corrected basic strategy and game logic.

This addresses the critical issues causing the 40% win rate:
1. Incorrect basic strategy implementation
2. Wrong ace handling
3. Poor player decision logic
4. Missing key strategy rules
"""

import requests
import numpy as np
import pandas as pd 
import matplotlib.pyplot as plt
import sqlite3 as sql
from typing import Dict, List, Tuple, Optional
import logging
from dataclasses import dataclass


@dataclass
class Hand:
    """Represents a hand of cards with proper ace handling."""
    cards: List[Dict]
    
    def get_total_value(self) -> int:
        """Calculate total hand value with proper ace handling."""
        total = 0
        aces = 0
        
        for card in self.cards:
            value = self._get_card_value(card)
            if value == 11:
                aces += 1
            total += value
        
        # Adjust for aces (convert 11 to 1 if needed)
        while total > 21 and aces > 0:
            total -= 10
            aces -= 1
        
        return total
    
    def _get_card_value(self, card: Dict) -> int:
        """Get the value of a single card."""
        value = card['value']
        if value == 'ACE':
            return 11
        elif value in ['KING', 'QUEEN', 'JACK']:
            return 10
        elif value == '10':
            return 10
        else:
            return int(value)
    
    def is_bust(self) -> bool:
        """Check if hand is bust."""
        return self.get_total_value() > 21
    
    def is_blackjack(self) -> bool:
        """Check if hand is blackjack."""
        return self.get_total_value() == 21 and len(self.cards) == 2


class CorrectedBasicStrategy:
    """Corrected basic strategy implementation."""
    
    @staticmethod
    def should_hit(player_hand: Hand, dealer_upcard: Dict) -> bool:
        """Determine if player should hit based on CORRECT basic strategy."""
        player_total = player_hand.get_total_value()
        dealer_value = CorrectedBasicStrategy._get_dealer_value(dealer_upcard)
        
        # Handle soft hands (with ace counted as 11)
        if CorrectedBasicStrategy._is_soft_hand(player_hand):
            return CorrectedBasicStrategy._soft_hand_strategy(player_total, dealer_value)
        
        # Handle hard hands
        return CorrectedBasicStrategy._hard_hand_strategy(player_total, dealer_value)
    
    @staticmethod
    def _get_dealer_value(dealer_upcard: Dict) -> int:
        """Get dealer upcard value."""
        value = dealer_upcard['value']
        if value == 'ACE':
            return 11
        elif value in ['KING', 'QUEEN', 'JACK']:
            return 10
        elif value == '10':
            return 10
        else:
            return int(value)
    
    @staticmethod
    def _is_soft_hand(hand: Hand) -> bool:
        """Check if hand is soft (has ace counted as 11)."""
        total = 0
        aces = 0
        
        for card in hand.cards:
            value = hand._get_card_value(card)
            if value == 11:
                aces += 1
            total += value
        
        # If we have aces and total is <= 21, it's soft
        return aces > 0 and total <= 21
    
    @staticmethod
    def _soft_hand_strategy(player_total: int, dealer_value: int) -> bool:
        """CORRECTED soft hand strategy."""
        if player_total <= 17:
            return True
        elif player_total == 18:
            # Hit A7 vs 9,10,A - Stand vs 2,3,4,5,6,7,8
            return dealer_value >= 9
        elif player_total == 19:
            # Hit A8 vs 6 - Stand vs all others
            return dealer_value == 6
        else:
            # A9+ always stand
            return False
    
    @staticmethod
    def _hard_hand_strategy(player_total: int, dealer_value: int) -> bool:
        """CORRECTED hard hand strategy."""
        if player_total <= 11:
            return True
        elif player_total == 12:
            # Hit on 12 vs 2,3,7,8,9,10,A - Stand vs 4,5,6
            return dealer_value not in [4, 5, 6]
        elif 13 <= player_total <= 16:
            # Hit on 13-16 vs 7,8,9,10,A - Stand vs 2,3,4,5,6
            return dealer_value >= 7
        else:
            # 17+ always stand
            return False


def generate_deck(count: int) -> str:
    """Generate a new shuffled deck."""
    try:
        response = requests.post(f"https://deckofcardsapi.com/api/deck/new/shuffle/?deck_count={count}")
        response.raise_for_status()
        data = response.json()
        return data['deck_id']
    except Exception as e:
        logging.error(f"Failed to generate deck: {e}")
        raise


def draw_card(deckid: str, cards: int) -> Dict:
    """Draw cards from the deck with proper error handling."""
    try:
        response = requests.post(f"https://deckofcardsapi.com/api/deck/{deckid}/draw/?count={cards}")
        response.raise_for_status()
        data = response.json()
        
        if not data.get('cards') or not data['cards']:
            raise ValueError("No cards returned from API")
        
        return data
    except Exception as e:
        logging.error(f"API request failed: {e}")
        raise


def return_card(deckid: str, card: str) -> None:
    """Return a card to the deck."""
    try:
        response = requests.post(f"https://deckofcardsapi.com/api/deck/{deckid}/return/?cards={card}")
        response.raise_for_status()
    except Exception as e:
        logging.error(f"Failed to return card: {e}")
        raise


def reshuffle(deckid: str) -> None:
    """Reshuffle the deck."""
    try:
        response = requests.post(f"https://deckofcardsapi.com/api/deck/{deckid}/shuffle")
        response.raise_for_status()
    except Exception as e:
        logging.error(f"Failed to reshuffle deck: {e}")
        raise


def count(card_value: int) -> int:
    """Calculate Hi-Lo count value for a card."""
    if card_value < 7:
        return 1
    elif card_value > 9:
        return -1
    else:
        return 0


def corrected_automated_play():
    """CORRECTED automated play with proper basic strategy."""
    money_to_bet = input("Enter starting money:")
    while not money_to_bet.isdigit():
        print("\nPlease enter a number")
        money_to_bet = input("Enter starting money:")
    
    money_to_bet = int(money_to_bet)
    deck_id = generate_deck(1)
    deck_count = 0
    unit = 10
    rounds = 1
    total_win = 0
    total_lost = 0
    total_draw = 0
    won = 0
    lost = 0
    draw = 0
    
    while True:
        games_to_play = input("Enter number of games to simulate or enter x to exit:")
        
        if games_to_play == 'x':
            break
        while not games_to_play.isdigit():
            games_to_play = input("Enter number of games to simulate or enter x to exit:")
        games_to_play = int(games_to_play)

        if(won+lost+draw != 0):
            print("Games Won %: ", (won)/(won+lost+draw))
            print("Games Lost %: ", (lost)/(won+lost+draw))
            print("Games Drawn %: ", (draw)/(won+lost+draw))

        print("Current Money: ", money_to_bet)
        
        total_win += won
        total_lost += lost
        total_draw += draw
        
        # reset stats before new simulation
        won = 0
        lost = 0
        draw = 0
        game = 1
        win_results = []
        
        while game <= games_to_play:
            print(f"Game {game}")
            
            # set game bet based on count
            bet = max(unit, (deck_count-1)*unit)
            if bet < unit:
                bet = unit

            # check deck size at start of round
            card = draw_card(deck_id, 1)
            if card['remaining'] <= 10:
                deck_count = 0  # Reset count on reshuffle
                reshuffle(deck_id)
                print("Deck reshuffled")
            return_card(deck_id, card['cards'][0]['code'])   
            
            # Deal initial cards
            player_cards = draw_card(deck_id, 2)
            dealer_cards = draw_card(deck_id, 2)
            
            # Update count for all cards
            for card_data in player_cards['cards'] + dealer_cards['cards']:
                card_value = convert_card_value(card_data['value'])
                deck_count += count(card_value)
            
            # Create hand objects
            player_hand = Hand(player_cards['cards'])
            dealer_hand = Hand(dealer_cards['cards'])
            
            # CORRECTED player strategy - use proper basic strategy
            while not player_hand.is_bust():
                if CorrectedBasicStrategy.should_hit(player_hand, dealer_cards['cards'][0]):
                    new_card = draw_card(deck_id, 1)
                    player_hand.cards.append(new_card['cards'][0])
                    deck_count += count(convert_card_value(new_card['cards'][0]['value']))
                else:
                    break
            
            # Dealer plays if player didn't bust
            if not player_hand.is_bust():
                while dealer_hand.get_total_value() < 17:
                    new_card = draw_card(deck_id, 1)
                    dealer_hand.cards.append(new_card['cards'][0])
                    deck_count += count(convert_card_value(new_card['cards'][0]['value']))
            
            # Determine result
            if player_hand.is_bust():
                lost += 1
                money_to_bet -= bet
            elif dealer_hand.is_bust():
                won += 1
                money_to_bet += bet
            elif player_hand.get_total_value() > dealer_hand.get_total_value():
                won += 1
                money_to_bet += bet
            elif player_hand.get_total_value() < dealer_hand.get_total_value():
                lost += 1
                money_to_bet -= bet
            else:
                draw += 1
            
            # Calculate win percentage
            if(won+lost+draw != 0):
                win_results.append((won)/(won+lost+draw)-0.5)
            
            game += 1

        print(f"\nFinal Results:")
        print(f"Games Won: {won}")
        print(f"Games Lost: {lost}")
        print(f"Games Drawn: {draw}")
        print(f"Win Rate: {(won/(won+lost+draw)*100):.1f}%")
        print(f"Final Money: ${money_to_bet}")


def convert_card_value(value: str) -> int:
    """Convert card value string to integer."""
    if value == 'ACE':
        return 11
    elif value in ['KING', 'QUEEN', 'JACK']:
        return 10
    elif value == '10':
        return 10
    else:
        return int(value)


def main():
    """Main function with corrected logic."""
    print("=== CORRECTED BLACKJACK CARD COUNTING SIMULATOR ===")
    print("This version fixes the critical issues causing low win rates:")
    print("1. Corrected basic strategy implementation")
    print("2. Proper ace handling")
    print("3. Fixed player decision logic")
    print("4. Improved game flow")
    print()
    
    corrected_automated_play()


if __name__ == "__main__":
    main()
