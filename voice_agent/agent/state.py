from enum import Enum
from typing import Optional, Dict, Any
from dataclasses import dataclass, field


class BookingState(Enum):
    SEARCH = "search"
    REVIEW = "review"
    CONFIRM = "confirm"
    BOOK = "book"
    COMPLETED = "completed"


@dataclass
class ConversationState:
    current_state: BookingState = BookingState.SEARCH
    search_params: Dict[str, Any] = field(default_factory=dict)
    selected_listing: Optional[str] = None
    confirmation_received: bool = False
    booking_details: Optional[Dict[str, Any]] = None
    
    def can_transition_to(self, new_state: BookingState) -> bool:
        transitions = {
            BookingState.SEARCH: [BookingState.REVIEW],
            BookingState.REVIEW: [BookingState.CONFIRM, BookingState.SEARCH],
            BookingState.CONFIRM: [BookingState.BOOK, BookingState.REVIEW],
            BookingState.BOOK: [BookingState.COMPLETED],
            BookingState.COMPLETED: [BookingState.SEARCH],
        }
        return new_state in transitions.get(self.current_state, [])
    
    def transition_to(self, new_state: BookingState) -> bool:
        if self.can_transition_to(new_state):
            self.current_state = new_state
            return True
        return False
    
    def record_search_params(self, params: Dict[str, Any]):
        self.search_params.update(params)
    
    def select_listing(self, listing_id: str):
        self.selected_listing = listing_id
        self.transition_to(BookingState.CONFIRM)
    
    def confirm_booking(self):
        self.confirmation_received = True
        if self.current_state == BookingState.CONFIRM:
            self.transition_to(BookingState.BOOK)
    
    def complete_booking(self, details: Dict[str, Any]):
        self.booking_details = details
        self.transition_to(BookingState.COMPLETED)
    
    def reset(self):
        self.current_state = BookingState.SEARCH
        self.search_params = {}
        self.selected_listing = None
        self.confirmation_received = False
        self.booking_details = None

