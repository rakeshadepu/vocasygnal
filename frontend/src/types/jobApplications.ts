
export type ApplicationStatus =
  | "applied"
  | "assessment"
  | "interview"
  | "offer"
  | "rejected"
  | "withdrawn";

export type ApplicationSortOption =
  | "application_date"
  | "updated_at"
  | "follow_up_date"
  | "company"
  | "job_title";

export interface ApplicationCompany {
  id: string;
  name: string;
  website: string | null;
  industry: string | null;
}

export interface ApplicationJob {
  id: string;
  title: string;
  location: string | null;
  employment_type: string | null;
  source_url: string | null;
  company: ApplicationCompany;
}

export interface JobApplication {
  id: string;
  candidate_id: string;
  job_id: string;
  status: ApplicationStatus;
  application_date: string;
  follow_up_date: string | null;
  notes: string | null;
  created_at: string;
  updated_at: string;
  job: ApplicationJob;
}

export interface JobApplicationListResponse {
  items: JobApplication[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export interface JobApplicationCreate {
  job_id: string;
  status: ApplicationStatus;
  application_date: string;
  follow_up_date: string | null;
  notes: string | null;
}

export interface JobApplicationUpdate {
  status?: ApplicationStatus;
  application_date?: string;
  follow_up_date?: string | null;
  notes?: string | null;
}

export interface ApplicationFilters {
  status?: ApplicationStatus | "";
  search?: string;
  sort_by?: ApplicationSortOption;
  descending?: boolean;
  page?: number;
  page_size?: number;
}

export const APPLICATION_STATUSES: ApplicationStatus[] = [
  "applied",
  "assessment",
  "interview",
  "offer",
  "rejected",
  "withdrawn",
];

export const APPLICATION_STATUS_LABELS: Record<
  ApplicationStatus,
  string
> = {
  applied: "Applied",
  assessment: "Assessment",
  interview: "Interview",
  offer: "Offer",
  rejected: "Rejected",
  withdrawn: "Withdrawn",
};
