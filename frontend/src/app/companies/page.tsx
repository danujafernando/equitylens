
"use client";

import { useEffect, useMemo, useState } from "react";
import { Search, Building2, RefreshCw } from "lucide-react";

import Sidebar from "@/components/layout/sidebar";
import Header from "@/components/layout/header";
import { getCompanies, getMarkets } from "@/lib/api";
import type { Market } from "@/types/market";
import type { Company } from "@/types/company";
import Link from "next/link";

export default function CompaniesPage() {
  const [companies, setCompanies] = useState<Company[]>([]);
  const [markets, setMarkets] = useState<Market[]>([]);
  const [selectedMarket, setSelectedMarket] = useState("all");
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [reloadKey, setReloadKey] = useState(0);

  useEffect(() => {
    getMarkets()
      .then(setMarkets)
      .catch((err: Error) => setError(err.message));
  }, []);

  useEffect(() => {
    let cancelled = false;

    async function loadCompanies() {
      setLoading(true);
      setError("");

      try {
        const data = await getCompanies(
          selectedMarket === "all" ? undefined : Number(selectedMarket)
        );

        if (!cancelled) {
          setCompanies(data);
        }
      } catch (err) {
        if (!cancelled) {
          setError(
            err instanceof Error ? err.message : "Unable to load companies."
          );
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }

    loadCompanies();

    return () => {
      cancelled = true;
    };
  }, [selectedMarket, reloadKey]);

  const filteredCompanies = useMemo(() => {
    const term = search.trim().toLowerCase();

    if (!term) return companies;

    return companies.filter(
      (company) =>
        company.name.toLowerCase().includes(term) ||
        company.symbol.toLowerCase().includes(term)
    );
  }, [companies, search]);

  return (
    <div className="flex min-h-screen bg-slate-50">
      <div className="hidden lg:block">
        <Sidebar />
      </div>

      <main className="min-w-0 flex-1">
        <Header />

        <div className="space-y-6 p-6 lg:p-8">
          <section className="flex flex-wrap items-center justify-between gap-4">
            <div>
              <h1 className="text-2xl font-bold text-slate-900">
                Companies
              </h1>
              <p className="mt-1 text-sm text-slate-500">
                Explore listed companies across supported markets.
              </p>
            </div>

            <div className="rounded-lg bg-white px-4 py-2 text-sm text-slate-600 shadow-sm">
              {filteredCompanies.length} companies
            </div>
          </section>

          <section className="flex flex-col gap-3 rounded-xl border border-slate-200 bg-white p-4 sm:flex-row">
            <div className="flex flex-1 items-center gap-2 rounded-lg border border-slate-200 px-3">
              <Search size={18} className="text-slate-400" />
              <input
                value={search}
                onChange={(event) => setSearch(event.target.value)}
                placeholder="Search by company name or symbol..."
                className="w-full py-3 text-sm outline-none"
              />
            </div>

            <select
              value={selectedMarket}
              onChange={(event) => setSelectedMarket(event.target.value)}
              className="rounded-lg border border-slate-200 bg-white px-3 py-3 text-sm outline-none"
            >
              <option value="all">All markets</option>
              {markets.map((market) => (
                <option key={market.id} value={market.id}>
                  {market.name}
                </option>
              ))}
            </select>
          </section>

          <section className="overflow-hidden rounded-xl border border-slate-200 bg-white">
            <div className="border-b border-slate-200 px-6 py-4">
              <h2 className="font-semibold text-slate-900">
                Listed companies
              </h2>
            </div>

            {loading ? (
              <div className="p-12 text-center text-sm text-slate-500">
                Loading companies...
              </div>
            ) : error ? (
              <div className="p-8 text-center">
                <p className="text-sm text-red-600">{error}</p>
                <button
                  onClick={() => setReloadKey((value) => value + 1)}
                  className="mt-3 inline-flex items-center gap-2 text-sm text-emerald-700"
                >
                  <RefreshCw size={15} />
                  Try again
                </button>
              </div>
            ) : filteredCompanies.length === 0 ? (
              <div className="p-12 text-center">
                <Building2
                  size={32}
                  className="mx-auto text-slate-300"
                />
                <p className="mt-3 font-medium text-slate-700">
                  No companies found
                </p>
                <p className="mt-1 text-sm text-slate-500">
                  Try changing your search or market filter.
                </p>
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-left text-sm">
                  <thead className="bg-slate-50 text-xs uppercase text-slate-500">
                    <tr>
                      <th className="px-6 py-4 font-medium">Company</th>
                      <th className="px-6 py-4 font-medium">Symbol</th>
                      <th className="px-6 py-4 font-medium">Market</th>
                      <th className="px-6 py-4 font-medium">Status</th>
                    </tr>
                  </thead>

                  <tbody className="divide-y divide-slate-100">
                    {filteredCompanies.map((company) => {
                      const market = markets.find(
                        (item) => item.id === company.market_id
                      );

                      return (
                        <tr
                          key={company.id}
                          className="transition hover:bg-slate-50"
                        >
                          <td className="px-6 py-4 font-medium">
                            <Link
                                href={`/companies/${encodeURIComponent(company.symbol)}`}
                                className="text-slate-900 hover:text-emerald-600"
                            >
                                {company.name}
                            </Link>
                        </td>
                          <td className="px-6 py-4 text-slate-600">
                            {company.symbol}
                          </td>
                          <td className="px-6 py-4 text-slate-600">
                            {market?.code ?? "—"}
                          </td>
                          <td className="px-6 py-4">
                            <span
                              className={`rounded-full px-2.5 py-1 text-xs font-medium ${
                                company.is_active
                                  ? "bg-emerald-50 text-emerald-700"
                                  : "bg-slate-100 text-slate-500"
                              }`}
                            >
                              {company.is_active ? "Active" : "Inactive"}
                            </span>
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            )}
          </section>
        </div>
      </main>
    </div>
  );
}
