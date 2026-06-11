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

    def attach(self) -> "asyncio.Queue[AuthEvent]":
        """새 구독 큐를 생성하고 브로드캐스트 목록에 등록한다."""
        queue: asyncio.Queue[AuthEvent] = asyncio.Queue()
        self._queues.append(queue)
        return queue

    def detach(self, queue: "asyncio.Queue[AuthEvent]") -> None:
        """구독 큐를 브로드캐스트 목록에서 제거한다."""
        try:
            self._queues.remove(queue)
        except ValueError:
            pass  # 이미 제거된 경우 무시

    async def subscribe(self) -> AsyncIterator[AuthEvent]:
        queue = self.attach()
        try:
            while True:
                yield await queue.get()
        finally:
            self.detach(queue)

    def reset(self) -> None:
        self._seq = 0
        self.history.clear()
