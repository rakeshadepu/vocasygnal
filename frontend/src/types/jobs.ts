export interface JobDetails {
  id: string;
  company_id: string;
  title: string;
  description: string;
  location: string | null;
  employment_type: string | null;
  source: string;
  external_id: string;
  source_url: string | null;
  posted_at: string | null;
  created_at: string;
}

export interface CompanyDetails {
  id: string;
  name: string;
  website: string | null;
  industry: string | null;
  created_at: string;
}