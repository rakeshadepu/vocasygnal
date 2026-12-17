import { useCallback, useEffect, useMemo, useState } from "react";
import {
  APPLICATION_STATUSES,
  APPLICATION_STATUS_LABELS,
  type ApplicationStatus,
  type JobApplication,
  type JobApplicationCreate,
} from "../../types/jobApplications";
import {
  createApplication,
  deleteApplication,
  getApplications,
  updateApplication,
} from "../../services/jobApplicationsApi";
import "./ApplicationTracking.css";

interface Props {
  candidateId: string;
}

type ViewMode = "board" | "list";

const PAGE_SIZE = 20;

const BOARD_STATUSES: ApplicationStatus[] = [
  "applied",
  "assessment",
  "interview",
  "offer",
];

const EMPTY_FORM = {
  job_id: "",
  status: "applied" as ApplicationStatus,
  application_date: new Date().toISOString().slice(0, 10),
  follow_up_date: "",
  notes: "",
};

function formatDate(value: string | null): string {
  if (!value) return "Not set";

  return new Intl.DateTimeFormat(undefined, {
    day: "numeric",
    month: "short",
    year: "numeric",
  }).format(new Date(`${value.slice(0, 10)}T12:00:00`));
}

function ApplicationTracking({ candidateId }: Props) {
  const [applications, setApplications] = useState<JobApplication[]>([]);
  const [total, setTotal] = useState(0);
  const [totalPages, setTotalPages] = useState(0);
  const [page, setPage] = useState(1);

  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [sortBy, setSortBy] = useState("application_date");
  const [descending, setDescending] = useState(true);
  const [view, setView] = useState<ViewMode>("board");

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  const [formOpen, setFormOpen] = useState(false);
  const [editing, setEditing] = useState<JobApplication | null>(null);
  const [form, setForm] = useState(EMPTY_FORM);
  const [formError, setFormError] = useState("");

  
  const fetchApplications = useCallback(
    (signal?: AbortSignal) =>
      getApplications(
        candidateId,
        {
          search,
          status: statusFilter as ApplicationStatus | "",
          sort_by: sortBy as
            | "application_date"
            | "updated_at"
            | "follow_up_date"
            | "company"
            | "job_title",
          descending,
          page,
          page_size: PAGE_SIZE,
        },
        signal,
      ),
    [candidateId, search, statusFilter, sortBy, descending, page],
  );

  const refreshApplications = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const result = await fetchApplications();

      setApplications(result.items);
      setTotal(result.total);
      setTotalPages(result.total_pages);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Could not load your applications.",
      );
    } finally {
      setLoading(false);
    }
  }, [fetchApplications]);

  useEffect(() => {
    const controller = new AbortController();
    let active = true;

    fetchApplications(controller.signal)
      .then((result) => {
        if (active && !controller.signal.aborted) {
          setError("");
          setApplications(result.items);
          setTotal(result.total);
          setTotalPages(result.total_pages);
        }
      })
      .catch((err: unknown) => {
        if (active && !controller.signal.aborted) {
          setError(
            err instanceof Error
              ? err.message
              : "Could not load your applications.",
          );
        }
      })
      .finally(() => {
        if (active && !controller.signal.aborted) {
          setLoading(false);
        }
      });

    return () => {
      active = false;
      controller.abort();
    };
  }, [fetchApplications]);


  
  useEffect(() => {
    const controller = new AbortController();
    let active = true;

    fetchApplications(controller.signal)
      .then((result) => {
        if (active && !controller.signal.aborted) {
          setError("");
          setApplications(result.items);
          setTotal(result.total);
          setTotalPages(result.total_pages);
        }
      })
      .catch((err: unknown) => {
        if (active && !controller.signal.aborted) {
          setError(
            err instanceof Error
              ? err.message
              : "Could not load your applications.",
          );
        }
      })
      .finally(() => {
        if (active && !controller.signal.aborted) {
          setLoading(false);
        }
      });

    return () => {
      active = false;
      controller.abort();
    };
  }, [fetchApplications]);


  const summary = useMemo(() => {
    const counts: Record<ApplicationStatus, number> = {
      applied: 0,
      assessment: 0,
      interview: 0,
      offer: 0,
      rejected: 0,
      withdrawn: 0,
    };

    applications.forEach((application) => {
      counts[application.status] += 1;
    });

    return counts;
  }, [applications]);

  function openCreateForm() {
    setEditing(null);
    setForm(EMPTY_FORM);
    setFormError("");
    setFormOpen(true);
  }

  function openEditForm(application: JobApplication) {
    setEditing(application);
    setForm({
      job_id: application.job_id,
      status: application.status,
      application_date: application.application_date,
      follow_up_date: application.follow_up_date ?? "",
      notes: application.notes ?? "",
    });
    setFormError("");
    setFormOpen(true);
  }

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setFormError("");

    if (!editing && !form.job_id.trim()) {
      setFormError("Enter the job ID you want to track.");
      return;
    }

    if (form.follow_up_date && form.follow_up_date < form.application_date) {
      setFormError("Follow-up date cannot be earlier than application date.");
      return;
    }

    const payload: JobApplicationCreate = {
      job_id: form.job_id.trim(),
      status: form.status,
      application_date: form.application_date,
      follow_up_date: form.follow_up_date || null,
      notes: form.notes.trim() || null,
    };

    setSaving(true);

    try {
      if (editing) {
        await updateApplication(candidateId, editing.id, {
          status: payload.status,
          application_date: payload.application_date,
          follow_up_date: payload.follow_up_date,
          notes: payload.notes,
        });
      } else {
        await createApplication(candidateId, payload);
      }

      setFormOpen(false);
      await refreshApplications();
    } catch (err) {
      setFormError(
        err instanceof Error ? err.message : "Could not save application.",
      );
    } finally {
      setSaving(false);
    }
  }

  async function handleStatusChange(
    application: JobApplication,
    status: ApplicationStatus,
  ) {
    try {
      await updateApplication(candidateId, application.id, { status });
      await refreshApplications();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not update status.");
    }
  }

  async function handleDelete(application: JobApplication) {
    const confirmed = window.confirm(
      `Delete your application for ${application.job.title} at ${application.job.company.name}?`,
    );

    if (!confirmed) return;

    try {
      await deleteApplication(candidateId, application.id);
      await refreshApplications();
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Could not delete application.",
      );
    }
  }

  function renderApplication(application: JobApplication) {
    return (
      <article className="application-card" key={application.id}>
        <div className="application-card-top">
          <div className="application-company-mark" aria-hidden="true">
            {application.job.company.name.charAt(0).toUpperCase()}
          </div>
          <div className="application-card-heading">
            <h3>{application.job.title}</h3>
            <p>{application.job.company.name}</p>
          </div>
          <span className={`application-status status-${application.status}`}>
            {APPLICATION_STATUS_LABELS[application.status]}
          </span>
        </div>

        <div className="application-meta">
          {application.job.location && <span>{application.job.location}</span>}
          {application.job.employment_type && (
            <span>{application.job.employment_type}</span>
          )}
        </div>

        <div className="application-dates">
          <span>
            <strong>Applied</strong>
            {formatDate(application.application_date)}
          </span>
          <span>
            <strong>Follow-up</strong>
            {formatDate(application.follow_up_date)}
          </span>
        </div>

        {application.notes && (
          <p className="application-notes">{application.notes}</p>
        )}

        <div className="application-card-actions">
          <label>
            <span className="visually-hidden">
              Change status for {application.job.title}
            </span>
            <select
              value={application.status}
              onChange={(event) =>
                void handleStatusChange(
                  application,
                  event.target.value as ApplicationStatus,
                )
              }
              aria-label={`Status for ${application.job.title}`}
            >
              {APPLICATION_STATUSES.map((status) => (
                <option value={status} key={status}>
                  {APPLICATION_STATUS_LABELS[status]}
                </option>
              ))}
            </select>
          </label>

          <button type="button" onClick={() => openEditForm(application)}>
            Edit
          </button>

          {application.job.source_url && (
            <a
              href={application.job.source_url}
              target="_blank"
              rel="noopener noreferrer"
            >
              Job link
            </a>
          )}

          <button
            type="button"
            className="application-delete"
            onClick={() => void handleDelete(application)}
            aria-label={`Delete ${application.job.title} application`}
          >
            Delete
          </button>
        </div>
      </article>
    );
  }

  return (
    <section className="applications-page" aria-label="Application tracking">
      <div className="applications-toolbar">
        <div>
          <p className="applications-eyebrow">YOUR JOB SEARCH</p>
          <h2>Application tracker</h2>
          <p className="applications-description">
            Keep every opportunity organised, from your first application to the
            final decision.
          </p>
        </div>

        <button
          type="button"
          className="application-primary-button"
          onClick={openCreateForm}
        >
          + Add application
        </button>
      </div>

      <div className="application-summary" aria-label="Application summary">
        <SummaryCard label="Total" value={total} />
        <SummaryCard label="Applied" value={summary.applied} />
        <SummaryCard label="Assessments" value={summary.assessment} />
        <SummaryCard label="Interviews" value={summary.interview} />
        <SummaryCard label="Offers" value={summary.offer} />
      </div>

      <div className="application-controls">
        <label className="application-search">
          <span className="visually-hidden">Search applications</span>
          <input
            type="search"
            value={search}
            onChange={(event) => {
              setSearch(event.target.value);
              setPage(1);
            }}
            placeholder="Search company or job title"
          />
        </label>

        <label>
          <span className="visually-hidden">Filter by status</span>
          <select
            value={statusFilter}
            onChange={(event) => {
              setStatusFilter(event.target.value);
              setPage(1);
            }}
          >
            <option value="">All statuses</option>
            {APPLICATION_STATUSES.map((status) => (
              <option value={status} key={status}>
                {APPLICATION_STATUS_LABELS[status]}
              </option>
            ))}
          </select>
        </label>

        <label>
          <span className="visually-hidden">Sort applications</span>
          <select
            value={sortBy}
            onChange={(event) => setSortBy(event.target.value)}
          >
            <option value="application_date">Application date</option>
            <option value="updated_at">Recently updated</option>
            <option value="follow_up_date">Follow-up date</option>
            <option value="company">Company</option>
            <option value="job_title">Job title</option>
          </select>
        </label>

        <button
          type="button"
          className="application-sort-button"
          onClick={() => setDescending((value) => !value)}
          aria-label={`Sort ${descending ? "ascending" : "descending"}`}
        >
          {descending ? "Newest first" : "Oldest first"}
        </button>

        <div className="application-view-switch" aria-label="Display mode">
          <button
            type="button"
            className={view === "board" ? "selected" : ""}
            aria-pressed={view === "board"}
            onClick={() => setView("board")}
          >
            Board
          </button>
          <button
            type="button"
            className={view === "list" ? "selected" : ""}
            aria-pressed={view === "list"}
            onClick={() => setView("list")}
          >
            List
          </button>
        </div>
      </div>

      {error && (
        <div className="application-error" role="alert">
          <span>{error}</span>
          <button type="button" onClick={() => void refreshApplications()}>
            Retry
          </button>
        </div>
      )}

      {loading ? (
        <div className="application-state" role="status">
          Loading your applications...
        </div>
      ) : applications.length === 0 ? (
        <div className="application-empty">
          <h3>No applications found</h3>
          <p>
            {search || statusFilter
              ? "Try changing your search or filters."
              : "Add your first application to start tracking your job search."}
          </p>
          {!search && !statusFilter && (
            <button
              type="button"
              className="application-primary-button"
              onClick={openCreateForm}
            >
              Add your first application
            </button>
          )}
        </div>
      ) : view === "board" ? (
        <div className="application-board">
          {BOARD_STATUSES.map((status) => {
            const items = applications.filter(
              (application) => application.status === status,
            );

            return (
              <section className="application-column" key={status}>
                <header>
                  <h3>{APPLICATION_STATUS_LABELS[status]}</h3>
                  <span>{items.length}</span>
                </header>
                <div className="application-column-content">
                  {items.length ? (
                    items.map(renderApplication)
                  ) : (
                    <p className="application-column-empty">No applications</p>
                  )}
                </div>
              </section>
            );
          })}
          <section className="application-column application-closed-column">
            <header>
              <h3>Closed</h3>
              <span>
                {
                  applications.filter(
                    (application) =>
                      application.status === "rejected" ||
                      application.status === "withdrawn",
                  ).length
                }
              </span>
            </header>
            <div className="application-column-content">
              {applications
                .filter(
                  (application) =>
                    application.status === "rejected" ||
                    application.status === "withdrawn",
                )
                .map(renderApplication)}
            </div>
          </section>
        </div>
      ) : (
        <div className="application-list">
          {applications.map(renderApplication)}
        </div>
      )}

      {!loading && totalPages > 1 && (
        <nav className="application-pagination" aria-label="Application pages">
          <button
            type="button"
            disabled={page <= 1}
            onClick={() => setPage((value) => value - 1)}
          >
            Previous
          </button>
          <span>
            Page {page} of {totalPages}
          </span>
          <button
            type="button"
            disabled={page >= totalPages}
            onClick={() => setPage((value) => value + 1)}
          >
            Next
          </button>
        </nav>
      )}

      {formOpen && (
        <div className="application-modal-backdrop">
          <section
            className="application-form-panel"
            role="dialog"
            aria-modal="true"
            aria-labelledby="application-form-title"
          >
            <div className="application-form-heading">
              <div>
                <p className="applications-eyebrow">APPLICATION DETAILS</p>
                <h2 id="application-form-title">
                  {editing ? "Edit application" : "Add application"}
                </h2>
              </div>
              <button
                type="button"
                className="application-close-button"
                onClick={() => setFormOpen(false)}
                aria-label="Close form"
              >
                ×
              </button>
            </div>

            <form onSubmit={handleSubmit}>
              {!editing && (
                <label>
                  Job ID
                  <input
                    required
                    value={form.job_id}
                    onChange={(event) =>
                      setForm({ ...form, job_id: event.target.value })
                    }
                    placeholder="Paste the job UUID"
                  />
                  <small>
                    Use the job ID from a VocaSygnal job or recommendation.
                  </small>
                </label>
              )}

              <label>
                Application status
                <select
                  value={form.status}
                  onChange={(event) =>
                    setForm({
                      ...form,
                      status: event.target.value as ApplicationStatus,
                    })
                  }
                >
                  {APPLICATION_STATUSES.map((status) => (
                    <option value={status} key={status}>
                      {APPLICATION_STATUS_LABELS[status]}
                    </option>
                  ))}
                </select>
              </label>

              <label>
                Application date
                <input
                  type="date"
                  required
                  value={form.application_date}
                  onChange={(event) =>
                    setForm({ ...form, application_date: event.target.value })
                  }
                />
              </label>

              <label>
                Follow-up date
                <input
                  type="date"
                  value={form.follow_up_date}
                  onChange={(event) =>
                    setForm({ ...form, follow_up_date: event.target.value })
                  }
                />
              </label>

              <label>
                Notes
                <textarea
                  rows={4}
                  maxLength={10000}
                  value={form.notes}
                  onChange={(event) =>
                    setForm({ ...form, notes: event.target.value })
                  }
                  placeholder="Interview details, recruiter contact, next steps..."
                />
              </label>

              {formError && (
                <p className="application-form-error" role="alert">
                  {formError}
                </p>
              )}

              <div className="application-form-actions">
                <button
                  type="button"
                  className="application-secondary-button"
                  onClick={() => setFormOpen(false)}
                  disabled={saving}
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="application-primary-button"
                  disabled={saving}
                >
                  {saving
                    ? "Saving..."
                    : editing
                      ? "Save changes"
                      : "Create application"}
                </button>
              </div>
            </form>
          </section>
        </div>
      )}
    </section>
  );
}

function SummaryCard({ label, value }: { label: string; value: number }) {
  return (
    <article className="application-summary-card">
      <span>{label}</span>
      <strong>{value}</strong>
    </article>
  );
}

export default ApplicationTracking;
