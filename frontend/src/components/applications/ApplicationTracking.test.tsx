import { beforeEach, describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import ApplicationTracking from "./ApplicationTracking";
import * as api from "../../services/jobApplicationsApi";

vi.mock("../../services/jobApplicationsApi", () => ({
  getApplications: vi.fn(),
  createApplication: vi.fn(),
  updateApplication: vi.fn(),
  deleteApplication: vi.fn(),
}));

const mockApplication = {
  id: "application-1",
  candidate_id: "candidate-1",
  job_id: "job-1",
  status: "interview" as const,
  application_date: "2026-12-01",
  follow_up_date: "2026-12-20",
  notes: "Technical interview scheduled",
  created_at: "2026-12-01T10:00:00Z",
  updated_at: "2026-12-01T10:00:00Z",
  job: {
    id: "job-1",
    title: "Junior Data Scientist",
    location: "Berlin",
    employment_type: "Working Student",
    source_url: "https://example.com/job",
    company: {
      id: "company-1",
      name: "Example Company",
      website: null,
      industry: "Technology",
    },
  },
};

const mockResponse = {
  items: [mockApplication],
  total: 1,
  page: 1,
  page_size: 20,
  total_pages: 1,
};

describe("ApplicationTracking", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(api.getApplications).mockResolvedValue(mockResponse);
  });

  it("loads and displays applications", async () => {
    render(<ApplicationTracking candidateId="candidate-1" />);

    expect(
      await screen.findByText("Junior Data Scientist"),
    ).toBeInTheDocument();

    expect(screen.getByText("Example Company")).toBeInTheDocument();
    expect(
      screen.getByText("Technical interview scheduled"),
    ).toBeInTheDocument();
  });

  it("displays the empty state", async () => {
    vi.mocked(api.getApplications).mockResolvedValue({
      ...mockResponse,
      items: [],
      total: 0,
      total_pages: 0,
    });

    render(<ApplicationTracking candidateId="candidate-1" />);

    expect(
      await screen.findByText("No applications found"),
    ).toBeInTheDocument();
  });

  it("opens the create application form", async () => {
    render(<ApplicationTracking candidateId="candidate-1" />);

    await screen.findByText("Junior Data Scientist");

    fireEvent.click(screen.getByRole("button", { name: /add application/i }));

    expect(
      screen.getByRole("heading", { name: "Add application" }),
    ).toBeInTheDocument();

    expect(
      screen.getByPlaceholderText("Paste the job UUID"),
    ).toBeInTheDocument();
  });

  it("switches between board and list views", async () => {
    render(<ApplicationTracking candidateId="candidate-1" />);

    await screen.findByText("Junior Data Scientist");

    fireEvent.click(screen.getByRole("button", { name: "List" }));

    expect(screen.getByRole("button", { name: "List" })).toHaveAttribute(
      "aria-pressed",
      "true",
    );
  });

  it("displays an API error and retry action", async () => {
    vi.mocked(api.getApplications).mockRejectedValue(
      new Error("Unable to reach the server"),
    );

    render(<ApplicationTracking candidateId="candidate-1" />);

    expect(
      await screen.findByText("Unable to reach the server"),
    ).toBeInTheDocument();

    expect(screen.getByRole("button", { name: "Retry" })).toBeInTheDocument();
  });

  it("creates a new application", async () => {
    vi.mocked(api.createApplication).mockResolvedValue(mockApplication);

    render(<ApplicationTracking candidateId="candidate-1" />);

    await screen.findByText("Junior Data Scientist");

    fireEvent.click(screen.getByRole("button", { name: /add application/i }));

    fireEvent.change(screen.getByPlaceholderText("Paste the job UUID"), {
      target: { value: "job-2" },
    });

    fireEvent.click(screen.getByRole("button", { name: "Create application" }));

    await waitFor(() => {
      expect(api.createApplication).toHaveBeenCalledWith(
        "candidate-1",
        expect.objectContaining({
          job_id: "job-2",
          status: "applied",
        }),
      );
    });
  });
});
