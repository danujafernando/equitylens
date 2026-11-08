
import type { Market } from "@/types/market";
import type { Company } from "@/types/company";
import type { FinancialPeriod } from "@/types/financial-period";

const API_URL = process.env.NEXT_PUBLIC_API_URL;

async function apiRequest<T>(endpoint: string): Promise<T> {
  if (!API_URL) {
    throw new Error("NEXT_PUBLIC_API_URL is not configured.");
  }

  const response = await fetch(`${API_URL}${endpoint}`, {
    headers: {
      Accept: "application/json",
    },
    cache: "no-store",
  });

  if (!response.ok) {
    throw new Error(
      `API request failed: ${response.status} ${response.statusText}`
    );
  }

  return response.json() as Promise<T>;
}

export function getMarkets(): Promise<Market[]> {
  return apiRequest<Market[]>("/markets/");
}

export function getCompanies(marketId?: number): Promise<Company[]> {
  const params = new URLSearchParams();

  if (marketId !== undefined) {
    params.set("market_id", String(marketId));
  }

  const query = params.toString();

  return apiRequest<Company[]>(`/companies/${query ? `?${query}` : ""}`);
}

export function getCompany(companyId: number): Promise<Company> {
  return apiRequest<Company>(`/companies/${companyId}`);
}

export function getFinancialPeriods(
  companyId: number
): Promise<FinancialPeriod[]> {
  return apiRequest<FinancialPeriod[]>(
    `/companies/${companyId}/periods`
  );
}
