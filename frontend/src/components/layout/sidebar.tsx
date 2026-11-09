
"use client";

import { Suspense } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard,
  Building2,
  FileText,
  BrainCircuit,
  Eye,
  Settings,
  ChartNoAxesCombined,
} from "lucide-react";

const navigation = [
  { name: "Dashboard", href: "/", icon: LayoutDashboard },
  { name: "Companies", href: "/companies", icon: Building2 },
  { name: "Documents", href: "/documents", icon: FileText },
  { name: "AI Research", href: "/research", icon: BrainCircuit },
  { name: "Watchlist", href: "/watchlist", icon: Eye },
];

export default function Sidebar() {
  return (
    <Suspense fallback={<SidebarContent pathname={null} />}>
      <SidebarWithPathname />
    </Suspense>
  );
}

function SidebarWithPathname() {
  const pathname = usePathname();
  return <SidebarContent pathname={pathname} />;
}

function SidebarContent({ pathname }: { pathname: string | null }) {
  return (
    <aside className="flex h-screen w-64 shrink-0 flex-col border-r border-slate-800 bg-slate-950 text-slate-300">
      <div className="flex h-20 items-center gap-3 border-b border-slate-800 px-6">
        <div className="rounded-lg bg-emerald-500 p-2 text-slate-950">
          <ChartNoAxesCombined size={22} />
        </div>
        <div>
          <h1 className="text-xl font-bold text-white">EquityLens</h1>
          <p className="text-xs text-slate-400">See beyond the numbers.</p>
        </div>
      </div>

      <nav className="flex-1 space-y-1 px-4 py-6">
        <p className="mb-3 px-3 text-xs font-semibold uppercase tracking-wider text-slate-500">
          Workspace
        </p>

        {navigation.map((item) => {
          const Icon = item.icon;
          const active = pathname === item.href;

          return (
            <Link
              key={item.href}
              href={item.href}
              className={`flex items-center gap-3 rounded-lg px-3 py-3 text-sm transition ${
                active
                  ? "bg-emerald-500/10 font-medium text-emerald-400"
                  : "text-slate-400 hover:bg-slate-900 hover:text-white"
              }`}
            >
              <Icon size={19} />
              {item.name}
            </Link>
          );
        })}
      </nav>

      <div className="border-t border-slate-800 p-4">
        <Link
          href="/settings"
          className="flex items-center gap-3 rounded-lg px-3 py-3 text-sm text-slate-400 hover:bg-slate-900 hover:text-white"
        >
          <Settings size={19} />
          Settings
        </Link>
      </div>
    </aside>
  );
}
