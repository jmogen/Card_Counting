"""API interface for deck of cards service."""

import requests
import logging
from typing import Dict, List, Optional
from models import Card


def draw_card(deck: List[Card]) -> Card:
    """Draw a card from the deck."""
    if not deck:
        raise ValueError("Deck is empty")
    return deck.pop()


class DeckAPI:
    """Interface for the deck of cards API."""
    
    BASE_URL = "https://deckofcardsapi.com/api"
    
    def __init__(self):
        """Initialize the API client."""
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'CardCountingApp/1.0'
        })
    
    def generate_deck(self, deck_count: int = 1) -> str:
        """Generate a new shuffled deck."""
        try:
            response = self.session.post(
                f"{self.BASE_URL}/deck/new/shuffle/",
                params={'deck_count': deck_count}
            )
            response.raise_for_status()
            data = response.json()
            return data['deck_id']
        except requests.exceptions.RequestException as e:
            logging.error(f"Failed to generate deck: {e}")
            raise
        except KeyError as e:
            logging.error(f"Invalid deck response: {e}")
            raise
    
    def draw_cards(self, deck_id: str, count: int = 1) -> List[Card]:
        """Draw cards from the deck."""
        try:
            response = self.session.post(
                f"{self.BASE_URL}/deck/{deck_id}/draw/",
                params={'count': count}
            )
            response.raise_for_status()
            data = response.json()
            
            if not data.get('cards'):
                raise ValueError("No cards returned from API")
            
            return [self._parse_card(card_data) for card_data in data['cards']]
        except requests.exceptions.RequestException as e:
            logging.error(f"API request failed: {e}")
            raise
        except (KeyError, ValueError) as e:
            logging.error(f"Invalid API response: {e}")
            raise
    
    def return_cards(self, deck_id: str, cards: List[str]) -> None:
        """Return cards to the deck."""
        try:
            card_codes = ','.join(cards)
            response = self.session.post(
                f"{self.BASE_URL}/deck/{deck_id}/return/",
                params={'cards': card_codes}
            )
            response.raise_for_status()
        except requests.exceptions.RequestException as e:
            logging.error(f"Failed to return cards: {e}")
            raise
    
    def reshuffle_deck(self, deck_id: str) -> None:
        """Reshuffle the deck."""
        try:
            response = self.session.post(f"{self.BASE_URL}/deck/{deck_id}/shuffle/")
            response.raise_for_status()
        except requests.exceptions.RequestException as e:
            logging.error(f"Failed to reshuffle deck: {e}")
            raise
    
    def get_deck_info(self, deck_id: str) -> Dict:
        """Get information about the deck."""
        try:
            response = self.session.get(f"{self.BASE_URL}/deck/{deck_id}/")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logging.error(f"Failed to get deck info: {e}")
            raise
    
    def _parse_card(self, card_data: Dict) -> Card:
        """Parse card data from API response."""
        return Card(
            code=card_data['code'],
            suit=card_data['suit'],
            value=card_data['value'],
            blackjack_value=0  # Will be calculated in __post_init__
        )
