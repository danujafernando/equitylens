export type DocumentType =
  | "annual_report"
  | "quarterly_report"
  | "interim_report";

export interface CompanyDocument {
  id: number;
  company_id: number;
  financial_period_id: number | null;
  document_type: DocumentType;
  title: string;
  original_filename: string;
  storage_path: string;
  mime_type: string;
  file_size_bytes: number;
  sha256_hash: string | null;
  processing_status: string;
  uploaded_at: string;
}