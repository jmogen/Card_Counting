"""Database operations for storing simulation results."""

import sqlite3
import logging
from typing import List, Dict, Any
from contextlib import contextmanager


class DatabaseManager:
    """Manages database operations for simulation data."""
    
    def __init__(self, db_path: str = 'game_data_storage.db'):
        """Initialize database manager."""
        self.db_path = db_path
        self._create_tables()
    
    @contextmanager
    def get_connection(self):
        """Context manager for database connections."""
        conn = sqlite3.connect(self.db_path)
        try:
            yield conn
        finally:
            conn.close()
    
    def _create_tables(self) -> None:
        """Create necessary database tables."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Create simulations table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS simulations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    games_played INTEGER,
                    games_won INTEGER,
                    games_lost INTEGER,
                    games_drawn INTEGER,
                    final_money INTEGER,
                    win_percentage REAL,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create game_results table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS game_results (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    simulation_id INTEGER,
                    game_number INTEGER,
                    win_percentage REAL,
                    FOREIGN KEY (simulation_id) REFERENCES simulations (id)
                )
            ''')
            
            conn.commit()
    
    def save_simulation(self, simulation_data: Dict[str, Any]) -> int:
        """Save simulation results to database."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO simulations 
                (games_played, games_won, games_lost, games_drawn, final_money, win_percentage)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                simulation_data['games_played'],
                simulation_data['games_won'],
                simulation_data['games_lost'],
                simulation_data['games_drawn'],
                simulation_data['final_money'],
                simulation_data['win_percentage']
            ))
            
            simulation_id = cursor.lastrowid
            
            # Save individual game results
            for game_num, win_percentage in enumerate(simulation_data['win_results'], 1):
                cursor.execute('''
                    INSERT INTO game_results (simulation_id, game_number, win_percentage)
                    VALUES (?, ?, ?)
                ''', (simulation_id, game_num, win_percentage))
            
            conn.commit()
            return simulation_id
    
    def get_simulation_results(self, simulation_id: int) -> Dict[str, Any]:
        """Retrieve simulation results by ID."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT * FROM simulations WHERE id = ?
            ''', (simulation_id,))
            
            simulation = cursor.fetchone()
            if not simulation:
                return {}
            
            # Get game results
            cursor.execute('''
                SELECT game_number, win_percentage 
                FROM game_results 
                WHERE simulation_id = ? 
                ORDER BY game_number
            ''', (simulation_id,))
            
            game_results = cursor.fetchall()
            
            return {
                'id': simulation[0],
                'games_played': simulation[1],
                'games_won': simulation[2],
                'games_lost': simulation[3],
                'games_drawn': simulation[4],
                'final_money': simulation[5],
                'win_percentage': simulation[6],
                'timestamp': simulation[7],
                'win_results': [result[1] for result in game_results]
            }
    
    def get_all_simulations(self) -> List[Dict[str, Any]]:
        """Get all simulation results."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT id, games_played, games_won, games_lost, games_drawn, 
                       final_money, win_percentage, timestamp
                FROM simulations 
                ORDER BY timestamp DESC
            ''')
            
            simulations = cursor.fetchall()
            
            return [
                {
                    'id': sim[0],
                    'games_played': sim[1],
                    'games_won': sim[2],
                    'games_lost': sim[3],
                    'games_drawn': sim[4],
                    'final_money': sim[5],
                    'win_percentage': sim[6],
                    'timestamp': sim[7]
                }
                for sim in simulations
            ]
    
    def delete_simulation(self, simulation_id: int) -> bool:
        """Delete a simulation and its results."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Delete game results first
            cursor.execute('DELETE FROM game_results WHERE simulation_id = ?', (simulation_id,))
            
            # Delete simulation
            cursor.execute('DELETE FROM simulations WHERE id = ?', (simulation_id,))
            
            conn.commit()
            return cursor.rowcount > 0
