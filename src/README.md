# Mergington High School Activities

A FastAPI application for viewing extracurricular activities and managing school announcements.

## Getting started

Start MongoDB on `localhost:27017`, then from the repository root run:

```sh
pip install -r requirements.txt
uvicorn src.app:app --reload
```

Open http://localhost:8000. Interactive API documentation is available at http://localhost:8000/docs.

Activities, teacher accounts, announcements, and sign-in sessions are stored in the `mergington_high` MongoDB database. Initial activities and teacher accounts are added when their collections are empty. A sample announcement is added once when announcements are first initialized; deleting it will not recreate it on restart.

## Announcements

Everyone can see active announcements above the header. Signed-in teachers can use **Announcements** in the header to create, edit, and delete messages, including scheduled or expired messages. A start date is optional; the expiration date is required. Both dates are inclusive UTC calendar dates, and a missing start date means the message is visible immediately. Messages are limited to 500 characters.

## API endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/activities` | List activities; accepts optional `day`, `start_time`, and `end_time` filters. |
| GET | `/activities/days` | List activity days. |
| POST | `/activities/{activity_name}/signup` | Sign up a student using `email` and `teacher_username` query parameters. |
| POST | `/activities/{activity_name}/unregister` | Remove a student using `email` and `teacher_username` query parameters. |
| POST | `/auth/login` | Sign in with a JSON body containing `username` and `password`; sets an HTTP-only session cookie valid for 12 hours. |
| GET | `/auth/check-session` | Return the teacher associated with the session cookie. |
| POST | `/auth/logout` | Revoke the session and clear its cookie. |
| GET | `/announcements` | List currently active announcements; no sign-in required. |
| GET | `/announcements/manage` | List all announcements; requires a valid session cookie. |
| POST | `/announcements` | Create an announcement; requires a valid session cookie. |
| PUT | `/announcements/{id}` | Replace an announcement; requires a valid session cookie. |
| DELETE | `/announcements/{id}` | Delete an announcement; requires a valid session cookie. |

Announcement writes accept JSON containing `message`, optional `start_date`, and required `expiration_date`. Dates use `YYYY-MM-DD`.

The login endpoint now accepts JSON instead of username and password query parameters, and session checks use the cookie rather than a username. Existing clients must update accordingly; users with an old locally saved login must sign in again.
