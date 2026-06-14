# Agent Guidelines

## Backend Code Comments

- When modifying files under `backend/`, add clear comments for non-obvious logic.
- Comments should explain why the code exists or how the flow works, not repeat the code line by line.
- Keep comments concise and useful for beginners learning Flask, SQLite, routing, and service layering.

## Backend Change Records

- When modifying files under `backend/`, update `backend/REQUIREMENTS.md` in the same change.
- Record what changed, which backend files were touched, and why the change was made.
- Keep the newest record at the top of `backend/REQUIREMENTS.md`.
- Do not use `backend/REQUIREMENTS.md` for Python package dependencies. Python dependencies belong in the root `requirements.txt`.

## Project Structure

- Keep Flask API code in `backend/`.
- Keep React frontend code in `my-react-app/`.
- Keep the root `app.py` as a thin startup entrypoint for `python3 app.py`.
