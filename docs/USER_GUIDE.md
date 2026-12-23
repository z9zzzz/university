# User guide

## Students

Create an account from the public registration page, then sign in. The dashboard summarizes enrollments, grades and support requests. Browse the course catalog to enroll; duplicate or full courses are rejected by the server. The enrollment page lets you review and drop your own courses. Grades and complaint records are scoped to the signed-in student. Update contact details on My Profile, and use Security to change your password.

Submit support requests from Help & requests. The administration team can update request status and add a response, which appears in the student's history. Announcements show published university updates.

## Administrators

An administrator must be created locally using `flask --app run.py create-admin`. From the management sidebar, administer student status, course catalog, enrollment overview, grades, complaints, announcements, and contact messages. Role checks run on every server route and API.

Grade assignment takes the database IDs shown in management records. Letter grades are computed from the numeric score using A ≥90, B ≥80, C ≥70, D ≥60, and F <60. Course deletion cascades to enrollments and grades.

## Public visitors

Home, About and Contact are available without an account. Contact form submissions are stored in the database. Password reset is intentionally local-only; no message or token is emailed.

## User interface

Use the theme toggle in the top bar to switch between light and dark modes. Mobile navigation is available through the menu button. All image assets are stored under `app/static/images/` for offline display.
