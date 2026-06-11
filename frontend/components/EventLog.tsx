import type { AuthEvent } from "@/lib/types";

export default function EventLog({ events }: { events: AuthEvent[] }) {
  return (
    <div className="mt-6">
      <h2 className="mb-2 text-sm font-semibold text-gray-700">실시간 인증 이벤트</h2>
      <ul className="space-y-1 font-mono text-xs">
        {events.map((e) => (
          <li
            key={e.seq}
            className={
              e.type.startsWith("AUTH_SUCCESS") ? "text-green-700" : "text-red-700"
            }
          >
            [{e.timestamp.slice(11, 19)}] {e.type} — 사용자: {e.user_id ?? "미등록"}{" "}
            (자격: {e.credential})
          </li>
        ))}
        {events.length === 0 && (
          <li className="text-gray-400">이벤트 대기 중...</li>
        )}
      </ul>
    </div>
  );
}
