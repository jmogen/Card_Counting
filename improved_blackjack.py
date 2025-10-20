"""Improved Blackjack Card Counting Application.

This is a comprehensive rewrite of the original blackjack.py with:
- Better code organization
- Proper error handling
- Type hints
- Modular design
- Enhanced features
"""

import logging
import sys
from typing import Optional
from models import GameState, Hand, Card
from card_api import DeckAPI
from game_engine import BlackjackGame
from database import DatabaseManager
from visualization import SimulationVisualizer
from card_counter import HiLoCounter, BettingStrategy


class BlackjackApp:
    """Main application class for the blackjack card counting simulator."""
    
    def __init__(self):
        """Initialize the application."""
        self.setup_logging()
        self.deck_api = DeckAPI()
        self.game_engine = BlackjackGame(self.deck_api)
        self.db_manager = DatabaseManager()
        self.visualizer = SimulationVisualizer()
        self.counter = HiLoCounter()
        self.betting_strategy = BettingStrategy()
    
    def setup_logging(self) -> None:
        """Setup logging configuration."""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('blackjack.log'),
                logging.StreamHandler(sys.stdout)
            ]
        )
    
    def get_user_input(self, prompt: str, input_type: type = str, 
                      min_value: Optional[int] = None, 
                      max_value: Optional[int] = None) -> any:
        """Get validated user input."""
        while True:
            try:
                user_input = input(prompt)
                
                if input_type == int:
                    value = int(user_input)
                    if min_value is not None and value < min_value:
                        print(f"Value must be at least {min_value}")
                        continue
                    if max_value is not None and value > max_value:
                        print(f"Value must be at most {max_value}")
                        continue
                    return value
                elif input_type == str:
                    return user_input
                else:
                    return input_type(user_input)
            except ValueError:
                print(f"Invalid input. Please enter a valid {input_type.__name__}")
            except KeyboardInterrupt:
                print("\nExiting...")
                sys.exit(0)
    
    def manual_play(self) -> None:
        """Interactive manual play mode."""
        print("\n=== Manual Play Mode ===")
        
        starting_money = self.get_user_input(
            "Enter starting money: $", int, min_value=1
        )
        
        deck_id = self.deck_api.generate_deck(1)
        self.counter.reset()
        money = starting_money
        game_number = 1
        
        while True:
            print(f"\n--- Game {game_number} ---")
            print(f"Current Money: ${money}")
            print(f"Running Count: {self.counter.running_count}")
            
            # Check deck status
            deck_info = self.deck_api.get_deck_info(deck_id)
            if deck_info['remaining'] <= 10:
                print("Deck reshuffled!")
                self.deck_api.reshuffle_deck(deck_id)
                self.counter.reset()
            
            # Get bet
            bet = self.get_user_input(
                f"Enter bet (minimum $10): $", int, min_value=10, max_value=money
            )
            
            # Play hand
            try:
                # Deal cards
                player_cards = self.deck_api.draw_cards(deck_id, 2)
                dealer_cards = self.deck_api.draw_cards(deck_id, 2)
                
                # Update count
                for card in player_cards + dealer_cards:
                    self.counter.count_card(card)
                
                player_hand = Hand(player_cards)
                dealer_hand = Hand(dealer_cards)
                
                print(f"\nYour cards: {[f'{c.value} of {c.suit}' for c in player_hand.cards]} "
                      f"(Total: {player_hand.total_value})")
                print(f"Dealer shows: {dealer_cards[0].value} of {dealer_cards[0].suit}")
                
                # Player turn
                while not player_hand.is_bust:
                    action = self.get_user_input(
                        "Hit (h) or Stand (s)? ", str
                    ).lower()
                    
                    if action == 'h':
                        new_card = self.deck_api.draw_cards(deck_id, 1)[0]
                        player_hand.cards.append(new_card)
                        self.counter.count_card(new_card)
                        print(f"New card: {new_card.value} of {new_card.suit} "
                              f"(Total: {player_hand.total_value})")
                    elif action == 's':
                        break
                    else:
                        print("Invalid choice. Enter 'h' for hit or 's' for stand.")
                
                # Dealer turn
                if not player_hand.is_bust:
                    print(f"\nDealer's turn...")
                    while dealer_hand.total_value < 17:
                        new_card = self.deck_api.draw_cards(deck_id, 1)[0]
                        dealer_hand.cards.append(new_card)
                        self.counter.count_card(new_card)
                        print(f"Dealer draws: {new_card.value} of {new_card.suit} "
                              f"(Total: {dealer_hand.total_value})")
                
                # Determine result
                if player_hand.is_bust:
                    result = "You busted! Dealer wins."
                    money -= bet
                elif dealer_hand.is_bust:
                    result = "Dealer busted! You win!"
                    money += bet
                elif player_hand.total_value > dealer_hand.total_value:
                    result = "You win!"
                    money += bet
                elif player_hand.total_value < dealer_hand.total_value:
                    result = "Dealer wins."
                    money -= bet
                else:
                    result = "Push (tie)."
                
                print(f"\n{result}")
                print(f"Final money: ${money}")
                
                if money <= 0:
                    print("You're out of money! Game over.")
                    break
                
                # Ask to continue
                continue_play = self.get_user_input(
                    "Continue playing? (y/n): ", str
                ).lower()
                
                if continue_play != 'y':
                    break
                
                game_number += 1
                
            except Exception as e:
                logging.error(f"Error in manual play: {e}")
                print(f"An error occurred: {e}")
                break
    
    def automated_simulation(self) -> None:
        """Run automated simulation."""
        print("\n=== Automated Simulation Mode ===")
        
        starting_money = self.get_user_input(
            "Enter starting money: $", int, min_value=1
        )
        
        num_games = self.get_user_input(
            "Enter number of games to simulate: ", int, min_value=1
        )
        
        print(f"\nRunning simulation of {num_games} games...")
        
        try:
            results = self.game_engine.run_simulation(starting_money, num_games)
            
            # Display results
            print(f"\n=== Simulation Results ===")
            print(f"Games Played: {results.games_played}")
            print(f"Games Won: {results.games_won}")
            print(f"Games Lost: {results.games_lost}")
            print(f"Games Drawn: {results.games_drawn}")
            print(f"Win Percentage: {results.win_percentage:.2%}")
            print(f"Final Money: ${results.final_money}")
            print(f"Net Profit/Loss: ${results.final_money - starting_money}")
            
            # Save to database
            simulation_data = {
                'games_played': results.games_played,
                'games_won': results.games_won,
                'games_lost': results.games_lost,
                'games_drawn': results.games_drawn,
                'final_money': results.final_money,
                'win_percentage': results.win_percentage,
                'win_results': results.win_results
            }
            
            sim_id = self.db_manager.save_simulation(simulation_data)
            print(f"Results saved to database with ID: {sim_id}")
            
            # Create visualization
            if results.win_results:
                self.visualizer.plot_win_percentage_evolution(
                    results.win_results, 
                    f"Win Percentage Evolution ({num_games} games)"
                )
            
        except Exception as e:
            logging.error(f"Error in automated simulation: {e}")
            print(f"Simulation failed: {e}")
    
    def multiple_simulations(self) -> None:
        """Run multiple simulations for comparison."""
        print("\n=== Multiple Simulations Mode ===")
        
        starting_money = self.get_user_input(
            "Enter starting money: $", int, min_value=1
        )
        
        num_games = self.get_user_input(
            "Enter number of games per simulation: ", int, min_value=1
        )
        
        num_simulations = self.get_user_input(
            "Enter number of simulations: ", int, min_value=1, max_value=20
        )
        
        print(f"\nRunning {num_simulations} simulations of {num_games} games each...")
        
        all_results = {}
        
        try:
            for sim_num in range(1, num_simulations + 1):
                print(f"Running simulation {sim_num}/{num_simulations}...")
                
                results = self.game_engine.run_simulation(starting_money, num_games)
                all_results[f'Simulation {sim_num}'] = results.win_results
                
                # Save to database
                simulation_data = {
                    'games_played': results.games_played,
                    'games_won': results.games_won,
                    'games_lost': results.games_lost,
                    'games_drawn': results.games_drawn,
                    'final_money': results.final_money,
                    'win_percentage': results.win_percentage,
                    'win_results': results.win_results
                }
                
                self.db_manager.save_simulation(simulation_data)
            
            # Create comparison visualization
            self.visualizer.plot_multiple_simulations(
                all_results,
                f"Multiple Simulations Comparison ({num_simulations} runs)"
            )
            
            print(f"\nCompleted {num_simulations} simulations!")
            
        except Exception as e:
            logging.error(f"Error in multiple simulations: {e}")
            print(f"Simulations failed: {e}")
    
    def view_historical_data(self) -> None:
        """View historical simulation data."""
        print("\n=== Historical Data ===")
        
        try:
            simulations = self.db_manager.get_all_simulations()
            
            if not simulations:
                print("No historical data found.")
                return
            
            print(f"Found {len(simulations)} historical simulations:")
            print("-" * 80)
            print(f"{'ID':<5} {'Games':<8} {'Win%':<8} {'Final $':<10} {'Date':<20}")
            print("-" * 80)
            
            for sim in simulations:
                print(f"{sim['id']:<5} {sim['games_played']:<8} "
                      f"{sim['win_percentage']:<8.1%} ${sim['final_money']:<9} "
                      f"{sim['timestamp']}")
            
            # Ask if user wants to view specific simulation
            sim_id = self.get_user_input(
                "\nEnter simulation ID to view details (or 0 to skip): ", int, min_value=0
            )
            
            if sim_id > 0:
                sim_data = self.db_manager.get_simulation_results(sim_id)
                if sim_data:
                    print(f"\n=== Simulation {sim_id} Details ===")
                    print(f"Games Played: {sim_data['games_played']}")
                    print(f"Win Percentage: {sim_data['win_percentage']:.2%}")
                    print(f"Final Money: ${sim_data['final_money']}")
                    
                    if sim_data['win_results']:
                        self.visualizer.plot_win_percentage_evolution(
                            sim_data['win_results'],
                            f"Simulation {sim_id} - Win Percentage Evolution"
                        )
                else:
                    print("Simulation not found.")
            
        except Exception as e:
            logging.error(f"Error viewing historical data: {e}")
            print(f"Error loading data: {e}")
    
    def main_menu(self) -> None:
        """Display main menu and handle user choices."""
        while True:
            print("\n" + "="*50)
            print("    BLACKJACK CARD COUNTING SIMULATOR")
            print("="*50)
            print("1. Manual Play")
            print("2. Automated Simulation")
            print("3. Multiple Simulations")
            print("4. View Historical Data")
            print("5. Exit")
            print("-"*50)
            
            choice = self.get_user_input("Enter your choice (1-5): ", str)
            
            try:
                if choice == '1':
                    self.manual_play()
                elif choice == '2':
                    self.automated_simulation()
                elif choice == '3':
                    self.multiple_simulations()
                elif choice == '4':
                    self.view_historical_data()
                elif choice == '5':
                    print("Thanks for playing! Goodbye!")
                    break
                else:
                    print("Invalid choice. Please enter 1-5.")
            except KeyboardInterrupt:
                print("\nExiting...")
                break
            except Exception as e:
                logging.error(f"Unexpected error: {e}")
                print(f"An unexpected error occurred: {e}")


def main():
    """Main entry point."""
    app = BlackjackApp()
    app.main_menu()


if __name__ == "__main__":
    main()
