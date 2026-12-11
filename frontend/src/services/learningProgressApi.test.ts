
import { afterEach, describe, expect, it, vi } from 'vitest'
import { getLearningProgress } from './learningProgressApi'
import type { LearningProgressResponse } from '../types/learningProgress'

const mockProgress = {
  candidate_id: 'candidate-123',
  overview: {
    total_goals: 2,
    completed_goals: 1,
    in_progress_goals: 1,
    planned_goals: 0,
    completion_percentage: 50,
  },
  hours: {
    total_estimated_hours: 40,
    completed_hours: 20,
    remaining_hours: 20,
  },
  resources: {
    total_resources: 2,
    completed_resources: 1,
    in_progress_resources: 1,
    planned_resources: 0,
    completion_percentage: 50,
  },
  milestones: {
    total_milestones: 2,
    completed_milestones: 1,
    in_progress_milestones: 1,
    planned_milestones: 0,
    completion_percentage: 50,
  },
  milestone_hours: {
    total_estimated_hours: 20,
    completed_hours: 10,
    remaining_hours: 10,
    completion_percentage: 50,
  },
  skill_progress: [],
  recent_activity: [],
} satisfies LearningProgressResponse

afterEach(() => {
  vi.unstubAllGlobals()
})

describe('getLearningProgress', () => {
  it('fetches and returns learning progress successfully', async () => {
    const fetchMock = vi.fn().mockResolvedValue(
      new Response(JSON.stringify(mockProgress), {
        status: 200,
        headers: { 'Content-Type': 'application/json' },
      }),
    )

    vi.stubGlobal('fetch', fetchMock)

    const result = await getLearningProgress('candidate-123')

    expect(result).toEqual(mockProgress)
    expect(fetchMock).toHaveBeenCalledOnce()
  })

  it('uses the correct URL and GET request options', async () => {
    const fetchMock = vi.fn().mockResolvedValue(
      new Response(JSON.stringify(mockProgress), {
        status: 200,
        headers: { 'Content-Type': 'application/json' },
      }),
    )

    vi.stubGlobal('fetch', fetchMock)

    await getLearningProgress('candidate 123')

    expect(fetchMock).toHaveBeenCalledWith(
      'http://localhost:8000/api/v1/candidates/candidate%20123/learning-progress',
      expect.objectContaining({
        method: 'GET',
        headers: {
          Accept: 'application/json',
        },
      }),
    )
  })

  it('passes the supplied AbortSignal to fetch', async () => {
    const fetchMock = vi.fn().mockResolvedValue(
      new Response(JSON.stringify(mockProgress), {
        status: 200,
        headers: { 'Content-Type': 'application/json' },
      }),
    )

    vi.stubGlobal('fetch', fetchMock)

    const controller = new AbortController()

    await getLearningProgress('candidate-123', controller.signal)

    expect(fetchMock).toHaveBeenCalledWith(
      expect.any(String),
      expect.objectContaining({
        signal: controller.signal,
      }),
    )
  })

  it('throws the API detail message when the request fails', async () => {
    const fetchMock = vi.fn().mockResolvedValue(
      new Response(JSON.stringify({ detail: 'Candidate not found' }), {
        status: 404,
        headers: { 'Content-Type': 'application/json' },
      }),
    )

    vi.stubGlobal('fetch', fetchMock)

    await expect(getLearningProgress('unknown-candidate')).rejects.toThrow(
      'Candidate not found',
    )
  })

  it('uses a default message when the error response is not JSON', async () => {
    const fetchMock = vi.fn().mockResolvedValue(
      new Response('Internal Server Error', {
        status: 500,
      }),
    )

    vi.stubGlobal('fetch', fetchMock)

    await expect(getLearningProgress('candidate-123')).rejects.toThrow(
      'Unable to load learning progress (500)',
    )
  })

  it('uses a default message when the error response has no detail', async () => {
    const fetchMock = vi.fn().mockResolvedValue(
      new Response(JSON.stringify({ message: 'Something went wrong' }), {
        status: 400,
        headers: { 'Content-Type': 'application/json' },
      }),
    )

    vi.stubGlobal('fetch', fetchMock)

    await expect(getLearningProgress('candidate-123')).rejects.toThrow(
      'Unable to load learning progress (400)',
    )
  })

  it('propagates network errors', async () => {
    const fetchMock = vi
      .fn()
      .mockRejectedValue(new Error('Network connection failed'))

    vi.stubGlobal('fetch', fetchMock)

    await expect(getLearningProgress('candidate-123')).rejects.toThrow(
      'Network connection failed',
    )
  })

  it('propagates request cancellation', async () => {
    const fetchMock = vi.fn().mockRejectedValue(
      new DOMException('The operation was aborted', 'AbortError'),
    )

    vi.stubGlobal('fetch', fetchMock)

    const controller = new AbortController()
    controller.abort()

    await expect(
      getLearningProgress('candidate-123', controller.signal),
    ).rejects.toThrow('The operation was aborted')
  })
})
