"use client";
import { useEffect, useState } from "react";
import type { AuthEvent } from "@/lib/types";

export function useAuthEvents() {
  const [events, setEvents] = useState<AuthEvent[]>([]);

  useEffect(() => {
    const es = new EventSource("/api/events/stream");
    es.onmessage = (e) => {
      const event: AuthEvent = JSON.parse(e.data);
      setEvents((prev) => [event, ...prev].slice(0, 100));
    };
    return () => es.close();
  }, []);

  return events;
}
