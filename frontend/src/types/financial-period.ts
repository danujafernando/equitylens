export interface FinancialPeriod {
  id: number;
  company_id: number;
  period_type: "quarterly" | "annual" | "interim";
  fiscal_year: string;
  period_label: string;
  start_date: string;
  end_date: string;
  filing_date: string | null;
}
