
import Sidebar from "@/components/layout/sidebar";
import Header from "@/components/layout/header";
import {
  TrendingUp,
  TrendingDown,
  Building2,
  BarChart3,
  Activity,
} from "lucide-react";

const marketStats = [
  {
    title: "ASPI",
    value: "—",
    change: "Awaiting market data",
    icon: TrendingUp,
  },
  {
    title: "S&P SL20",
    value: "—",
    change: "Awaiting market data",
    icon: Activity,
  },
  {
    title: "Market Capitalization",
    value: "—",
    change: "Awaiting market data",
    icon: Building2,
  },
  {
    title: "Market Turnover",
    value: "—",
    change: "Awaiting market data",
    icon: BarChart3,
  },
];

export default function DashboardPage() {
  return (
    <div className="flex min-h-screen bg-slate-50">
      <div className="hidden lg:block">
        <Sidebar />
      </div>

      <main className="min-w-0 flex-1">
        <Header />

        <div className="space-y-8 p-6 lg:p-8">
          <section>
            <h1 className="text-2xl font-bold text-slate-900">
              Welcome to EquityLens
            </h1>
            <p className="mt-1 text-slate-500">
              Understand the market. Discover opportunities.
            </p>
          </section>

          <section>
            <div className="mb-4 flex items-center justify-between">
              <h2 className="text-lg font-semibold text-slate-900">
                Market Overview
              </h2>
              <span className="rounded-full bg-slate-200 px-3 py-1 text-xs text-slate-600">
                Colombo Stock Exchange
              </span>
            </div>

            <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
              {marketStats.map((stat) => {
                const Icon = stat.icon;

                return (
                  <div
                    key={stat.title}
                    className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm"
                  >
                    <div className="flex items-center justify-between">
                      <p className="text-sm text-slate-500">{stat.title}</p>
                      <Icon size={20} className="text-emerald-600" />
                    </div>
                    <p className="mt-4 text-2xl font-bold text-slate-900">
                      {stat.value}
                    </p>
                    <p className="mt-2 text-xs text-slate-400">
                      {stat.change}
                    </p>
                  </div>
                );
              })}
            </div>
          </section>

          <section className="grid gap-6 xl:grid-cols-3">
            <div className="rounded-xl border border-slate-200 bg-white p-6 xl:col-span-2">
              <h2 className="font-semibold text-slate-900">
                Market Performance
              </h2>
              <div className="flex h-64 items-center justify-center text-sm text-slate-400">
                Market chart will appear here
              </div>
            </div>

            <div className="rounded-xl border border-slate-200 bg-white p-6">
              <h2 className="font-semibold text-slate-900">
                Research Activity
              </h2>
              <div className="mt-6 space-y-5 text-sm">
                <div>
                  <p className="font-medium text-slate-800">
                    Company reports
                  </p>
                  <p className="mt-1 text-slate-500">
                    Upload financial reports to begin your research.
                  </p>
                </div>
                <div>
                  <p className="font-medium text-slate-800">
                    AI-powered insights
                  </p>
                  <p className="mt-1 text-slate-500">
                    Discover financial trends and potential risks.
                  </p>
                </div>
              </div>
            </div>
          </section>

          <section className="rounded-xl border border-slate-200 bg-white p-6">
            <h2 className="font-semibold text-slate-900">
              Featured Companies
            </h2>
            <p className="mt-2 text-sm text-slate-500">
              Company data will be displayed here once connected to the
              EquityLens API.
            </p>
          </section>
        </div>
      </main>
    </div>
  );
}
