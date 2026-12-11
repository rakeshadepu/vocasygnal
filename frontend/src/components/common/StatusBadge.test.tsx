import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import StatusBadge from "./StatusBadge";

describe("StatusBadge", () => {
  it("renders completed status", () => {
    render(<StatusBadge status="completed" />);

    expect(screen.getByText("completed")).toBeInTheDocument();
  });

  it("renders in-progress status with readable text", () => {
    render(<StatusBadge status="in_progress" />);

    expect(screen.getByText("in progress")).toBeInTheDocument();
  });

  it("renders planned status", () => {
    render(<StatusBadge status="planned" />);

    expect(screen.getByText("planned")).toBeInTheDocument();
  });
});
