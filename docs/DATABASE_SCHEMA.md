# Database schema

SQLAlchemy models use SQLite locally. Flask-Migrate owns schema changes; `db.create_all()` is available only through the explicit bootstrap command, not on every application startup.

## Tables

- **users**: `id`, `full_name`, unique indexed `email`, unique indexed optional `student_id`, `password_hash`, indexed `role`, `department`, `academic_year`, `phone`, `profile_image`, `is_active`, `created_at`, `updated_at`. Roles are `student` and `admin`.
- **courses**: `id`, unique indexed `course_code`, `title`, `description`, indexed `department`, `credit_hours`, `instructor`, `capacity`, `image`, indexed `is_active`, timestamps.
- **enrollments**: `id`, `student_id`, `course_id`, `enrollment_date`, indexed `status`; a unique constraint prevents duplicate student/course pairs.
- **grades**: `id`, `student_id`, `course_id`, `grade_value`, `letter_grade`, `semester`, `academic_year`, `comments`, timestamps; a unique constraint prevents duplicate grades for the same student/course/term.
- **complaints**: `id`, `student_id`, `subject`, `message`, `category`, indexed `status`, `admin_response`, timestamps.
- **announcements**: `id`, `title`, `content`, nullable `author_id`, `target_audience`, indexed `is_published`, timestamps.
- **contact_messages**: `id`, `name`, `email`, `subject`, `message`, indexed `status`, `created_at`.

Foreign-key behavior: student-owned enrollments, grades and complaints cascade on student deletion; course-owned enrollments and grades cascade on course deletion; announcement authors are set null on account deletion. API deletion of a course consequently removes associated academic records, so use it cautiously.

## ER diagram

```mermaid
erDiagram
  USERS ||--o{ ENROLLMENTS : enrolls
  COURSES ||--o{ ENROLLMENTS : contains
  USERS ||--o{ GRADES : receives
  COURSES ||--o{ GRADES : assesses
  USERS ||--o{ COMPLAINTS : submits
  USERS ||--o{ ANNOUNCEMENTS : authors
  USERS { int id PK string email UK string role }
  COURSES { int id PK string course_code UK }
  ENROLLMENTS { int id PK int student_id FK int course_id FK }
  GRADES { int id PK int student_id FK int course_id FK }
  COMPLAINTS { int id PK int student_id FK }
  ANNOUNCEMENTS { int id PK int author_id FK }
  CONTACT_MESSAGES { int id PK string email }
```

The Pentest Lab has its own separate `instance/pentest_lab.sqlite` database and is not part of these production application tables.
