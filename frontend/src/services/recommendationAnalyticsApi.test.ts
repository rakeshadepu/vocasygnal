
import { afterEach, describe, expect, it, vi } from "vitest";
import {
  getAllRecommendationFeedback,
  getRecommendationEvaluation,
} from "./recommendationAnalyticsApi";

describe("recommendationAnalyticsApi", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
    vi.restoreAllMocks();
  });

  it("requests recommendation evaluation with the selected K", async () => {
    const evaluation = {
      candidate_id: "candidate-123",
      k: 20,
      recommendations_evaluated: 20,
      relevant_feedback_count: 5,
      precision_at_k: 0.25,
      recall_at_k: 0.8,
      ndcg_at_k: 0.7,
    };

    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => evaluation,
    });

    vi.stubGlobal("fetch", fetchMock);

    const result = await getRecommendationEvaluation(
      "candidate-123",
      20,
    );

    expect(result).toEqual(evaluation);
    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining(
        "/candidates/candidate-123/recommendations/evaluation?k=20",
      ),
      expect.objectContaining({
        method: "GET",
        headers: { Accept: "application/json" },
      }),
    );
  });

  it("loads feedback from all available pages", async () => {
    const firstPage = {
      items: Array.from({ length: 100 }, (_, index) => ({
        id: `feedback-${index}`,
        candidate_id: "candidate-123",
        job_id: `job-${index}`,
        status: "saved",
        created_at: "2026-12-01T10:00:00Z",
        updated_at: "2026-12-01T10:00:00Z",
      })),
      total: 125,
      page: 1,
      page_size: 100,
    };

    const secondPage = {
      items: [
        {
          id: "feedback-100",
          candidate_id: "candidate-123",
          job_id: "job-100",
          status: "interested",
          created_at: "2026-12-02T10:00:00Z",
          updated_at: "2026-12-02T10:00:00Z",
        },
        ...Array.from({ length: 24 }, (_, index) => ({
          id: `feedback-${index + 101}`,
          candidate_id: "candidate-123",
          job_id: `job-${index + 101}`,
          status: "saved",
          created_at: "2026-12-02T10:00:00Z",
          updated_at: "2026-12-02T10:00:00Z",
        })),
      ],
      total: 125,
      page: 2,
      page_size: 100,
    };

    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce({
        ok: true,
        json: async () => firstPage,
      })
      .mockResolvedValueOnce({
        ok: true,
        json: async () => secondPage,
      });

    vi.stubGlobal("fetch", fetchMock);

    const result = await getAllRecommendationFeedback("candidate-123");

    expect(result).toHaveLength(125);
    expect(fetchMock).toHaveBeenCalledTimes(2);
    expect(fetchMock).toHaveBeenNthCalledWith(
      2,
      expect.stringContaining("page=2"),
      expect.any(Object),
    );
  });

  it("throws a useful API error when the request fails", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: false,
      status: 422,
      json: async () => ({ detail: "Candidate has no recognized skills." }),
    });

    vi.stubGlobal("fetch", fetchMock);

    await expect(
      getRecommendationEvaluation("candidate-123"),
    ).rejects.toThrow("Candidate has no recognized skills.");
  });
});
