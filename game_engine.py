"""Blackjack game engine and simulation logic."""

import logging
from typing import List, Tuple
from models import GameState, Hand, Card, GameResult, SimulationResults
from card_api import DeckAPI
from card_counter import HiLoCounter, BasicStrategy, BettingStrategy


class BlackjackGame:
    """Main blackjack game engine."""
    
    def __init__(self, deck_api: DeckAPI):
        """Initialize the game engine."""
        self.deck_api = deck_api
        self.counter = HiLoCounter()
        self.betting_strategy = BettingStrategy()
        self.basic_strategy = BasicStrategy()
    
    def play_hand(self, game_state: GameState) -> Tuple[GameResult, GameState]:
        """Play a single hand of blackjack."""
        try:
            # Deal initial cards
            player_cards = self.deck_api.draw_cards(game_state.deck_id, 2)
            dealer_cards = self.deck_api.draw_cards(game_state.deck_id, 2)
            
            # Update counts
            for card in player_cards + dealer_cards:
                self.counter.count_card(card)
            
            player_hand = Hand(player_cards)
            dealer_hand = Hand(dealer_cards)
            
            # Player turn
            while not player_hand.is_bust:
                if self.basic_strategy.should_hit(player_hand, dealer_cards[0]):
                    new_card = self.deck_api.draw_cards(game_state.deck_id, 1)[0]
                    player_hand.cards.append(new_card)
                    self.counter.count_card(new_card)
                else:
                    break
            
            # Dealer turn (if player didn't bust)
            if not player_hand.is_bust:
                while dealer_hand.total_value < 17:
                    new_card = self.deck_api.draw_cards(game_state.deck_id, 1)[0]
                    dealer_hand.cards.append(new_card)
                    self.counter.count_card(new_card)
            
            # Determine result
            result = self._determine_result(player_hand, dealer_hand)
            
            # Update game state
            new_money = self._update_money(game_state.money, result, game_state.current_bet)
            
            return result, GameState(
                deck_id=game_state.deck_id,
                deck_count=game_state.deck_count,
                player_hand=player_hand,
                dealer_hand=dealer_hand,
                money=new_money,
                current_bet=game_state.current_bet,
                game_number=game_state.game_number + 1
            )
            
        except Exception as e:
            logging.error(f"Error playing hand: {e}")
            raise
    
    def _determine_result(self, player_hand: Hand, dealer_hand: Hand) -> GameResult:
        """Determine the result of a hand."""
        if player_hand.is_bust:
            return GameResult.LOSS
        elif dealer_hand.is_bust:
            return GameResult.WIN
        elif player_hand.total_value > dealer_hand.total_value:
            return GameResult.WIN
        elif player_hand.total_value < dealer_hand.total_value:
            return GameResult.LOSS
        else:
            return GameResult.DRAW
    
    def _update_money(self, current_money: int, result: GameResult, bet: int) -> int:
        """Update money based on game result."""
        if result == GameResult.WIN:
            return current_money + bet
        elif result == GameResult.LOSS:
            return current_money - bet
        else:  # DRAW
            return current_money
    
    def run_simulation(self, starting_money: int, num_games: int) -> SimulationResults:
        """Run a complete simulation."""
        deck_id = self.deck_api.generate_deck(1)
        self.counter.reset()
        
        money = starting_money
        games_won = 0
        games_lost = 0
        games_drawn = 0
        win_results = []
        
        for game_num in range(1, num_games + 1):
            # Check if deck needs reshuffling
            deck_info = self.deck_api.get_deck_info(deck_id)
            if deck_info['remaining'] <= 10:
                self.deck_api.reshuffle_deck(deck_id)
                self.counter.reset()
            
            # Calculate bet based on count
            true_count = self.counter.get_true_count(deck_info['remaining'] / 52)
            bet = self.betting_strategy.calculate_bet(true_count)
            
            # Create game state
            game_state = GameState(
                deck_id=deck_id,
                deck_count=self.counter.running_count,
                player_hand=Hand([]),
                dealer_hand=Hand([]),
                money=money,
                current_bet=bet,
                game_number=game_num
            )
            
            # Play the hand
            result, updated_state = self.play_hand(game_state)
            money = updated_state.money
            
            # Update statistics
            if result == GameResult.WIN:
                games_won += 1
            elif result == GameResult.LOSS:
                games_lost += 1
            else:
                games_drawn += 1
            
            # Calculate win percentage
            total_games = games_won + games_lost + games_drawn
            if total_games > 0:
                win_percentage = (games_won / total_games) - 0.5  # Deviation from 50%
                win_results.append(win_percentage)
        
        return SimulationResults(
            games_played=num_games,
            games_won=games_won,
            games_lost=games_lost,
            games_drawn=games_drawn,
            final_money=money,
            win_percentage=games_won / num_games if num_games > 0 else 0,
            win_results=win_results
        )
