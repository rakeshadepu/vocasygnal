
import type {
  CandidateRecommendationsResponse,
  FeedbackStatus,
  RecommendationExplanation,
  RecommendationFeedback,
  RecommendationFeedbackListResponse,
  RecommendationFilters,
} from "../types/recommendations";

const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1"
).replace(/\/+$/, "");

async function request<T>(
  path: string,
  options: RequestInit = {},
): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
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
      const errorData: { detail?: string } = await response.json();

      if (typeof errorData.detail === "string") {
        message = errorData.detail;
      }
    } catch {
      // Keep the default error message.
    }

    throw new Error(message);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return (await response.json()) as T;
}

function candidatePath(candidateId: string): string {
  return `/candidates/${encodeURIComponent(candidateId)}`;
}

export function getCandidateRecommendations(
  candidateId: string,
  filters: RecommendationFilters = {},
  signal?: AbortSignal,
): Promise<CandidateRecommendationsResponse> {
  const params = new URLSearchParams();

  if (filters.location?.trim()) {
    params.set("location", filters.location.trim());
  }

  if (filters.employment_type?.trim()) {
    params.set("employment_type", filters.employment_type.trim());
  }

  if (filters.min_match !== undefined) {
    params.set("min_match", String(filters.min_match));
  }

  if (filters.sort_by && filters.sort_by !== "relevance") {
    params.set("sort_by", filters.sort_by);
  }

  params.set("page", String(filters.page ?? 1));
  params.set("page_size", String(filters.page_size ?? 20));

  return request(
    `${candidatePath(candidateId)}/recommendations?${params.toString()}`,
    { method: "GET", signal },
  );
}

export function getRecommendationExplanation(
  candidateId: string,
  jobId: string,
  signal?: AbortSignal,
): Promise<RecommendationExplanation> {
  return request(
    `${candidatePath(candidateId)}/recommendations/${encodeURIComponent(jobId)}/explanation`,
    { method: "GET", signal },
  );
}

export function setRecommendationFeedback(
  candidateId: string,
  jobId: string,
  status: FeedbackStatus,
): Promise<RecommendationFeedback> {
  return request(
    `${candidatePath(candidateId)}/feedback/${encodeURIComponent(jobId)}`,
    {
      method: "PUT",
      body: JSON.stringify({ status }),
    },
  );
}

export function getRecommendationFeedback(
  candidateId: string,
  page = 1,
  pageSize = 20,
  signal?: AbortSignal,
): Promise<RecommendationFeedbackListResponse> {
  const params = new URLSearchParams({
    page: String(page),
    page_size: String(pageSize),
  });

  return request(
    `${candidatePath(candidateId)}/feedback?${params.toString()}`,
    { method: "GET", signal },
  );
}

export function deleteRecommendationFeedback(
  candidateId: string,
  jobId: string,
): Promise<void> {
  return request(
    `${candidatePath(candidateId)}/feedback/${encodeURIComponent(jobId)}`,
    { method: "DELETE" },
  );
}
