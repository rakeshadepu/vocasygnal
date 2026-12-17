import {
  useCallback,
  useEffect,
  useMemo,
  useState,
  type FormEvent,
} from "react";
import { APPLICATION_STATUS_LABELS } from "../../../types/jobApplications";
import type { JobApplication } from "../../../types/jobApplications";
import { getApplications } from "../../../services/jobApplicationsApi";
import {
  createAssessment,
  createInterview,
  deleteAssessment,
  deleteInterview,
  getAssessments,
  getInterviews,
  getUpcomingInterviewAssessments,
  updateAssessment,
  updateInterview,
} from "../../../services/interviewAssessmentsApi";
import type {
  AssessmentStatus,
  AssessmentType,
  InterviewOutcome,
  InterviewRound,
  InterviewStatus,
  InterviewType,
  TechnicalAssessment,
  UpcomingInterviewAssessmentResponse,
} from "../../../types/interviewAssessments";
import "./InterviewWorkspace.css";

interface Props {
  candidateId: string;
}

type WorkspaceTab = "interviews" | "assessments";
type FormMode = "create" | "edit";

const INTERVIEW_TYPES: InterviewType[] = [
  "phone",
  "video",
  "onsite",
  "technical",
  "behavioral",
  "other",
];

const INTERVIEW_STATUSES: InterviewStatus[] = [
  "scheduled",
  "completed",
  "cancelled",
];

const INTERVIEW_OUTCOMES: InterviewOutcome[] = [
  "pending",
  "positive",
  "negative",
  "needs_follow_up",
];

const ASSESSMENT_TYPES: AssessmentType[] = [
  "coding_test",
  "take_home",
  "technical",
  "case_study",
  "other",
];

const ASSESSMENT_STATUSES: AssessmentStatus[] = [
  "pending",
  "in_progress",
  "submitted",
  "completed",
  "overdue",
  "cancelled",
];

const EMPTY_INTERVIEW = {
  round_number: "1",
  title: "",
  interview_type: "video" as InterviewType,
  scheduled_at: "",
  duration_minutes: "60",
  location: "",
  meeting_url: "",
  interviewer_name: "",
  interviewer_email: "",
  preparation_notes: "",
  feedback: "",
  status: "scheduled" as InterviewStatus,
  outcome: "pending" as InterviewOutcome,
};

const EMPTY_ASSESSMENT = {
  title: "",
  assessment_type: "coding_test" as AssessmentType,
  instructions: "",
  assessment_url: "",
  assigned_at: new Date().toISOString().slice(0, 16),
  due_at: "",
  submitted_at: "",
  submission_url: "",
  status: "pending" as AssessmentStatus,
  result_notes: "",
};

function toLocalDateTime(value: string | null): string {
  if (!value) return "";

  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "";

  const offset = date.getTimezoneOffset() * 60000;
  return new Date(date.getTime() - offset).toISOString().slice(0, 16);
}

function toIsoDateTime(value: string): string {
  return new Date(value).toISOString();
}

function formatDate(value: string | null): string {
  if (!value) return "Not set";

  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "Invalid date";

  return new Intl.DateTimeFormat(undefined, {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(date);
}

function formatLabel(value: string): string {
  return value
    .split("_")
    .map((part) => part.charAt(0).toUpperCase() + part.slice(1))
    .join(" ");
}

function isValidHttpUrl(value: string): boolean {
  try {
    const url = new URL(value);
    return url.protocol === "http:" || url.protocol === "https:";
  } catch {
    return false;
  }
}

function InterviewWorkspace({ candidateId }: Props) {
  const [applications, setApplications] = useState<JobApplication[]>([]);
  const [selectedApplicationId, setSelectedApplicationId] = useState("");

  const [schedule, setSchedule] = useState<UpcomingInterviewAssessmentResponse>(
    {
      interviews: [],
      assessments: [],
    },
  );

  const [interviews, setInterviews] = useState<InterviewRound[]>([]);
  const [assessments, setAssessments] = useState<TechnicalAssessment[]>([]);

  const [activeTab, setActiveTab] = useState<WorkspaceTab>("interviews");
  const [loading, setLoading] = useState(true);
  const [recordsLoading, setRecordsLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [formError, setFormError] = useState("");

  const [formOpen, setFormOpen] = useState(false);
  const [formMode, setFormMode] = useState<FormMode>("create");
  const [editingInterview, setEditingInterview] =
    useState<InterviewRound | null>(null);
  const [editingAssessment, setEditingAssessment] =
    useState<TechnicalAssessment | null>(null);

  const [interviewForm, setInterviewForm] = useState(EMPTY_INTERVIEW);
  const [assessmentForm, setAssessmentForm] = useState(EMPTY_ASSESSMENT);

  const selectedApplication = useMemo(
    () =>
      applications.find(
        (application) => application.id === selectedApplicationId,
      ) ?? null,
    [applications, selectedApplicationId],
  );

  const applicationById = useMemo(
    () =>
      new Map(applications.map((application) => [application.id, application])),
    [applications],
  );

  const loadWorkspace = useCallback(
    async (signal?: AbortSignal) => {
      setLoading(true);
      setError("");

      try {
        const [applicationResult, upcomingResult] = await Promise.all([
          getApplications(
            candidateId,
            {
              page: 1,
              page_size: 100,
              sort_by: "updated_at",
              descending: true,
            },
            signal,
          ),
          getUpcomingInterviewAssessments(candidateId, signal),
        ]);

        if (signal?.aborted) return;

        setApplications(applicationResult.items);
        setSchedule(upcomingResult);

        setSelectedApplicationId((current) => {
          if (
            current &&
            applicationResult.items.some((item) => item.id === current)
          ) {
            return current;
          }

          return applicationResult.items[0]?.id ?? "";
        });
      } catch (err) {
        if (signal?.aborted) return;

        setError(
          err instanceof Error
            ? err.message
            : "Could not load interview and assessment data.",
        );
      } finally {
        if (!signal?.aborted) setLoading(false);
      }
    },
    [candidateId],
  );

  useEffect(() => {
    const controller = new AbortController();

    void Promise.resolve().then(() => {
      if (!controller.signal.aborted) {
        void loadWorkspace(controller.signal);
      }
    });

    return () => controller.abort();
  }, [loadWorkspace]);

  const loadSelectedRecords = useCallback(
    async (signal?: AbortSignal) => {
      if (!selectedApplicationId) {
        setInterviews([]);
        setAssessments([]);
        setRecordsLoading(false);
        return;
      }

      setRecordsLoading(true);
      setError("");

      try {
        const [interviewResult, assessmentResult] = await Promise.all([
          getInterviews(candidateId, selectedApplicationId, signal),
          getAssessments(candidateId, selectedApplicationId, signal),
        ]);

        if (signal?.aborted) return;

        setInterviews(interviewResult.items);
        setAssessments(assessmentResult.items);
      } catch (err) {
        if (signal?.aborted) return;

        setError(
          err instanceof Error
            ? err.message
            : "Could not load application records.",
        );
      } finally {
        if (!signal?.aborted) setRecordsLoading(false);
      }
    },
    [candidateId, selectedApplicationId],
  );

  useEffect(() => {
    const controller = new AbortController();

    void Promise.resolve().then(() => {
      if (!controller.signal.aborted) {
        void loadSelectedRecords(controller.signal);
      }
    });

    return () => controller.abort();
  }, [loadSelectedRecords]);

  async function refreshAll() {
    await loadWorkspace();
    // await loadSelectedRecords();
  }

  function openCreateInterview() {
    setFormMode("create");
    setEditingInterview(null);
    setInterviewForm({
      ...EMPTY_INTERVIEW,
      round_number: String(
        Math.max(0, ...interviews.map((item) => item.round_number)) + 1,
      ),
    });
    setFormError("");
    setFormOpen(true);
  }

  function openEditInterview(interview: InterviewRound) {
    setFormMode("edit");
    setEditingInterview(interview);
    setInterviewForm({
      round_number: String(interview.round_number),
      title: interview.title,
      interview_type: interview.interview_type,
      scheduled_at: toLocalDateTime(interview.scheduled_at),
      duration_minutes: interview.duration_minutes
        ? String(interview.duration_minutes)
        : "",
      location: interview.location ?? "",
      meeting_url: interview.meeting_url ?? "",
      interviewer_name: interview.interviewer_name ?? "",
      interviewer_email: interview.interviewer_email ?? "",
      preparation_notes: interview.preparation_notes ?? "",
      feedback: interview.feedback ?? "",
      status: interview.status,
      outcome: interview.outcome,
    });
    setFormError("");
    setFormOpen(true);
  }

  function openCreateAssessment() {
    setFormMode("create");
    setEditingAssessment(null);
    setAssessmentForm(EMPTY_ASSESSMENT);
    setFormError("");
    setFormOpen(true);
  }

  function openEditAssessment(assessment: TechnicalAssessment) {
    setFormMode("edit");
    setEditingAssessment(assessment);
    setAssessmentForm({
      title: assessment.title,
      assessment_type: assessment.assessment_type,
      instructions: assessment.instructions ?? "",
      assessment_url: assessment.assessment_url ?? "",
      assigned_at: toLocalDateTime(assessment.assigned_at ?? ""),
      due_at: toLocalDateTime(assessment.due_at),
      submitted_at: toLocalDateTime(assessment.submitted_at),
      submission_url: assessment.submission_url ?? "",
      status: assessment.status,
      result_notes: assessment.result_notes ?? "",
    });
    setFormError("");
    setFormOpen(true);
  }

  async function handleInterviewSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!selectedApplicationId) return;

    setFormError("");

    const scheduledDate = new Date(interviewForm.scheduled_at);

    if (!interviewForm.scheduled_at || Number.isNaN(scheduledDate.getTime())) {
      setFormError("Enter a valid interview date and time.");
      return;
    }

    if (
      interviewForm.meeting_url.trim() &&
      !isValidHttpUrl(interviewForm.meeting_url.trim())
    ) {
      setFormError("Meeting URL must use HTTP or HTTPS.");
      return;
    }

    if (
      interviewForm.interviewer_email.trim() &&
      !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(interviewForm.interviewer_email.trim())
    ) {
      setFormError("Enter a valid interviewer email address.");
      return;
    }

    const duration = interviewForm.duration_minutes.trim()
      ? Number(interviewForm.duration_minutes)
      : null;

    if (
      duration !== null &&
      (!Number.isInteger(duration) || duration < 1 || duration > 1440)
    ) {
      setFormError("Duration must be between 1 and 1440 minutes.");
      return;
    }

    const payload = {
      round_number: Number(interviewForm.round_number),
      title: interviewForm.title.trim(),
      interview_type: interviewForm.interview_type,
      scheduled_at: toIsoDateTime(interviewForm.scheduled_at),
      duration_minutes: duration,
      location: interviewForm.location.trim() || null,
      meeting_url: interviewForm.meeting_url.trim() || null,
      interviewer_name: interviewForm.interviewer_name.trim() || null,
      interviewer_email: interviewForm.interviewer_email.trim() || null,
      preparation_notes: interviewForm.preparation_notes.trim() || null,
    };

    if (!Number.isInteger(payload.round_number) || payload.round_number < 1) {
      setFormError("Round number must be a positive whole number.");
      return;
    }

    if (!payload.title || payload.title.length > 255) {
      setFormError("Enter a title with no more than 255 characters.");
      return;
    }

    setSaving(true);

    try {
      if (formMode === "edit" && editingInterview) {
        await updateInterview(
          candidateId,
          selectedApplicationId,
          editingInterview.id,
          {
            ...payload,
            feedback: interviewForm.feedback.trim() || null,
            status: interviewForm.status,
            outcome: interviewForm.outcome,
          },
        );
      } else {
        await createInterview(candidateId, selectedApplicationId, payload);
      }

      setFormOpen(false);
      await refreshAll();
    } catch (err) {
      setFormError(
        err instanceof Error ? err.message : "Could not save interview.",
      );
    } finally {
      setSaving(false);
    }
  }

  async function handleAssessmentSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!selectedApplicationId) return;

    setFormError("");

    const assigned = new Date(assessmentForm.assigned_at);
    const due = assessmentForm.due_at ? new Date(assessmentForm.due_at) : null;
    const submitted = assessmentForm.submitted_at
      ? new Date(assessmentForm.submitted_at)
      : null;

    if (!assessmentForm.assigned_at || Number.isNaN(assigned.getTime())) {
      setFormError("Enter a valid assigned date and time.");
      return;
    }

    if (due && (Number.isNaN(due.getTime()) || due < assigned)) {
      setFormError("Due date cannot be earlier than assigned date.");
      return;
    }

    if (
      submitted &&
      (Number.isNaN(submitted.getTime()) || submitted < assigned)
    ) {
      setFormError("Submission date cannot be earlier than assigned date.");
      return;
    }

    if (
      assessmentForm.assessment_url.trim() &&
      !isValidHttpUrl(assessmentForm.assessment_url.trim())
    ) {
      setFormError("Assessment URL must use HTTP or HTTPS.");
      return;
    }

    if (
      assessmentForm.submission_url.trim() &&
      !isValidHttpUrl(assessmentForm.submission_url.trim())
    ) {
      setFormError("Submission URL must use HTTP or HTTPS.");
      return;
    }

    const title = assessmentForm.title.trim();

    if (!title || title.length > 255) {
      setFormError("Enter a title with no more than 255 characters.");
      return;
    }

    const payload = {
      title,
      assessment_type: assessmentForm.assessment_type,
      instructions: assessmentForm.instructions.trim() || null,
      assessment_url: assessmentForm.assessment_url.trim() || null,
      assigned_at: toIsoDateTime(assessmentForm.assigned_at),
      due_at: assessmentForm.due_at
        ? toIsoDateTime(assessmentForm.due_at)
        : null,
    };

    setSaving(true);

    try {
      if (formMode === "edit" && editingAssessment) {
        await updateAssessment(
          candidateId,
          selectedApplicationId,
          editingAssessment.id,
          {
            ...payload,
            submitted_at: assessmentForm.submitted_at
              ? toIsoDateTime(assessmentForm.submitted_at)
              : null,
            submission_url: assessmentForm.submission_url.trim() || null,
            status: assessmentForm.status,
            result_notes: assessmentForm.result_notes.trim() || null,
          },
        );
      } else {
        await createAssessment(candidateId, selectedApplicationId, payload);
      }

      setFormOpen(false);
      await refreshAll();
    } catch (err) {
      setFormError(
        err instanceof Error ? err.message : "Could not save assessment.",
      );
    } finally {
      setSaving(false);
    }
  }

  async function handleDeleteInterview(interview: InterviewRound) {
    if (
      !window.confirm(
        `Delete "${interview.title}" (round ${interview.round_number})?`,
      )
    ) {
      return;
    }

    try {
      await deleteInterview(
        candidateId,
        interview.application_id,
        interview.id,
      );
      await refreshAll();
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Could not delete interview.",
      );
    }
  }

  async function handleDeleteAssessment(assessment: TechnicalAssessment) {
    if (!window.confirm(`Delete "${assessment.title}"?`)) return;

    try {
      await deleteAssessment(
        candidateId,
        assessment.application_id,
        assessment.id,
      );
      await refreshAll();
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Could not delete assessment.",
      );
    }
  }

  const upcomingInterviews = useMemo(
    () =>
      [...schedule.interviews].sort(
        (a, b) =>
          new Date(a.scheduled_at).getTime() -
          new Date(b.scheduled_at).getTime(),
      ),
    [schedule.interviews],
  );

  const upcomingAssessments = useMemo(
    () =>
      [...schedule.assessments].sort((a, b) => {
        if (!a.due_at) return 1;
        if (!b.due_at) return -1;
        return new Date(a.due_at).getTime() - new Date(b.due_at).getTime();
      }),
    [schedule.assessments],
  );

  const completedInterviews = interviews.filter(
    (item) => item.status === "completed",
  ).length;

  const pendingAssessments = assessments.filter(
    (item) =>
      item.status === "pending" ||
      item.status === "in_progress" ||
      item.status === "overdue",
  ).length;

  return (
    <section
      className="interview-workspace"
      aria-label="Interview and assessment management"
    >
      <div className="interview-workspace-header">
        <div>
          <p className="interview-eyebrow">YOUR NEXT CAREER STEP</p>
          <h2>Interview & assessment workspace</h2>
          <p className="interview-description">
            Prepare for interviews, manage technical tasks and keep every
            hiring-stage detail organised.
          </p>
        </div>

        <div className="interview-header-actions">
          <button
            type="button"
            className="interview-secondary-button"
            onClick={() => void refreshAll()}
            disabled={loading || recordsLoading}
          >
            Refresh
          </button>
          <button
            type="button"
            className="interview-primary-button"
            onClick={
              activeTab === "interviews"
                ? openCreateInterview
                : openCreateAssessment
            }
            disabled={!selectedApplicationId}
          >
            + Add {activeTab === "interviews" ? "interview" : "assessment"}
          </button>
        </div>
      </div>

      <div className="interview-metrics">
        <MetricCard
          label="Upcoming interviews"
          value={schedule.interviews.length}
          detail="Scheduled rounds"
        />
        <MetricCard
          label="Upcoming assessments"
          value={schedule.assessments.length}
          detail="Open deadlines"
        />
        <MetricCard
          label="Completed interviews"
          value={completedInterviews}
          detail="For selected application"
        />
        <MetricCard
          label="Open assessments"
          value={pendingAssessments}
          detail="For selected application"
        />
      </div>

      <section className="interview-schedule">
        <div className="interview-section-heading">
          <div>
            <p className="interview-eyebrow">WHAT'S COMING UP</p>
            <h3>Upcoming schedule</h3>
          </div>
        </div>

        {loading ? (
          <p className="interview-state" role="status">
            Loading schedule...
          </p>
        ) : upcomingInterviews.length === 0 &&
          upcomingAssessments.length === 0 ? (
          <div className="interview-empty compact">
            <h4>Your schedule is clear</h4>
            <p>Upcoming interviews and assessments will appear here.</p>
          </div>
        ) : (
          <div className="schedule-grid">
            <div className="schedule-column">
              <h4>Interviews</h4>
              {upcomingInterviews.length === 0 ? (
                <p className="interview-muted">No upcoming interviews.</p>
              ) : (
                upcomingInterviews.slice(0, 5).map((item) => {
                  const application = applicationById.get(item.application_id);

                  return (
                    <article className="schedule-item" key={item.id}>
                      <div className="schedule-date-icon" aria-hidden="true">
                        <span>
                          {new Date(item.scheduled_at).toLocaleDateString(
                            undefined,
                            { month: "short" },
                          )}
                        </span>
                        <strong>{new Date(item.scheduled_at).getDate()}</strong>
                      </div>
                      <div className="schedule-item-content">
                        <strong>{item.title}</strong>
                        <span>
                          {application
                            ? `${application.job.title} · ${application.job.company.name}`
                            : "Application"}
                        </span>
                        <time dateTime={item.scheduled_at}>
                          {formatDate(item.scheduled_at)}
                        </time>
                      </div>
                    </article>
                  );
                })
              )}
            </div>

            <div className="schedule-column">
              <h4>Assessments</h4>
              {upcomingAssessments.length === 0 ? (
                <p className="interview-muted">No upcoming assessments.</p>
              ) : (
                upcomingAssessments.slice(0, 5).map((item) => {
                  const application = applicationById.get(item.application_id);

                  return (
                    <article className="schedule-item" key={item.id}>
                      <div
                        className="schedule-date-icon assessment-date-icon"
                        aria-hidden="true"
                      >
                        <span>DUE</span>
                        <strong>
                          {item.due_at ? new Date(item.due_at).getDate() : "—"}
                        </strong>
                      </div>
                      <div className="schedule-item-content">
                        <strong>{item.title}</strong>
                        <span>
                          {application
                            ? `${application.job.title} · ${application.job.company.name}`
                            : "Application"}
                        </span>
                        <time dateTime={item.due_at ?? undefined}>
                          Due {formatDate(item.due_at)}
                        </time>
                      </div>
                    </article>
                  );
                })
              )}
            </div>
          </div>
        )}
      </section>

      <section className="interview-records">
        <div className="interview-records-heading">
          <div>
            <p className="interview-eyebrow">APPLICATION MANAGEMENT</p>
            <h3>Manage hiring stages</h3>
          </div>

          <label className="interview-application-select">
            <span>Job application</span>
            <select
              value={selectedApplicationId}
              onChange={(event) => setSelectedApplicationId(event.target.value)}
              disabled={loading || applications.length === 0}
            >
              {applications.length === 0 && (
                <option value="">No applications available</option>
              )}
              {applications.map((application) => (
                <option value={application.id} key={application.id}>
                  {application.job.company.name} — {application.job.title}
                </option>
              ))}
            </select>
          </label>
        </div>

        {selectedApplication && (
          <div className="interview-selected-application">
            <div>
              <strong>{selectedApplication.job.title}</strong>
              <span>{selectedApplication.job.company.name}</span>
            </div>
            <span
              className={`application-status status-${selectedApplication.status}`}
            >
              {APPLICATION_STATUS_LABELS[selectedApplication.status]}
            </span>
          </div>
        )}

        <div
          className="interview-tabs"
          role="tablist"
          aria-label="Hiring stage records"
        >
          <button
            type="button"
            role="tab"
            aria-selected={activeTab === "interviews"}
            className={activeTab === "interviews" ? "selected" : ""}
            onClick={() => {
              setActiveTab("interviews");
              setFormOpen(false);
            }}
          >
            Interviews <span>{interviews.length}</span>
          </button>
          <button
            type="button"
            role="tab"
            aria-selected={activeTab === "assessments"}
            className={activeTab === "assessments" ? "selected" : ""}
            onClick={() => {
              setActiveTab("assessments");
              setFormOpen(false);
            }}
          >
            Technical assessments <span>{assessments.length}</span>
          </button>
        </div>

        {error && (
          <div className="interview-error" role="alert">
            <span>{error}</span>
            <button type="button" onClick={() => void refreshAll()}>
              Retry
            </button>
          </div>
        )}

        {recordsLoading ? (
          <p className="interview-state" role="status">
            Loading application records...
          </p>
        ) : !selectedApplication ? (
          <div className="interview-empty">
            <h4>No job applications yet</h4>
            <p>
              Add a job application in Application Tracking before creating
              interviews or assessments.
            </p>
          </div>
        ) : activeTab === "interviews" ? (
          <div className="interview-record-list">
            {interviews.length === 0 ? (
              <div className="interview-empty">
                <h4>No interview rounds yet</h4>
                <p>Add your first interview round for this application.</p>
                <button
                  type="button"
                  className="interview-primary-button"
                  onClick={openCreateInterview}
                >
                  Add interview
                </button>
              </div>
            ) : (
              interviews.map((item) => (
                <InterviewCard
                  key={item.id}
                  interview={item}
                  onEdit={() => openEditInterview(item)}
                  onDelete={() => void handleDeleteInterview(item)}
                />
              ))
            )}
          </div>
        ) : (
          <div className="interview-record-list">
            {assessments.length === 0 ? (
              <div className="interview-empty">
                <h4>No technical assessments yet</h4>
                <p>
                  Track coding tests, take-home tasks and other assessments
                  here.
                </p>
                <button
                  type="button"
                  className="interview-primary-button"
                  onClick={openCreateAssessment}
                >
                  Add assessment
                </button>
              </div>
            ) : (
              assessments.map((item) => (
                <AssessmentCard
                  key={item.id}
                  assessment={item}
                  onEdit={() => openEditAssessment(item)}
                  onDelete={() => void handleDeleteAssessment(item)}
                />
              ))
            )}
          </div>
        )}
      </section>

      {formOpen && (
        <div
          className="interview-modal-backdrop"
          onMouseDown={(event) => {
            if (event.target === event.currentTarget && !saving) {
              setFormOpen(false);
            }
          }}
        >
          <section
            className="interview-form-panel"
            role="dialog"
            aria-modal="true"
            aria-labelledby="interview-form-title"
          >
            <div className="interview-form-heading">
              <div>
                <p className="interview-eyebrow">
                  {activeTab === "interviews"
                    ? "INTERVIEW DETAILS"
                    : "ASSESSMENT DETAILS"}
                </p>
                <h3 id="interview-form-title">
                  {formMode === "edit" ? "Edit" : "Add"}{" "}
                  {activeTab === "interviews"
                    ? "interview round"
                    : "technical assessment"}
                </h3>
              </div>
              <button
                type="button"
                className="interview-close-button"
                onClick={() => setFormOpen(false)}
                disabled={saving}
                aria-label="Close form"
              >
                ×
              </button>
            </div>

            {activeTab === "interviews" ? (
              <form onSubmit={handleInterviewSubmit}>
                <div className="interview-form-grid">
                  <label>
                    Round number
                    <input
                      type="number"
                      min="1"
                      max="100"
                      required
                      value={interviewForm.round_number}
                      onChange={(event) =>
                        setInterviewForm({
                          ...interviewForm,
                          round_number: event.target.value,
                        })
                      }
                    />
                  </label>
                  <label>
                    Interview type
                    <select
                      value={interviewForm.interview_type}
                      onChange={(event) =>
                        setInterviewForm({
                          ...interviewForm,
                          interview_type: event.target.value as InterviewType,
                        })
                      }
                    >
                      {INTERVIEW_TYPES.map((type) => (
                        <option key={type} value={type}>
                          {formatLabel(type)}
                        </option>
                      ))}
                    </select>
                  </label>
                </div>

                <label>
                  Interview title
                  <input
                    required
                    maxLength={255}
                    value={interviewForm.title}
                    onChange={(event) =>
                      setInterviewForm({
                        ...interviewForm,
                        title: event.target.value,
                      })
                    }
                    placeholder="e.g. Technical interview with engineering team"
                  />
                </label>

                <div className="interview-form-grid">
                  <label>
                    Date and time
                    <input
                      type="datetime-local"
                      required
                      value={interviewForm.scheduled_at}
                      onChange={(event) =>
                        setInterviewForm({
                          ...interviewForm,
                          scheduled_at: event.target.value,
                        })
                      }
                    />
                  </label>
                  <label>
                    Duration (minutes)
                    <input
                      type="number"
                      min="1"
                      max="1440"
                      value={interviewForm.duration_minutes}
                      onChange={(event) =>
                        setInterviewForm({
                          ...interviewForm,
                          duration_minutes: event.target.value,
                        })
                      }
                    />
                  </label>
                </div>

                <div className="interview-form-grid">
                  <label>
                    Interviewer name
                    <input
                      maxLength={255}
                      value={interviewForm.interviewer_name}
                      onChange={(event) =>
                        setInterviewForm({
                          ...interviewForm,
                          interviewer_name: event.target.value,
                        })
                      }
                    />
                  </label>
                  <label>
                    Interviewer email
                    <input
                      type="email"
                      maxLength={255}
                      value={interviewForm.interviewer_email}
                      onChange={(event) =>
                        setInterviewForm({
                          ...interviewForm,
                          interviewer_email: event.target.value,
                        })
                      }
                    />
                  </label>
                </div>

                <label>
                  Location
                  <input
                    maxLength={500}
                    value={interviewForm.location}
                    onChange={(event) =>
                      setInterviewForm({
                        ...interviewForm,
                        location: event.target.value,
                      })
                    }
                    placeholder="Office address or online"
                  />
                </label>

                <label>
                  Meeting URL
                  <input
                    type="url"
                    maxLength={2048}
                    value={interviewForm.meeting_url}
                    onChange={(event) =>
                      setInterviewForm({
                        ...interviewForm,
                        meeting_url: event.target.value,
                      })
                    }
                    placeholder="https://..."
                  />
                </label>

                {formMode === "edit" && (
                  <>
                    <div className="interview-form-grid">
                      <label>
                        Interview status
                        <select
                          value={interviewForm.status}
                          onChange={(event) =>
                            setInterviewForm({
                              ...interviewForm,
                              status: event.target.value as InterviewStatus,
                            })
                          }
                        >
                          {INTERVIEW_STATUSES.map((status) => (
                            <option key={status} value={status}>
                              {formatLabel(status)}
                            </option>
                          ))}
                        </select>
                      </label>
                      <label>
                        Outcome
                        <select
                          value={interviewForm.outcome}
                          onChange={(event) =>
                            setInterviewForm({
                              ...interviewForm,
                              outcome: event.target.value as InterviewOutcome,
                            })
                          }
                        >
                          {INTERVIEW_OUTCOMES.map((outcome) => (
                            <option key={outcome} value={outcome}>
                              {formatLabel(outcome)}
                            </option>
                          ))}
                        </select>
                      </label>
                    </div>
                    <label>
                      Interview feedback
                      <textarea
                        rows={3}
                        maxLength={10000}
                        value={interviewForm.feedback}
                        onChange={(event) =>
                          setInterviewForm({
                            ...interviewForm,
                            feedback: event.target.value,
                          })
                        }
                      />
                    </label>
                  </>
                )}

                <label>
                  Preparation notes
                  <textarea
                    rows={4}
                    maxLength={10000}
                    value={interviewForm.preparation_notes}
                    onChange={(event) =>
                      setInterviewForm({
                        ...interviewForm,
                        preparation_notes: event.target.value,
                      })
                    }
                    placeholder="Topics to revise, questions to ask, preparation checklist..."
                  />
                </label>

                <FormActions
                  saving={saving}
                  error={formError}
                  onCancel={() => setFormOpen(false)}
                  submitLabel={
                    formMode === "edit" ? "Save changes" : "Create interview"
                  }
                />
              </form>
            ) : (
              <form onSubmit={handleAssessmentSubmit}>
                <label>
                  Assessment title
                  <input
                    required
                    maxLength={255}
                    value={assessmentForm.title}
                    onChange={(event) =>
                      setAssessmentForm({
                        ...assessmentForm,
                        title: event.target.value,
                      })
                    }
                    placeholder="e.g. Python coding challenge"
                  />
                </label>

                <label>
                  Assessment type
                  <select
                    value={assessmentForm.assessment_type}
                    onChange={(event) =>
                      setAssessmentForm({
                        ...assessmentForm,
                        assessment_type: event.target.value as AssessmentType,
                      })
                    }
                  >
                    {ASSESSMENT_TYPES.map((type) => (
                      <option key={type} value={type}>
                        {formatLabel(type)}
                      </option>
                    ))}
                  </select>
                </label>

                <div className="interview-form-grid">
                  <label>
                    Assigned at
                    <input
                      type="datetime-local"
                      required
                      value={assessmentForm.assigned_at}
                      onChange={(event) =>
                        setAssessmentForm({
                          ...assessmentForm,
                          assigned_at: event.target.value,
                        })
                      }
                    />
                  </label>
                  <label>
                    Due at
                    <input
                      type="datetime-local"
                      value={assessmentForm.due_at}
                      onChange={(event) =>
                        setAssessmentForm({
                          ...assessmentForm,
                          due_at: event.target.value,
                        })
                      }
                    />
                  </label>
                </div>

                <label>
                  Assessment URL
                  <input
                    type="url"
                    maxLength={2048}
                    value={assessmentForm.assessment_url}
                    onChange={(event) =>
                      setAssessmentForm({
                        ...assessmentForm,
                        assessment_url: event.target.value,
                      })
                    }
                    placeholder="https://..."
                  />
                </label>

                <label>
                  Instructions
                  <textarea
                    rows={4}
                    maxLength={10000}
                    value={assessmentForm.instructions}
                    onChange={(event) =>
                      setAssessmentForm({
                        ...assessmentForm,
                        instructions: event.target.value,
                      })
                    }
                  />
                </label>

                {formMode === "edit" && (
                  <>
                    <div className="interview-form-grid">
                      <label>
                        Status
                        <select
                          value={assessmentForm.status}
                          onChange={(event) =>
                            setAssessmentForm({
                              ...assessmentForm,
                              status: event.target.value as AssessmentStatus,
                            })
                          }
                        >
                          {ASSESSMENT_STATUSES.map((status) => (
                            <option key={status} value={status}>
                              {formatLabel(status)}
                            </option>
                          ))}
                        </select>
                      </label>
                      <label>
                        Submitted at
                        <input
                          type="datetime-local"
                          value={assessmentForm.submitted_at}
                          onChange={(event) =>
                            setAssessmentForm({
                              ...assessmentForm,
                              submitted_at: event.target.value,
                            })
                          }
                        />
                      </label>
                    </div>

                    <label>
                      Submission URL
                      <input
                        type="url"
                        maxLength={2048}
                        value={assessmentForm.submission_url}
                        onChange={(event) =>
                          setAssessmentForm({
                            ...assessmentForm,
                            submission_url: event.target.value,
                          })
                        }
                        placeholder="https://..."
                      />
                    </label>

                    <label>
                      Result notes
                      <textarea
                        rows={3}
                        maxLength={10000}
                        value={assessmentForm.result_notes}
                        onChange={(event) =>
                          setAssessmentForm({
                            ...assessmentForm,
                            result_notes: event.target.value,
                          })
                        }
                      />
                    </label>
                  </>
                )}

                <FormActions
                  saving={saving}
                  error={formError}
                  onCancel={() => setFormOpen(false)}
                  submitLabel={
                    formMode === "edit" ? "Save changes" : "Create assessment"
                  }
                />
              </form>
            )}
          </section>
        </div>
      )}
    </section>
  );
}

function MetricCard({
  label,
  value,
  detail,
}: {
  label: string;
  value: number;
  detail: string;
}) {
  return (
    <article className="interview-metric-card">
      <span>{label}</span>
      <strong>{value}</strong>
      <small>{detail}</small>
    </article>
  );
}

function InterviewCard({
  interview,
  onEdit,
  onDelete,
}: {
  interview: InterviewRound;
  onEdit: () => void;
  onDelete: () => void;
}) {
  return (
    <article className="hiring-record-card">
      <div className="hiring-record-main">
        <div className="hiring-record-icon" aria-hidden="true">
          ↗
        </div>
        <div className="hiring-record-content">
          <div className="hiring-record-title">
            <h4>{interview.title}</h4>
            <span className={`record-status record-${interview.status}`}>
              {formatLabel(interview.status)}
            </span>
          </div>
          <p>
            Round {interview.round_number} ·{" "}
            {formatLabel(interview.interview_type)}
            {interview.duration_minutes
              ? ` · ${interview.duration_minutes} min`
              : ""}
          </p>
          <div className="hiring-record-meta">
            <span>{formatDate(interview.scheduled_at)}</span>
            {interview.interviewer_name && (
              <span>{interview.interviewer_name}</span>
            )}
            {interview.location && <span>{interview.location}</span>}
          </div>
          {interview.preparation_notes && (
            <p className="record-notes">{interview.preparation_notes}</p>
          )}
          {interview.feedback && (
            <p className="record-feedback">
              <strong>Feedback:</strong> {interview.feedback}
            </p>
          )}
          {interview.meeting_url && (
            <a
              href={interview.meeting_url}
              target="_blank"
              rel="noopener noreferrer"
            >
              Open meeting link
            </a>
          )}
        </div>
      </div>
      <div className="hiring-record-actions">
        <span className="record-outcome">{formatLabel(interview.outcome)}</span>
        <button type="button" onClick={onEdit}>
          Edit
        </button>
        <button type="button" className="record-delete" onClick={onDelete}>
          Delete
        </button>
      </div>
    </article>
  );
}

function AssessmentCard({
  assessment,
  onEdit,
  onDelete,
}: {
  assessment: TechnicalAssessment;
  onEdit: () => void;
  onDelete: () => void;
}) {
  return (
    <article className="hiring-record-card">
      <div className="hiring-record-main">
        <div className="hiring-record-icon assessment-icon" aria-hidden="true">
          ⌘
        </div>
        <div className="hiring-record-content">
          <div className="hiring-record-title">
            <h4>{assessment.title}</h4>
            <span className={`record-status record-${assessment.status}`}>
              {formatLabel(assessment.status)}
            </span>
          </div>
          <p>{formatLabel(assessment.assessment_type)}</p>
          <div className="hiring-record-meta">
            <span>Assigned: {formatDate(assessment.assigned_at)}</span>
            <span>Due: {formatDate(assessment.due_at)}</span>
            {assessment.submitted_at && (
              <span>Submitted: {formatDate(assessment.submitted_at)}</span>
            )}
          </div>
          {assessment.instructions && (
            <p className="record-notes">{assessment.instructions}</p>
          )}
          {assessment.result_notes && (
            <p className="record-feedback">
              <strong>Result:</strong> {assessment.result_notes}
            </p>
          )}
          <div className="assessment-links">
            {assessment.assessment_url && (
              <a
                href={assessment.assessment_url}
                target="_blank"
                rel="noopener noreferrer"
              >
                Assessment instructions
              </a>
            )}
            {assessment.submission_url && (
              <a
                href={assessment.submission_url}
                target="_blank"
                rel="noopener noreferrer"
              >
                View submission
              </a>
            )}
          </div>
        </div>
      </div>
      <div className="hiring-record-actions">
        <button type="button" onClick={onEdit}>
          Edit
        </button>
        <button type="button" className="record-delete" onClick={onDelete}>
          Delete
        </button>
      </div>
    </article>
  );
}

function FormActions({
  saving,
  error,
  onCancel,
  submitLabel,
}: {
  saving: boolean;
  error: string;
  onCancel: () => void;
  submitLabel: string;
}) {
  return (
    <>
      {error && (
        <p className="interview-form-error" role="alert">
          {error}
        </p>
      )}
      <div className="interview-form-actions">
        <button
          type="button"
          className="interview-secondary-button"
          onClick={onCancel}
          disabled={saving}
        >
          Cancel
        </button>
        <button
          type="submit"
          className="interview-primary-button"
          disabled={saving}
        >
          {saving ? "Saving..." : submitLabel}
        </button>
      </div>
    </>
  );
}

export default InterviewWorkspace;
