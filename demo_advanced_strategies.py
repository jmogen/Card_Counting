"""Demonstration of advanced card counting and betting strategies."""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from advanced_strategies import compare_counting_systems, CountingSystem
from advanced_blackjack import AdvancedBlackjackEngine
from strategy_tester import StrategyTester


def demo_counting_systems():
    """Demonstrate different counting systems."""
    print("🎯 ADVANCED CARD COUNTING SYSTEMS DEMO")
    print("="*60)
    
    # Show theoretical comparison
    compare_counting_systems()
    
    print("\n" + "="*60)
    print("💡 KEY INSIGHTS:")
    print("• Hi-Lo: Simplest, most popular, 97% betting efficiency")
    print("• Hi-Opt II: Most accurate, 99% betting efficiency")
    print("• Omega II: Balanced system, good for beginners")
    print("• Zen Count: Good balance of simplicity and accuracy")
    print("• Red Seven: Simple alternative to Hi-Lo")


def demo_betting_strategies():
    """Demonstrate advanced betting strategies."""
    print("\n💰 ADVANCED BETTING STRATEGIES DEMO")
    print("="*60)
    
    # Test Hi-Lo system with different bankrolls
    tester = StrategyTester()
    
    print("Testing Hi-Lo system with different bankroll sizes...")
    results = tester.test_betting_strategies(
        CountingSystem.HI_LO, 
        bankrolls=[5000, 10000, 20000, 50000]
    )
    
    print(f"\n📊 BETTING STRATEGY RESULTS:")
    print("-" * 50)
    print(f"{'Bankroll':<12} {'Win Rate':<10} {'Profit':<12} {'ROI':<8}")
    print("-" * 50)
    
    for bankroll, result in results.items():
        print(f"{bankroll:<12} {result['win_rate']:<10.1%} "
              f"${result['net_profit']:<11} {result['roi']:<8.1f}%")
    
    print(f"\n💡 BETTING STRATEGY INSIGHTS:")
    print("• Larger bankrolls allow for bigger bets")
    print("• Kelly Criterion optimizes bet sizing")
    print("• Betting spreads amplify the edge")
    print("• Risk management is crucial")


def demo_strategy_comparison():
    """Compare different strategies."""
    print("\n🧪 STRATEGY COMPARISON DEMO")
    print("="*60)
    
    tester = StrategyTester()
    
    # Quick comparison of top systems
    systems = [CountingSystem.HI_LO, CountingSystem.HI_OPT_II, CountingSystem.OMEGA_II]
    results = {}
    
    print("Running quick comparison of top counting systems...")
    for system in systems:
        print(f"   Testing {system.value.upper()}...")
        result = tester.test_single_strategy(system, 3000, 10000)
        results[system.value] = result
    
    print(f"\n📊 COMPARISON RESULTS:")
    print("-" * 60)
    print(f"{'System':<12} {'Win Rate':<10} {'Profit':<12} {'ROI':<8} {'Count Acc':<10}")
    print("-" * 60)
    
    for system, result in results.items():
        print(f"{system:<12} {result['win_rate']:<10.1%} "
              f"${result['net_profit']:<11} {result['roi']:<8.1f}% "
              f"{result['count_accuracy']:<10.1%}")
    
    # Find best system
    best_system = max(results.keys(), key=lambda x: results[x]['net_profit'])
    best_result = results[best_system]
    
    print(f"\n🏆 BEST SYSTEM: {best_system.upper()}")
    print(f"   Net Profit: ${best_result['net_profit']:,}")
    print(f"   Win Rate: {best_result['win_rate']:.1%}")
    print(f"   ROI: {best_result['roi']:.1f}%")


def demo_advanced_features():
    """Demonstrate advanced features."""
    print("\n🚀 ADVANCED FEATURES DEMO")
    print("="*60)
    
    # Create advanced engine
    engine = AdvancedBlackjackEngine(CountingSystem.HI_LO, bankroll=10000)
    
    print("Running advanced simulation with professional strategies...")
    result = engine.run_advanced_simulation(2000)
    
    print(f"\n📊 ADVANCED SIMULATION RESULTS:")
    print("-" * 40)
    print(f"Games Played: {result.games_played:,}")
    print(f"Win Rate: {result.win_percentage:.1%}")
    print(f"Net Profit: ${result.net_profit:,}")
    print(f"ROI: {(result.net_profit/result.starting_money)*100:.1f}%")
    print(f"Average Bet: ${result.average_bet:.2f}")
    print(f"Max Bet: ${result.max_bet}")
    print(f"Count Accuracy: {result.count_accuracy:.1%}")
    print(f"Strategy Accuracy: {result.strategy_accuracy:.1%}")
    print(f"Speed: {result.games_per_second:.0f} games/sec")
    
    # Show advanced analysis
    analysis = engine.analyze_performance()
    print(f"\n🔍 ADVANCED ANALYSIS:")
    print("-" * 40)
    print(f"Average True Count: {analysis['average_true_count']:.2f}")
    print(f"Max True Count: {analysis['max_true_count']:.2f}")
    print(f"Average Advantage: {analysis['average_advantage']:.3f}")
    print(f"Max Advantage: {analysis['max_advantage']:.3f}")


def main():
    """Run comprehensive demonstration."""
    print("🎯 ADVANCED CARD COUNTING & BETTING STRATEGIES")
    print("="*80)
    print("This demo shows how to beat the house with professional strategies!")
    print("="*80)
    
    try:
        # Demo 1: Counting Systems
        demo_counting_systems()
        
        # Demo 2: Betting Strategies  
        demo_betting_strategies()
        
        # Demo 3: Strategy Comparison
        demo_strategy_comparison()
        
        # Demo 4: Advanced Features
        demo_advanced_features()
        
        print("\n" + "="*80)
        print("🎉 DEMONSTRATION COMPLETE!")
        print("="*80)
        print("✅ You now have access to professional-level card counting!")
        print("✅ Multiple counting systems implemented")
        print("✅ Advanced betting strategies")
        print("✅ Optimal bankroll management")
        print("✅ Risk analysis tools")
        print("✅ Performance tracking")
        
        print(f"\n🎯 NEXT STEPS:")
        print("1. Run 'python strategy_tester.py' for comprehensive analysis")
        print("2. Run 'python advanced_blackjack.py' for system comparison")
        print("3. Practice with different bankroll sizes")
        print("4. Test different game counts for statistical significance")
        
    except Exception as e:
        print(f"❌ Error during demonstration: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
