
"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { ArrowLeft, Building2, CalendarDays } from "lucide-react";

import Sidebar from "@/components/layout/sidebar";
import Header from "@/components/layout/header";
import { getCompanies, getFinancialPeriods } from "@/lib/api";
import type { Company } from "@/types/company";
import type { FinancialPeriod } from "@/types/financial-period";

export default function CompanyDetailsClient({
  symbol,
}: {
  symbol: string;
}) {
  const [company, setCompany] = useState<Company | null>(null);
  const [periods, setPeriods] = useState<FinancialPeriod[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let cancelled = false;

    async function loadCompany() {
      setLoading(true);
      setError("");

      try {
        const companies = await getCompanies();

        const selectedCompany = companies.find(
          (item) => item.symbol === symbol
        );

        if (!selectedCompany) {
          throw new Error("Company not found.");
        }

        const financialPeriods = await getFinancialPeriods(
          selectedCompany.id
        );

        if (!cancelled) {
          setCompany(selectedCompany);
          setPeriods(financialPeriods);
        }
      } catch (err) {
        if (!cancelled) {
          setError(
            err instanceof Error
              ? err.message
              : "Unable to load company details."
          );
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }

    loadCompany();

    return () => {
      cancelled = true;
    };
  }, [symbol]);

  return (
    <div className="flex min-h-screen bg-slate-50">
      <div className="hidden lg:block">
        <Sidebar />
      </div>

      <main className="min-w-0 flex-1">
        <Header />

        <div className="space-y-6 p-6 lg:p-8">
          <Link
            href="/companies"
            className="inline-flex items-center gap-2 text-sm text-slate-500 hover:text-emerald-600"
          >
            <ArrowLeft size={16} />
            Back to Companies
          </Link>

          {loading ? (
            <div className="rounded-xl border bg-white p-12 text-center text-slate-500">
              Loading company details...
            </div>
          ) : error || !company ? (
            <div className="rounded-xl border bg-white p-12 text-center text-red-600">
              {error || "Company not found."}
            </div>
          ) : (
            <>
              <section className="rounded-xl border border-slate-200 bg-white p-6">
                <div className="flex items-center gap-4">
                  <div className="rounded-xl bg-emerald-50 p-4">
                    <Building2 size={30} className="text-emerald-600" />
                  </div>

                  <div>
                    <h1 className="text-2xl font-bold text-slate-900">
                      {company.name}
                    </h1>

                    <div className="mt-2 flex items-center gap-3 text-sm text-slate-500">
                      <span>{company.symbol}</span>
                      <span>•</span>
                      <span>
                        {company.is_active ? "Active" : "Inactive"}
                      </span>
                    </div>
                  </div>
                </div>
              </section>

              <section className="overflow-hidden rounded-xl border border-slate-200 bg-white">
                <div className="border-b border-slate-200 p-6">
                  <div className="flex items-center gap-2">
                    <CalendarDays size={20} className="text-emerald-600" />
                    <h2 className="font-semibold text-slate-900">
                      Financial Periods
                    </h2>
                  </div>

                  <p className="mt-1 text-sm text-slate-500">
                    Reporting periods available for this company.
                  </p>
                </div>

                {periods.length === 0 ? (
                  <div className="p-10 text-center text-sm text-slate-500">
                    No financial periods have been added yet.
                  </div>
                ) : (
                  <div className="overflow-x-auto">
                    <table className="w-full text-left text-sm">
                      <thead className="bg-slate-50 text-xs uppercase text-slate-500">
                        <tr>
                          <th className="px-6 py-4">Period</th>
                          <th className="px-6 py-4">Type</th>
                          <th className="px-6 py-4">Start date</th>
                          <th className="px-6 py-4">End date</th>
                          <th className="px-6 py-4">Filing date</th>
                        </tr>
                      </thead>

                      <tbody className="divide-y divide-slate-100">
                        {periods.map((period) => (
                          <tr key={period.id}>
                            <td className="px-6 py-4 font-medium text-slate-900">
                              {period.period_label} {period.fiscal_year}
                            </td>
                            <td className="px-6 py-4 capitalize text-slate-600">
                              {period.period_type}
                            </td>
                            <td className="px-6 py-4 text-slate-600">
                              {period.start_date}
                            </td>
                            <td className="px-6 py-4 text-slate-600">
                              {period.end_date}
                            </td>
                            <td className="px-6 py-4 text-slate-600">
                              {period.filing_date ?? "—"}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                )}
              </section>
            </>
          )}
        </div>
      </main>
    </div>
  );
}
