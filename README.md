# Card Counting Blackjack Simulator

A comprehensive blackjack card counting simulator with advanced features for analyzing betting strategies and win percentages.

## Features

### 🎯 Core Functionality
- **Hi-Lo Card Counting System**: Industry-standard counting method
- **Basic Strategy Implementation**: Optimal play decisions
- **Automated Betting Strategy**: Kelly criterion-inspired betting
- **Multiple Game Modes**: Manual play, automated simulation, and batch analysis

### 📊 Advanced Analytics
- **Real-time Win Percentage Tracking**: Monitor performance over time
- **Multiple Simulation Comparison**: Compare different runs
- **Historical Data Storage**: SQLite database for persistent storage
- **Interactive Visualizations**: Matplotlib and Seaborn charts

### 🛠️ Technical Improvements
- **Modular Architecture**: Clean separation of concerns
- **Type Hints**: Full type annotation support
- **Error Handling**: Robust exception management
- **Logging**: Comprehensive logging system
- **Database Security**: SQL injection protection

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
Run the improved application:
```bash
python improved_blackjack.py
```

### Original Application
The original `blackjack.py` is still available for reference:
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

## Performance Optimizations

### API Efficiency
- Session-based HTTP requests
- Connection pooling
- Error retry logic
- Rate limiting compliance

### Database Performance
- Indexed queries
- Connection management
- Batch operations
- Memory optimization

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

## Future Enhancements

### Planned Features
- [ ] Additional counting systems (Omega II, Hi-Opt II)
- [ ] Advanced betting strategies
- [ ] Multi-deck simulations
- [ ] Web interface
- [ ] Machine learning integration

### Technical Improvements
- [ ] Async/await support
- [ ] Caching layer
- [ ] API rate limiting
- [ ] Unit test coverage
- [ ] CI/CD pipeline

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is open source and available under the MIT License.

## Acknowledgments

- Deck of Cards API for card simulation
- Hi-Lo counting system (industry standard)
- Basic strategy tables (professional blackjack)
- Kelly criterion for optimal betting
