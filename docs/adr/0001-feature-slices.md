# Organise the backend by feature, not by layer

The backend is split into feature packages (`weather/`, `cities/`), each owning its router, service, repository and schemas, with only cross-cutting concerns (config, db, auth, errors) in `core/`. We chose this over layer folders (`api/`, `services/`, `repositories/`) because the codebase is expected to grow to many times its current number of endpoints, and a change to one feature should stay inside one directory instead of spreading across four.
