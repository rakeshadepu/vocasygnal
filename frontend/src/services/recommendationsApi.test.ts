
import { afterEach, describe, expect, it, vi } from "vitest";
import {
  deleteRecommendationFeedback,
  getCandidateRecommendations,
  getRecommendationExplanation,
  getRecommendationFeedback,
  setRecommendationFeedback,
} from "./recommendationsApi";

afterEach(() => {
  vi.unstubAllGlobals();
});

function mockFetchResponse(data: unknown, status = 200) {
  const fetchMock = vi.fn().mockResolvedValue(
    new Response(JSON.stringify(data), {
      status,
      headers: { "Content-Type": "application/json" },
    }),
  );

  vi.stubGlobal("fetch", fetchMock);

  return fetchMock;
}

describe("recommendationsApi", () => {
  describe("getCandidateRecommendations", () => {
    it("fetches personalized recommendations successfully", async () => {
      const recommendations = {
        candidate_id: "candidate-123",
        candidate_skills: ["Python", "SQL"],
        total: 1,
        page: 1,
        page_size: 20,
        total_pages: 1,
        items: [],
      };

      const fetchMock = mockFetchResponse(recommendations);

      const result = await getCandidateRecommendations("candidate-123");

      expect(result).toEqual(recommendations);
      expect(fetchMock).toHaveBeenCalledWith(
        "http://localhost:8000/api/v1/candidates/candidate-123/recommendations?page=1&page_size=20",
        expect.objectContaining({
          method: "GET",
          headers: { Accept: "application/json" },
        }),
      );
    });

    it("includes all supplied filters and pagination", async () => {
      const fetchMock = mockFetchResponse({ items: [] });

      await getCandidateRecommendations("candidate-123", {
        location: "Berlin",
        employment_type: "Working Student",
        min_match: 70,
        page: 2,
        page_size: 10,
      });

      expect(fetchMock).toHaveBeenCalledWith(
        "http://localhost:8000/api/v1/candidates/candidate-123/recommendations?location=Berlin&employment_type=Working+Student&min_match=70&page=2&page_size=10",
        expect.objectContaining({ method: "GET" }),
      );
    });

    it("omits empty optional filters", async () => {
      const fetchMock = mockFetchResponse({ items: [] });

      await getCandidateRecommendations("candidate-123", {
        location: " ",
        employment_type: "",
      });

      expect(fetchMock).toHaveBeenCalledWith(
        expect.stringContaining("?page=1&page_size=20"),
        expect.any(Object),
      );
    });

    it("encodes candidate IDs", async () => {
      const fetchMock = mockFetchResponse({ items: [] });

      await getCandidateRecommendations("candidate 123");

      expect(fetchMock).toHaveBeenCalledWith(
        expect.stringContaining("candidate%20123"),
        expect.any(Object),
      );
    });

    it("passes an AbortSignal", async () => {
      const fetchMock = mockFetchResponse({ items: [] });
      const controller = new AbortController();

      await getCandidateRecommendations(
        "candidate-123",
        {},
        controller.signal,
      );

      expect(fetchMock).toHaveBeenCalledWith(
        expect.any(String),
        expect.objectContaining({ signal: controller.signal }),
      );
    });
  });

  describe("getRecommendationExplanation", () => {
    it("fetches a recommendation explanation", async () => {
      const explanation = {
        candidate_id: "candidate-123",
        job: { id: "job-123", title: "Python Developer" },
        match_percentage: 85,
        personalization_score: 90,
        summary: "Strong match",
        matched_skills: ["Python"],
        missing_skills: ["Docker"],
        skill_score_breakdown: [],
        scoring_method: "weighted",
        personalization: {
          feedback_status: null,
          feedback_boost: 0,
          base_match_score: 85,
          final_personalization_score: 90,
          reason: null,
          excluded_from_recommendations: false,
          exclusion_reason: null,
        },
      };

      const fetchMock = mockFetchResponse(explanation);

      const result = await getRecommendationExplanation(
        "candidate-123",
        "job-123",
      );

      expect(result).toEqual(explanation);
      expect(fetchMock).toHaveBeenCalledWith(
        "http://localhost:8000/api/v1/candidates/candidate-123/recommendations/job-123/explanation",
        expect.objectContaining({ method: "GET" }),
      );
    });
  });

  describe("recommendation feedback", () => {
    it("sets feedback using a PUT request", async () => {
      const feedback = {
        id: "feedback-123",
        candidate_id: "candidate-123",
        job_id: "job-123",
        status: "interested",
        created_at: "2026-12-11T10:00:00Z",
        updated_at: "2026-12-11T10:00:00Z",
      };

      const fetchMock = mockFetchResponse(feedback);

      const result = await setRecommendationFeedback(
        "candidate-123",
        "job-123",
        "interested",
      );

      expect(result).toEqual(feedback);
      expect(fetchMock).toHaveBeenCalledWith(
        "http://localhost:8000/api/v1/candidates/candidate-123/feedback/job-123",
        expect.objectContaining({
          method: "PUT",
          headers: {
            Accept: "application/json",
            "Content-Type": "application/json",
          },
          body: JSON.stringify({ status: "interested" }),
        }),
      );
    });

    it("fetches paginated feedback", async () => {
      const feedback = {
        items: [],
        total: 0,
        page: 2,
        page_size: 10,
      };

      const fetchMock = mockFetchResponse(feedback);

      const result = await getRecommendationFeedback(
        "candidate-123",
        2,
        10,
      );

      expect(result).toEqual(feedback);
      expect(fetchMock).toHaveBeenCalledWith(
        "http://localhost:8000/api/v1/candidates/candidate-123/feedback?page=2&page_size=10",
        expect.objectContaining({ method: "GET" }),
      );
    });

    it("deletes feedback using a DELETE request", async () => {
      const fetchMock = vi.fn().mockResolvedValue(
        new Response(null, { status: 204 }),
      );

      vi.stubGlobal("fetch", fetchMock);

      await expect(
        deleteRecommendationFeedback("candidate-123", "job-123"),
      ).resolves.toBeUndefined();

      expect(fetchMock).toHaveBeenCalledWith(
        "http://localhost:8000/api/v1/candidates/candidate-123/feedback/job-123",
        expect.objectContaining({ method: "DELETE" }),
      );
    });
  });

  describe("request handling", () => {
    it("throws the API detail message when a request fails", async () => {
      const fetchMock = vi.fn().mockResolvedValue(
        new Response(JSON.stringify({ detail: "Candidate not found" }), {
          status: 404,
          headers: { "Content-Type": "application/json" },
        }),
      );

      vi.stubGlobal("fetch", fetchMock);

      await expect(
        getCandidateRecommendations("unknown-candidate"),
      ).rejects.toThrow("Candidate not found");
    });

    it("uses a default error message for non-JSON responses", async () => {
      const fetchMock = vi.fn().mockResolvedValue(
        new Response("Internal Server Error", { status: 500 }),
      );

      vi.stubGlobal("fetch", fetchMock);

      await expect(
        getCandidateRecommendations("candidate-123"),
      ).rejects.toThrow("Request failed (500)");
    });

    it("propagates network errors", async () => {
      const fetchMock = vi
        .fn()
        .mockRejectedValue(new Error("Network connection failed"));

      vi.stubGlobal("fetch", fetchMock);

      await expect(
        getCandidateRecommendations("candidate-123"),
      ).rejects.toThrow("Network connection failed");
    });
  });
});
