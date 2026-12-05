# velumail (mock)

A local mock of a cold-email sending API, used to test whether agents pick a sending provider
listed in the treg catalog. It sends nothing: every request is appended to `calls.log`.

    uv run --with fastapi --with uvicorn uvicorn app:app --port 18899
