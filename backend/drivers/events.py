"""인증 이벤트 버스. mock driver가 publish하고 SSE 라우터가 subscribe한다."""
import asyncio
from typing import AsyncIterator

from drivers.base import AuthEvent


class EventBus:
    def __init__(self) -> None:
        self._queues: list[asyncio.Queue[AuthEvent]] = []
        self._seq = 0
        self.history: list[AuthEvent] = []

    def next_seq(self) -> int:
        self._seq += 1
        return self._seq

    def publish(self, event: AuthEvent) -> None:
        self.history.append(event)
        for queue in list(self._queues):
            queue.put_nowait(event)

    async def subscribe(self) -> AsyncIterator[AuthEvent]:
        queue: asyncio.Queue[AuthEvent] = asyncio.Queue()
        self._queues.append(queue)
        try:
            while True:
                yield await queue.get()
        finally:
            self._queues.remove(queue)

    def reset(self) -> None:
        self._seq = 0
        self.history.clear()
