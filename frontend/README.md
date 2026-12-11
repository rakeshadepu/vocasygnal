# VocaSygnal Frontend

The VocaSygnal frontend is a responsive React and TypeScript application for exploring learning progress and managing personalized learning roadmaps.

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

### User Experience

- Responsive layouts for desktop, tablet and mobile.
- Light, dark and system appearance preferences.
- Accessible navigation, form labels and status indicators.
- Consistent components and shared design styles.
- Loading, empty, success and error states.
- External resource links opened safely in a new tab.

## Technology Stack

- React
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
│   │   ├── dashboard/
│   │   ├── roadmap/
│   │   └── common/
│   ├── hooks/
│   ├── services/
│   ├── types/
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

Do not put API secrets, private credentials or sensitive tokens in Vite environment variables. Variables prefixed with `VITE_` are exposed to the browser.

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
4. Select **View progress** to load your learning dashboard.
5. Use the navigation to switch between the dashboard and learning roadmap.
6. Generate a roadmap if one has not yet been created.
7. Open a learning goal to manage its milestones and recommended resources.
8. Update statuses as you make progress.

## Backend API Integration

The frontend communicates with the VocaSygnal REST API.

### Learning Progress

```http
GET /api/v1/candidates/{candidate_id}/learning-progress
```

### Learning Roadmap

```http
GET  /api/v1/candidates/{candidate_id}/learning-roadmap

POST /api/v1/candidates/{candidate_id}/learning-roadmap/generate

PATCH /api/v1/candidates/{candidate_id}/learning-roadmap/{goal_id}
```

### Learning Milestones

```http
GET  /api/v1/candidates/{candidate_id}/learning-roadmap/{goal_id}/milestones

POST /api/v1/candidates/{candidate_id}/learning-roadmap/{goal_id}/milestones

PATCH /api/v1/candidates/{candidate_id}/learning-roadmap/{goal_id}/milestones/{milestone_id}
```

### Recommended Learning Resources

```http
GET /api/v1/candidates/{candidate_id}/learning-roadmap/{goal_id}/resources

PUT /api/v1/candidates/{candidate_id}/learning-roadmap/{goal_id}/resources/{resource_id}
```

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

**Important implementation details:**

- Learning goals are generated from candidate skill gaps. They cannot currently be created or deleted individually.
- A goal can only be marked completed when all its milestones are completed.
- Milestones can be created and their statuses updated, but cannot currently be edited or deleted.
- Resource recommendations are retrieved for individual learning goals.
- Resource progress can be tracked, but resource entries cannot currently be edited or deleted.
- The backend supports creating shared resource catalog entries. However, the frontend does not currently expose this operation because a general skills-listing endpoint is not available for selecting skill IDs.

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

## Development Principles

The frontend follows these principles:

- Reusable and maintainable React components.
- Strict TypeScript typing.
- Separation of UI, API services and data types.
- Accessible and responsive interfaces.
- Consistent light and dark theme support.
- Safe handling of external links and user input.
- No exposure of private credentials in client-side code.
- Meaningful error handling and predictable UI states.
- Automated testing for components and API services.

## License

See the repository's root-level license file for licensing information.
