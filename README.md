# Card Counting Blackjack Simulator

A comprehensive blackjack card counting simulator that implements advanced betting strategies, card counting systems, and ROI analysis tools. This project simulates blackjack games using both basic strategy and card counting approaches to analyze their effectiveness.

## Latest Results

The simulation results demonstrate the effectiveness of card counting versus basic strategy:
- Card counting strategy shows improved ROI over basic strategy
- Results are visualized in the `simulation_plots` directory
- Multiple simulation runs validate the consistency of results

## Features

### Core Functionality
- **Hi-Lo Card Counting System**: Industry-standard counting method
- **Basic Strategy Implementation**: Optimal play decisions
- **Automated Betting Strategy**: Kelly criterion-inspired betting
- **Multiple Game Modes**: Manual play, automated simulation, and batch analysis

### Advanced Analytics
- **Real-time Win Percentage Tracking**: Monitor performance over time
- **Multiple Simulation Comparison**: Compare different runs
- **Historical Data Storage**: SQLite database for persistent storage
- **Interactive Visualizations**: Matplotlib and Seaborn charts


## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd Card_Counting
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Quick Start
```bash
python blackjack.py
```

## Game Modes

### 1. Manual Play
- Interactive blackjack gameplay
- Real-time card counting
- Manual betting decisions
- Educational mode for learning

### 2. Automated Simulation
- Single simulation run
- Configurable number of games
- Automatic betting based on count
- Results visualization

### 3. Multiple Simulations
- Batch processing of multiple runs
- Statistical analysis across runs
- Comparative visualizations
- Performance benchmarking

### 4. Historical Data
- View past simulation results
- Detailed performance metrics
- Trend analysis
- Data export capabilities

## Architecture

### Core Modules
- **`models.py`**: Data structures and enums
- **`card_api.py`**: Deck of Cards API interface
- **`card_counter.py`**: Counting systems and strategies
- **`game_engine.py`**: Game logic and simulation
- **`database.py`**: Data persistence layer
- **`visualization.py`**: Chart generation and analysis

### Key Classes
- **`BlackjackApp`**: Main application controller
- **`BlackjackGame`**: Game engine and simulation logic
- **`HiLoCounter`**: Card counting implementation
- **`DatabaseManager`**: Data storage operations
- **`SimulationVisualizer`**: Chart and graph generation

## Configuration

### Betting Strategy
- Base unit betting (default: $10)
- True count-based adjustments
- Kelly criterion implementation
- Risk management controls

### Card Counting
- Hi-Lo system (industry standard)
- Running count tracking
- True count calculation
- Deck penetration monitoring

## Database Schema

### Tables
- **`simulations`**: Simulation metadata
- **`game_results`**: Individual game outcomes
- **Relationships**: Foreign key constraints

### Data Storage
- SQLite database (`game_data_storage.db`)
- Automatic table creation
- Data integrity constraints
- Query optimization

## Visualization Features

### Chart Types
- Win percentage evolution
- Multiple simulation comparison
- Money progression tracking
- Count distribution analysis
- Summary dashboards

### Export Options
- High-resolution image export
- Customizable plot styling
- Interactive matplotlib plots
- Seaborn statistical visualizations

## Performance Analysis

### Strategy Comparison
- Basic Strategy vs Card Counting ROI analysis
- Kelly Criterion-based betting optimization
- Win rate tracking across different bankroll levels
- Performance visualization with matplotlib

### Simulation Results
The project includes extensive simulation results:
- ROI evolution graphs for both strategies
- Bankroll progression analysis
- Win/loss distribution charts
- Impact of different betting strategies

### Performance Optimizations
- Efficient card counting implementation
- Optimized betting calculations
- Memory-efficient history tracking
- Fast simulation capabilities

## Error Handling

### Robust Exception Management
- API failure recovery
- Database transaction safety
- User input validation
- Graceful degradation

### Logging System
- File and console output
- Configurable log levels
- Error tracking
- Performance monitoring

## Core Files
- blackjack.py: Main game implementation with optimized logic
- card_counter.py: Card counting implementation
- models.py: Data models for cards, hands, and players
- game_engine.py: Game simulation engine
- visualization.py: Data visualization tools
- database.py: Game data persistence
- strategy_tester.py: Strategy analysis framework
- test_blackjack.py: Comprehensive test suite

## Features
- Multiple strategy support (Basic Strategy, Card Counting)
- Performance analysis and visualization
- Data persistence for game analysis
- Configurable number of decks and game rules
