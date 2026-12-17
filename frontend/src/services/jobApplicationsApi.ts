
import type {
  ApplicationFilters,
  JobApplication,
  JobApplicationCreate,
  JobApplicationListResponse,
  JobApplicationUpdate,
} from "../types/jobApplications";

const API_BASE =
  import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1";

function candidatePath(candidateId: string): string {
  return `${API_BASE}/candidates/${encodeURIComponent(candidateId)}/applications`;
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
      // Keep the safe fallback message.
    }

    throw new Error(message);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return (await response.json()) as T;
}

export function getApplications(
  candidateId: string,
  filters: ApplicationFilters = {},
  signal?: AbortSignal,
): Promise<JobApplicationListResponse> {
  const params = new URLSearchParams();

  if (filters.status) params.set("status", filters.status);
  if (filters.search?.trim()) params.set("search", filters.search.trim());

  params.set("sort_by", filters.sort_by ?? "application_date");
  params.set(
    "descending",
    String(filters.descending ?? true),
  );
  params.set("page", String(filters.page ?? 1));
  params.set("page_size", String(filters.page_size ?? 20));

  return request<JobApplicationListResponse>(
    `${candidatePath(candidateId)}?${params.toString()}`,
    { signal },
  );
}

export function getApplication(
  candidateId: string,
  applicationId: string,
  signal?: AbortSignal,
): Promise<JobApplication> {
  return request<JobApplication>(
    `${candidatePath(candidateId)}/${encodeURIComponent(applicationId)}`,
    { signal },
  );
}

export function createApplication(
  candidateId: string,
  data: JobApplicationCreate,
): Promise<JobApplication> {
  return request<JobApplication>(candidatePath(candidateId), {
    method: "POST",
    body: JSON.stringify(data),
  });
}

export function updateApplication(
  candidateId: string,
  applicationId: string,
  data: JobApplicationUpdate,
): Promise<JobApplication> {
  return request<JobApplication>(
    `${candidatePath(candidateId)}/${encodeURIComponent(applicationId)}`,
    {
      method: "PATCH",
      body: JSON.stringify(data),
    },
  );
}

export function deleteApplication(
  candidateId: string,
  applicationId: string,
): Promise<void> {
  return request<void>(
    `${candidatePath(candidateId)}/${encodeURIComponent(applicationId)}`,
    { method: "DELETE" },
  );
}
