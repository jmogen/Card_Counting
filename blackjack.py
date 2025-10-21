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
        self.minimum_cards = int(num_decks * 52 * 0.15)  # Reshuffle at 15% remaining for better penetration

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
            
        # Check for pair splitting
        if self._can_split(player_hand) and self._should_split(player_hand, dealer_hand.cards[0], player.strategy):
            return self._play_split_hands(player, bet, player_hand, dealer_hand)
            
        # Check for doubling down
        if self._can_double(player_hand) and self._should_double(player_hand, dealer_hand.cards[0], player.strategy):
            player_hand.add_card(self.deal_card())
            if player_hand.total_value > 21:
                return -2 * bet, False
            # Play out dealer's hand and compare
            while dealer_hand.total_value < 17:
                dealer_hand.add_card(self.deal_card())
            if dealer_hand.total_value > 21:
                return 2 * bet, True
            elif player_hand.total_value > dealer_hand.total_value:
                return 2 * bet, True
            elif player_hand.total_value < dealer_hand.total_value:
                return -2 * bet, False
            return 0, False

        # Player's turn
        while self._should_hit(player_hand, dealer_hand.cards[0], player.strategy):
            player_hand.add_card(self.deal_card())
            if player_hand.total_value > 21:
                return -bet, False

        # Dealer's turn
        while self._dealer_should_hit(dealer_hand):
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
    
    def _dealer_should_hit(self, hand: Hand) -> bool:
        """Implement dealer's hit on soft 17 rule."""
        if hand.total_value < 17:
            return True
            
        # Check for soft 17
        if hand.total_value == 17:
            has_ace = any(card.value == 'ACE' for card in hand.cards)
            if has_ace and any(card.blackjack_value == 6 for card in hand.cards):
                return True
                
        return False
        
    def _can_split(self, hand: Hand) -> bool:
        return len(hand.cards) == 2 and hand.cards[0].blackjack_value == hand.cards[1].blackjack_value

    def _can_double(self, hand: Hand) -> bool:
        return len(hand.cards) == 2

    def _should_hit(self, hand: Hand, dealer_up_card: Card, strategy: str) -> bool:
        """Determine if player should hit based on strategy."""
        if strategy == "basic":
            return self._basic_strategy_hit(hand, dealer_up_card)
        elif strategy == "counting":
            return self._counting_strategy_hit(hand, dealer_up_card)
        return self._basic_strategy_hit(hand, dealer_up_card)
    
    def _basic_strategy_hit(self, hand: Hand, dealer_up_card: Card) -> bool:
        """Basic strategy for hitting."""
        total = hand.total_value
        dealer_value = dealer_up_card.blackjack_value
        has_ace = any(card.value == 'ACE' for card in hand.cards)
        
        # Bust
        if total > 21:
            return False
            
        # Hard totals
        if not has_ace or total <= 11:
            if total <= 11:
                return True  # Always hit 11 or less
            if total == 12:
                return dealer_value not in [4, 5, 6]  # Stand against 4,5,6
            if 13 <= total <= 16:
                return dealer_value >= 7  # Hit against 7 or higher
            return False  # Stand on 17+
            
        # Soft totals
        else:
            if total <= 17:
                return True  # Always hit soft 17 or less
            if total == 18:
                return dealer_value >= 9  # Hit soft 18 against 9,10,A
            return False  # Stand on soft 19+
    
    def _counting_strategy_hit(self, hand: Hand, dealer_up_card: Card) -> bool:
        """Strategy with count-based deviations."""
        total = hand.total_value
        dealer_value = dealer_up_card.blackjack_value
        true_count = self.card_counter.get_true_count(self.get_decks_remaining())
        
        # Basic strategy first
        basic_decision = self._basic_strategy_hit(hand, dealer_up_card)
        
        # Count-based deviations
        if 12 <= total <= 16 and dealer_value >= 7:
            if true_count > 3:  # More conservative at high counts
                return False
                
        if total == 16 and dealer_value == 10:
            if true_count > 0:  # Stand on 16 vs 10 at positive counts
                return False
                
        if total == 15 and dealer_value == 10:
            if true_count >= 4:  # Stand on 15 vs 10 at very high counts
                return False
        
        return basic_decision

    def _should_split(self, hand: Hand, dealer_up_card: Card, strategy: str) -> bool:
        if not self._can_split(hand):
            return False
            
        pair_value = hand.cards[0].blackjack_value
        dealer_value = dealer_up_card.blackjack_value
        
        # Always split aces and eights
        if pair_value in [1, 8]:
            return True
            
        # Never split fives and tens
        if pair_value in [5, 10]:
            return False
            
        # Conditional splits based on dealer's up card
        if pair_value == 9 and dealer_value not in [7, 10, 11]:
            return True
        if pair_value == 7 and dealer_value < 8:
            return True
        if pair_value == 6 and dealer_value < 7:
            return True
        if pair_value == 4 and dealer_value in [5, 6]:
            return True
        if pair_value in [2, 3] and dealer_value < 8:
            return True
            
        return False

    def _should_double(self, hand: Hand, dealer_up_card: Card, strategy: str) -> bool:
        if not self._can_double(hand):
            return False
            
        total = hand.total_value
        dealer_value = dealer_up_card.blackjack_value
        has_ace = any(card.value == 'ACE' for card in hand.cards)
        
        # Hard totals
        if not has_ace:
            if total == 11:
                return True
            if total == 10 and dealer_value < 10:
                return True
            if total == 9 and dealer_value in [3, 4, 5, 6]:
                return True
                
        # Soft totals
        else:
            if total in [19, 20]:
                return False
            if total == 18 and dealer_value in [2, 3, 4, 5, 6]:
                return True
            if total == 17 and dealer_value in [3, 4, 5, 6]:
                return True
            if total == 16 and dealer_value in [4, 5, 6]:
                return True
            if total == 15 and dealer_value in [4, 5, 6]:
                return True
            if total == 14 and dealer_value in [5, 6]:
                return True
                
        return False
        
    def _play_split_hands(self, player: Player, bet: float, original_hand: Hand, dealer_hand: Hand) -> Tuple[float, bool]:
        """Play a split pair of hands."""
        # Create two new hands from the split pair
        hand1 = Hand([original_hand.cards[0]])
        hand2 = Hand([original_hand.cards[1]])
        
        # Deal one additional card to each hand
        hand1.add_card(self.deal_card())
        hand2.add_card(self.deal_card())
        
        # Track total profit from both hands
        total_profit = 0.0
        total_wins = 0
        
        # Play first hand
        profit1, won1 = self._play_single_hand(player, bet, hand1, dealer_hand)
        total_profit += profit1
        if won1:
            total_wins += 1
            
        # Play second hand
        profit2, won2 = self._play_single_hand(player, bet, hand2, dealer_hand)
        total_profit += profit2
        if won2:
            total_wins += 1
            
        # Return total profit and True if at least one hand won
        return total_profit, total_wins > 0
        
    def _play_single_hand(self, player: Player, bet: float, player_hand: Hand, dealer_hand: Hand) -> Tuple[float, bool]:
        """Play a single hand after splitting."""
        # Check for blackjack after split (only possible with Aces)
        if self._is_blackjack(player_hand):
            if not self._is_blackjack(dealer_hand):
                return bet * 1.5, True
            return 0, False
            
        # Check for double down opportunity
        if self._can_double(player_hand) and self._should_double(player_hand, dealer_hand.cards[0], player.strategy):
            player_hand.add_card(self.deal_card())
            if player_hand.total_value > 21:
                return -2 * bet, False
            final_value = player_hand.total_value
            # Compare against dealer's hand after they play
            while dealer_hand.total_value < 17:
                dealer_hand.add_card(self.deal_card())
            if dealer_hand.total_value > 21 or final_value > dealer_hand.total_value:
                return 2 * bet, True
            elif final_value < dealer_hand.total_value:
                return -2 * bet, False
            return 0, False
            
        # Normal play - play out player's hand
        while self._should_hit(player_hand, dealer_hand.cards[0], player.strategy):
            player_hand.add_card(self.deal_card())
            if player_hand.total_value > 21:
                return -bet, False  # Player busts
                
        # Play out dealer's hand
        while dealer_hand.total_value < 17:
            dealer_hand.add_card(self.deal_card())
        
        # Compare hands
        player_total = player_hand.total_value
        dealer_total = dealer_hand.total_value
        
        if dealer_total > 21:
            return bet, True  # Dealer busts
        elif player_total > dealer_total:
            return bet, True  # Player wins even money
        elif player_total < dealer_total:
            return -bet, False  # Player loses
        else:
            return 0, False  # Push    def _should_hit(self, player_hand: Hand, dealer_up_card: Card, strategy: str) -> bool:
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
        
        player_value = player_hand.total_value
        dealer_value = dealer_up_card.blackjack_value
        is_soft = any(card.value == 'ACE' for card in player_hand.cards)
        
        # Insurance decisions (handled elsewhere)
        
        # Hard hand deviations
        if not is_soft:
            # 16 vs 10: Stand at +0 or higher
            if player_value == 16 and dealer_value == 10 and true_count >= 0:
                return False
                
            # 15 vs 10: Stand at +3 or higher
            if player_value == 15 and dealer_value == 10 and true_count >= 3:
                return False
                
            # 13 or 14 vs 10: Stand at +4 or higher
            if player_value in [13, 14] and dealer_value == 10 and true_count >= 4:
                return False
                
            # 12 vs 3: Stand at +2 or higher
            if player_value == 12 and dealer_value == 3 and true_count >= 2:
                return False
                
            # 12 vs 2: Stand at +3 or higher
            if player_value == 12 and dealer_value == 2 and true_count >= 3:
                return False
                
            # 16 vs 9: Stand at +5 or higher
            if player_value == 16 and dealer_value == 9 and true_count >= 5:
                return False
                
            # 12 vs 4: Hit at -2 or lower
            if player_value == 12 and dealer_value == 4 and true_count <= -2:
                return True
        
        # Soft hand deviations
        else:
            # Soft 19 vs 6: Double (or hit) at +1 or higher
            if player_value == 19 and dealer_value == 6 and true_count >= 1:
                return True
            
            # Soft 17 vs 2: Double (or hit) at +1 or higher
            if player_value == 17 and dealer_value == 2 and true_count >= 1:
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
    bankroll_history = [initial_bankroll]  # Initialize bankroll history with starting amount
    
    logging.info(f"Starting simulation with {strategy} strategy")
    logging.info(f"Initial bankroll: ${initial_bankroll}")
    
    for hand in range(num_hands):
        # Calculate bet size based on count using Kelly-inspired betting
        decks_remaining = game.get_decks_remaining()
        true_count = game.card_counter.get_true_count(decks_remaining)
        
        # More conservative betting strategy
        if true_count <= 0:
            # Minimum bet for negative or neutral counts
            bet = base_bet
        else:
            # Calculate advantage based on true count
            # Conservative estimate: each true count point is worth about 0.5%
            advantage = (true_count * 0.5) / 100
            
            # Use quarter Kelly for more conservative growth
            kelly_fraction = 0.25
            
            # Calculate optimal bet using fractional Kelly
            optimal_bet = player.bankroll * advantage * kelly_fraction
            
            # Progressive betting with tighter limits
            spread = min(4, 1 + true_count * 0.5)  # More conservative spread
            max_bet = base_bet * spread
            
            # Use the smaller of Kelly bet and maximum bet
            bet = min(max(base_bet, optimal_bet), max_bet)
        
        # Can't bet more than we have
        bet = min(bet, player.bankroll)
        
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
        bankroll_history.append(player.bankroll)  # Track bankroll over time
        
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
        "Individual Results": win_results,  # List of True/False for each hand
        "Bankroll History": bankroll_history  # List of bankroll values over time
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
    import os
    import numpy as np
    plots_dir = "simulation_plots"
    os.makedirs(plots_dir, exist_ok=True)
    
    # Generate timestamp for filenames
    from datetime import datetime
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    param_str = f"{num_hands}h_{int(base_bet)}bet"
    
    # Create figure for win rates
    plt.figure(figsize=(15, 8))
    
    # Create x-axis values as numpy array for win rate plot
    games = np.arange(len(basic_results["Win Percentages"]))
    
    # Plot win percentages over time
    plt.plot(games, basic_results["Win Percentages"], 
             label="Basic Strategy", color='blue', alpha=0.7, linewidth=2)
    plt.plot(games, counting_results["Win Percentages"], 
             label="Card Counting", color='green', alpha=0.7, linewidth=2)
    
    # Add reference line for break-even win rate
    plt.axhline(y=50, color='red', linestyle='--', alpha=0.3, label='Break Even (50%)')
    
    # Set reasonable axis limits with padding for win rates
    win_rates = np.array(basic_results["Win Percentages"] + counting_results["Win Percentages"])
    min_rate = win_rates.min()
    max_rate = win_rates.max()
    plt.ylim(min_rate - 2, max_rate + 2)
    plt.xlim(-len(games) * 0.02, len(games) * 1.02)  # Add 2% padding
    
    # Set reasonable number of ticks and grid
    plt.gca().xaxis.set_major_locator(plt.MaxNLocator(10))
    plt.gca().xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{int(x):,}'))
    plt.grid(True, alpha=0.3)
    
    # Add labels and title
    plt.title("Win Rate Evolution Over Time", fontsize=14, pad=20)
    plt.xlabel("Number of Hands Played", fontsize=12)
    plt.ylabel("Win Rate (%)", fontsize=12)
    plt.legend()
    
    # Save win rate plot
    win_rate_file = os.path.join(plots_dir, f'win_rate_comparison_{param_str}_{timestamp}.png')
    win_rate_latest = os.path.join(plots_dir, 'win_rate_latest.png')
    plt.savefig(win_rate_file, dpi=300, bbox_inches='tight')
    plt.savefig(win_rate_latest, dpi=300, bbox_inches='tight')
    plt.close()
    
    # Create new figure for ROI plot
    plt.figure(figsize=(15, 8))
    
    # Calculate ROI over time for both strategies
    basic_history = basic_results["Bankroll History"]
    counting_history = counting_results["Bankroll History"]
    
    # Calculate ROI arrays using numpy for better performance
    basic_roi = np.array([(money - basic_history[0]) / basic_history[0] * 100 
                         for money in basic_history[1:]])
    counting_roi = np.array([(money - counting_history[0]) / counting_history[0] * 100 
                            for money in counting_history[1:]])
    
    # Plot ROI evolution
    plt.plot(games, basic_roi, label="Basic Strategy", color='blue', alpha=0.7, linewidth=2)
    plt.plot(games, counting_roi, label="Card Counting", color='green', alpha=0.7, linewidth=2)
    
    # Add break-even line for ROI
    plt.axhline(y=0, color='red', linestyle='--', alpha=0.3, label='Break Even (0% ROI)')
    
    # Set reasonable axis limits with padding for ROI
    min_roi = min(basic_roi.min(), counting_roi.min())
    max_roi = max(basic_roi.max(), counting_roi.max())
    roi_padding = (max_roi - min_roi) * 0.1  # 10% padding
    plt.ylim(min_roi - roi_padding, max_roi + roi_padding)
    plt.xlim(-len(games) * 0.02, len(games) * 1.02)  # Add 2% padding
    
    # Set reasonable number of ticks and grid
    plt.gca().xaxis.set_major_locator(plt.MaxNLocator(10))
    plt.gca().xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{int(x):,}'))
    plt.grid(True, alpha=0.3)
    
    # Add labels and title
    plt.title("Return on Investment (ROI) Evolution Over Time", fontsize=14, pad=20)
    plt.xlabel("Number of Hands Played", fontsize=12)
    plt.ylabel("ROI (%)", fontsize=12)
    plt.legend()
    
    # Save ROI plot
    roi_file = os.path.join(plots_dir, f'roi_comparison_{param_str}_{timestamp}.png')
    roi_latest = os.path.join(plots_dir, 'roi_latest.png')
    plt.savefig(roi_file, dpi=300, bbox_inches='tight')
    plt.savefig(roi_latest, dpi=300, bbox_inches='tight')
    plt.close()
    
    # Print summary
    print("\nPlotting summary:")
    print(f"Win Rate Comparison:")
    print(f"  Basic Strategy: {basic_results['Win Rate']:.1f}%")
    print(f"  Card Counting: {counting_results['Win Rate']:.1f}%")
    print(f"  Difference: {counting_results['Win Rate'] - basic_results['Win Rate']:.1f}%")
    print(f"\nROI Comparison:")
    print(f"  Basic Strategy: {basic_roi[-1]:.1f}%")
    print(f"  Card Counting: {counting_roi[-1]:.1f}%")
    print(f"  Difference: {counting_roi[-1] - basic_roi[-1]:.1f}%")
    
    print(f"\nPlots saved as:")
    print(f"- {win_rate_file}")
    print(f"- {win_rate_latest}")
    print(f"- {roi_file}")
    print(f"- {roi_latest}")
    
    plt.title("Win Rate Comparison", fontsize=14, pad=20)
    plt.xlabel("Games Played")
    plt.ylabel("Win Rate (%)")
    plt.legend()
    plt.grid(True, alpha=0.3)

    # Add ROI subplot
    plt.subplot(2, 1, 2)

    # Calculate ROI over time for both strategies
    basic_history = basic_results["Bankroll History"]
    counting_history = counting_results["Bankroll History"]
    
    # Calculate ROI arrays using numpy for better performance
    basic_roi = np.array([(money - basic_history[0]) / basic_history[0] * 100 
                         for money in basic_history[1:]])
    counting_roi = np.array([(money - counting_history[0]) / counting_history[0] * 100 
                            for money in counting_history[1:]])
    
    # Plot ROI evolution
    plt.plot(games, basic_roi, label="Basic Strategy", color='blue', alpha=0.7, linewidth=2)
    plt.plot(games, counting_roi, label="Card Counting", color='green', alpha=0.7, linewidth=2)

    # Add break-even line for ROI
    plt.axhline(y=0, color='red', linestyle='--', alpha=0.3, label='Break Even (0% ROI)')

    # Set reasonable axis limits with padding for ROI
    min_roi = min(basic_roi.min(), counting_roi.min())
    max_roi = max(basic_roi.max(), counting_roi.max())
    roi_padding = (max_roi - min_roi) * 0.1  # 10% padding
    plt.ylim(min_roi - roi_padding, max_roi + roi_padding)
    plt.xlim(-len(games) * 0.02, len(games) * 1.02)  # Add 2% padding
    plt.xlim(-num_hands * 0.02, num_hands * 1.02)  # Add 2% padding on each side
    
    # Set reasonable number of x-axis ticks
    plt.gca().xaxis.set_major_locator(plt.MaxNLocator(10))  # Show ~10 tick marks
    plt.gca().xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{int(x):,}'))
    
    # Formatting
    # Set reasonable number of ticks and grid
    plt.gca().xaxis.set_major_locator(plt.MaxNLocator(10))
    plt.gca().xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{int(x):,}'))
    plt.grid(True, alpha=0.3)

    # Add labels and title
    plt.title("Return on Investment (ROI) Over Time", fontsize=14, pad=20)
    plt.xlabel("Number of Hands Played", fontsize=12)
    plt.ylabel("ROI (%)", fontsize=12)
    plt.legend()

    # Add overall title
    plt.suptitle("Blackjack Strategy Comparison", fontsize=16, y=0.95)

    # Adjust layout and save
    plt.tight_layout()
    
    # Save plots with timestamp
    from datetime import datetime
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    param_str = f"{num_hands}h_{int(base_bet)}bet"
    
    # Print summary before saving
    print("\nPlotting summary:")
    print(f"Basic Strategy final ROI: {basic_roi[-1]:.1f}%")
    print(f"Card Counting final ROI: {counting_roi[-1]:.1f}%")
    print(f"ROI difference: {counting_roi[-1] - basic_roi[-1]:.1f}%")
    
    # Save with timestamp for archival
    timestamped_filename = os.path.join(plots_dir, f'strategy_comparison_{param_str}_{timestamp}.png')
    plt.savefig(timestamped_filename, dpi=300, bbox_inches='tight')
    
    # Save as latest version
    latest_filename = os.path.join(plots_dir, 'strategy_comparison_latest.png')
    plt.savefig(latest_filename, dpi=300, bbox_inches='tight')
    
    print(f"\nPlots saved as:")
    print(f"- {timestamped_filename}")
    print(f"- {latest_filename}")
    
    plt.close()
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