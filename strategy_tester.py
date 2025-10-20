"""Comprehensive strategy testing and analysis tool.

This tool allows you to test different card counting systems and betting
strategies to find the optimal approach for beating the house.
"""

import time
import matplotlib.pyplot as plt
import numpy as np
from typing import Dict, List, Tuple
from advanced_blackjack import AdvancedBlackjackEngine, CountingSystem
from advanced_strategies import StrategyAnalyzer


class StrategyTester:
    """Comprehensive strategy testing framework."""
    
    def __init__(self):
        """Initialize strategy tester."""
        self.results = {}
        self.analyzer = StrategyAnalyzer()
    
    def test_single_strategy(self, counting_system: CountingSystem, 
                           num_games: int = 10000, bankroll: int = 10000) -> Dict:
        """Test a single counting system."""
        print(f"🧪 Testing {counting_system.value.upper()} system...")
        
        engine = AdvancedBlackjackEngine(counting_system, bankroll)
        result = engine.run_advanced_simulation(num_games)
        
        # Analyze performance
        analysis = engine.analyze_performance()
        
        return {
            'system': counting_system.value,
            'games_played': result.games_played,
            'win_rate': result.win_percentage,
            'net_profit': result.net_profit,
            'roi': (result.net_profit / result.starting_money) * 100,
            'average_bet': result.average_bet,
            'max_bet': result.max_bet,
            'count_accuracy': result.count_accuracy,
            'strategy_accuracy': result.strategy_accuracy,
            'games_per_second': result.games_per_second,
            'duration': result.duration,
            'analysis': analysis
        }
    
    def compare_all_systems(self, num_games: int = 10000, bankroll: int = 10000) -> Dict:
        """Compare all counting systems."""
        print("🎯 COMPREHENSIVE COUNTING SYSTEMS COMPARISON")
        print("="*80)
        
        systems = [
            CountingSystem.HI_LO,
            CountingSystem.HI_OPT_II,
            CountingSystem.OMEGA_II,
            CountingSystem.ZEN_COUNT,
            CountingSystem.RED_SEVEN
        ]
        
        results = {}
        
        for system in systems:
            print(f"\n🧪 Testing {system.value.upper()}...")
            result = self.test_single_strategy(system, num_games, bankroll)
            results[system.value] = result
        
        return results
    
    def test_betting_strategies(self, counting_system: CountingSystem = CountingSystem.HI_LO,
                              bankrolls: List[int] = [5000, 10000, 20000, 50000]) -> Dict:
        """Test different bankroll sizes with same counting system."""
        print(f"💰 TESTING BETTING STRATEGIES WITH {counting_system.value.upper()}")
        print("="*80)
        
        results = {}
        
        for bankroll in bankrolls:
            print(f"\n💵 Testing with ${bankroll:,} bankroll...")
            result = self.test_single_strategy(counting_system, 5000, bankroll)
            results[f"${bankroll:,}"] = result
        
        return results
    
    def test_game_counts(self, counting_system: CountingSystem = CountingSystem.HI_LO,
                        game_counts: List[int] = [1000, 5000, 10000, 25000, 50000]) -> Dict:
        """Test different game counts to see statistical significance."""
        print(f"📊 TESTING STATISTICAL SIGNIFICANCE WITH {counting_system.value.upper()}")
        print("="*80)
        
        results = {}
        
        for games in game_counts:
            print(f"\n🎮 Testing {games:,} games...")
            result = self.test_single_strategy(counting_system, games, 10000)
            results[f"{games:,} games"] = result
        
        return results
    
    def analyze_risk_of_ruin(self, counting_system: CountingSystem = CountingSystem.HI_LO,
                            bankroll: int = 10000, num_simulations: int = 100) -> Dict:
        """Analyze risk of ruin with multiple simulations."""
        print(f"⚠️  RISK OF RUIN ANALYSIS - {counting_system.value.upper()}")
        print("="*80)
        
        bankruptcies = 0
        profits = []
        max_drawdowns = []
        
        for sim in range(num_simulations):
            print(f"   Simulation {sim + 1}/{num_simulations}...", end='\r')
            
            engine = AdvancedBlackjackEngine(counting_system, bankroll)
            result = engine.run_advanced_simulation(10000)
            
            if result.final_money <= 0:
                bankruptcies += 1
            
            profits.append(result.net_profit)
            
            # Calculate max drawdown
            min_bankroll = min([gr.count_result.betting_unit for gr in engine.game_results])
            max_drawdown = bankroll - min_bankroll if min_bankroll < bankroll else 0
            max_drawdowns.append(max_drawdown)
        
        print(f"\n📊 RISK OF RUIN RESULTS:")
        print(f"   Bankruptcies: {bankruptcies}/{num_simulations} ({bankruptcies/num_simulations:.1%})")
        print(f"   Average Profit: ${np.mean(profits):,.2f}")
        print(f"   Average Max Drawdown: ${np.mean(max_drawdowns):,.2f}")
        print(f"   Profit Std Dev: ${np.std(profits):,.2f}")
        
        return {
            'bankruptcy_rate': bankruptcies / num_simulations,
            'average_profit': np.mean(profits),
            'profit_std': np.std(profits),
            'average_drawdown': np.mean(max_drawdowns),
            'max_profit': max(profits),
            'min_profit': min(profits)
        }
    
    def create_performance_charts(self, results: Dict):
        """Create performance visualization charts."""
        print("📊 Creating performance charts...")
        
        # Extract data for plotting
        systems = list(results.keys())
        win_rates = [results[sys]['win_rate'] for sys in systems]
        profits = [results[sys]['net_profit'] for sys in systems]
        roi = [results[sys]['roi'] for sys in systems]
        
        # Create subplots
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 12))
        fig.suptitle('Card Counting Systems Performance Analysis', fontsize=16, fontweight='bold')
        
        # Win Rate Chart
        ax1.bar(systems, win_rates, color='skyblue', alpha=0.7)
        ax1.set_title('Win Rate by System')
        ax1.set_ylabel('Win Rate (%)')
        ax1.set_ylim(0, 1)
        ax1.tick_params(axis='x', rotation=45)
        
        # Net Profit Chart
        colors = ['green' if p > 0 else 'red' for p in profits]
        ax2.bar(systems, profits, color=colors, alpha=0.7)
        ax2.set_title('Net Profit by System')
        ax2.set_ylabel('Net Profit ($)')
        ax2.axhline(y=0, color='black', linestyle='--', alpha=0.5)
        ax2.tick_params(axis='x', rotation=45)
        
        # ROI Chart
        ax3.bar(systems, roi, color='orange', alpha=0.7)
        ax3.set_title('Return on Investment by System')
        ax3.set_ylabel('ROI (%)')
        ax3.axhline(y=0, color='black', linestyle='--', alpha=0.5)
        ax3.tick_params(axis='x', rotation=45)
        
        # Performance Summary
        performance_scores = []
        for sys in systems:
            # Weighted score: 40% win rate, 30% profit, 30% ROI
            score = (results[sys]['win_rate'] * 0.4 + 
                    min(results[sys]['net_profit'] / 1000, 1) * 0.3 + 
                    min(results[sys]['roi'] / 10, 1) * 0.3)
            performance_scores.append(score)
        
        ax4.bar(systems, performance_scores, color='purple', alpha=0.7)
        ax4.set_title('Overall Performance Score')
        ax4.set_ylabel('Performance Score')
        ax4.tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        plt.savefig('card_counting_performance_analysis.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        print("✅ Charts saved as 'card_counting_performance_analysis.png'")
    
    def generate_report(self, results: Dict) -> str:
        """Generate comprehensive analysis report."""
        report = []
        report.append("🎯 CARD COUNTING STRATEGY ANALYSIS REPORT")
        report.append("="*80)
        report.append("")
        
        # Find best system
        best_system = max(results.keys(), key=lambda x: results[x]['net_profit'])
        best_result = results[best_system]
        
        report.append(f"🏆 BEST PERFORMING SYSTEM: {best_system.upper()}")
        report.append(f"   Net Profit: ${best_result['net_profit']:,}")
        report.append(f"   Win Rate: {best_result['win_rate']:.1%}")
        report.append(f"   ROI: {best_result['roi']:.1f}%")
        report.append(f"   Count Accuracy: {best_result['count_accuracy']:.1%}")
        report.append("")
        
        # System comparison table
        report.append("📊 DETAILED COMPARISON:")
        report.append("-" * 80)
        report.append(f"{'System':<12} {'Win Rate':<10} {'Profit':<12} {'ROI':<8} {'Count Acc':<10}")
        report.append("-" * 80)
        
        for system, result in results.items():
            report.append(f"{system:<12} {result['win_rate']:<10.1%} "
                         f"${result['net_profit']:<11} {result['roi']:<8.1f}% "
                         f"{result['count_accuracy']:<10.1%}")
        
        report.append("")
        
        # Key insights
        report.append("💡 KEY INSIGHTS:")
        report.append("-" * 40)
        
        # Find most accurate system
        most_accurate = max(results.keys(), key=lambda x: results[x]['count_accuracy'])
        report.append(f"• Most Accurate Counting: {most_accurate.upper()}")
        
        # Find most profitable system
        most_profitable = max(results.keys(), key=lambda x: results[x]['net_profit'])
        report.append(f"• Most Profitable: {most_profitable.upper()}")
        
        # Find fastest system
        fastest = max(results.keys(), key=lambda x: results[x]['games_per_second'])
        report.append(f"• Fastest Simulation: {fastest.upper()}")
        
        report.append("")
        
        # Recommendations
        report.append("🎯 RECOMMENDATIONS:")
        report.append("-" * 40)
        report.append("🥇 FOR BEGINNERS: Hi-Lo (simple, effective)")
        report.append("🥈 FOR EXPERTS: Hi-Opt II (highest accuracy)")
        report.append("🥉 FOR BALANCE: Omega II (good compromise)")
        report.append("")
        report.append("💡 STRATEGY TIPS:")
        report.append("• Start with Hi-Lo system")
        report.append("• Practice with smaller bankrolls first")
        report.append("• Use proper bankroll management")
        report.append("• Learn basic strategy deviations")
        report.append("• Track your performance")
        
        return "\n".join(report)


def run_comprehensive_test():
    """Run comprehensive strategy testing."""
    print("🎯 COMPREHENSIVE CARD COUNTING STRATEGY TEST")
    print("="*80)
    
    tester = StrategyTester()
    
    # Test all counting systems
    print("\n1️⃣ Testing All Counting Systems...")
    results = tester.compare_all_systems(num_games=10000, bankroll=10000)
    
    # Test betting strategies
    print("\n2️⃣ Testing Betting Strategies...")
    betting_results = tester.test_betting_strategies(CountingSystem.HI_LO)
    
    # Test statistical significance
    print("\n3️⃣ Testing Statistical Significance...")
    game_count_results = tester.test_game_counts(CountingSystem.HI_LO)
    
    # Risk of ruin analysis
    print("\n4️⃣ Risk of Ruin Analysis...")
    risk_results = tester.analyze_risk_of_ruin(CountingSystem.HI_LO)
    
    # Create charts
    print("\n5️⃣ Creating Performance Charts...")
    tester.create_performance_charts(results)
    
    # Generate report
    print("\n6️⃣ Generating Analysis Report...")
    report = tester.generate_report(results)
    
    # Save report
    with open('strategy_analysis_report.txt', 'w') as f:
        f.write(report)
    
    print("✅ Analysis complete! Report saved as 'strategy_analysis_report.txt'")
    print("\n" + "="*80)
    print(report)


def quick_test():
    """Run a quick test of the best systems."""
    print("⚡ QUICK STRATEGY TEST")
    print("="*50)
    
    tester = StrategyTester()
    
    # Test top 3 systems quickly
    systems = [CountingSystem.HI_LO, CountingSystem.HI_OPT_II, CountingSystem.OMEGA_II]
    results = {}
    
    for system in systems:
        print(f"\n🧪 Testing {system.value.upper()}...")
        result = tester.test_single_strategy(system, 5000, 10000)
        results[system.value] = result
    
    # Display results
    print(f"\n📊 QUICK RESULTS:")
    print("-" * 50)
    print(f"{'System':<12} {'Win Rate':<10} {'Profit':<12} {'ROI':<8}")
    print("-" * 50)
    
    for system, result in results.items():
        print(f"{system:<12} {result['win_rate']:<10.1%} "
              f"${result['net_profit']:<11} {result['roi']:<8.1f}%")
    
    # Find best
    best = max(results.keys(), key=lambda x: results[x]['net_profit'])
    print(f"\n🏆 BEST: {best.upper()} (${results[best]['net_profit']:,} profit)")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "quick":
        quick_test()
    else:
        run_comprehensive_test()
