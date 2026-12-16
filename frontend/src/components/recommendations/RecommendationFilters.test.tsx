import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import type { RecommendationFilters as Filters } from "../../types/recommendations";
import RecommendationFilters from "./RecommendationFilters";

const defaultFilters: Filters = {
  location: "",
  employment_type: "",
  min_match: 0,
  sort_by: "relevance",
};

const renderComponent = (
  overrides: Partial<{
    filters: Filters;
    appliedFilters: Filters;
    loading: boolean;
  }> = {},
) => {
  const onChange = vi.fn();
  const onApply = vi.fn();
  const onReset = vi.fn();

  render(
    <RecommendationFilters
      filters={overrides.filters ?? defaultFilters}
      appliedFilters={overrides.appliedFilters ?? defaultFilters}
      onChange={onChange}
      onApply={onApply}
      onReset={onReset}
      loading={overrides.loading ?? false}
    />,
  );

  return { onChange, onApply, onReset };
};

describe("RecommendationFilters", () => {
  it("renders all filter controls", () => {
    renderComponent();

    expect(screen.getByLabelText(/location/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/employment type/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/minimum match/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/sort by/i)).toBeInTheDocument();
  });

  it("updates the location filter", () => {
    const { onChange } = renderComponent();

    fireEvent.change(screen.getByLabelText(/location/i), {
      target: { value: "Berlin" },
    });

    expect(onChange).toHaveBeenCalledWith({
      ...defaultFilters,
      location: "Berlin",
    });
  });

  it("updates the employment type filter", () => {
    const { onChange } = renderComponent();

    fireEvent.change(screen.getByLabelText(/employment type/i), {
      target: { value: "Working Student" },
    });

    expect(onChange).toHaveBeenCalledWith({
      ...defaultFilters,
      employment_type: "Working Student",
    });
  });

  it("updates the minimum match filter", () => {
    const { onChange } = renderComponent();

    fireEvent.change(screen.getByLabelText(/minimum match/i), {
      target: { value: "70" },
    });

    expect(onChange).toHaveBeenCalledWith({
      ...defaultFilters,
      min_match: 70,
    });
  });

  it("updates the sorting option", () => {
    const { onChange } = renderComponent();

    fireEvent.change(screen.getByLabelText(/sort by/i), {
      target: { value: "date_desc" },
    });

    expect(onChange).toHaveBeenCalledWith({
      ...defaultFilters,
      sort_by: "date_desc",
    });
  });

  it("renders the available sorting options", () => {
    renderComponent();

    const sortSelect = screen.getByLabelText(/sort by/i);

    expect(
      screen.getByRole("option", { name: /most relevant/i }),
    ).toBeInTheDocument();
    expect(
      screen.getByRole("option", { name: /highest match/i }),
    ).toBeInTheDocument();
    expect(
      screen.getByRole("option", { name: /lowest match/i }),
    ).toBeInTheDocument();
    expect(
      screen.getByRole("option", { name: /newest first/i }),
    ).toBeInTheDocument();
    expect(
      screen.getByRole("option", { name: /oldest first/i }),
    ).toBeInTheDocument();

    expect(sortSelect).toHaveValue("relevance");
  });

  it("displays active filters using applied values", () => {
    renderComponent({
        filters: {
        ...defaultFilters,
        location: "Munich",
        },
        appliedFilters: {
        location: "Berlin",
        employment_type: "Working Student",
        min_match: 60,
        sort_by: "date_desc",
        },
    });

    expect(screen.getByText("Location: Berlin")).toBeInTheDocument();
    expect(screen.getByText("Employment: Working Student")).toBeInTheDocument();
    expect(screen.getByText("Minimum match: 60%")).toBeInTheDocument();
    expect(screen.getByText("Sort: Newest first")).toBeInTheDocument();

    expect(screen.queryByText("Location: Munich")).not.toBeInTheDocument();
  });

  it("does not display active filters when no filters are applied", () => {
    renderComponent();

    expect(screen.queryByText(/active filters/i)).not.toBeInTheDocument();
    expect(
      screen.queryByRole("button", { name: /clear all/i }),
    ).not.toBeInTheDocument();
  });

  it("calls onReset when Clear all is clicked", () => {
    const { onReset } = renderComponent({
      appliedFilters: {
        location: "Berlin",
        employment_type: "",
        min_match: 0,
        sort_by: "relevance",
      },
    });

    fireEvent.click(screen.getByRole("button", { name: /clear all/i }));

    expect(onReset).toHaveBeenCalledTimes(1);
  });

  it("calls onApply when Apply filters is clicked", () => {
    const { onApply } = renderComponent();

    fireEvent.click(screen.getByRole("button", { name: /apply filters/i }));

    expect(onApply).toHaveBeenCalledTimes(1);
  });

  it("calls onReset when Reset filters is clicked", () => {
    const { onReset } = renderComponent();

    fireEvent.click(screen.getByRole("button", { name: /reset filters/i }));

    expect(onReset).toHaveBeenCalledTimes(1);
  });

  it("disables filter action buttons while loading", () => {
    renderComponent({ loading: true });

    expect(screen.getByRole("button", { name: /updating/i })).toBeDisabled();

    expect(
      screen.getByRole("button", { name: /reset filters/i }),
    ).toBeDisabled();
  });
});
