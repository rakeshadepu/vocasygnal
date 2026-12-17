# VocaSygnal Frontend

The VocaSygnal frontend is a responsive React and TypeScript application for tracking learning progress, managing personalized learning roadmaps, discovering job opportunities and managing saved jobs based on candidate skills, experience and feedback.

Built with React, TypeScript, Vite and CSS.

## Features

### Learning Progress Dashboard

- Overview of learning goals and completion percentage.
- Estimated, completed and remaining learning hours.
- Milestone completion analytics.
- Skill-level progress.
- Recent learning activity.
- Loading, empty and error states.

### Learning Roadmap Management

- View personalized learning goals generated from candidate skill gaps.
- Generate or refresh a learning roadmap.
- Track goal statuses: planned, in progress and completed.
- View goal priorities, estimated hours, skill demand and prerequisites.
- View and create learning milestones.
- Update milestone statuses.
- Browse recommended learning resources for each goal.
- Track resource progress.
- Validate user input and display API operation feedback.

### Personalized Job Recommendations

- View job opportunities ranked by candidate skills and experience.
- Display skill match percentages and personalization scores.
- Explore matched skills and skills that need improvement.
- View detailed recommendation explanations and skill score breakdowns.
- Filter opportunities by location, employment type and minimum match percentage.
- Submit feedback: interested, not interested, saved or applied.
- Navigate paginated recommendation results.
- Open original job postings through safely handled external links.
- Handle loading, empty, error and retry states.

### Saved Jobs Management

- View job opportunities saved from personalized recommendations.
- Display job titles, company names, locations and employment types.
- Open original job postings through safely handled external links.
- Mark saved jobs as interested or applied.
- Remove jobs from the saved list with confirmation.
- Navigate paginated saved job results.
- Handle loading, empty, error and retry states.
- Retrieve job and company details through existing backend APIs.

### Saved Job Comparison Workspace

- Select up to three saved job opportunities for comparison.
- Compare job titles, companies, locations and employment types.
- Review posted dates, descriptions and job sources.
- Highlight differences between selected opportunities.
- Open original job listings directly from the comparison.
- Remove individual jobs from comparison without deleting saved jobs.
- Clear the current comparison selection.
- Use the responsive comparison table on desktop, tablet and mobile.
- Support light, dark and system themes.
- Provide accessible selection controls and comparison feedback.

### User Experience

- Responsive layouts for desktop, tablet and mobile.
- Light, dark and system appearance preferences.
- Accessible navigation, form labels and status indicators.
- Consistent components and shared design styles.
- Loading, empty, success and error states.
- External resource links opened safely in a new tab.

## Technology Stack

- React 19
- TypeScript
- Vite
- CSS
- Vitest
- React Testing Library
- ESLint

## Project Structure

```text
frontend/
├── src/
│   ├── components/
│   │   ├── common/
│   │   ├── dashboard/
│   │   ├── roadmap/
│   │   ├── recommendations/
│   │   └── savedJobs/
│   ├── hooks/
│   ├── services/
│   ├── types/
│   │   └── jobs.ts
│   ├── utils/
│   ├── App.tsx
│   ├── App.css
│   └── main.tsx
├── public/
├── package.json
└── README.md
```

## Getting Started

### Prerequisites

- Node.js (LTS recommended)
- npm
- A running VocaSygnal backend API

### Installation

From the frontend directory:

```bash
npm install
```

### Environment Configuration

Create a `.env` file in the frontend directory:

```env
VITE_API_BASE_URL=http://localhost:8000/api/v1
```

Change the URL to match your backend deployment.

**Security note:** Do not put API secrets, private credentials or sensitive tokens in Vite environment variables. Variables prefixed with `VITE_` are exposed to the browser.

### Start Development Server

```bash
npm run dev
```

The application will be available at the local URL displayed by Vite, normally:

```text
http://localhost:5173
```

## Using the Application

1. Start the VocaSygnal backend.
2. Open the frontend in your browser.
3. Enter your candidate ID.
4. Select **Load candidate**.
5. Use the navigation to switch between:
   - Learning dashboard
   - Learning roadmap
   - Job recommendations
6. Generate a learning roadmap if one has not yet been created.
7. Open learning goals to manage milestones and recommended resources.
8. Explore personalized job recommendations, apply filters and review match explanations.
9. Submit feedback on recommended jobs to personalize future recommendations.\
10. Open Saved jobs to review saved opportunities.
11. Mark saved opportunities as interested or applied, or remove them from your saved list.
12. Select two or three saved jobs to compare their details side by side.

**Note:** Job recommendations require the candidate to have skills registered in the backend.

## Backend API Integration

The frontend communicates with the VocaSygnal REST API.

All endpoints below use the configured API base URL.

### Learning Progress

```http
GET /candidates/{candidate_id}/learning-progress
```

### Learning Roadmap

```http
GET   /candidates/{candidate_id}/learning-roadmap

POST  /candidates/{candidate_id}/learning-roadmap/generate

PATCH /candidates/{candidate_id}/learning-roadmap/{goal_id}
```

### Learning Milestones

```http
GET   /candidates/{candidate_id}/learning-roadmap/{goal_id}/milestones

POST  /candidates/{candidate_id}/learning-roadmap/{goal_id}/milestones

PATCH /candidates/{candidate_id}/learning-roadmap/{goal_id}/milestones/{milestone_id}
```

### Recommended Learning Resources

```http
GET /candidates/{candidate_id}/learning-roadmap/{goal_id}/resources

PUT /candidates/{candidate_id}/learning-roadmap/{goal_id}/resources/{resource_id}
```

### Personalized Job Recommendations

```http
GET /candidates/{candidate_id}/recommendations

GET /candidates/{candidate_id}/recommendations/{job_id}/explanation

GET /candidates/{candidate_id}/recommendations/evaluation
```

Supported recommendation query parameters:

- `location`
- `employment_type`
- `min_match`
- `page`
- `page_size`

### Recommendation Feedback

```http
PUT    /candidates/{candidate_id}/feedback/{job_id}

GET    /candidates/{candidate_id}/feedback

DELETE /candidates/{candidate_id}/feedback/{job_id}
```

Supported feedback statuses:

- `interested`
- `not_interested`
- `saved`
- `applied`

### Saved Jobs

The Saved Jobs interface reuses recommendation feedback and existing job/company detail endpoints.

```http
GET    /candidates/{candidate_id}/feedback?page=1&page_size=100

GET    /jobs/{job_id}

GET    /companies/{company_id}

PUT    /candidates/{candidate_id}/feedback/{job_id}

DELETE /candidates/{candidate_id}/feedback/{job_id}

DELETE /candidates/{candidate_id}/feedback/{job_id}


### Recommendation Analytics

The Recommendation Analytics dashboard provides:

- Precision@K, Recall@K and NDCG@K evaluation metrics.
- Configurable evaluation size (K = 5, 10, 20, 50 or 100).
- Recommendation feedback distribution.
- Saved, interested, applied and not-interested feedback counts.
- Loading, empty, error and retry states.

API endpoints used:

```http
GET /candidates/{candidate_id}/recommendations/evaluation?k=10
GET /candidates/{candidate_id}/feedback?page=1&page_size=100
```

Evaluation metrics are calculated by the backend using the current
recommendation ranking and recorded feedback.

Feedback relevance grades:

- Saved: 2
- Interested: 1
- Not interested: excluded from relevant feedback
- Applied: excluded from relevant feedback

The dashboard does not display historical performance trends because
the current API does not provide historical evaluation snapshots.

## Current API Limitations

The frontend reflects the operations currently supported by the backend.

| Operation | Availability |
|---|---|
| View and generate learning goals | Supported |
| Update goal status | Supported |
| Create milestones | Supported |
| Update milestone status | Supported |
| Edit or delete milestones | Not supported |
| Create or delete individual learning goals | Not supported |
| View recommended resources | Supported |
| Update resource progress | Supported |
| Edit or delete resource entries | Not supported |
| View personalized job recommendations | Supported |
| Filter recommendations and paginate results | Supported |
| View recommendation explanations | Supported |
| Submit recommendation feedback | Supported |
| View recommendation evaluation metrics | Backend supported; no dedicated frontend view |
| Remove recommendation feedback | Backend supported; no dedicated frontend action |
| View saved jobs | Supported |
| View job and company details | Supported |
| Change saved jobs to interested or applied | Supported |
| Remove saved jobs | Supported |
| Compare saved job details | Supported in frontend using existing job data |

**Important implementation details:**

- Learning goals are generated from candidate skill gaps. They cannot currently be created or deleted individually.
- A goal can only be marked completed when all its milestones are completed.
- Milestones can be created and their statuses updated, but cannot currently be edited or deleted.
- Resource recommendations are retrieved for individual learning goals.
- Resource progress can be tracked, but resource entries cannot currently be edited or deleted.
- The backend supports creating shared resource catalog entries. However, the frontend does not currently expose this operation because a general skills-listing endpoint is not available for selecting skill IDs.
- Job recommendations require the candidate to have skills registered in the backend.
- Recommendation filtering and pagination are handled by the backend API.
- Recommendation scores and explanations are provided by the backend; the frontend does not reimplement the recommendation algorithm.
- Feedback influences future recommendation personalization.
- Saved job comparison is performed entirely in the frontend using existing saved job, job detail and company detail data. It does not generate or infer recommendation scores.

These limitations can be addressed when the corresponding backend capabilities become available.

## Testing and Quality Checks

Run the frontend test suite:

```bash
npm run test
```

Run TypeScript checks:

```bash
npx tsc --noEmit
```

Run ESLint:

```bash
npm run lint
```

Create a production build:

```bash
npm run build
```

Check for whitespace errors in Git changes:

```bash
git diff --check
```

## Development Principles

The frontend follows these principles:

- Reusable and maintainable React components.
- Strict TypeScript typing.
- Separation of UI, API services and data types.
- Accessible and responsive interfaces.
- Consistent light, dark and system theme support.
- Safe handling of external links and user input.
- No exposure of private credentials in client-side code.
- Meaningful error handling and predictable UI states.
- Automated testing for components and API services.
- Recommendation scores and explanations are sourced from backend APIs.
- Candidate data and feedback are handled through API services rather than browser credential storage.
- Paginated data requests support cancellation to avoid stale responses.
- Minimal dependencies and efficient rendering.

## License

See the repository's root-level license file for licensing information.