
import { afterEach, describe, expect, it, vi } from "vitest";
import {
  getApplicationFollowUps,
  getApplicationInsights,
  getApplicationStatusHistory,
} from "./applicationInsightsApi";

const candidateId = "candidate-123";
const applicationId = "application-456";

function mockFetch(data: unknown, ok = true, status = 200) {
  const fetchMock = vi.fn().mockResolvedValue({
    ok,
    status,
    json: vi.fn().mockResolvedValue(data),
  });

  vi.stubGlobal("fetch", fetchMock);

  return fetchMock;
}

afterEach(() => {
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});

describe("applicationInsightsApi", () => {
  it("fetches application insights for a candidate", async () => {
    const responseData = {
      total_applications: 12,
      active_applications: 9,
      interview_count: 3,
      offer_count: 1,
      rejected_count: 2,
      overdue_follow_ups: 2,
      upcoming_follow_ups: 3,
      status_counts: {
        applied: 4,
        assessment: 2,
        interview: 3,
        offer: 1,
        rejected: 2,
        withdrawn: 0,
      },
      offer_rate: 1 / 12,
      interview_progression_rate: 4 / 12,
      offer_rate_denominator: "total applications",
      interview_progression_denominator: "total applications",
    };

    const fetchMock = mockFetch(responseData);

    const result = await getApplicationInsights(candidateId);

    expect(result).toEqual(responseData);
    expect(fetchMock).toHaveBeenCalledOnce();
    expect(fetchMock.mock.calls[0][0]).toContain(
      `/candidates/${candidateId}/application-insights`,
    );
  });

  it("fetches follow-ups with the supplied filters", async () => {
    const responseData = {
      items: [],
      total: 0,
      page: 2,
      page_size: 10,
      total_pages: 0,
      kind: "overdue",
      start_date: "2026-12-01",
      end_date: "2026-12-17",
    };

    const fetchMock = mockFetch(responseData);

    const result = await getApplicationFollowUps(candidateId, {
      kind: "overdue",
      start_date: "2026-12-01",
      end_date: "2026-12-17",
      page: 2,
      page_size: 10,
      descending: true,
    });

    expect(result).toEqual(responseData);

    const requestedUrl = new URL(fetchMock.mock.calls[0][0] as string);

    expect(requestedUrl.pathname).toContain(
      `/candidates/${candidateId}/application-insights/follow-ups`,
    );
    expect(requestedUrl.searchParams.get("kind")).toBe("overdue");
    expect(requestedUrl.searchParams.get("start_date")).toBe("2026-12-01");
    expect(requestedUrl.searchParams.get("end_date")).toBe("2026-12-17");
    expect(requestedUrl.searchParams.get("page")).toBe("2");
    expect(requestedUrl.searchParams.get("page_size")).toBe("10");
    expect(requestedUrl.searchParams.get("descending")).toBe("true");
  });

  it("fetches status history for a specific application", async () => {
    const responseData = {
      items: [
        {
          id: "history-1",
          application_id: applicationId,
          previous_status: null,
          new_status: "applied",
          created_at: "2026-12-17T10:00:00Z",
        },
      ],
      total: 1,
    };

    const fetchMock = mockFetch(responseData);

    const result = await getApplicationStatusHistory(
      candidateId,
      applicationId,
    );

    expect(result).toEqual(responseData);
    expect(fetchMock.mock.calls[0][0]).toContain(
      `/candidates/${candidateId}/applications/${applicationId}/history`,
    );
  });

  it("passes an abort signal to the request", async () => {
    const fetchMock = mockFetch({ items: [], total: 0 });
    const controller = new AbortController();

    await getApplicationStatusHistory(
      candidateId,
      applicationId,
      controller.signal,
    );

    expect(fetchMock.mock.calls[0][1]).toMatchObject({
      signal: controller.signal,
    });
  });

  it("throws the API error detail when a request fails", async () => {
    mockFetch({ detail: "Candidate not found" }, false, 404);

    await expect(
      getApplicationInsights(candidateId),
    ).rejects.toThrow("Candidate not found");
  });

  it("uses a fallback error when the response has no detail", async () => {
    mockFetch({}, false, 500);

    await expect(
      getApplicationInsights(candidateId),
    ).rejects.toThrow("Request failed (500)");
  });
});
