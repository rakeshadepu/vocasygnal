# VocaSygnal API Reference

## 1. Overview

VocaSygnal exposes versioned REST APIs through FastAPI.

Base URL (local development):

`http://localhost:8000/api/v1`

Interactive API documentation:

`http://localhost:8000/docs`

All identifiers use UUIDs unless otherwise specified.

## 2. Learning Roadmap APIs

### Generate a learning roadmap

`POST /candidates/{candidate_id}/learning-roadmap/generate`

Generates a personalized learning roadmap using candidate skills and relevant job requirements.

Optional query parameters:

- `location`: Filter jobs by location.
- `employment_type`: Filter by employment type.
- `min_match`: Minimum job match percentage (0-100).

### Retrieve a learning roadmap

`GET /candidates/{candidate_id}/learning-roadmap`

Returns the candidate's learning goals and progress information.

### Update a learning goal

`PATCH /candidates/{candidate_id}/learning-roadmap/{goal_id}`

Example request:

```json
{
  "status": "in_progress"
}
```

A goal cannot be marked as `completed` while it has unfinished milestones.

The response includes:

- `total_milestones`
- `completed_milestones`
- `milestone_completion_percentage`

## 3. Learning Milestone APIs

### Create a milestone

`POST /candidates/{candidate_id}/learning-roadmap/{goal_id}/milestones`

Returns HTTP 201 when successful.

Example request:

```json
{
  "title": "Complete SQL fundamentals",
  "description": "Study queries, joins and aggregations.",
  "estimated_hours": 10
}
```

### Retrieve milestones

`GET /candidates/{candidate_id}/learning-roadmap/{goal_id}/milestones`

Returns milestones associated with the specified goal.

### Update milestone status

`PATCH /candidates/{candidate_id}/learning-roadmap/{goal_id}/milestones/{milestone_id}`

Example request:

```json
{
  "status": "completed"
}
```

Supported statuses:

- `planned`
- `in_progress`
- `completed`

When a milestone is completed, `completed_at` is populated. When moved back to another status, `completed_at` is cleared.

## 4. Milestone Response Fields

- `id`
- `goal_id`
- `title`
- `description`
- `estimated_hours`
- `status`
- `completed_at`
- `created_at`
- `updated_at`

## 5. Error Responses

| HTTP status | Meaning |
|---|---|
| 404 | Candidate, learning goal or milestone not found |
| 409 | Duplicate milestone for the same learning goal |
| 422 | Invalid request or unfinished milestones prevent goal completion |

## 6. Progress Calculation

Goal milestone completion percentage:

`(completed milestones / total milestones) * 100`

If a goal has no milestones, its milestone completion percentage is zero.

Roadmap regeneration preserves existing milestone records and their progress.


## 7. Learning Progress Analytics

### Retrieve candidate learning progress

`GET /candidates/{candidate_id}/learning-progress`

Returns a consolidated learning progress report for a candidate, including goal, resource and milestone analytics.

#### Response structure

**Overview (`overview`)**

- `total_goals`: Total learning goals.
- `completed_goals`: Completed goals.
- `in_progress_goals`: Goals currently in progress.
- `planned_goals`: Goals not yet started.
- `completion_percentage`: Percentage of completed goals.

**Goal hours (`hours`)**

- `total_estimated_hours`: Total estimated learning hours.
- `completed_hours`: Hours assigned to completed goals.
- `remaining_hours`: Hours remaining.

**Resource analytics (`resources`)**

- `total_resources`: Total learning resources.
- `completed_resources`: Completed resources.
- `in_progress_resources`: Resources currently in progress.
- `planned_resources`: Resources not yet started.
- `completion_percentage`: Percentage of completed resources.

**Milestone analytics (`milestones`)**

- `total_milestones`: Total milestones across all learning goals.
- `completed_milestones`: Completed milestones.
- `in_progress_milestones`: Milestones currently in progress.
- `planned_milestones`: Milestones not yet started.
- `completion_percentage`: Percentage of completed milestones.

**Milestone hours (`milestone_hours`)**

- `total_estimated_hours`: Total estimated hours across milestones.
- `completed_hours`: Estimated hours assigned to completed milestones.
- `remaining_hours`: Estimated hours assigned to unfinished milestones.
- `completion_percentage`: Percentage of milestone hours completed.

**Per-skill progress (`skill_progress`)**

Each skill entry includes:

- Skill ID and name.
- Goal status and estimated hours.
- Completed and remaining goal hours.
- Resource counts and completion percentage.
- Total, completed, in-progress and planned milestone counts.
- `milestone_completion_percentage`.

**Recent activity (`recent_activity`)**

Returns up to 10 recent activities, including:

- `learning_goal`
- `learning_resource`
- `learning_milestone`

Each activity includes its item name, current status and last updated timestamp.

#### Calculation rules

- Completion percentages are rounded to two decimal places.
- Milestone completion percentage is calculated using completed milestone count divided by total milestone count.
- Milestone-hour completion percentage uses completed milestone hours divided by total estimated milestone hours.
- When the relevant total is zero, the completion percentage is zero.
- An empty learning roadmap returns zero-valued analytics and empty skill and activity lists.

#### Error responses

- `404`: Candidate not found.


## 8 API Validation

Request and response payloads are validated using Pydantic.

Database operations use SQLAlchemy, with schema changes managed through Alembic migrations.