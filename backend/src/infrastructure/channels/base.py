from abc import ABC, abstractmethod
from typing import List, Dict, Any
from src.domain.models import MessageDocument

class BaseChannelAdapter(ABC):

    @abstractmethod
    def parse_webhook_payload(self, payload: Dict[str, Any]) -> List[MessageDocument]:
        """Converts raw channel webhook data into normalized domain MessageDocument instances."""
        pass

    @abstractmethod
    async def send_message(self, recipient: str, thread_id: str, content: str) -> bool:
        """Dispatches an outbound text message back to the channel user."""
        pass
