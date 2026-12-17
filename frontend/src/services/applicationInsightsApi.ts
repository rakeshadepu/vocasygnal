import type {
  ApplicationInsights,
  ApplicationStatusHistoryListResponse,
  FollowUpFilters,
  FollowUpListResponse,
} from "../types/applicationInsights";

const API_BASE =
  import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1";

function candidatePath(candidateId: string): string {
  return `/candidates/${encodeURIComponent(candidateId)}`;
}

async function request<T>(
  path: string,
  signal?: AbortSignal,
): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    method: "GET",
    headers: { Accept: "application/json" },
    signal,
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
      // Keep the safe fallback message.
    }

    throw new Error(message);
  }

  return (await response.json()) as T;
}

export function getApplicationInsights(
  candidateId: string,
  signal?: AbortSignal,
): Promise<ApplicationInsights> {
  return request<ApplicationInsights>(
    `${candidatePath(candidateId)}/application-insights`,
    signal,
  );
}

export function getApplicationFollowUps(
  candidateId: string,
  filters: FollowUpFilters = {},
  signal?: AbortSignal,
): Promise<FollowUpListResponse> {
  const params = new URLSearchParams();

  if (filters.kind) params.set("kind", filters.kind);
  if (filters.start_date) params.set("start_date", filters.start_date);
  if (filters.end_date) params.set("end_date", filters.end_date);
  params.set("page", String(filters.page ?? 1));
  params.set("page_size", String(filters.page_size ?? 10));
  params.set("descending", String(filters.descending ?? false));

  return request<FollowUpListResponse>(
    `${candidatePath(candidateId)}/application-insights/follow-ups?${params.toString()}`,
    signal,
  );
}

export function getApplicationStatusHistory(
  candidateId: string,
  applicationId: string,
  signal?: AbortSignal,
): Promise<ApplicationStatusHistoryListResponse> {
  return request<ApplicationStatusHistoryListResponse>(
    `${candidatePath(candidateId)}/applications/${encodeURIComponent(applicationId)}/history`,
    signal,
  );
}