
# VocaSygnal - System Architecture

## 1. Architecture Overview

VocaSygnal follows a modular monolithic architecture.

The frontend communicates with the backend through
versioned REST APIs.

The backend separates API handling, business logic,
data access, and persistence.

## 2. Backend Layers

### API Layer
Handles HTTP requests, routing, and response validation.

### Service Layer
Contains application business logic.

### Repository Layer
Handles database queries and persistence.

### Database Layer
Uses SQLAlchemy ORM and PostgreSQL.

### ML Layer
Contains NLP processing, skill extraction,
job matching, and machine learning workflows.

## 3. Database Entities

The database contains entities supporting job intelligence,
candidate profiles, recommendations, and learning progress.

Core entities:

- Company
- Job
- Skill
- JobSkill
- Candidate
- CandidateSkill
- RecommendationFeedback
- CandidateLearningGoal
- CandidateLearningMilestone

Additional entities support skill prerequisites,
learning resources, and learning progress.

## 4. Relationships

- One company can publish multiple jobs.
- One job can require multiple skills.
- One skill can belong to multiple jobs.
- JobSkill represents the many-to-many job-skill relationship.
- One candidate can have multiple candidate skills.
- Candidates can receive personalized job recommendations.
- Recommendation feedback records candidate interactions.
- One candidate can have multiple learning goals.
- One learning goal can contain multiple milestones.
- Milestones track progress towards individual learning goals.


## 5. Technology Decisions

- FastAPI for REST API development.
- SQLAlchemy 2.0 for database operations.
- PostgreSQL for relational data storage.
- Alembic for database migrations.
- Pydantic Settings for application configuration.

## 6. Architectural Principles

- Separation of concerns.
- Modular design.
- Dependency injection.
- Explicit database migrations.
- Automated testing.
- Reproducible development.
- Secure configuration management.

## 7. Future Extensions

Potential future improvements include:

- Authentication and authorization.
- Background job processing.
- Automated job ingestion pipelines.
- Semantic job matching.
- Advanced recommendation models.
- Frontend dashboard and visualization.
- Deployment and production monitoring.

## 8. Job Management Module

The job management module handles vacancy creation,
retrieval, modification, deletion and filtering.

### API Layer
Provides REST endpoints for jobs and companies.

### Schema Layer
Uses Pydantic for request and response validation.

### Service Layer
Implements job creation, duplicate detection,
company validation and business rules.

### Repository Layer
Implements SQLAlchemy database operations.

### Database Layer
Persists job and company records in PostgreSQL.

### Supported Operations
- Create company
- Retrieve companies
- Create job
- Retrieve job
- Update job
- Delete job
- Search and filter vacancies
- Paginate results

## 9. Learning and Progress Tracking Module

The learning module helps candidates address skill gaps
identified through job-market analysis.

### Learning Roadmaps

Generates personalized learning goals based on candidate
skills and job requirements.

### Learning Milestones

Allows candidates to divide learning goals into smaller
tasks with estimated hours and progress statuses.

Supported milestone statuses:

- planned
- in_progress
- completed

### Progress Tracking

Tracks completed milestones and calculates goal-level
completion percentages.

A learning goal cannot be marked as completed while
it contains unfinished milestones.

Roadmap regeneration preserves existing milestone progress.
