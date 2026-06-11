import type { Metadata } from "next";
import Link from "next/link";
import "./globals.css";
import Sidebar from "@/components/Sidebar";
import ModeBadge from "@/components/ModeBadge";

export const metadata: Metadata = {
  title: "G-SDK / BioStar 테스트 콘솔",
};

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="ko">
      <body className="flex h-screen flex-col bg-white text-gray-900 antialiased">
        <header className="flex items-center justify-between border-b border-gray-200 px-4 py-3">
          <Link href="/" className="font-bold">
            G-SDK / BioStar 테스트 콘솔
          </Link>
          <div className="flex items-center gap-4">
            <Link href="/tests" className="text-sm text-blue-600 hover:underline">
              테스트 러너
            </Link>
            <ModeBadge />
          </div>
        </header>
        <div className="flex min-h-0 flex-1">
          <Sidebar />
          <main className="flex-1 overflow-y-auto p-6">{children}</main>
        </div>
      </body>
    </html>
  );
}
