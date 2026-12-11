
import type { LearningProgressResponse } from '../types/learningProgress'

const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000/api/v1'
).replace(/\/+$/, '')

export async function getLearningProgress(
  candidateId: string,
  signal?: AbortSignal,
): Promise<LearningProgressResponse> {
  const response = await fetch(
    `${API_BASE_URL}/candidates/${encodeURIComponent(candidateId)}/learning-progress`,
    {
      method: 'GET',
      headers: {
        Accept: 'application/json',
      },
      signal,
    },
  )

  if (!response.ok) {
    let message = `Unable to load learning progress (${response.status})`

    try {
      const errorData: { detail?: string } = await response.json()

      if (errorData.detail) {
        message = errorData.detail
      }
    } catch {
      // Keep the default error message when the response is not JSON.
    }

    throw new Error(message)
  }

  return (await response.json()) as LearningProgressResponse
}
