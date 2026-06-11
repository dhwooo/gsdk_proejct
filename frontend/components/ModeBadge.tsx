"use client";
import { useEffect, useState } from "react";
import { api } from "@/lib/api";

export default function ModeBadge() {
  const [mode, setMode] = useState("...");

  useEffect(() => {
    api<{ mode: string }>("/api/device/info")
      .then((d) => setMode(d.mode))
      .catch(() => setMode("offline"));
  }, []);

  const color =
    mode === "mock"
      ? "bg-amber-100 text-amber-800"
      : mode === "offline"
        ? "bg-red-100 text-red-800"
        : "bg-green-100 text-green-800";

  return (
    <span className={`rounded-full px-3 py-1 text-xs font-semibold ${color}`}>
      {mode.toUpperCase()}
    </span>
  );
}
