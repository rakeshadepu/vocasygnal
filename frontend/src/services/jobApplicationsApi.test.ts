
import { afterEach, describe, expect, it, vi } from "vitest";
import {
  createApplication,
  deleteApplication,
  getApplications,
  updateApplication,
} from "./jobApplicationsApi";

afterEach(() => {
  vi.restoreAllMocks();
});

const candidateId = "candidate-123";
const applicationId = "application-456";

describe("jobApplicationsApi", () => {
  it("requests applications with filters and pagination", async () => {
    const response = {
      items: [],
      total: 0,
      page: 1,
      page_size: 20,
      total_pages: 0,
    };

    const fetchMock = vi.spyOn(globalThis, "fetch").mockResolvedValue(
      new Response(JSON.stringify(response), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      }),
    );

    await getApplications(candidateId, {
      status: "interview",
      search: "Data Scientist",
      page: 2,
      page_size: 20,
    });

    const [url] = fetchMock.mock.calls[0];
    const parsedUrl = new URL(String(url));

    expect(parsedUrl.pathname).toContain(
      `/candidates/${candidateId}/applications`,
    );
    expect(parsedUrl.searchParams.get("status")).toBe("interview");
    expect(parsedUrl.searchParams.get("search")).toBe("Data Scientist");
    expect(parsedUrl.searchParams.get("page")).toBe("2");
  });

  it("creates an application", async () => {
    const payload = {
      job_id: "job-123",
      status: "applied" as const,
      application_date: "2026-12-17",
      follow_up_date: null,
      notes: null,
    };

    const response = { id: applicationId, ...payload };

    const fetchMock = vi.spyOn(globalThis, "fetch").mockResolvedValue(
      new Response(JSON.stringify(response), { status: 201 }),
    );

    await createApplication(candidateId, payload);

    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining(`/candidates/${candidateId}/applications`),
      expect.objectContaining({
        method: "POST",
        body: JSON.stringify(payload),
      }),
    );
  });

  it("updates an application", async () => {
    const payload = { status: "interview" as const };

    const fetchMock = vi.spyOn(globalThis, "fetch").mockResolvedValue(
      new Response(JSON.stringify({ id: applicationId, ...payload }), {
        status: 200,
      }),
    );

    await updateApplication(candidateId, applicationId, payload);

    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining(
        `/candidates/${candidateId}/applications/${applicationId}`,
      ),
      expect.objectContaining({
        method: "PATCH",
        body: JSON.stringify(payload),
      }),
    );
  });

  it("deletes an application", async () => {
    const fetchMock = vi.spyOn(globalThis, "fetch").mockResolvedValue(
      new Response(null, { status: 204 }),
    );

    await expect(
      deleteApplication(candidateId, applicationId),
    ).resolves.toBeUndefined();

    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining(
        `/candidates/${candidateId}/applications/${applicationId}`,
      ),
      expect.objectContaining({ method: "DELETE" }),
    );
  });

  it("returns useful API error messages", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValue(
      new Response(JSON.stringify({ detail: "Application already exists" }), {
        status: 409,
      }),
    );

    await expect(
      createApplication(candidateId, {
        job_id: "job-123",
        status: "applied",
        application_date: "2026-12-17",
        follow_up_date: null,
        notes: null,
      }),
    ).rejects.toThrow("Application already exists");
  });
});
