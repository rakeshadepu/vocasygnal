
export type InterviewType =
  | "phone"
  | "video"
  | "onsite"
  | "technical"
  | "behavioral"
  | "other";

export type InterviewStatus = "scheduled" | "completed" | "cancelled";

export type InterviewOutcome =
  | "pending"
  | "positive"
  | "negative"
  | "needs_follow_up";

export type AssessmentType =
  | "coding_test"
  | "take_home"
  | "technical"
  | "case_study"
  | "other";

export type AssessmentStatus =
  | "pending"
  | "in_progress"
  | "submitted"
  | "completed"
  | "overdue"
  | "cancelled";

export interface InterviewRound {
  id: string;
  application_id: string;
  round_number: number;
  title: string;
  interview_type: InterviewType;
  scheduled_at: string;
  duration_minutes: number | null;
  location: string | null;
  meeting_url: string | null;
  interviewer_name: string | null;
  interviewer_email: string | null;
  preparation_notes: string | null;
  feedback: string | null;
  status: InterviewStatus;
  outcome: InterviewOutcome;
  created_at: string;
  updated_at: string;
}

export interface TechnicalAssessment {
  id: string;
  application_id: string;
  title: string;
  assessment_type: AssessmentType;
  instructions: string | null;
  assessment_url: string | null;
  assigned_at: string | null;
  due_at: string | null;
  submitted_at: string | null;
  submission_url: string | null;
  status: AssessmentStatus;
  result_notes: string | null;
  created_at: string;
  updated_at: string;
}

export interface InterviewRoundCreate {
  round_number: number;
  title: string;
  interview_type: InterviewType;
  scheduled_at: string;
  duration_minutes: number | null;
  location: string | null;
  meeting_url: string | null;
  interviewer_name: string | null;
  interviewer_email: string | null;
  preparation_notes: string | null;
}

export type InterviewRoundUpdate = Partial<
  InterviewRoundCreate & {
    feedback: string | null;
    status: InterviewStatus;
    outcome: InterviewOutcome;
  }
>;

export interface TechnicalAssessmentCreate {
  title: string;
  assessment_type: AssessmentType;
  instructions: string | null;
  assessment_url: string | null;
  assigned_at: string;
  due_at: string | null;
}

export type TechnicalAssessmentUpdate = Partial<
  TechnicalAssessmentCreate & {
    submitted_at: string | null;
    submission_url: string | null;
    status: AssessmentStatus;
    result_notes: string | null;
  }
>;

export interface InterviewRoundListResponse {
  items: InterviewRound[];
  total: number;
}

export interface TechnicalAssessmentListResponse {
  items: TechnicalAssessment[];
  total: number;
}

export interface UpcomingInterviewAssessmentResponse {
  interviews: InterviewRound[];
  assessments: TechnicalAssessment[];
}
