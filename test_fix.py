"""Test script to verify the type error fix."""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from optimized_blackjack import OptimizedGameEngine


def test_local_deck():
    """Test local deck functionality."""
    print("🧪 Testing Local Deck Fix...")
    
    try:
        # Test local deck engine
        engine = OptimizedGameEngine(use_local_deck=True)
        
        # Run a small simulation
        results = engine.run_optimized_simulation(1000, 100)
        
        print("✅ Local deck test passed!")
        print(f"   Games: {results['games_played']}")
        print(f"   Win rate: {results['win_percentage']:.1%}")
        print(f"   Duration: {results['duration']:.2f}s")
        print(f"   Speed: {results['games_per_second']:.1f} games/sec")
        
        return True
        
    except Exception as e:
        print(f"❌ Local deck test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_api_deck():
    """Test API deck functionality."""
    print("\n🌐 Testing API Deck...")
    
    try:
        # Test API deck engine
        engine = OptimizedGameEngine(use_local_deck=False)
        
        # Run a small simulation
        results = engine.run_optimized_simulation(1000, 10)  # Small test
        
        print("✅ API deck test passed!")
        print(f"   Games: {results['games_played']}")
        print(f"   Win rate: {results['win_percentage']:.1%}")
        print(f"   Duration: {results['duration']:.2f}s")
        print(f"   Speed: {results['games_per_second']:.1f} games/sec")
        
        return True
        
    except Exception as e:
        print(f"❌ API deck test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests."""
    print("🔧 TESTING TYPE ERROR FIX")
    print("="*50)
    
    local_success = test_local_deck()
    api_success = test_api_deck()
    
    print("\n" + "="*50)
    if local_success and api_success:
        print("✅ ALL TESTS PASSED!")
        print("The type error has been fixed.")
    else:
        print("❌ SOME TESTS FAILED!")
        print("Check the error messages above.")
    print("="*50)


if __name__ == "__main__":
    main()
