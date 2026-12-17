
import type {
  InterviewRound,
  InterviewRoundCreate,
  InterviewRoundListResponse,
  InterviewRoundUpdate,
  TechnicalAssessment,
  TechnicalAssessmentCreate,
  TechnicalAssessmentListResponse,
  TechnicalAssessmentUpdate,
  UpcomingInterviewAssessmentResponse,
} from "../types/interviewAssessments";

const API_BASE =
  import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1";

function candidatePath(candidateId: string): string {
  return `${API_BASE}/candidates/${encodeURIComponent(candidateId)}`;
}

function applicationPath(
  candidateId: string,
  applicationId: string,
): string {
  return `${candidatePath(candidateId)}/applications/${encodeURIComponent(applicationId)}`;
}

async function request<T>(
  url: string,
  options: RequestInit = {},
): Promise<T> {
  const response = await fetch(url, {
    ...options,
    headers: {
      Accept: "application/json",
      ...(options.body ? { "Content-Type": "application/json" } : {}),
      ...options.headers,
    },
  });

  if (!response.ok) {
    let message = `Request failed (${response.status})`;

    try {
      const body: unknown = await response.json();

      if (
        typeof body === "object" &&
        body !== null &&
        "detail" in body &&
        typeof body.detail === "string"
      ) {
        message = body.detail;
      }
    } catch {
      // Retain the safe fallback.
    }

    throw new Error(message);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return (await response.json()) as T;
}

export function getUpcomingInterviewAssessments(
  candidateId: string,
  signal?: AbortSignal,
): Promise<UpcomingInterviewAssessmentResponse> {
  return request(
    `${candidatePath(candidateId)}/interview-assessments/upcoming`,
    { signal },
  );
}

export function getInterviews(
  candidateId: string,
  applicationId: string,
  signal?: AbortSignal,
): Promise<InterviewRoundListResponse> {
  return request(
    `${applicationPath(candidateId, applicationId)}/interviews`,
    { signal },
  );
}

export function createInterview(
  candidateId: string,
  applicationId: string,
  data: InterviewRoundCreate,
): Promise<InterviewRound> {
  return request(
    `${applicationPath(candidateId, applicationId)}/interviews`,
    { method: "POST", body: JSON.stringify(data) },
  );
}

export function updateInterview(
  candidateId: string,
  applicationId: string,
  interviewId: string,
  data: InterviewRoundUpdate,
): Promise<InterviewRound> {
  return request(
    `${applicationPath(candidateId, applicationId)}/interviews/${encodeURIComponent(interviewId)}`,
    { method: "PATCH", body: JSON.stringify(data) },
  );
}

export function deleteInterview(
  candidateId: string,
  applicationId: string,
  interviewId: string,
): Promise<void> {
  return request(
    `${applicationPath(candidateId, applicationId)}/interviews/${encodeURIComponent(interviewId)}`,
    { method: "DELETE" },
  );
}

export function getAssessments(
  candidateId: string,
  applicationId: string,
  signal?: AbortSignal,
): Promise<TechnicalAssessmentListResponse> {
  return request(
    `${applicationPath(candidateId, applicationId)}/assessments`,
    { signal },
  );
}

export function createAssessment(
  candidateId: string,
  applicationId: string,
  data: TechnicalAssessmentCreate,
): Promise<TechnicalAssessment> {
  return request(
    `${applicationPath(candidateId, applicationId)}/assessments`,
    { method: "POST", body: JSON.stringify(data) },
  );
}

export function updateAssessment(
  candidateId: string,
  applicationId: string,
  assessmentId: string,
  data: TechnicalAssessmentUpdate,
): Promise<TechnicalAssessment> {
  return request(
    `${applicationPath(candidateId, applicationId)}/assessments/${encodeURIComponent(assessmentId)}`,
    { method: "PATCH", body: JSON.stringify(data) },
  );
}

export function deleteAssessment(
  candidateId: string,
  applicationId: string,
  assessmentId: string,
): Promise<void> {
  return request(
    `${applicationPath(candidateId, applicationId)}/assessments/${encodeURIComponent(assessmentId)}`,
    { method: "DELETE" },
  );
}
