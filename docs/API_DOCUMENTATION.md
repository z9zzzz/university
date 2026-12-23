# REST API documentation

All endpoints are same-origin JSON under `/api`. Success envelope: `{"success":true,"message":"...","data":{}}`. Failure envelope: `{"success":false,"message":"...","error":"ERROR_CODE"}`. For state-changing requests send the CSRF value from the page's `<meta name="csrf-token">` in `X-CSRFToken`, and send JSON with `Content-Type: application/json`. List endpoints accept `page` and `per_page` (maximum 100); search endpoints accept `q`.

## Authentication

| Method and URL | Auth / role | Request | Success | Common errors |
|---|---|---|---|---|
| `POST /api/auth/register` | Public; creates student | `{ "full_name":"A Student", "email":"a@example.test", "student_id":"NSU-3001", "department":"Science", "academic_year":"Year 1", "password":"LongPassphrase!", "confirm_password":"LongPassphrase!", "terms":true }` | 201; signed-in student | `VALIDATION_ERROR`, `PASSWORD_MISMATCH`, `ALREADY_EXISTS`, CSRF 400 |
| `POST /api/auth/login` | Public | `{ "email":"student01@northstar.local", "password":"Student123!", "remember":false }` | Current user summary | `INVALID_CREDENTIALS` 401 |
| `POST /api/auth/logout` | Signed in | `{}` | Signed out | `UNAUTHORIZED` 401 |
| `GET /api/auth/me` | Signed in | — | Current account details | `UNAUTHORIZED` 401 |
| `POST /api/auth/change-password` | Signed in | `{ "current_password":"...", "new_password":"AtLeastTenCharacters" }` | Password changed | `INVALID_PASSWORD`, `VALIDATION_ERROR`, `PASSWORD_REUSE` |
| `POST /api/auth/forgot-password` | Public | `{ "email":"a@example.test" }` | Generic local-only support message | CSRF 400 |

Password reset does not send email and does not create reset tokens. The response deliberately does not reveal whether an email exists.

## Public data

| Method and URL | Auth / role | Request | Success | Common errors |
|---|---|---|---|---|
| `GET /api/health` | Public | — | `data.status=ok` | — |
| `GET /api/courses` | Public | `q`, `department`, `page`, `per_page` query params | Paginated active courses | `BAD_REQUEST` |
| `GET /api/courses/{course_id}` | Public | — | Active course object | `NOT_FOUND` 404 |
| `GET /api/announcements` | Public | `page`, `per_page` | Published announcements | `BAD_REQUEST` |
| `POST /api/contact` | Public | `{ "name":"A Visitor", "email":"a@example.test", "subject":"Question", "message":"At least ten characters" }` | 201 stored message ID | `VALIDATION_ERROR`, CSRF 400 |

## Student endpoints

All require an active authenticated student session. Identity always comes from the session; client-supplied user IDs are not used to select the current student.

| Method and URL | Request | Response / errors |
|---|---|---|
| `GET /api/student/me` | — | Private profile; `UNAUTHORIZED` / `FORBIDDEN` |
| `PATCH /api/student/me` | Any of `full_name`, `email`, `phone`, `department`, `academic_year` | Updated profile; `VALIDATION_ERROR`, `ALREADY_EXISTS` |
| `GET /api/student/me/enrollments` | Pagination | Current student's enrollments |
| `POST /api/student/enrollments` | `{ "course_id": 1 }` | 201 enrollment; `NOT_FOUND`, `DUPLICATE_ENROLLMENT`, `COURSE_FULL` |
| `DELETE /api/student/enrollments/{enrollment_id}` | — | Removes only the current student's enrollment; `NOT_FOUND` otherwise |
| `GET /api/student/me/grades` | Pagination | Current student's grades only |
| `GET /api/student/me/complaints` | Pagination | Current student's complaints only |
| `POST /api/student/complaints` | `{ "subject":"Support request", "message":"Please help with a university issue.", "category":"General" }` | 201 complaint; `VALIDATION_ERROR` |
| `GET /api/student/complaints/{complaint_id}` | — | Own complaint only; other users' IDs return 404 |

## Administrator endpoints

All require an active session with server-side `admin` role. Students do not gain access by changing browser values.

| Method and URL | Request/query | Result / common errors |
|---|---|---|
| `GET /api/admin/dashboard` | — | Database counts for students, courses, enrollments, unresolved complaints, announcements |
| `GET /api/admin/students` | `q`, `active=true|false`, pagination | Paginated student records |
| `GET /api/admin/students/{student_id}` | — | Student record; 404 if absent |
| `PATCH /api/admin/students/{student_id}` | Allowed profile fields and/or `is_active` | Updated student; validation and duplicate email errors |
| `GET /api/admin/courses` | `q`, pagination | Paginated courses |
| `POST /api/admin/courses` | `course_code`, `title`, `department`, `instructor`; optional description, credit_hours, capacity, is_active | 201 course; duplicate code 409; invalid range 400 |
| `GET /api/admin/courses/{course_id}` | — | Course or 404 |
| `PATCH /api/admin/courses/{course_id}` | Editable course fields | Updated course; duplicate code or validation errors |
| `DELETE /api/admin/courses/{course_id}` | — | Deletes course plus associated enrollments and grades; 404 if absent |
| `GET /api/admin/enrollments` | Optional `student_id`, `course_id`, pagination | Paginated enrollments |
| `GET /api/admin/grades` | Optional `student_id`, pagination | Paginated grade records |
| `POST /api/admin/grades` | `{ "student_id":1, "course_id":1, "grade_value":86, "semester":"Fall", "academic_year":"2026-2027", "comments":"Optional" }` | 201 grade with derived letter; unique term conflicts 409 |
| `PATCH /api/admin/grades/{grade_id}` | `grade_value`, `semester`, `academic_year`, `comments` | Updated grade; invalid range 400 |
| `GET /api/admin/complaints` | Optional `status=open|in_progress|resolved`, pagination | Paginated complaint records |
| `GET /api/admin/complaints/{complaint_id}` | — | Complaint or 404 |
| `PATCH /api/admin/complaints/{complaint_id}` | `{ "status":"in_progress", "admin_response":"We are reviewing this." }` | Updated complaint; invalid status 400 |
| `GET /api/admin/announcements` | Pagination | All announcements, including drafts |
| `POST /api/admin/announcements` | `{ "title":"Campus update", "content":"Details...", "target_audience":"all", "is_published":true }` | 201 announcement; validation error 400 |
| `PATCH /api/admin/announcements/{announcement_id}` | Title/content/audience/published fields | Updated announcement; 404 or validation error |
| `DELETE /api/admin/announcements/{announcement_id}` | — | Deletes announcement; 404 if absent |
| `GET /api/admin/contact-messages` | Pagination | Contact inbox records |
| `PATCH /api/admin/contact-messages/{message_id}` | `{ "status":"reviewed" }` | Updated status; allowed values new/reviewed/closed |

A 401 indicates a missing session. A 403 indicates the role or account status is insufficient. A 404 is used when a requested object is absent or intentionally not visible to the current student. CSRF validation errors use HTTP 400. Server errors never include tracebacks or secrets.
