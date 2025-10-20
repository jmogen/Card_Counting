import random
from typing import List, Tuple, Optional, Dict, Any
from card_counter import HiLoCounter
from models import Card, Hand, Player
from card_api import draw_card
import logging
import matplotlib.pyplot as plt
import numpy as np

logging.basicConfig(filename='blackjack.log', level=logging.INFO)

class Blackjack:
    def __init__(self, num_decks: int = 6):
        self.num_decks = num_decks
        self.card_counter = HiLoCounter()
        self.deck = self._initialize_deck()
        self.minimum_cards = int(num_decks * 52 * 0.25)  # Reshuffle at 25% remaining

    def _initialize_deck(self) -> List[Card]:
        deck = []
        for _ in range(self.num_decks):
            for suit in ['Hearts', 'Diamonds', 'Clubs', 'Spades']:
                # Number cards
                for value in range(2, 11):
                    deck.append(Card(
                        code=str(value),
                        suit=suit,
                        value=str(value),
                        blackjack_value=value
                    ))
                # Face cards
                face_cards = {'J': 'JACK', 'Q': 'QUEEN', 'K': 'KING'}
                for code, name in face_cards.items():
                    deck.append(Card(
                        code=code,
                        suit=suit,
                        value=name,
                        blackjack_value=10
                    ))
                # Ace
                deck.append(Card(
                    code='A',
                    suit=suit,
                    value='ACE',
                    blackjack_value=11
                ))
        random.shuffle(deck)
        return deck

    def get_decks_remaining(self) -> float:
        """Calculate the number of decks remaining."""
        return len(self.deck) / 52

    def deal_card(self) -> Card:
        if len(self.deck) < self.minimum_cards:
            self.deck = self._initialize_deck()
            self.card_counter.reset()
        
        card = draw_card(self.deck)
        self.card_counter.count_card(card)  # Fixed method name
        return card

    def play_hand(self, player: Player, bet: float) -> Tuple[float, bool]:
        # Deal initial hands
        player_hand = Hand([])
        dealer_hand = Hand([])
        
        # Initial deal
        player_hand.add_card(self.deal_card())
        dealer_hand.add_card(self.deal_card())
        player_hand.add_card(self.deal_card())
        dealer_hand.add_card(self.deal_card())
        
        # Handle blackjacks
        if self._is_blackjack(player_hand):
            if not self._is_blackjack(dealer_hand):
                return bet * 1.5, True
            return 0, False

        # Player's turn
        while self._should_hit(player_hand, dealer_hand.cards[0], player.strategy):
            player_hand.add_card(self.deal_card())
            if player_hand.total_value > 21:
                return -bet, False

        # Dealer's turn
        while dealer_hand.total_value < 17:
            dealer_hand.add_card(self.deal_card())
            if dealer_hand.total_value > 21:
                return bet, True

        # Compare hands
        player_value = player_hand.total_value
        dealer_value = dealer_hand.total_value
        
        if player_value > dealer_value:
            return bet, True
        elif player_value < dealer_value:
            return -bet, False
        return 0, False

    @staticmethod
    def _is_blackjack(hand: Hand) -> bool:
        return len(hand.cards) == 2 and hand.total_value == 21

    def _should_hit(self, player_hand: Hand, dealer_up_card: Card, strategy: str) -> bool:
        if strategy == "basic":
            return self._basic_strategy(player_hand, dealer_up_card)
        elif strategy == "counting":
            return self._counting_strategy(player_hand, dealer_up_card)
        return self._basic_strategy(player_hand, dealer_up_card)

    def _basic_strategy(self, player_hand: Hand, dealer_up_card: Card) -> bool:
        player_value = player_hand.total_value
        dealer_value = dealer_up_card.blackjack_value
        
        if player_value <= 11:
            return True
        if player_value == 12 and dealer_value in [4, 5, 6]:
            return False
        if 12 <= player_value <= 16 and dealer_value >= 7:
            return True
        return player_value <= 16

    def _counting_strategy(self, player_hand: Hand, dealer_up_card: Card) -> bool:
        decks_remaining = self.get_decks_remaining()
        true_count = self.card_counter.get_true_count(decks_remaining)
        basic_decision = self._basic_strategy(player_hand, dealer_up_card)
        
        if true_count >= 2 and player_hand.total_value == 16:
            return False
        if true_count <= -2 and player_hand.total_value == 12:
            return True
            
        return basic_decision


def run_simulation(num_hands: int = 1000, 
                  initial_bankroll: float = 10000.0, 
                  base_bet: float = 10.0,
                  strategy: str = "counting") -> Dict[str, Any]:
    """Run a complete blackjack simulation and return statistics."""
    game = Blackjack()
    player = Player(strategy=strategy, bankroll=initial_bankroll)
    
    wins = 0
    total_profit = 0.0
    max_bankroll = initial_bankroll
    min_bankroll = initial_bankroll
    running_win_pct = []  # Track win percentage over time
    win_results = []  # Track individual hand results
    
    logging.info(f"Starting simulation with {strategy} strategy")
    logging.info(f"Initial bankroll: ${initial_bankroll}")
    
    for hand in range(num_hands):
        # Calculate bet size based on count
        decks_remaining = game.get_decks_remaining()
        true_count = game.card_counter.get_true_count(decks_remaining)
        bet = base_bet * (true_count + 1) if true_count > 0 else base_bet
        bet = min(bet, player.bankroll)  # Can't bet more than you have
        
        # Play the hand
        win_amount, won = game.play_hand(player, bet)
        player.bankroll += win_amount
        
        # Update statistics
        if won:
            wins += 1
        win_results.append(won)  # Store the result of this hand
        running_win_pct.append((wins / (hand + 1)) * 100)  # Calculate running win percentage
        
        total_profit += win_amount
        max_bankroll = max(max_bankroll, player.bankroll)
        min_bankroll = min(min_bankroll, player.bankroll)
        
        # Log progress every 100 hands
        if (hand + 1) % 100 == 0:
            win_rate = (wins / (hand + 1)) * 100
            logging.info(f"Hand {hand + 1}: Win Rate {win_rate:.1f}%, Bankroll ${player.bankroll:.2f}")
            print(f"Hand {hand + 1}: Win Rate {win_rate:.1f}%, Bankroll ${player.bankroll:.2f}")
    
    # Calculate final statistics
    win_rate = (wins / num_hands) * 100
    roi = (total_profit / initial_bankroll) * 100
    
    final_stats = {
        "Hands Played": num_hands,
        "Win Rate": win_rate,
        "Total Profit": total_profit,
        "Final Bankroll": player.bankroll,
        "Max Bankroll": max_bankroll,
        "Min Bankroll": min_bankroll,
        "Return on Investment": roi,
        "Win Percentages": running_win_pct,  # List of running win percentages
        "Individual Results": win_results  # List of True/False for each hand
    }
    
    print(f"\n{strategy.title()} Strategy Summary:")
    print(f"  Final Win Rate: {win_rate:.2f}%")
    print(f"  ROI: {roi:.2f}%")
    print(f"  Final Bankroll: ${player.bankroll:,.2f}")
    
    print(f"\nFinal Statistics for {strategy.title()} Strategy:")
    for stat, value in final_stats.items():
        if isinstance(value, float):
            print(f"{stat}: {value:.2f}")
        elif isinstance(value, list):
            continue
        else:
            print(f"{stat}: {value}")
        if not isinstance(value, list):
            logging.info(f"{stat}: {value}")
    
    return final_stats


def plot_strategy_comparison(basic_results: Dict[str, Any], counting_results: Dict[str, Any], 
                          num_hands: int = 1000, base_bet: float = 10.0) -> None:
    """Plot a comparison of basic strategy vs card counting."""
    # Create plots directory if it doesn't exist
    import os
    plots_dir = "simulation_plots"
    os.makedirs(plots_dir, exist_ok=True)
    plt.figure(figsize=(15, 10))
    
    # Debug print the data
    print("\nPlotting data summary:")
    print(f"Basic Strategy data points: {len(basic_results['Win Percentages'])}")
    print(f"Card Counting data points: {len(counting_results['Win Percentages'])}")
    print(f"Basic Strategy win rate range: {min(basic_results['Win Percentages']):.1f}% - {max(basic_results['Win Percentages']):.1f}%")
    print(f"Card Counting win rate range: {min(counting_results['Win Percentages']):.1f}% - {max(counting_results['Win Percentages']):.1f}%")
    
    # Create x-axis values as numpy array for proper plotting
    num_hands = len(basic_results["Win Percentages"])
    games = np.arange(num_hands)
    
    # Plot win percentages over time with distinct colors
    plt.plot(games, basic_results["Win Percentages"], 
             label="Basic Strategy", color='blue', alpha=0.7, linewidth=2)
    plt.plot(games, counting_results["Win Percentages"], 
             label="Card Counting", color='green', alpha=0.7, linewidth=2)
    
    # Add reference line for break-even
    plt.axhline(y=50, color='red', linestyle='--', alpha=0.3, label='Break Even (50%)')
    
    # Set reasonable axis limits with padding
    win_rates = basic_results["Win Percentages"] + counting_results["Win Percentages"]
    min_rate = min(win_rates)
    max_rate = max(win_rates)
    margin = (max_rate - min_rate) * 0.1  # 10% margin
    plt.ylim(min_rate - margin, max_rate + margin)
    plt.xlim(-num_hands * 0.02, num_hands * 1.02)  # Add 2% padding on each side
    
    # Set reasonable number of x-axis ticks
    plt.gca().xaxis.set_major_locator(plt.MaxNLocator(10))  # Show ~10 tick marks
    plt.gca().xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{int(x):,}'))
    
    # Formatting
    plt.title("Blackjack Strategy Comparison: Basic vs Card Counting", fontsize=14, pad=20)
    plt.xlabel("Number of Hands Played", fontsize=12)
    plt.ylabel("Win Percentage (%)", fontsize=12)
    plt.grid(True, alpha=0.3)
    plt.legend(fontsize=10, loc='upper right')
    
    # Add metrics to the plot
    stats_text = (
        f'Final Statistics:\n'
        f'Basic Strategy:\n'
        f'  Win Rate: {basic_results["Win Rate"]:.1f}%\n'
        f'  ROI: {basic_results["Return on Investment"]:.1f}%\n'
        f'Card Counting:\n'
        f'  Win Rate: {counting_results["Win Rate"]:.1f}%\n'
        f'  ROI: {counting_results["Return on Investment"]:.1f}%'
    )
    
    plt.text(0.02, 0.98, 
             stats_text,
             transform=plt.gca().transAxes,
             bbox=dict(facecolor='white', alpha=0.9, edgecolor='gray'),
             verticalalignment='top',
             fontsize=10)
    
    # Add number formatting to axis
    plt.gca().yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: f'{y:.1f}%'))
    plt.gca().xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'{int(x):,}'))
    
    plt.tight_layout()
    
    # Prepare filename base with simulation parameters
    param_str = f"{num_hands}hands_{base_bet}bet"
    
    # Save with timestamp
    from datetime import datetime
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    timestamped_filename = os.path.join(plots_dir, f'strategy_comparison_{param_str}_{timestamp}.png')
    plt.savefig(timestamped_filename, dpi=300, bbox_inches='tight')
    
    # Find next available numbered version
    version = 1
    while os.path.exists(os.path.join(plots_dir, f'strategy_comparison_v{version}_{param_str}.png')):
        version += 1
    numbered_filename = os.path.join(plots_dir, f'strategy_comparison_v{version}_{param_str}.png')
    
    # Save numbered version
    plt.savefig(numbered_filename, dpi=300, bbox_inches='tight')
    
    # Save as latest version
    latest_filename = os.path.join(plots_dir, 'strategy_comparison_latest.png')
    plt.savefig(latest_filename, dpi=300, bbox_inches='tight')
    
    print(f"\nPlots saved in {plots_dir}/:")
    print(f"- {os.path.basename(timestamped_filename)} (Timestamped version)")
    print(f"- {os.path.basename(numbered_filename)} (Numbered version)")
    print(f"- strategy_comparison_latest.png (Latest version)")
    
    # Create a log entry for this simulation
    log_file = os.path.join(plots_dir, "simulation_history.txt")
    with open(log_file, "a") as f:
        f.write(f"\nSimulation run on {timestamp}:\n")
        f.write(f"- Parameters: {num_hands} hands, ${base_bet:.2f} base bet\n")
        f.write(f"- Basic Strategy final win rate: {basic_results['Win Rate']:.2f}%\n")
        f.write(f"- Card Counting final win rate: {counting_results['Win Rate']:.2f}%\n")
        f.write(f"- Files: {os.path.basename(numbered_filename)}\n")
        f.write("-" * 50 + "\n")
    
    plt.close()


if __name__ == "__main__":
    # Simulation parameters
    num_hands = 5000  # Increased for better statistical significance
    base_bet = 10.0
    initial_bankroll = 10000.0
    
    print(f"Running simulations with:")
    print(f"- {num_hands:,} hands per strategy")
    print(f"- ${base_bet:.2f} base bet")
    print(f"- ${initial_bankroll:,.2f} initial bankroll")
    
    # Run both strategies
    print("\nRunning Basic Strategy...")
    basic_results = run_simulation(
        strategy="basic", 
        num_hands=num_hands,
        base_bet=base_bet,
        initial_bankroll=initial_bankroll
    )
    
    print("\nRunning Card Counting Strategy...")
    counting_results = run_simulation(
        strategy="counting", 
        num_hands=num_hands,
        base_bet=base_bet,
        initial_bankroll=initial_bankroll
    )
    
    # Plot comparison with parameters
    plot_strategy_comparison(
        basic_results, 
        counting_results,
        num_hands=num_hands,
        base_bet=base_bet
    )
    
    # Print final comparison
    print("\nFinal Results:")
    print(f"Basic Strategy:")
    print(f"  Win Rate: {basic_results['Win Rate']:.2f}%")
    print(f"  ROI: {basic_results['Return on Investment']:.2f}%")
    print(f"  Final Bankroll: ${basic_results['Final Bankroll']:,.2f}")
    print(f"\nCard Counting Strategy:")
    print(f"  Win Rate: {counting_results['Win Rate']:.2f}%")
    print(f"  ROI: {counting_results['Return on Investment']:.2f}%")
    print(f"  Final Bankroll: ${counting_results['Final Bankroll']:,.2f}")