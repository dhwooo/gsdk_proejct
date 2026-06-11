"use client";
import { useCallback, useEffect, useState } from "react";
import { api } from "@/lib/api";
import type { User } from "@/lib/types";

export default function UsersPanel() {
  const [users, setUsers] = useState<User[]>([]);
  const [userId, setUserId] = useState("");
  const [name, setName] = useState("");
  const [error, setError] = useState("");

  const reload = useCallback(() => {
    api<{ users: User[] }>("/api/users")
      .then((d) => setUsers(d.users))
      .catch((e) => setError(String(e)));
  }, []);

  useEffect(() => {
    reload();
  }, [reload]);

  async function create() {
    setError("");
    try {
      await api("/api/users", {
        method: "POST",
        body: JSON.stringify({ user_id: userId, name }),
      });
      setUserId("");
      setName("");
      reload();
    } catch (e) {
      setError(String(e));
    }
  }

  async function remove(id: string) {
    setError("");
    try {
      await api(`/api/users/${id}`, { method: "DELETE" });
      reload();
    } catch (e) {
      setError(String(e));
    }
  }

  return (
    <div className="max-w-2xl">
      <h1 className="mb-4 text-lg font-bold">사용자 관리</h1>

      <div className="mb-4 flex gap-2">
        <input
          value={userId}
          onChange={(e) => setUserId(e.target.value)}
          placeholder="사용자 ID (예: 1001)"
          className="rounded border border-gray-300 px-3 py-1.5 text-sm"
        />
        <input
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder="이름"
          className="rounded border border-gray-300 px-3 py-1.5 text-sm"
        />
        <button
          onClick={create}
          disabled={!userId || !name}
          className="rounded bg-blue-600 px-4 py-1.5 text-sm text-white disabled:opacity-40"
        >
          등록
        </button>
      </div>

      {error && <p className="mb-3 text-sm text-red-600">{error}</p>}

      <table className="w-full text-left text-sm">
        <thead>
          <tr className="border-b border-gray-200 text-gray-500">
            <th className="py-2">ID</th>
            <th>이름</th>
            <th>카드</th>
            <th>얼굴</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          {users.map((u) => (
            <tr key={u.user_id} className="border-b border-gray-100">
              <td className="py-2">{u.user_id}</td>
              <td>{u.name}</td>
              <td>{u.card_ids.length}장</td>
              <td>{u.has_face ? "등록됨" : "-"}</td>
              <td className="text-right">
                <button
                  onClick={() => remove(u.user_id)}
                  className="text-xs text-red-600 hover:underline"
                >
                  삭제
                </button>
              </td>
            </tr>
          ))}
          {users.length === 0 && (
            <tr>
              <td colSpan={5} className="py-4 text-center text-gray-400">
                사용자가 없습니다
              </td>
            </tr>
          )}
        </tbody>
      </table>
    </div>
  );
}
