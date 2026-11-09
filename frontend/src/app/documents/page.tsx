
"use client";

import { useCallback, useEffect, useState } from "react";
import {
  Download,
  FileText,
  Loader2,
  RefreshCw,
  Upload,
  FileCheck,
  AlertCircle,
} from "lucide-react";

import Sidebar from "@/components/layout/sidebar";
import Header from "@/components/layout/header";

import {
  getCompanies,
  getCompanyDocuments,
  getDocumentDownloadUrl,
  uploadCompanyDocument,
} from "@/lib/api";

import type { Company } from "@/types/company";
import type {
  CompanyDocument,
  DocumentType,
} from "@/types/document";

const DOCUMENT_TYPES: {
  value: DocumentType;
  label: string;
}[] = [
  { value: "annual_report", label: "Annual Report" },
  { value: "quarterly_report", label: "Quarterly Report" },
  { value: "interim_report", label: "Interim Report" },
];

function formatFileSize(bytes: number): string {
  if (bytes < 1024 * 1024) {
    return `${(bytes / 1024).toFixed(1)} KB`;
  }

  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

function formatDate(value: string): string {
  return new Date(value).toLocaleDateString("en-GB", {
    day: "2-digit",
    month: "short",
    year: "numeric",
  });
}

function getStatusStyle(status: string): string {
  switch (status.toLowerCase()) {
    case "completed":
    case "processed":
      return "bg-emerald-50 text-emerald-700";

    case "failed":
      return "bg-red-50 text-red-700";

    case "processing":
      return "bg-blue-50 text-blue-700";

    default:
      return "bg-slate-100 text-slate-600";
  }
}

export default function DocumentsPage() {
  const [companies, setCompanies] = useState<Company[]>([]);
  const [documents, setDocuments] = useState<CompanyDocument[]>([]);

  const [selectedCompany, setSelectedCompany] = useState("");

  const [documentType, setDocumentType] =
    useState<DocumentType>("quarterly_report");

  const [title, setTitle] = useState("");
  const [file, setFile] = useState<File | null>(null);

  const [loadingCompanies, setLoadingCompanies] = useState(true);
  const [loadingDocuments, setLoadingDocuments] = useState(false);
  const [uploading, setUploading] = useState(false);

  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [reloadKey, setReloadKey] = useState(0);

  // Load companies
  useEffect(() => {
    async function loadCompanies() {
      try {
        const result = await getCompanies();
        setCompanies(result);

        if (result.length > 0) {
          setSelectedCompany(String(result[0].id));
        }
      } catch (err) {
        setError(
          err instanceof Error
            ? err.message
            : "Failed to load companies."
        );
      } finally {
        setLoadingCompanies(false);
      }
    }

    loadCompanies();
  }, []);

  // Load documents
  const loadDocuments = useCallback(async (companyId: number) => {
    setLoadingDocuments(true);
    setError("");

    try {
      const result = await getCompanyDocuments(companyId);
      setDocuments(result);
    } catch (err) {
      setDocuments([]);
      setError(
        err instanceof Error
          ? err.message
          : "Failed to load documents."
      );
    } finally {
      setLoadingDocuments(false);
    }
  }, []);

  useEffect(() => {
    if (selectedCompany) {
      loadDocuments(Number(selectedCompany));
    } else {
      setDocuments([]);
    }
  }, [selectedCompany, reloadKey, loadDocuments]);

  // Upload document
  async function handleUpload(
    event: React.FormEvent<HTMLFormElement>
  ) {
    event.preventDefault();

    setError("");
    setSuccess("");

    if (!selectedCompany || !file) {
      setError("Select a company and choose a PDF file.");
      return;
    }

    if (!title.trim()) {
      setError("Document title is required.");
      return;
    }

    if (
      file.type !== "application/pdf" &&
      !file.name.toLowerCase().endsWith(".pdf")
    ) {
      setError("Please select a PDF file.");
      return;
    }

    if (file.size > 25 * 1024 * 1024) {
      setError("Maximum file size is 25 MB.");
      return;
    }

    setUploading(true);

    try {
      await uploadCompanyDocument(Number(selectedCompany), {
        documentType,
        title: title.trim(),
        file,
      });

      setSuccess("Document uploaded successfully.");

      setTitle("");
      setFile(null);

      const fileInput = document.getElementById(
        "document-file"
      ) as HTMLInputElement | null;

      if (fileInput) {
        fileInput.value = "";
      }

      await loadDocuments(Number(selectedCompany));
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Document upload failed."
      );
    } finally {
      setUploading(false);
    }
  }

  const selectedCompanyName = companies.find(
    (company) => String(company.id) === selectedCompany
  )?.name;

  return (
    <div className="flex min-h-screen bg-slate-50">
      {/* Sidebar */}
      <div className="hidden lg:block">
        <Sidebar />
      </div>

      {/* Main workspace */}
      <main className="min-w-0 flex-1">
        <Header />

        <div className="space-y-6 p-6 lg:p-8">

          {/* Page heading */}
          <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-center">
            <div>
              <h1 className="text-2xl font-bold text-slate-900">
                Documents
              </h1>

              <p className="mt-1 text-sm text-slate-500">
                Manage company annual reports and financial statements.
              </p>
            </div>

            <div className="flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm text-slate-600 shadow-sm">
              <FileText size={16} className="text-emerald-600" />
              {documents.length} Documents
            </div>
          </div>

          {/* Alerts */}
          {error && (
            <div className="flex items-start gap-3 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">
              <AlertCircle size={18} className="mt-0.5 shrink-0" />
              {error}
            </div>
          )}

          {success && (
            <div className="flex items-start gap-3 rounded-xl border border-emerald-200 bg-emerald-50 p-4 text-sm text-emerald-700">
              <FileCheck size={18} className="mt-0.5 shrink-0" />
              {success}
            </div>
          )}

          {/* Upload form */}
          <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
            <div className="mb-6">
              <h2 className="text-lg font-semibold text-slate-900">
                Upload financial report
              </h2>

              <p className="mt-1 text-sm text-slate-500">
                Upload a company's annual or quarterly financial report.
              </p>
            </div>

            <form onSubmit={handleUpload} className="space-y-5">

              <div className="grid gap-5 md:grid-cols-2">

                {/* Company */}
                <div>
                  <label className="mb-2 block text-sm font-medium text-slate-700">
                    Company
                  </label>

                  <select
                    value={selectedCompany}
                    onChange={(event) =>
                      setSelectedCompany(event.target.value)
                    }
                    disabled={loadingCompanies || uploading}
                    className="w-full rounded-lg border border-slate-200 bg-white px-3 py-2.5 text-sm text-slate-700 outline-none transition focus:border-emerald-500 focus:ring-2 focus:ring-emerald-100"
                  >
                    <option value="">Select company</option>

                    {companies.map((company) => (
                      <option
                        key={company.id}
                        value={company.id}
                      >
                        {company.name} ({company.symbol})
                      </option>
                    ))}
                  </select>
                </div>

                {/* Document type */}
                <div>
                  <label className="mb-2 block text-sm font-medium text-slate-700">
                    Document type
                  </label>

                  <select
                    value={documentType}
                    onChange={(event) =>
                      setDocumentType(
                        event.target.value as DocumentType
                      )
                    }
                    disabled={uploading}
                    className="w-full rounded-lg border border-slate-200 bg-white px-3 py-2.5 text-sm text-slate-700 outline-none transition focus:border-emerald-500 focus:ring-2 focus:ring-emerald-100"
                  >
                    {DOCUMENT_TYPES.map((type) => (
                      <option
                        key={type.value}
                        value={type.value}
                      >
                        {type.label}
                      </option>
                    ))}
                  </select>
                </div>

              </div>

              {/* Title */}
              <div>
                <label className="mb-2 block text-sm font-medium text-slate-700">
                  Document title
                </label>

                <input
                  type="text"
                  value={title}
                  onChange={(event) =>
                    setTitle(event.target.value)
                  }
                  placeholder="e.g. John Keells Q1 2026/27 Financial Report"
                  required
                  maxLength={255}
                  disabled={uploading}
                  className="w-full rounded-lg border border-slate-200 bg-white px-3 py-2.5 text-sm text-slate-700 outline-none transition placeholder:text-slate-400 focus:border-emerald-500 focus:ring-2 focus:ring-emerald-100"
                />
              </div>

              {/* File */}
              <div>
                <label className="mb-2 block text-sm font-medium text-slate-700">
                  PDF file
                </label>

                <div className="rounded-lg border border-dashed border-slate-300 bg-slate-50 p-5">
                  <input
                    id="document-file"
                    type="file"
                    accept=".pdf,application/pdf"
                    required
                    disabled={uploading}
                    onChange={(event) =>
                      setFile(event.target.files?.[0] ?? null)
                    }
                    className="block w-full text-sm text-slate-600 file:mr-4 file:rounded-lg file:border-0 file:bg-emerald-50 file:px-4 file:py-2 file:text-sm file:font-medium file:text-emerald-700 hover:file:bg-emerald-100"
                  />

                  <p className="mt-2 text-xs text-slate-500">
                    PDF format only. Maximum file size: 25 MB.
                  </p>
                </div>
              </div>

              {/* Submit */}
              <div className="flex justify-end">
                <button
                  type="submit"
                  disabled={
                    uploading ||
                    loadingCompanies ||
                    !selectedCompany
                  }
                  className="inline-flex items-center gap-2 rounded-lg bg-emerald-600 px-5 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-emerald-700 disabled:cursor-not-allowed disabled:opacity-50"
                >
                  {uploading ? (
                    <>
                      <Loader2 size={16} className="animate-spin" />
                      Uploading...
                    </>
                  ) : (
                    <>
                      <Upload size={16} />
                      Upload document
                    </>
                  )}
                </button>
              </div>

            </form>
          </section>

          {/* Document list */}
          <section className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">

            {/* Table heading */}
            <div className="flex flex-col justify-between gap-3 border-b border-slate-200 p-5 sm:flex-row sm:items-center">
              <div>
                <h2 className="text-lg font-semibold text-slate-900">
                  Uploaded documents
                </h2>

                <p className="mt-1 text-sm text-slate-500">
                  {selectedCompanyName ?? "Select a company"}
                </p>
              </div>

              <button
                type="button"
                onClick={() =>
                  setReloadKey((value) => value + 1)
                }
                disabled={!selectedCompany || loadingDocuments}
                className="inline-flex items-center justify-center gap-2 rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm font-medium text-slate-600 transition hover:bg-slate-50 disabled:opacity-50"
              >
                <RefreshCw
                  size={15}
                  className={loadingDocuments ? "animate-spin" : ""}
                />
                Refresh
              </button>
            </div>

            {/* Loading */}
            {loadingDocuments ? (
              <div className="flex items-center justify-center gap-3 p-12 text-sm text-slate-500">
                <Loader2
                  size={20}
                  className="animate-spin text-emerald-600"
                />
                Loading documents...
              </div>
            ) : documents.length === 0 ? (

              /* Empty state */
              <div className="flex flex-col items-center justify-center p-12 text-center">
                <div className="flex h-14 w-14 items-center justify-center rounded-full bg-slate-100">
                  <FileText
                    size={26}
                    className="text-slate-400"
                  />
                </div>

                <h3 className="mt-4 text-sm font-semibold text-slate-800">
                  No documents found
                </h3>

                <p className="mt-1 max-w-sm text-sm text-slate-500">
                  Upload a company's financial report to start building its financial history.
                </p>
              </div>

            ) : (

              /* Documents table */
              <div className="overflow-x-auto">
                <table className="w-full text-left text-sm">
                  <thead className="bg-slate-50 text-xs uppercase text-slate-500">
                    <tr>
                      <th className="px-5 py-3 font-semibold">
                        Document
                      </th>

                      <th className="px-5 py-3 font-semibold">
                        Type
                      </th>

                      <th className="px-5 py-3 font-semibold">
                        Size
                      </th>

                      <th className="px-5 py-3 font-semibold">
                        Uploaded
                      </th>

                      <th className="px-5 py-3 font-semibold">
                        Status
                      </th>

                      <th className="px-5 py-3 text-right font-semibold">
                        Action
                      </th>
                    </tr>
                  </thead>

                  <tbody className="divide-y divide-slate-100">
                    {documents.map((document) => (
                      <tr
                        key={document.id}
                        className="transition hover:bg-slate-50"
                      >
                        <td className="px-5 py-4">
                          <div className="flex items-center gap-3">
                            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-red-50">
                              <FileText
                                size={19}
                                className="text-red-500"
                              />
                            </div>

                            <div className="min-w-0">
                              <p className="font-medium text-slate-800">
                                {document.title}
                              </p>

                              <p className="mt-0.5 max-w-xs truncate text-xs text-slate-400">
                                {document.original_filename}
                              </p>
                            </div>
                          </div>
                        </td>

                        <td className="px-5 py-4 text-slate-600">
                          {DOCUMENT_TYPES.find(
                            (type) =>
                              type.value === document.document_type
                          )?.label ?? document.document_type}
                        </td>

                        <td className="whitespace-nowrap px-5 py-4 text-slate-600">
                          {formatFileSize(document.file_size_bytes)}
                        </td>

                        <td className="whitespace-nowrap px-5 py-4 text-slate-600">
                          {formatDate(document.uploaded_at)}
                        </td>

                        <td className="px-5 py-4">
                          <span
                            className={`inline-flex rounded-full px-2.5 py-1 text-xs font-medium capitalize ${getStatusStyle(
                              document.processing_status
                            )}`}
                          >
                            {document.processing_status}
                          </span>
                        </td>

                        <td className="px-5 py-4 text-right">
                          <a
                            href={getDocumentDownloadUrl(document.id)}
                            className="inline-flex items-center gap-1.5 rounded-lg px-3 py-2 text-sm font-medium text-emerald-700 transition hover:bg-emerald-50"
                          >
                            <Download size={15} />
                            Download
                          </a>
                        </td>
                      </tr>
                    ))}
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
