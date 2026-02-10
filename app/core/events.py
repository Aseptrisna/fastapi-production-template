"""
Lightweight in-process event bus for domain decoupling.

Usage:
    # Subscribe (typically in domain __init__ or main.py)
    from app.core.events import event_bus

    @event_bus.on("activity.created")
    async def handle_activity_created(data: dict):
        ...

    # Publish (from a service)
    await event_bus.emit("activity.created", {"id": "...", "name": "..."})

For production at scale, swap this with a message broker adapter
(RabbitMQ, Redis Streams, Kafka) behind the same interface.
"""

import asyncio
import logging
from collections import defaultdict
from collections.abc import Callable, Coroutine
from typing import Any

logger = logging.getLogger(__name__)

Handler = Callable[..., Coroutine[Any, Any, None]]


class EventBus:
    def __init__(self) -> None:
        self._handlers: dict[str, list[Handler]] = defaultdict(list)

    # ── Subscribe ────────────────────────────────────────────────

    def on(self, event_name: str) -> Callable:
        """Decorator to register an async handler for an event."""

        def decorator(func: Handler) -> Handler:
            self._handlers[event_name].append(func)
            return func

        return decorator

    def subscribe(self, event_name: str, handler: Handler) -> None:
        self._handlers[event_name].append(handler)

    # ── Publish ──────────────────────────────────────────────────

    async def emit(self, event_name: str, data: dict | None = None) -> None:
        """Emit an event — all registered handlers run concurrently."""
        handlers = self._handlers.get(event_name, [])
        if not handlers:
            return

        logger.debug("Event '%s' → %d handler(s)", event_name, len(handlers))
        results = await asyncio.gather(
            *(h(data or {}) for h in handlers),
            return_exceptions=True,
        )
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                logger.error(
                    "Event handler %s for '%s' raised: %s",
                    handlers[i].__name__,
                    event_name,
                    result,
                )


# Global singleton
event_bus = EventBus()
