# Blog — FastAPI Tutorial

A minimal blog API with styled HTML pages, built while following the [FastAPI Full Course](https://youtu.be/7AMjmCTumuo?si=1KWXniowqB-o05Mz) on YouTube.

[Read the full course notes](docs/course-notes.md) · [Application code](app) · [Routes](routers)

## Local development

The project targets Python 3.14+ with uv and expects a sibling `../pydd` checkout in [pyproject.toml](pyproject.toml). Check that the local distribution name matches the configured dependency before syncing. The published web debugger is called [pydd-web](https://pypi.org/project/pydd-web/).

After configuring the local dependencies, use `uv sync` and `uv run fastapi dev main.py`. Individual lesson snippets reflect earlier stages of the course.

## Lesson index

| Part | Video | Topics |
|------|-------|--------|
| 1 | [Part 1](https://youtu.be/7AMjmCTumuo?si=1KWXniowqB-o05Mz) | FastAPI setup, JSON API, inline HTML |
| 2 | [Part 2](https://youtu.be/G4NIB9Rx9Qs?si=ZXfoVQvaBLzCIM9K) | Jinja2 templates, static files, Tailwind CSS, single post view |
| 3 | [Part 3](https://youtu.be/WRjXIA5pMtk?si=n6uJOrhtggajfJKz) | Path parameters, API vs web routes, validation errors, custom exception handlers |
| 4 | [Part 4](https://youtu.be/9GHxnttXxrA?si=a0H4pr6UwjQeoKkm) | Pydantic schemas, field validation, `response_model`, POST create |
| 5 | [Part 5](https://youtu.be/NvOV3ig2tGY?si=SYpgR6_fNCHQy3Ba) | SQLAlchemy, SQLite, ORM models, repositories, services, dependency injection |
| 6 | [Part 6](https://youtu.be/VyoGAoxQhxM?si=9gPDm9_53fXVvLQg) | PUT / PATCH / DELETE, partial updates, cascade delete |
| 7 | [Part 7](https://youtu.be/2JPDt-Jp6fM?si=4OlTPXFiG1TvSDqY) | Sync vs async, async SQLAlchemy, aiosqlite, await everywhere |
| 8 | [Part 8](https://youtu.be/NkgIHa6KtHg?si=PiDtpeWly1twPCP7) | `APIRouter`, split routes into modules, `include_router` |
| 9 | [Part 9](https://youtu.be/vqjZOyT4QRs?si=1cDeYpf-DUCGQEoa) | Interactive frontend, Fetch API, modal forms, create/edit/delete in browser |
| 10 | [Part 10](https://youtu.be/Go4wYJJhR3k?si=hrDydQ-xCO8hMlPl) | Auth: Argon2 passwords, JWT API tokens, web sessions, login/register UI |
| 11 | [Part 11](https://youtu.be/MY0TFMMm9B0?si=cRCeZns2Z9_J3WZO) | Authorization: `get_current_user`, ownership checks, Account/profile page |
| 12 | [Part 12](https://youtu.be/AExumWjfbyo?si=SWN8VArwq3kKW9h5) | Profile uploads: `UploadFile`, Pillow, validation, `run_in_threadpool`, FormData |
