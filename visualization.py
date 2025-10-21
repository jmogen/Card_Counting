"""Visualization tools for simulation results."""

import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from typing import List, Dict, Any
import seaborn as sns

# Set style for better looking plots
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")


class SimulationVisualizer:
    """Creates visualizations for simulation results."""
    
    def __init__(self):
        """Initialize the visualizer."""
        self.fig_size = (12, 8)
    
    def plot_win_percentage_evolution(self, win_results: List[float], 
                                    title: str = "Win Percentage Evolution") -> None:
        """Plot how win percentage evolves over games."""
        plt.figure(figsize=self.fig_size)
        
        games = np.arange(1, len(win_results) + 1)
        
        plt.plot(games, win_results, alpha=0.7, linewidth=2, label='Win Percentage')
        plt.axhline(y=0, color='red', linestyle='--', alpha=0.5, label='50% Win Rate')
        
        # Add moving average
        if len(win_results) > 10:
            window_size = min(50, len(win_results) // 10)
            moving_avg = pd.Series(win_results).rolling(window=window_size).mean()
            plt.plot(games, moving_avg, color='orange', linewidth=3, 
                    label=f'Moving Average ({window_size} games)')
        
        plt.title(title, fontsize=16, fontweight='bold')
        plt.xlabel('Games Played', fontsize=12)
        plt.ylabel('Win Percentage Deviation', fontsize=12)
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.show()
    
    def plot_multiple_simulations(self, simulation_data: Dict[str, List[float]], 
                                 title: str = "Multiple Simulation Comparison") -> None:
        """Plot multiple simulation runs for comparison."""
        plt.figure(figsize=self.fig_size)
        
        colors = plt.cm.viridis(np.linspace(0, 1, len(simulation_data)))
        
        for i, (sim_name, win_results) in enumerate(simulation_data.items()):
            games = np.arange(1, len(win_results) + 1)
            plt.plot(games, win_results, alpha=0.6, color=colors[i], 
                    linewidth=1.5, label=sim_name)
        
        plt.axhline(y=0, color='red', linestyle='--', alpha=0.7, label='50% Win Rate')
        
        # Plot average
        all_results = np.array(list(simulation_data.values()))
        if len(all_results) > 0:
            avg_results = np.mean(all_results, axis=0)
            games = np.arange(1, len(avg_results) + 1)
            plt.plot(games, avg_results, color='black', linewidth=3, 
                    label='Average', alpha=0.8)
        
        plt.title(title, fontsize=16, fontweight='bold')
        plt.xlabel('Games Played', fontsize=12)
        plt.ylabel('Win Percentage Deviation', fontsize=12)
        plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.show()
    
    def plot_money_evolution(self, money_history: List[int], 
                           title: str = "Money Evolution") -> None:
        """Plot how money changes over time."""
        plt.figure(figsize=self.fig_size)
        
        games = np.arange(len(money_history))
        
        plt.plot(games, money_history, linewidth=2, color='green', alpha=0.8)
        plt.fill_between(games, money_history, alpha=0.3, color='green')
        
        # Add starting money line
        if money_history:
            plt.axhline(y=money_history[0], color='red', linestyle='--', 
                       alpha=0.7, label=f'Starting Money: ${money_history[0]}')
        
        plt.title(title, fontsize=16, fontweight='bold')
        plt.xlabel('Games Played', fontsize=12)
        plt.ylabel('Money ($)', fontsize=12)
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.show()
    
    def plot_roi_evolution(self, money_history: List[int], 
                           title: str = "ROI Evolution",
                           save_path: str = None) -> None:
        """Plot Return on Investment (ROI) over time."""
        plt.figure(figsize=self.fig_size)
        
        if not money_history:
            return
            
        initial_investment = money_history[0]
        roi_history = [(money - initial_investment) / initial_investment * 100 
                      for money in money_history]
        games = np.arange(len(roi_history))
        
        plt.plot(games, roi_history, linewidth=2, color='purple', alpha=0.8)
        plt.fill_between(games, roi_history, 0, 
                        where=[r >= 0 for r in roi_history],
                        color='green', alpha=0.3)
        plt.fill_between(games, roi_history, 0,
                        where=[r < 0 for r in roi_history],
                        color='red', alpha=0.3)
        
        # Add break-even line
        plt.axhline(y=0, color='black', linestyle='--', 
                   alpha=0.7, label='Break Even')
        
        plt.title(title, fontsize=16, fontweight='bold')
        plt.xlabel('Games Played', fontsize=12)
        plt.ylabel('ROI (%)', fontsize=12)
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path)
        plt.show()
        plt.close()

    def plot_count_distribution(self, counts: List[int], 
                              title: str = "Card Count Distribution") -> None:
        """Plot distribution of card counts."""
        plt.figure(figsize=self.fig_size)
        
        plt.hist(counts, bins=30, alpha=0.7, edgecolor='black', linewidth=0.5)
        plt.axvline(x=0, color='red', linestyle='--', alpha=0.7, label='Neutral Count')
        
        plt.title(title, fontsize=16, fontweight='bold')
        plt.xlabel('Card Count', fontsize=12)
        plt.ylabel('Frequency', fontsize=12)
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.show()
    
    def create_summary_dashboard(self, simulation_results: Dict[str, Any]) -> None:
        """Create a comprehensive dashboard of simulation results."""
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        fig.suptitle('Simulation Results Dashboard', fontsize=20, fontweight='bold')
        
        # Win percentage over time
        if 'win_results' in simulation_results:
            games = np.arange(1, len(simulation_results['win_results']) + 1)
            axes[0, 0].plot(games, simulation_results['win_results'], alpha=0.7)
            axes[0, 0].axhline(y=0, color='red', linestyle='--', alpha=0.5)
            axes[0, 0].set_title('Win Percentage Evolution')
            axes[0, 0].set_xlabel('Games Played')
            axes[0, 0].set_ylabel('Win Percentage Deviation')
            axes[0, 0].grid(True, alpha=0.3)
        
        # Results pie chart
        if all(key in simulation_results for key in ['games_won', 'games_lost', 'games_drawn']):
            labels = ['Wins', 'Losses', 'Draws']
            sizes = [simulation_results['games_won'], 
                    simulation_results['games_lost'], 
                    simulation_results['games_drawn']]
            colors = ['green', 'red', 'gray']
            
            axes[0, 1].pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%', startangle=90)
            axes[0, 1].set_title('Game Results Distribution')
        
        # Money evolution (if available)
        if 'money_history' in simulation_results:
            money_history = simulation_results['money_history']
            games = np.arange(len(money_history))
            axes[1, 0].plot(games, money_history, color='green', linewidth=2)
            axes[1, 0].set_title('Money Evolution')
            axes[1, 0].set_xlabel('Games Played')
            axes[1, 0].set_ylabel('Money ($)')
            axes[1, 0].grid(True, alpha=0.3)
        
        # Statistics summary
        stats_text = f"""
        Games Played: {simulation_results.get('games_played', 'N/A')}
        Win Rate: {simulation_results.get('win_percentage', 0):.2%}
        Final Money: ${simulation_results.get('final_money', 'N/A')}
        """
        axes[1, 1].text(0.1, 0.5, stats_text, fontsize=14, verticalalignment='center',
                        bbox=dict(boxstyle="round,pad=0.3", facecolor="lightblue", alpha=0.5))
        axes[1, 1].set_title('Simulation Summary')
        axes[1, 1].axis('off')
        
        plt.tight_layout()
        plt.show()
    
    def save_plot(self, filename: str, dpi: int = 300) -> None:
        """Save the current plot to a file."""
        plt.savefig(filename, dpi=dpi, bbox_inches='tight')
        print(f"Plot saved as {filename}")
