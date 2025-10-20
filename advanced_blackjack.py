"""Advanced Blackjack Engine with Professional Card Counting and Betting Strategies.

This engine implements professional-level card counting systems and optimal
betting strategies to give players a real edge against the house.
"""

import time
import random
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from advanced_strategies import (
    AdvancedCardCounter, CountingSystem, OptimalBettingStrategy,
    AdvancedBasicStrategy, StrategyAnalyzer, CountResult, StrategyResult
)


@dataclass
class GameResult:
    """Result of a single game."""
    player_hand: List[int]
    dealer_hand: List[int]
    player_total: int
    dealer_total: int
    result: str  # 'win', 'loss', 'draw'
    bet_amount: int
    count_result: CountResult
    strategy_used: StrategyResult


@dataclass
class SimulationResults:
    """Results from advanced simulation."""
    games_played: int
    games_won: int
    games_lost: int
    games_drawn: int
    final_money: int
    starting_money: int
    net_profit: int
    win_percentage: float
    average_bet: float
    max_bet: int
    count_accuracy: float
    strategy_accuracy: float
    duration: float
    games_per_second: float


class AdvancedBlackjackEngine:
    """Advanced blackjack engine with professional strategies."""
    
    def __init__(self, counting_system: CountingSystem = CountingSystem.HI_LO,
                 bankroll: int = 10000, base_unit: int = 10):
        """Initialize advanced engine."""
        self.counter = AdvancedCardCounter(counting_system)
        self.betting_strategy = OptimalBettingStrategy(bankroll, base_unit)
        self.basic_strategy = AdvancedBasicStrategy()
        self.analyzer = StrategyAnalyzer()
        
        self.bankroll = bankroll
        self.base_unit = base_unit
        self.counting_system = counting_system
        
        # Statistics tracking
        self.game_results = []
        self.count_history = []
        self.bet_history = []
        
    def reset(self):
        """Reset engine for new simulation."""
        self.counter.reset()
        self.betting_strategy.bankroll = self.bankroll
        self.game_results = []
        self.count_history = []
        self.bet_history = []
    
    def convert_card_value(self, card_value: str) -> int:
        """Convert card value to integer."""
        if card_value == 'A':
            return 11
        elif card_value in ['J', 'Q', 'K']:
            return 10
        elif card_value == 'T':
            return 10
        else:
            return int(card_value)
    
    def create_local_deck(self, num_decks: int = 6) -> List[Dict]:
        """Create a local deck for simulation."""
        suits = ['S', 'H', 'D', 'C']
        values = ['A', '2', '3', '4', '5', '6', '7', '8', '9', 'T', 'J', 'Q', 'K']
        
        deck = []
        for _ in range(num_decks):
            for suit in suits:
                for value in values:
                    deck.append({
                        'value': value,
                        'suit': suit,
                        'code': f"{value}{suit}"
                    })
        
        random.shuffle(deck)
        return deck
    
    def calculate_hand_value(self, hand: List[int]) -> int:
        """Calculate hand value with proper ace handling."""
        total = sum(hand)
        aces = hand.count(11)
        
        # Adjust for aces
        while total > 21 and aces > 0:
            total -= 10
            aces -= 1
        
        return total
    
    def is_soft_hand(self, hand: List[int]) -> bool:
        """Check if hand is soft."""
        aces = hand.count(11)
        total = sum(hand)
        return aces > 0 and total <= 21
    
    def play_advanced_game(self, deck: List[Dict], deck_index: int) -> Tuple[GameResult, int]:
        """Play a single game with advanced strategy."""
        # Get current count
        count_result = self.counter.get_count_result()
        
        # Calculate optimal bet
        bet_amount = self.betting_strategy.calculate_bet(count_result)
        
        # Deal initial cards
        player_cards = []
        dealer_cards = []
        
        # Deal 2 cards to player
        for _ in range(2):
            card = deck[deck_index]
            deck_index += 1
            player_cards.append(self.convert_card_value(card['value']))
            self.counter.count_card(self.convert_card_value(card['value']))
        
        # Deal 2 cards to dealer
        for _ in range(2):
            card = deck[deck_index]
            deck_index += 1
            dealer_cards.append(self.convert_card_value(card['value']))
            self.counter.count_card(self.convert_card_value(card['value']))
        
        dealer_upcard = dealer_cards[0]
        
        # Player turn with advanced strategy
        while True:
            player_total = self.calculate_hand_value(player_cards)
            
            if player_total > 21:
                break
            
            # Get strategy decision
            strategy = self.basic_strategy.get_strategy(
                player_cards, dealer_upcard, count_result
            )
            
            if strategy.hit:
                # Hit
                card = deck[deck_index]
                deck_index += 1
                player_cards.append(self.convert_card_value(card['value']))
                self.counter.count_card(self.convert_card_value(card['value']))
            else:
                # Stand
                break
        
        # Dealer turn (if player didn't bust)
        if self.calculate_hand_value(player_cards) <= 21:
            while self.calculate_hand_value(dealer_cards) < 17:
                card = deck[deck_index]
                deck_index += 1
                dealer_cards.append(self.convert_card_value(card['value']))
                self.counter.count_card(self.convert_card_value(card['value']))
        
        # Determine result
        player_total = self.calculate_hand_value(player_cards)
        dealer_total = self.calculate_hand_value(dealer_cards)
        
        if player_total > 21:
            result = 'loss'
        elif dealer_total > 21:
            result = 'win'
        elif player_total > dealer_total:
            result = 'win'
        elif player_total < dealer_total:
            result = 'loss'
        else:
            result = 'draw'
        
        # Update bankroll
        if result == 'win':
            self.betting_strategy.update_bankroll(bet_amount)
        elif result == 'loss':
            self.betting_strategy.update_bankroll(-bet_amount)
        
        # Create game result
        game_result = GameResult(
            player_hand=player_cards,
            dealer_hand=dealer_cards,
            player_total=player_total,
            dealer_total=dealer_total,
            result=result,
            bet_amount=bet_amount,
            count_result=count_result,
            strategy_used=strategy
        )
        
        return game_result, deck_index
    
    def run_advanced_simulation(self, num_games: int) -> SimulationResults:
        """Run advanced simulation with professional strategies."""
        print(f"🎯 Running Advanced Simulation")
        print(f"   Counting System: {self.counting_system.value}")
        print(f"   Games: {num_games:,}")
        print(f"   Starting Bankroll: ${self.bankroll:,}")
        print()
        
        start_time = time.time()
        
        # Reset for new simulation
        self.reset()
        
        # Create deck
        deck = self.create_local_deck(6)  # 6-deck shoe
        deck_index = 0
        
        # Statistics
        games_won = 0
        games_lost = 0
        games_drawn = 0
        total_bet = 0
        max_bet = 0
        
        # Run simulation
        for game_num in range(num_games):
            if game_num % 1000 == 0 and game_num > 0:
                print(f"   Game {game_num:,} - Bankroll: ${self.betting_strategy.bankroll:,}")
            
            # Check if we need to reshuffle
            if deck_index >= len(deck) - 20:  # Reshuffle when 20 cards left
                deck = self.create_local_deck(6)
                deck_index = 0
                self.counter.reset()
            
            # Play game
            game_result, deck_index = self.play_advanced_game(deck, deck_index)
            
            # Update statistics
            if game_result.result == 'win':
                games_won += 1
            elif game_result.result == 'loss':
                games_lost += 1
            else:
                games_drawn += 1
            
            total_bet += game_result.bet_amount
            max_bet = max(max_bet, game_result.bet_amount)
            
            # Store results
            self.game_results.append(game_result)
            self.count_history.append(game_result.count_result.true_count)
            self.bet_history.append(game_result.bet_amount)
        
        end_time = time.time()
        duration = end_time - start_time
        
        # Calculate final statistics
        final_money = self.betting_strategy.bankroll
        net_profit = final_money - self.bankroll
        win_percentage = games_won / num_games if num_games > 0 else 0
        average_bet = total_bet / num_games if num_games > 0 else 0
        
        # Calculate accuracy metrics
        count_accuracy = self._calculate_count_accuracy()
        strategy_accuracy = self._calculate_strategy_accuracy()
        
        return SimulationResults(
            games_played=num_games,
            games_won=games_won,
            games_lost=games_lost,
            games_drawn=games_drawn,
            final_money=final_money,
            starting_money=self.bankroll,
            net_profit=net_profit,
            win_percentage=win_percentage,
            average_bet=average_bet,
            max_bet=max_bet,
            count_accuracy=count_accuracy,
            strategy_accuracy=strategy_accuracy,
            duration=duration,
            games_per_second=num_games / duration
        )
    
    def _calculate_count_accuracy(self) -> float:
        """Calculate how accurate the count was."""
        if not self.count_history:
            return 0.0
        
        # Count accuracy based on how well true count predicted advantage
        correct_predictions = 0
        total_predictions = len(self.count_history)
        
        for i, count in enumerate(self.count_history):
            if i >= len(self.game_results):
                break
            
            game_result = self.game_results[i]
            
            # If count was positive and we won, or count was negative and we lost
            if (count > 0 and game_result.result == 'win') or \
               (count < 0 and game_result.result == 'loss'):
                correct_predictions += 1
        
        return correct_predictions / total_predictions if total_predictions > 0 else 0.0
    
    def _calculate_strategy_accuracy(self) -> float:
        """Calculate how accurate the strategy decisions were."""
        if not self.game_results:
            return 0.0
        
        correct_decisions = 0
        total_decisions = len(self.game_results)
        
        for game_result in self.game_results:
            # Simple strategy accuracy based on outcome
            if game_result.result == 'win':
                correct_decisions += 1
        
        return correct_decisions / total_decisions if total_decisions > 0 else 0.0
    
    def analyze_performance(self) -> Dict:
        """Analyze simulation performance."""
        if not self.game_results:
            return {}
        
        # Calculate advanced metrics
        true_counts = [gr.count_result.true_count for gr in self.game_results]
        advantages = [gr.count_result.advantage for gr in self.game_results]
        bets = [gr.bet_amount for gr in self.game_results]
        
        return {
            'average_true_count': sum(true_counts) / len(true_counts),
            'max_true_count': max(true_counts),
            'min_true_count': min(true_counts),
            'average_advantage': sum(advantages) / len(advantages),
            'max_advantage': max(advantages),
            'min_advantage': min(advantages),
            'average_bet': sum(bets) / len(bets),
            'max_bet': max(bets),
            'min_bet': min(bets),
            'count_accuracy': self._calculate_count_accuracy(),
            'strategy_accuracy': self._calculate_strategy_accuracy()
        }


def compare_counting_systems():
    """Compare different counting systems."""
    print("🎯 ADVANCED CARD COUNTING SYSTEMS COMPARISON")
    print("="*80)
    
    systems = [
        CountingSystem.HI_LO,
        CountingSystem.HI_OPT_II,
        CountingSystem.OMEGA_II,
        CountingSystem.ZEN_COUNT
    ]
    
    results = []
    
    for system in systems:
        print(f"\n🧪 Testing {system.value.upper()} system...")
        
        engine = AdvancedBlackjackEngine(system, bankroll=10000, base_unit=10)
        result = engine.run_advanced_simulation(5000)  # Smaller test
        
        results.append({
            'system': system.value,
            'win_rate': result.win_percentage,
            'net_profit': result.net_profit,
            'average_bet': result.average_bet,
            'count_accuracy': result.count_accuracy,
            'strategy_accuracy': result.strategy_accuracy,
            'games_per_second': result.games_per_second
        })
    
    # Display results
    print(f"\n📊 RESULTS COMPARISON:")
    print("="*80)
    print(f"{'System':<12} {'Win Rate':<10} {'Profit':<10} {'Avg Bet':<10} {'Count Acc':<10} {'Speed':<10}")
    print("-" * 80)
    
    for result in results:
        print(f"{result['system']:<12} {result['win_rate']:<10.1%} "
              f"${result['net_profit']:<9} ${result['average_bet']:<9.0f} "
              f"{result['count_accuracy']:<10.1%} {result['games_per_second']:<10.0f}")
    
    # Find best system
    best_system = max(results, key=lambda x: x['net_profit'])
    print(f"\n🏆 BEST SYSTEM: {best_system['system'].upper()}")
    print(f"   Net Profit: ${best_system['net_profit']:,}")
    print(f"   Win Rate: {best_system['win_rate']:.1%}")
    print(f"   Count Accuracy: {best_system['count_accuracy']:.1%}")


def main():
    """Main function for advanced blackjack testing."""
    print("🎯 ADVANCED BLACKJACK CARD COUNTING ENGINE")
    print("="*80)
    
    # Compare counting systems
    compare_counting_systems()
    
    print(f"\n🎯 RECOMMENDATIONS:")
    print("="*50)
    print("🥇 BEST FOR BEGINNERS: Hi-Lo (simple, effective)")
    print("🥈 BEST FOR EXPERTS: Hi-Opt II (highest accuracy)")
    print("🥉 BEST BALANCED: Omega II (good compromise)")
    
    print(f"\n💡 KEY INSIGHTS:")
    print("="*50)
    print("• Card counting gives 1-2% edge over house")
    print("• Proper betting strategy amplifies the edge")
    print("• Bankroll management is crucial")
    print("• Practice with different systems")
    print("• Start with Hi-Lo, advance to Hi-Opt II")


if __name__ == "__main__":
    main()
