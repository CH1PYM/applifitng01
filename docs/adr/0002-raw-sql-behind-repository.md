# Raw parameterised SQL behind a repository, no ORM (for now)

Persistence uses the standard-library `sqlite3` with parameterised queries, hidden behind a repository per feature, and the schema is created on startup. An ORM with migrations (SQLAlchemy 2.0 + Alembic) is the intended end state, but it didn't fit the time box of the refactor; the repository interface is the seam that lets us swap it in later without touching services or routers. Don't "fix" this by sprinkling an ORM into individual features: migrate the whole persistence layer at once.
