
import { afterEach, describe, expect, it, vi } from "vitest";
import { getCompany, getJob } from "./jobsApi";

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

describe("jobsApi", () => {
  describe("getJob", () => {
    it("fetches job details successfully", async () => {
      const job = {
        id: "job-123",
        company_id: "company-123",
        title: "Python Developer",
        description: "Develop backend applications.",
        location: "Berlin",
        employment_type: "Working Student",
        source: "LinkedIn",
        external_id: "external-123",
        source_url: "https://example.com/job",
        posted_at: "2026-12-10T10:00:00Z",
        created_at: "2026-12-10T10:00:00Z",
      };

      const fetchMock = mockFetchResponse(job);

      const result = await getJob("job-123");

      expect(result).toEqual(job);
      expect(fetchMock).toHaveBeenCalledWith(
        "http://localhost:8000/api/v1/jobs/job-123",
        expect.objectContaining({
          method: "GET",
          headers: { Accept: "application/json" },
        }),
      );
    });

    it("encodes job IDs", async () => {
      const fetchMock = mockFetchResponse({ id: "job 123" });

      await getJob("job 123");

      expect(fetchMock).toHaveBeenCalledWith(
        expect.stringContaining("job%20123"),
        expect.any(Object),
      );
    });

    it("passes an AbortSignal", async () => {
      const fetchMock = mockFetchResponse({});
      const controller = new AbortController();

      await getJob("job-123", controller.signal);

      expect(fetchMock).toHaveBeenCalledWith(
        expect.any(String),
        expect.objectContaining({ signal: controller.signal }),
      );
    });

    it("throws a useful error for failed requests", async () => {
      mockFetchResponse({ detail: "Job not found" }, 404);

      await expect(getJob("missing-job")).rejects.toThrow("Job not found");
    });
  });

  describe("getCompany", () => {
    it("fetches company details successfully", async () => {
      const company = {
        id: "company-123",
        name: "Example Technologies",
        website: "https://example.com",
        industry: "Software",
        created_at: "2026-12-10T10:00:00Z",
      };

      const fetchMock = mockFetchResponse(company);

      const result = await getCompany("company-123");

      expect(result).toEqual(company);
      expect(fetchMock).toHaveBeenCalledWith(
        "http://localhost:8000/api/v1/companies/company-123",
        expect.objectContaining({
          method: "GET",
          headers: { Accept: "application/json" },
        }),
      );
    });

    it("encodes company IDs", async () => {
      const fetchMock = mockFetchResponse({ id: "company 123" });

      await getCompany("company 123");

      expect(fetchMock).toHaveBeenCalledWith(
        expect.stringContaining("company%20123"),
        expect.any(Object),
      );
    });

    it("throws a useful error for failed requests", async () => {
      mockFetchResponse({ detail: "Company not found" }, 404);

      await expect(getCompany("missing-company")).rejects.toThrow(
        "Company not found",
      );
    });
  });
});
