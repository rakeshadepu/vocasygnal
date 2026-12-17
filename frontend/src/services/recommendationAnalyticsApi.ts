
export interface RecommendationEvaluation {
  candidate_id: string;
  k: number;
  recommendations_evaluated: number;
  relevant_feedback_count: number;
  precision_at_k: number;
  recall_at_k: number;
  ndcg_at_k: number;
}

export type AnalyticsFeedbackStatus =
  | "interested"
  | "not_interested"
  | "saved"
  | "applied";

export interface AnalyticsFeedback {
  id: string;
  candidate_id: string;
  job_id: string;
  status: AnalyticsFeedbackStatus;
  created_at: string;
  updated_at: string;
}

interface FeedbackPage {
  items: AnalyticsFeedback[];
  total: number;
  page: number;
  page_size: number;
}

const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1"
).replace(/\/+$/, "");

async function request<T>(
  path: string,
  signal?: AbortSignal,
): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    method: "GET",
    headers: {
      Accept: "application/json",
    },
    signal,
  });

  if (!response.ok) {
    let message = `Request failed (${response.status}).`;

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
      // Keep the safe fallback message when the response is not JSON.
    }

    throw new Error(message);
  }

  return (await response.json()) as T;
}

function candidatePath(candidateId: string): string {
  return `/candidates/${encodeURIComponent(candidateId)}`;
}

export function getRecommendationEvaluation(
  candidateId: string,
  k = 10,
  signal?: AbortSignal,
): Promise<RecommendationEvaluation> {
  const query = new URLSearchParams({ k: String(k) });

  return request<RecommendationEvaluation>(
    `${candidatePath(candidateId)}/recommendations/evaluation?${query}`,
    signal,
  );
}

async function getFeedbackPage(
  candidateId: string,
  page: number,
  pageSize: number,
  signal?: AbortSignal,
): Promise<FeedbackPage> {
  const query = new URLSearchParams({
    page: String(page),
    page_size: String(pageSize),
  });

  return request<FeedbackPage>(
    `${candidatePath(candidateId)}/feedback?${query}`,
    signal,
  );
}

/**
 * Loads all feedback records so the distribution is not limited
 * to the first page of results.
 */
export async function getAllRecommendationFeedback(
  candidateId: string,
  signal?: AbortSignal,
): Promise<AnalyticsFeedback[]> {
  const pageSize = 100;
  const firstPage = await getFeedbackPage(
    candidateId,
    1,
    pageSize,
    signal,
  );

  const feedback = [...firstPage.items];
  const totalPages = Math.ceil(firstPage.total / pageSize);

  if (totalPages <= 1) {
    return feedback;
  }

  const remainingPages = await Promise.all(
    Array.from({ length: totalPages - 1 }, (_, index) =>
      getFeedbackPage(candidateId, index + 2, pageSize, signal),
    ),
  );

  for (const page of remainingPages) {
    feedback.push(...page.items);
  }

  return feedback;
}
