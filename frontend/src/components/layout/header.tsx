
import { Search, Bell, UserCircle } from "lucide-react";

export default function Header() {
  return (
    <header className="flex h-20 items-center justify-between border-b border-slate-200 bg-white px-8">
      <div>
        <h2 className="text-lg font-semibold text-slate-900">
          Market Dashboard
        </h2>
        <p className="text-sm text-slate-500">
          Your financial research workspace
        </p>
      </div>

      <div className="flex items-center gap-5">
        <div className="hidden items-center gap-2 rounded-lg border border-slate-200 px-3 py-2 md:flex">
          <Search size={17} className="text-slate-400" />
          <input
            placeholder="Search companies..."
            className="w-48 text-sm outline-none"
          />
        </div>

        <button aria-label="Notifications" className="text-slate-500">
          <Bell size={20} />
        </button>

        <UserCircle size={28} className="text-slate-500" />
      </div>
    </header>
  );
}
