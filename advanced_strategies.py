"""Advanced card counting and betting strategies for beating the house.

This module implements professional-level card counting systems and
optimal betting strategies used by professional blackjack players.
"""

import math
import random
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from enum import Enum


class CountingSystem(Enum):
    """Available card counting systems."""
    HI_LO = "hi_lo"
    HI_OPT_II = "hi_opt_ii"
    OMEGA_II = "omega_ii"
    ZEN_COUNT = "zen_count"
    RED_SEVEN = "red_seven"


@dataclass
class CountResult:
    """Result of a card count calculation."""
    running_count: int
    true_count: float
    advantage: float
    betting_unit: int
    insurance_bet: bool


@dataclass
class StrategyResult:
    """Result of strategy analysis."""
    hit: bool
    stand: bool
    double_down: bool
    split: bool
    surrender: bool
    insurance: bool
    confidence: float


class AdvancedCardCounter:
    """Advanced card counting system with multiple counting methods."""
    
    def __init__(self, system: CountingSystem = CountingSystem.HI_LO):
        """Initialize with specified counting system."""
        self.system = system
        self.running_count = 0
        self.cards_seen = 0
        self.decks_remaining = 6.0  # Assume 6-deck shoe
        self.penetration = 0.0
        
    def reset(self):
        """Reset the counter."""
        self.running_count = 0
        self.cards_seen = 0
        self.decks_remaining = 6.0
        self.penetration = 0.0
    
    def count_card(self, card_value: int) -> None:
        """Count a card based on the selected system."""
        count_value = self._get_count_value(card_value)
        self.running_count += count_value
        self.cards_seen += 1
        self._update_deck_penetration()
    
    def _get_count_value(self, card_value: int) -> int:
        """Get count value based on counting system."""
        if self.system == CountingSystem.HI_LO:
            return self._hi_lo_count(card_value)
        elif self.system == CountingSystem.HI_OPT_II:
            return self._hi_opt_ii_count(card_value)
        elif self.system == CountingSystem.OMEGA_II:
            return self._omega_ii_count(card_value)
        elif self.system == CountingSystem.ZEN_COUNT:
            return self._zen_count(card_value)
        elif self.system == CountingSystem.RED_SEVEN:
            return self._red_seven_count(card_value)
        else:
            return self._hi_lo_count(card_value)
    
    def _hi_lo_count(self, card_value: int) -> int:
        """Hi-Lo counting system (most popular)."""
        if card_value in [2, 3, 4, 5, 6]:
            return 1
        elif card_value in [10, 11]:  # 10, J, Q, K, A
            return -1
        else:  # 7, 8, 9
            return 0
    
    def _hi_opt_ii_count(self, card_value: int) -> int:
        """Hi-Opt II counting system (more accurate)."""
        if card_value in [2, 3, 6, 7]:
            return 1
        elif card_value in [4, 5]:
            return 2
        elif card_value in [8, 9]:
            return 0
        elif card_value in [10, 11]:  # 10, J, Q, K, A
            return -2
        else:
            return 0
    
    def _omega_ii_count(self, card_value: int) -> int:
        """Omega II counting system (balanced)."""
        if card_value in [2, 3, 7]:
            return 1
        elif card_value in [4, 5, 6]:
            return 2
        elif card_value in [8, 9]:
            return 0
        elif card_value in [10, 11]:  # 10, J, Q, K, A
            return -2
        else:
            return 0
    
    def _zen_count(self, card_value: int) -> int:
        """Zen Count system."""
        if card_value in [2, 3, 7]:
            return 1
        elif card_value in [4, 5, 6]:
            return 2
        elif card_value in [8, 9]:
            return 0
        elif card_value in [10, 11]:  # 10, J, Q, K, A
            return -2
        else:
            return 0
    
    def _red_seven_count(self, card_value: int) -> int:
        """Red Seven counting system."""
        if card_value in [2, 3, 4, 5, 6]:
            return 1
        elif card_value == 7:  # Red 7s only
            return 1
        elif card_value in [8, 9]:
            return 0
        elif card_value in [10, 11]:  # 10, J, Q, K, A
            return -1
        else:
            return 0
    
    def _update_deck_penetration(self):
        """Update deck penetration based on cards seen."""
        self.penetration = self.cards_seen / 312  # 6 decks * 52 cards
        self.decks_remaining = 6.0 - self.penetration
    
    def get_true_count(self) -> float:
        """Calculate true count."""
        if self.decks_remaining <= 0:
            return 0.0
        return self.running_count / self.decks_remaining
    
    def get_advantage(self) -> float:
        """Calculate player advantage based on count."""
        true_count = self.get_true_count()
        
        # Base house edge: -0.5%
        base_edge = -0.005
        
        # Advantage per true count point
        if self.system == CountingSystem.HI_LO:
            advantage_per_tc = 0.005  # 0.5% per TC
        elif self.system == CountingSystem.HI_OPT_II:
            advantage_per_tc = 0.0055  # 0.55% per TC
        elif self.system == CountingSystem.OMEGA_II:
            advantage_per_tc = 0.0055  # 0.55% per TC
        elif self.system == CountingSystem.ZEN_COUNT:
            advantage_per_tc = 0.0055  # 0.55% per TC
        else:
            advantage_per_tc = 0.005
        
        return base_edge + (true_count * advantage_per_tc)
    
    def get_count_result(self) -> CountResult:
        """Get comprehensive count result."""
        true_count = self.get_true_count()
        advantage = self.get_advantage()
        
        # Calculate betting unit based on advantage
        betting_unit = self._calculate_betting_unit(advantage)
        
        # Insurance decision
        insurance_bet = true_count >= 3.0
        
        return CountResult(
            running_count=self.running_count,
            true_count=true_count,
            advantage=advantage,
            betting_unit=betting_unit,
            insurance_bet=insurance_bet
        )
    
    def _calculate_betting_unit(self, advantage: float) -> int:
        """Calculate betting unit based on advantage."""
        if advantage <= 0:
            return 1  # Minimum bet
        
        # Simple betting unit calculation
        # More sophisticated logic would be in OptimalBettingStrategy
        if advantage < 0.01:  # Less than 1% advantage
            return 1
        elif advantage < 0.02:  # 1-2% advantage
            return 2
        elif advantage < 0.03:  # 2-3% advantage
            return 4
        elif advantage < 0.04:  # 3-4% advantage
            return 8
        else:  # 4%+ advantage
            return 16


class OptimalBettingStrategy:
    """Optimal betting strategy using Kelly Criterion and betting spreads."""
    
    def __init__(self, bankroll: int, base_unit: int = 10):
        """Initialize betting strategy."""
        self.bankroll = bankroll
        self.base_unit = base_unit
        self.max_bet = bankroll // 10  # Never bet more than 10% of bankroll
        self.min_bet = base_unit
        
    def calculate_bet(self, count_result: CountResult) -> int:
        """Calculate optimal bet size."""
        advantage = count_result.advantage
        
        if advantage <= 0:
            return self.min_bet
        
        # Kelly Criterion: f = (bp - q) / b
        # where b = odds received, p = probability of winning, q = probability of losing
        kelly_fraction = advantage / 1.0  # Assuming 1:1 odds
        
        # Conservative Kelly (use 1/4 of Kelly for safety)
        conservative_kelly = kelly_fraction * 0.25
        
        # Calculate bet size
        bet_size = int(self.bankroll * conservative_kelly)
        
        # Apply betting spread based on true count
        spread_multiplier = self._get_spread_multiplier(count_result.true_count)
        bet_size = int(bet_size * spread_multiplier)
        
        # Apply limits
        bet_size = max(self.min_bet, min(bet_size, self.max_bet))
        
        # Round to nearest base unit
        bet_size = (bet_size // self.base_unit) * self.base_unit
        
        return max(bet_size, self.min_bet)
    
    def _get_spread_multiplier(self, true_count: float) -> float:
        """Get betting spread multiplier based on true count."""
        if true_count <= 1:
            return 1.0
        elif true_count <= 2:
            return 2.0
        elif true_count <= 3:
            return 4.0
        elif true_count <= 4:
            return 8.0
        elif true_count <= 5:
            return 12.0
        else:
            return 16.0
    
    def update_bankroll(self, amount: int):
        """Update bankroll after bet."""
        self.bankroll += amount


class AdvancedBasicStrategy:
    """Advanced basic strategy with count-based deviations."""
    
    def __init__(self):
        """Initialize advanced strategy."""
        self.deviations = self._load_deviations()
    
    def get_strategy(self, player_hand: List[int], dealer_upcard: int, 
                    count_result: CountResult) -> StrategyResult:
        """Get optimal strategy based on hand and count."""
        # Basic strategy first
        basic_strategy = self._get_basic_strategy(player_hand, dealer_upcard)
        
        # Apply count-based deviations
        deviation = self._get_deviation(player_hand, dealer_upcard, count_result.true_count)
        
        # Combine basic strategy with deviations
        if deviation:
            return deviation
        else:
            return basic_strategy
    
    def _get_basic_strategy(self, player_hand: List[int], dealer_upcard: int) -> StrategyResult:
        """Get basic strategy for hand."""
        total = sum(player_hand)
        is_soft = self._is_soft_hand(player_hand)
        
        if is_soft:
            return self._soft_hand_strategy(total, dealer_upcard)
        else:
            return self._hard_hand_strategy(total, dealer_upcard)
    
    def _is_soft_hand(self, hand: List[int]) -> bool:
        """Check if hand is soft (has ace counted as 11)."""
        aces = hand.count(11)
        total = sum(hand)
        return aces > 0 and total <= 21
    
    def _soft_hand_strategy(self, total: int, dealer_upcard: int) -> StrategyResult:
        """Strategy for soft hands."""
        if total <= 17:
            return StrategyResult(hit=True, stand=False, double_down=False, 
                               split=False, surrender=False, insurance=False, confidence=0.9)
        elif total == 18:
            if dealer_upcard >= 9:
                return StrategyResult(hit=True, stand=False, double_down=False, 
                                   split=False, surrender=False, insurance=False, confidence=0.8)
            else:
                return StrategyResult(hit=False, stand=True, double_down=False, 
                                   split=False, surrender=False, insurance=False, confidence=0.9)
        elif total == 19:
            if dealer_upcard == 6:
                return StrategyResult(hit=True, stand=False, double_down=False, 
                                   split=False, surrender=False, insurance=False, confidence=0.7)
            else:
                return StrategyResult(hit=False, stand=True, double_down=False, 
                                   split=False, surrender=False, insurance=False, confidence=0.9)
        else:
            return StrategyResult(hit=False, stand=True, double_down=False, 
                               split=False, surrender=False, insurance=False, confidence=0.95)
    
    def _hard_hand_strategy(self, total: int, dealer_upcard: int) -> StrategyResult:
        """Strategy for hard hands."""
        if total <= 11:
            return StrategyResult(hit=True, stand=False, double_down=False, 
                               split=False, surrender=False, insurance=False, confidence=0.95)
        elif total == 12:
            if dealer_upcard in [4, 5, 6]:
                return StrategyResult(hit=False, stand=True, double_down=False, 
                                   split=False, surrender=False, insurance=False, confidence=0.9)
            else:
                return StrategyResult(hit=True, stand=False, double_down=False, 
                                   split=False, surrender=False, insurance=False, confidence=0.8)
        elif 13 <= total <= 16:
            if dealer_upcard >= 7:
                return StrategyResult(hit=True, stand=False, double_down=False, 
                                   split=False, surrender=False, insurance=False, confidence=0.8)
            else:
                return StrategyResult(hit=False, stand=True, double_down=False, 
                                   split=False, surrender=False, insurance=False, confidence=0.9)
        else:
            return StrategyResult(hit=False, stand=True, double_down=False, 
                               split=False, surrender=False, insurance=False, confidence=0.95)
    
    def _get_deviation(self, player_hand: List[int], dealer_upcard: int, 
                      true_count: float) -> Optional[StrategyResult]:
        """Get count-based deviation from basic strategy."""
        total = sum(player_hand)
        is_soft = self._is_soft_hand(player_hand)
        
        # Key deviations based on true count
        deviations = {
            # 16 vs 10: Stand at TC >= 0
            (16, 10): (0, "stand"),
            # 15 vs 10: Stand at TC >= 4
            (15, 10): (4, "stand"),
            # 12 vs 2: Stand at TC >= 3
            (12, 2): (3, "stand"),
            # 12 vs 3: Stand at TC >= 2
            (12, 3): (2, "stand"),
            # 11 vs A: Double at TC >= 1
            (11, 11): (1, "double"),
            # 10 vs A: Double at TC >= 4
            (10, 11): (4, "double"),
            # 9 vs 2: Double at TC >= 1
            (9, 2): (1, "double"),
            # 9 vs 7: Double at TC >= 3
            (9, 7): (3, "double"),
        }
        
        key = (total, dealer_upcard)
        if key in deviations:
            threshold, action = deviations[key]
            if true_count >= threshold:
                if action == "stand":
                    return StrategyResult(hit=False, stand=True, double_down=False, 
                                       split=False, surrender=False, insurance=False, confidence=0.9)
                elif action == "double":
                    return StrategyResult(hit=False, stand=False, double_down=True, 
                                       split=False, surrender=False, insurance=False, confidence=0.8)
        
        return None
    
    def _load_deviations(self) -> Dict:
        """Load count-based deviations."""
        # This would contain a comprehensive list of deviations
        # For now, we'll use the key ones above
        return {}


class StrategyAnalyzer:
    """Analyze and compare different strategies."""
    
    def __init__(self):
        """Initialize analyzer."""
        self.results = {}
    
    def analyze_strategy(self, counting_system: CountingSystem, 
                        num_games: int = 10000) -> Dict:
        """Analyze a specific counting system."""
        # This would run a full simulation
        # For now, return theoretical analysis
        theoretical_edge = self._get_theoretical_edge(counting_system)
        
        return {
            'system': counting_system.value,
            'theoretical_edge': theoretical_edge,
            'betting_efficiency': self._get_betting_efficiency(counting_system),
            'playing_efficiency': self._get_playing_efficiency(counting_system),
            'insurance_efficiency': self._get_insurance_efficiency(counting_system)
        }
    
    def _get_theoretical_edge(self, system: CountingSystem) -> float:
        """Get theoretical edge for counting system."""
        edges = {
            CountingSystem.HI_LO: 0.01,  # 1%
            CountingSystem.HI_OPT_II: 0.012,  # 1.2%
            CountingSystem.OMEGA_II: 0.012,  # 1.2%
            CountingSystem.ZEN_COUNT: 0.012,  # 1.2%
            CountingSystem.RED_SEVEN: 0.01,  # 1%
        }
        return edges.get(system, 0.01)
    
    def _get_betting_efficiency(self, system: CountingSystem) -> float:
        """Get betting efficiency (how well system predicts betting opportunities)."""
        efficiencies = {
            CountingSystem.HI_LO: 0.97,
            CountingSystem.HI_OPT_II: 0.99,
            CountingSystem.OMEGA_II: 0.99,
            CountingSystem.ZEN_COUNT: 0.99,
            CountingSystem.RED_SEVEN: 0.97,
        }
        return efficiencies.get(system, 0.97)
    
    def _get_playing_efficiency(self, system: CountingSystem) -> float:
        """Get playing efficiency (how well system predicts playing decisions)."""
        efficiencies = {
            CountingSystem.HI_LO: 0.51,
            CountingSystem.HI_OPT_II: 0.58,
            CountingSystem.OMEGA_II: 0.58,
            CountingSystem.ZEN_COUNT: 0.58,
            CountingSystem.RED_SEVEN: 0.51,
        }
        return efficiencies.get(system, 0.51)
    
    def _get_insurance_efficiency(self, system: CountingSystem) -> float:
        """Get insurance efficiency."""
        efficiencies = {
            CountingSystem.HI_LO: 0.76,
            CountingSystem.HI_OPT_II: 0.76,
            CountingSystem.OMEGA_II: 0.76,
            CountingSystem.ZEN_COUNT: 0.76,
            CountingSystem.RED_SEVEN: 0.76,
        }
        return efficiencies.get(system, 0.76)


def compare_counting_systems():
    """Compare different counting systems."""
    analyzer = StrategyAnalyzer()
    
    print("🎯 ADVANCED CARD COUNTING SYSTEMS COMPARISON")
    print("="*80)
    
    systems = [
        CountingSystem.HI_LO,
        CountingSystem.HI_OPT_II,
        CountingSystem.OMEGA_II,
        CountingSystem.ZEN_COUNT,
        CountingSystem.RED_SEVEN
    ]
    
    results = []
    for system in systems:
        result = analyzer.analyze_strategy(system)
        results.append(result)
    
    # Display results
    print(f"{'System':<15} {'Edge':<8} {'Bet Eff':<8} {'Play Eff':<9} {'Ins Eff':<8}")
    print("-" * 60)
    
    for result in results:
        print(f"{result['system']:<15} {result['theoretical_edge']:<8.1%} "
              f"{result['betting_efficiency']:<8.1%} {result['playing_efficiency']:<9.1%} "
              f"{result['insurance_efficiency']:<8.1%}")
    
    print("\n📊 RECOMMENDATIONS:")
    print("-" * 40)
    print("🥇 BEST OVERALL: Hi-Opt II or Omega II")
    print("🥈 EASIEST TO LEARN: Hi-Lo")
    print("🥉 BALANCED: Zen Count")
    
    print("\n🎯 KEY INSIGHTS:")
    print("-" * 40)
    print("• Hi-Opt II: Highest accuracy, moderate complexity")
    print("• Omega II: Balanced system, good for beginners")
    print("• Hi-Lo: Simplest, most popular, still effective")
    print("• Zen Count: Good balance of simplicity and accuracy")
    print("• Red Seven: Simple, good for beginners")


if __name__ == "__main__":
    compare_counting_systems()
