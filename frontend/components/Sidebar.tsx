"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import { api } from "@/lib/api";
import type { MenuNode } from "@/lib/types";

export default function Sidebar() {
  const [menu, setMenu] = useState<MenuNode[]>([]);
  const [error, setError] = useState("");

  useEffect(() => {
    api<{ menu: MenuNode[] }>("/api/menu")
      .then((d) => setMenu(d.menu))
      .catch((e) => setError(String(e)));
  }, []);

  return (
    <nav className="w-64 shrink-0 overflow-y-auto border-r border-gray-200 p-3 text-sm">
      {error && <p className="px-2 text-xs text-red-600">메뉴 로드 실패: 백엔드 확인</p>}
      {menu.map((cat) => (
        <div key={cat.id} className="mb-3">
          <div className="px-2 py-1 font-semibold text-gray-500">{cat.label}</div>
          {cat.children?.map((item) => (
            <Link
              key={item.id}
              href={`/panel/${item.panel ?? "todo"}?label=${encodeURIComponent(item.label)}`}
              className={`block rounded px-2 py-1 hover:bg-gray-100 ${
                item.panel === "todo" ? "text-gray-400" : "text-gray-800"
              }`}
            >
              {item.label}
            </Link>
          ))}
        </div>
      ))}
    </nav>
  );
}
