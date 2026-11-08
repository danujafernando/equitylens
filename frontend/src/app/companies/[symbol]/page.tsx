import CompanyDetailsClient from "./company-details-client";

interface PageProps {
  params: Promise<{
    symbol: string;
  }>;
}

export default async function CompanyDetailsPage({
  params,
}: PageProps) {
  const { symbol } = await params;

  return <CompanyDetailsClient symbol={symbol} />;
}