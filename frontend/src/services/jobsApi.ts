import type { CompanyDetails, JobDetails } from "../types/jobs";

const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1"
).replace(/\/+$/, "");

async function request<T>(
  path: string,
  signal?: AbortSignal,
): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    method: "GET",
    signal,
    headers: {
      Accept: "application/json",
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
      // Retain the default error message.
    }

    throw new Error(message);
  }

  return (await response.json()) as T;
}

export function getJob(
  jobId: string,
  signal?: AbortSignal,
): Promise<JobDetails> {
  return request(`/jobs/${encodeURIComponent(jobId)}`, signal);
}

export function getCompany(
  companyId: string,
  signal?: AbortSignal,
): Promise<CompanyDetails> {
  return request(`/companies/${encodeURIComponent(companyId)}`, signal);
}