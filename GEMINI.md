# ViVu App - Project Overview

ViVu App is a social platform built with the [Flet](https://flet.dev/) framework (Python) for sharing and exploring interesting locations. It features a modern UI, real-time-like interactions, and a robust administrative system.

## Core Technologies
- **UI Framework:** [Flet](https://flet.dev/) (built on Flutter)
- **Programming Language:** Python
- **Database:** SQLite (`vivu_app.db`)
- **Routing:** Custom navigation system using `ft.TemplateRoute`
- **Session Management:** Local JSON-based persistence (`session.json`) and Flet's `page.session.store`

## Project Structure
- `main.py`: Entry point. Configures the app, initializes the database, and handles session recovery.
- `router.py`: Centralizes all navigation logic and implements authentication guards for protected routes.
- `database.py`: Contains the SQLite schema and all CRUD operations for users, places, favorites, likes, and notifications.
- `views/`: Contains individual page definitions (e.g., `home_view.py`, `login_view.py`, `admin_view.py`).
- `components/`: Reusable UI components (e.g., `header.py`, `post_card.py`, `more_menu.py`).
- `assets/`: Static assets including user avatars and uploaded location images (`assets/uploads/`).

## Building and Running
1.  **Environment:** Ensure you have Python installed. It is recommended to use the provided virtual environment (`.venv`).
2.  **Install Dependencies:**
    ```bash
    pip install flet
    ```
3.  **Run the App:**
    ```bash
    python main.py
    ```
4.  **Testing:** The `test.py` file can be used for isolated component or logic testing.

## Key Features
- **Authentication:** Login and registration with "Remember Me" functionality.
- **Location Sharing:** Users can create posts with images (local upload or URL), descriptions, and categories.
- **Social Interaction:** Like posts, save to favorites, and receive notifications for interactions.
- **Profile Management:** Custom avatars, cover photos, and bios.
- **Administration:** Admin and Moderator roles can manage posts, users, and handle reports/appeals via `admin_view.py`.
- **Soft Deletion:** Users and places use a `status` field (`active`/`deleted`) for safety.

## Development Conventions
- **Routing:** Always update `router.py` when adding new views. Use `page.go()` or trigger `route_change` for navigation.
- **Data Access:** All database interactions must go through functions in `database.py`. Never instantiate `sqlite3` connections directly in views.
- **Components:** Decompose complex UI into reusable controls in the `components/` directory.
- **Naming:** Follow Python PEP 8 conventions. UI-related functions often use Vietnamese names (e.g., `tao_bai_dang_fb`) consistent with the project's locale.
