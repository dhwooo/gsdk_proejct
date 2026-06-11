"use client";
import { useCallback, useEffect, useState } from "react";
import { api } from "@/lib/api";
import { useAuthEvents } from "@/lib/useEvents";
import EventLog from "@/components/EventLog";
import type { User } from "@/lib/types";

export default function CardPanel() {
  const [users, setUsers] = useState<User[]>([]);
  const [selected, setSelected] = useState("");
  const [cardId, setCardId] = useState("");
  const [tagId, setTagId] = useState("");
  const [error, setError] = useState("");
  const cardEvents = useAuthEvents().filter((e) => e.type.endsWith("_CARD"));

  const reload = useCallback(() => {
    api<{ users: User[] }>("/api/users")
      .then((d) => setUsers(d.users))
      .catch((e) => setError(String(e)));
  }, []);

  useEffect(() => {
    reload();
  }, [reload]);

  const user = users.find((u) => u.user_id === selected);

  async function scan() {
    setError("");
    try {
      const d = await api<{ card_id: string }>("/api/cards/scan", { method: "POST" });
      setCardId(d.card_id);
    } catch (e) {
      setError(String(e));
    }
  }

  async function enroll() {
    setError("");
    try {
      await api(`/api/users/${selected}/cards`, {
        method: "POST",
        body: JSON.stringify({ card_id: cardId }),
      });
      setCardId("");
      reload();
    } catch (e) {
      setError(String(e));
    }
  }

  async function removeCard(id: string) {
    await api(`/api/users/${selected}/cards/${id}`, { method: "DELETE" });
    reload();
  }

  async function simulateTag() {
    setError("");
    try {
      await api("/api/events/simulate/card", {
        method: "POST",
        body: JSON.stringify({ card_id: tagId }),
      });
    } catch (e) {
      setError(String(e));
    }
  }

  return (
    <div className="max-w-2xl">
      <h1 className="mb-4 text-lg font-bold">카드 등록/인증</h1>

      <section className="mb-6">
        <h2 className="mb-2 text-sm font-semibold text-gray-700">1. 카드 등록</h2>
        <div className="flex flex-wrap items-center gap-2">
          <select
            value={selected}
            onChange={(e) => setSelected(e.target.value)}
            className="rounded border border-gray-300 px-3 py-1.5 text-sm"
          >
            <option value="">사용자 선택</option>
            {users.map((u) => (
              <option key={u.user_id} value={u.user_id}>
                {u.user_id} ({u.name})
              </option>
            ))}
          </select>
          <input
            value={cardId}
            onChange={(e) => setCardId(e.target.value)}
            placeholder="카드 번호"
            className="rounded border border-gray-300 px-3 py-1.5 text-sm"
          />
          <button onClick={scan} className="rounded border border-gray-300 px-3 py-1.5 text-sm">
            카드 스캔
          </button>
          <button
            onClick={enroll}
            disabled={!selected || !cardId}
            className="rounded bg-blue-600 px-4 py-1.5 text-sm text-white disabled:opacity-40"
          >
            등록
          </button>
        </div>
        {user && (
          <ul className="mt-3 space-y-1 text-sm">
            {user.card_ids.map((id) => (
              <li key={id} className="flex items-center gap-3">
                <span className="font-mono">{id}</span>
                <button
                  onClick={() => removeCard(id)}
                  className="text-xs text-red-600 hover:underline"
                >
                  삭제
                </button>
              </li>
            ))}
            {user.card_ids.length === 0 && (
              <li className="text-gray-400">등록된 카드 없음</li>
            )}
          </ul>
        )}
      </section>

      <section>
        <h2 className="mb-2 text-sm font-semibold text-gray-700">
          2. 인증 테스트 (카드 태깅 시뮬레이트)
        </h2>
        <div className="flex gap-2">
          <input
            value={tagId}
            onChange={(e) => setTagId(e.target.value)}
            placeholder="태깅할 카드 번호"
            className="rounded border border-gray-300 px-3 py-1.5 text-sm"
          />
          <button
            onClick={simulateTag}
            disabled={!tagId}
            className="rounded bg-amber-500 px-4 py-1.5 text-sm text-white disabled:opacity-40"
          >
            태깅 시뮬레이트
          </button>
        </div>
      </section>

      {error && <p className="mt-3 text-sm text-red-600">{error}</p>}

      <EventLog events={cardEvents} />
    </div>
  );
}
