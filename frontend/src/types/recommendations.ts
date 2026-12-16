
export type FeedbackStatus =
  | "interested"
  | "not_interested"
  | "saved"
  | "applied";

export type RecommendationSortOption =
  | "relevance"
  | "match_desc"
  | "match_asc"
  | "date_desc"
  | "date_asc";

export interface RecommendedJob {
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

export interface SkillScoreBreakdown {
  skill_name: string;
  matched: boolean;
  proficiency: string | null;
  years_experience: number | null;
  proficiency_score: number;
  experience_score: number;
  requirement_weight: number;
  contribution_percentage: number;
}

export interface JobRecommendationItem {
  job: RecommendedJob;
  match_percentage: number;
  personalization_score: number;
  personalization_reason: string | null;
  matched_skills: string[];
  missing_skills: string[];
  skill_score_breakdown: SkillScoreBreakdown[];
}

export interface CandidateRecommendationsResponse {
  candidate_id: string;
  candidate_skills: string[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
  items: JobRecommendationItem[];
}

export interface RecommendationFilters {
  location?: string;
  employment_type?: string;
  min_match?: number;
  sort_by?: RecommendationSortOption;
  page?: number;
  page_size?: number;
}

export interface RecommendationPersonalization {
  feedback_status: string | null;
  feedback_boost: number;
  base_match_score: number;
  final_personalization_score: number;
  reason: string | null;
  excluded_from_recommendations: boolean;
  exclusion_reason: string | null;
}

export interface RecommendationExplanation {
  candidate_id: string;
  job: RecommendedJob;
  match_percentage: number;
  personalization_score: number;
  summary: string;
  matched_skills: string[];
  missing_skills: string[];
  skill_score_breakdown: SkillScoreBreakdown[];
  scoring_method: string;
  personalization: RecommendationPersonalization;
}

export interface RecommendationFeedback {
  id: string;
  candidate_id: string;
  job_id: string;
  status: FeedbackStatus;
  created_at: string;
  updated_at: string;
}

export interface RecommendationFeedbackListResponse {
  items: RecommendationFeedback[];
  total: number;
  page: number;
  page_size: number;
}
