
import { afterEach, describe, expect, it, vi } from "vitest";
import {
  createLearningMilestone,
  createLearningResource,
  generateLearningRoadmap,
  getLearningMilestones,
  getLearningResourceCatalog,
  getLearningRoadmap,
  getRecommendedLearningResources,
  updateLearningGoalStatus,
  updateLearningMilestoneStatus,
  updateLearningResourceProgress,
} from "./learningRoadmapApi";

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

describe("learningRoadmapApi", () => {
  describe("getLearningRoadmap", () => {
    it("fetches a candidate roadmap successfully", async () => {
      const roadmap = {
        candidate_id: "candidate-123",
        total_goals: 1,
        goals: [],
      };

      const fetchMock = mockFetchResponse(roadmap);

      const result = await getLearningRoadmap("candidate-123");

      expect(result).toEqual(roadmap);
      expect(fetchMock).toHaveBeenCalledWith(
        "http://localhost:8000/api/v1/candidates/candidate-123/learning-roadmap",
        expect.objectContaining({
          method: "GET",
          headers: { Accept: "application/json" },
        }),
      );
    });

    it("encodes candidate IDs in the request URL", async () => {
      const fetchMock = mockFetchResponse({ goals: [] });

      await getLearningRoadmap("candidate 123");

      expect(fetchMock).toHaveBeenCalledWith(
        expect.stringContaining("candidate%20123"),
        expect.any(Object),
      );
    });
  });

  describe("generateLearningRoadmap", () => {
    it("sends a POST request to generate a roadmap", async () => {
      const fetchMock = mockFetchResponse({ goals: [] });

      await generateLearningRoadmap("candidate-123");

      expect(fetchMock).toHaveBeenCalledWith(
        "http://localhost:8000/api/v1/candidates/candidate-123/learning-roadmap/generate",
        expect.objectContaining({
          method: "POST",
          headers: { Accept: "application/json" },
        }),
      );
    });
  });

  describe("updateLearningGoalStatus", () => {
    it("updates a goal status with a PATCH request", async () => {
      const goal = { id: "goal-123", status: "in_progress" };
      const fetchMock = mockFetchResponse(goal);

      const result = await updateLearningGoalStatus(
        "candidate-123",
        "goal-123",
        "in_progress",
      );

      expect(result).toEqual(goal);
      expect(fetchMock).toHaveBeenCalledWith(
        "http://localhost:8000/api/v1/candidates/candidate-123/learning-roadmap/goal-123",
        expect.objectContaining({
          method: "PATCH",
          headers: {
            Accept: "application/json",
            "Content-Type": "application/json",
          },
          body: JSON.stringify({ status: "in_progress" }),
        }),
      );
    });
  });

  describe("learning milestones", () => {
    it("fetches milestones for a goal", async () => {
      const milestones = [{ id: "milestone-123", title: "Learn Python" }];
      const fetchMock = mockFetchResponse(milestones);

      const result = await getLearningMilestones(
        "candidate-123",
        "goal-123",
      );

      expect(result).toEqual(milestones);
      expect(fetchMock).toHaveBeenCalledWith(
        "http://localhost:8000/api/v1/candidates/candidate-123/learning-roadmap/goal-123/milestones",
        expect.objectContaining({ method: "GET" }),
      );
    });

    it("creates a milestone with the supplied payload", async () => {
      const payload = {
        title: "Complete Python course",
        description: "Finish the beginner course",
        estimated_hours: 12,
      };

      const milestone = { id: "milestone-123", ...payload };
      const fetchMock = mockFetchResponse(milestone, 201);

      const result = await createLearningMilestone(
        "candidate-123",
        "goal-123",
        payload,
      );

      expect(result).toEqual(milestone);
      expect(fetchMock).toHaveBeenCalledWith(
        expect.stringContaining("/milestones"),
        expect.objectContaining({
          method: "POST",
          body: JSON.stringify(payload),
          headers: {
            Accept: "application/json",
            "Content-Type": "application/json",
          },
        }),
      );
    });

    it("updates a milestone status", async () => {
      const milestone = { id: "milestone-123", status: "completed" };
      const fetchMock = mockFetchResponse(milestone);

      await updateLearningMilestoneStatus(
        "candidate-123",
        "goal-123",
        "milestone-123",
        "completed",
      );

      expect(fetchMock).toHaveBeenCalledWith(
        "http://localhost:8000/api/v1/candidates/candidate-123/learning-roadmap/goal-123/milestones/milestone-123",
        expect.objectContaining({
          method: "PATCH",
          body: JSON.stringify({ status: "completed" }),
        }),
      );
    });
  });

  describe("learning resources", () => {
    it("fetches recommended resources for a goal", async () => {
      const recommendations = {
        candidate_id: "candidate-123",
        goal_id: "goal-123",
        total_resources: 0,
        resources: [],
      };

      const fetchMock = mockFetchResponse(recommendations);

      const result = await getRecommendedLearningResources(
        "candidate-123",
        "goal-123",
      );

      expect(result).toEqual(recommendations);
      expect(fetchMock).toHaveBeenCalledWith(
        "http://localhost:8000/api/v1/candidates/candidate-123/learning-roadmap/goal-123/resources",
        expect.objectContaining({ method: "GET" }),
      );
    });

    it("updates resource progress with a PUT request", async () => {
      const progress = {
        id: "progress-123",
        goal_id: "goal-123",
        resource_id: "resource-123",
        status: "in_progress",
      };

      const fetchMock = mockFetchResponse(progress);

      const result = await updateLearningResourceProgress(
        "candidate-123",
        "goal-123",
        "resource-123",
        "in_progress",
      );

      expect(result).toEqual(progress);
      expect(fetchMock).toHaveBeenCalledWith(
        "http://localhost:8000/api/v1/candidates/candidate-123/learning-roadmap/goal-123/resources/resource-123",
        expect.objectContaining({
          method: "PUT",
          body: JSON.stringify({ status: "in_progress" }),
        }),
      );
    });

    it("fetches the resource catalog with all supplied filters", async () => {
      const fetchMock = mockFetchResponse([]);

      await getLearningResourceCatalog({
        resource_type: "course",
        difficulty: "beginner",
        cost_type: "free",
      });

      expect(fetchMock).toHaveBeenCalledWith(
        "http://localhost:8000/api/v1/learning-resources?resource_type=course&difficulty=beginner&cost_type=free",
        expect.objectContaining({ method: "GET" }),
      );
    });

    it("fetches the resource catalog without empty filters", async () => {
      const fetchMock = mockFetchResponse([]);

      await getLearningResourceCatalog();

      expect(fetchMock).toHaveBeenCalledWith(
        "http://localhost:8000/api/v1/learning-resources",
        expect.objectContaining({ method: "GET" }),
      );
    });

    it("creates a resource with the supplied payload", async () => {
      const payload = {
        title: "Python Fundamentals",
        description: "A beginner course",
        url: "https://example.com/python",
        provider: "Example Academy",
        resource_type: "course" as const,
        difficulty: "beginner" as const,
        cost_type: "free" as const,
        estimated_hours: 10,
        skill_ids: ["skill-123"],
      };

      const resource = { id: "resource-123", ...payload };
      const fetchMock = mockFetchResponse(resource, 201);

      const result = await createLearningResource(payload);

      expect(result).toEqual(resource);
      expect(fetchMock).toHaveBeenCalledWith(
        "http://localhost:8000/api/v1/learning-resources",
        expect.objectContaining({
          method: "POST",
          body: JSON.stringify(payload),
        }),
      );
    });
  });

  describe("request handling", () => {
    it("passes an AbortSignal to fetch", async () => {
      const fetchMock = mockFetchResponse({ goals: [] });
      const controller = new AbortController();

      await getLearningRoadmap("candidate-123", controller.signal);

      expect(fetchMock).toHaveBeenCalledWith(
        expect.any(String),
        expect.objectContaining({ signal: controller.signal }),
      );
    });

    it("throws the API detail message when a request fails", async () => {
      const fetchMock = vi.fn().mockResolvedValue(
        new Response(JSON.stringify({ detail: "Candidate not found" }), {
          status: 404,
          headers: { "Content-Type": "application/json" },
        }),
      );

      vi.stubGlobal("fetch", fetchMock);

      await expect(
        getLearningRoadmap("unknown-candidate"),
      ).rejects.toThrow("Candidate not found");
    });

    it("uses a default error message for non-JSON error responses", async () => {
      const fetchMock = vi.fn().mockResolvedValue(
        new Response("Internal Server Error", { status: 500 }),
      );

      vi.stubGlobal("fetch", fetchMock);

      await expect(
        getLearningRoadmap("candidate-123"),
      ).rejects.toThrow("Request failed (500)");
    });

    it("propagates network errors", async () => {
      const fetchMock = vi
        .fn()
        .mockRejectedValue(new Error("Network connection failed"));

      vi.stubGlobal("fetch", fetchMock);

      await expect(
        getLearningRoadmap("candidate-123"),
      ).rejects.toThrow("Network connection failed");
    });
  });
});
