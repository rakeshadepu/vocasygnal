import type {
  ApplicationStatus,
  JobApplication,
} from "./jobApplications";

export interface ApplicationStatusCounts {
  applied: number;
  assessment: number;
  interview: number;
  offer: number;
  rejected: number;
  withdrawn: number;
}

export interface ApplicationInsights {
  total_applications: number;
  active_applications: number;
  interview_count: number;
  offer_count: number;
  rejected_count: number;
  overdue_follow_ups: number;
  upcoming_follow_ups: number;
  status_counts: ApplicationStatusCounts;
  offer_rate: number;
  interview_progression_rate: number;
  offer_rate_denominator: string;
  interview_progression_denominator: string;
}

export type FollowUpKind = "overdue" | "upcoming" | "all";

export interface FollowUpFilters {
  kind?: FollowUpKind;
  start_date?: string;
  end_date?: string;
  page?: number;
  page_size?: number;
  descending?: boolean;
}

export interface FollowUpListResponse {
  items: JobApplication[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
  kind: FollowUpKind;
  start_date: string | null;
  end_date: string | null;
}

export interface ApplicationStatusHistory {
  id: string;
  application_id: string;
  previous_status: ApplicationStatus | null;
  new_status: ApplicationStatus;
  created_at: string;
}

export interface ApplicationStatusHistoryListResponse {
  items: ApplicationStatusHistory[];
  total: number;
}