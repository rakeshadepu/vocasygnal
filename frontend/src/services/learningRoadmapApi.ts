import type {
  LearningGoal,
  LearningMilestone,
  LearningMilestoneCreate,
  LearningResource,
  LearningResourceCreate,
  LearningResourceFilters,
  LearningResourceProgressResponse,
  LearningResourceRecommendationResponse,
  LearningRoadmapResponse,
  LearningStatus,
} from "../types/learningRoadmap";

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
      // Retain the default message for non-JSON responses.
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

function goalPath(candidateId: string, goalId: string): string {
  return `${candidatePath(candidateId)}/learning-roadmap/${encodeURIComponent(goalId)}`;
}

export function getLearningRoadmap(
  candidateId: string,
  signal?: AbortSignal,
): Promise<LearningRoadmapResponse> {
  return request(
    `${candidatePath(candidateId)}/learning-roadmap`,
    { method: "GET", signal },
  );
}

export function generateLearningRoadmap(
  candidateId: string,
  signal?: AbortSignal,
): Promise<LearningRoadmapResponse> {
  return request(
    `${candidatePath(candidateId)}/learning-roadmap/generate`,
    { method: "POST", signal },
  );
}

export function updateLearningGoalStatus(
  candidateId: string,
  goalId: string,
  status: LearningStatus,
): Promise<LearningGoal> {
  return request(goalPath(candidateId, goalId), {
    method: "PATCH",
    body: JSON.stringify({ status }),
  });
}

export function getLearningMilestones(
  candidateId: string,
  goalId: string,
  signal?: AbortSignal,
): Promise<LearningMilestone[]> {
  return request(`${goalPath(candidateId, goalId)}/milestones`, {
    method: "GET",
    signal,
  });
}

export function createLearningMilestone(
  candidateId: string,
  goalId: string,
  payload: LearningMilestoneCreate,
): Promise<LearningMilestone> {
  return request(`${goalPath(candidateId, goalId)}/milestones`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function updateLearningMilestoneStatus(
  candidateId: string,
  goalId: string,
  milestoneId: string,
  status: LearningStatus,
): Promise<LearningMilestone> {
  return request(
    `${goalPath(candidateId, goalId)}/milestones/${encodeURIComponent(milestoneId)}`,
    {
      method: "PATCH",
      body: JSON.stringify({ status }),
    },
  );
}

export function getRecommendedLearningResources(
  candidateId: string,
  goalId: string,
  signal?: AbortSignal,
): Promise<LearningResourceRecommendationResponse> {
  return request(`${goalPath(candidateId, goalId)}/resources`, {
    method: "GET",
    signal,
  });
}

export function updateLearningResourceProgress(
  candidateId: string,
  goalId: string,
  resourceId: string,
  status: LearningStatus,
): Promise<LearningResourceProgressResponse> {
  return request(
    `${goalPath(candidateId, goalId)}/resources/${encodeURIComponent(resourceId)}`,
    {
      method: "PUT",
      body: JSON.stringify({ status }),
    },
  );
}

export function getLearningResourceCatalog(
  filters: LearningResourceFilters = {},
  signal?: AbortSignal,
): Promise<LearningResource[]> {
  const params = new URLSearchParams();

  if (filters.resource_type) {
    params.set("resource_type", filters.resource_type);
  }

  if (filters.difficulty) {
    params.set("difficulty", filters.difficulty);
  }

  if (filters.cost_type) {
    params.set("cost_type", filters.cost_type);
  }

  const query = params.toString();

  return request(
    `/learning-resources${query ? `?${query}` : ""}`,
    { method: "GET", signal },
  );
}

export function createLearningResource(
  payload: LearningResourceCreate,
): Promise<LearningResource> {
  return request("/learning-resources", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}
