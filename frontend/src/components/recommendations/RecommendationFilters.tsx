import type {
  RecommendationFilters as Filters,
  RecommendationSortOption,
} from "../../types/recommendations";

interface RecommendationFiltersProps {
  filters: Filters;
  appliedFilters: Filters;
  onChange: (filters: Filters) => void;
  onApply: () => void;
  onReset: () => void;
  loading: boolean;
}

function RecommendationFilters({
  filters,
  appliedFilters,
  onChange,
  onApply,
  onReset,
  loading,
}: RecommendationFiltersProps) {
  const activeFilters = [
    appliedFilters.location?.trim()
      ? `Location: ${appliedFilters.location.trim()}`
      : null,
    appliedFilters.employment_type?.trim()
      ? `Employment: ${appliedFilters.employment_type.trim()}`
      : null,
    (appliedFilters.min_match ?? 0) > 0
      ? `Minimum match: ${appliedFilters.min_match}%`
      : null,
    appliedFilters.sort_by && appliedFilters.sort_by !== "relevance"
      ? `Sort: ${getSortLabel(appliedFilters.sort_by)}`
      : null,
  ].filter((value): value is string => value !== null);

  return (
    <section
      className="recommendation-filters"
      aria-label="Recommendation filters"
    >
      <div className="recommendation-filter-heading">
        <div>
          <h2>Find your next opportunity</h2>
          <p>Refine and sort recommendations based on your preferences.</p>
        </div>

        <button
          type="button"
          className="recommendation-reset-button"
          onClick={onReset}
          disabled={loading}
        >
          Reset filters
        </button>
      </div>

      <div className="recommendation-filter-grid">
        <div className="recommendation-filter-field">
          <label htmlFor="recommendation-location">Location</label>
          <input
            id="recommendation-location"
            type="text"
            value={filters.location ?? ""}
            onChange={(event) =>
              onChange({
                ...filters,
                location: event.target.value,
              })
            }
            placeholder="e.g. Berlin, Potsdam"
            autoComplete="off"
          />
        </div>

        <div className="recommendation-filter-field">
          <label htmlFor="recommendation-employment">Employment type</label>
          <input
            id="recommendation-employment"
            type="text"
            value={filters.employment_type ?? ""}
            onChange={(event) =>
              onChange({
                ...filters,
                employment_type: event.target.value,
              })
            }
            placeholder="e.g. Working Student"
            autoComplete="off"
          />
        </div>

        <div className="recommendation-filter-field">
          <label htmlFor="recommendation-min-match">
            Minimum match: {filters.min_match ?? 0}%
          </label>
          <input
            id="recommendation-min-match"
            type="range"
            min="0"
            max="100"
            step="5"
            value={filters.min_match ?? 0}
            onChange={(event) =>
              onChange({
                ...filters,
                min_match: Number(event.target.value),
              })
            }
          />
        </div>

        <div className="recommendation-filter-field">
          <label htmlFor="recommendation-sort">Sort by</label>
          <select
            id="recommendation-sort"
            value={filters.sort_by ?? "relevance"}
            onChange={(event) =>
              onChange({
                ...filters,
                sort_by: event.target.value as RecommendationSortOption,
              })
            }
          >
            <option value="relevance">Most relevant</option>
            <option value="match_desc">Highest match</option>
            <option value="match_asc">Lowest match</option>
            <option value="date_desc">Newest first</option>
            <option value="date_asc">Oldest first</option>
          </select>
        </div>
      </div>

      <div className="recommendation-filter-actions">
        <button
          type="button"
          className="recommendation-apply-button"
          onClick={onApply}
          disabled={loading}
        >
          {loading ? "Updating..." : "Apply filters"}
        </button>
      </div>

      {activeFilters.length > 0 && (
        <div
          className="recommendation-active-filters"
          aria-label="Active filters"
          aria-live="polite"
        >
          <span className="recommendation-active-filters-label">
            Active filters:
          </span>

          {activeFilters.map((filter) => (
            <span className="recommendation-filter-chip" key={filter}>
              {filter}
            </span>
          ))}

          <button
            type="button"
            className="recommendation-clear-filters"
            onClick={onReset}
            disabled={loading}
          >
            Clear all
          </button>
        </div>
      )}
    </section>
  );
}

function getSortLabel(sortBy: RecommendationSortOption): string {
  const labels: Record<RecommendationSortOption, string> = {
    relevance: "Most relevant",
    match_desc: "Highest match",
    match_asc: "Lowest match",
    date_desc: "Newest first",
    date_asc: "Oldest first",
  };

  return labels[sortBy];
}

export default RecommendationFilters;
