# 6.006 Lecture Q&A

Question answering over MIT 6.006 (Introduction to Algorithms) lectures, with
answers that cite the video timestamp. **Work in progress:** ingestion, chunking
and search are built; answering is not.

## Run

    docker compose up -d --wait postgres
    cd backend
    python3 -m venv .venv && source .venv/bin/activate
    pip install -e ".[dev,embed]"
    alembic upgrade head
    python -m scripts.ingest
    python -m scripts.index
    python -m scripts.search "how does chaining work"

## Check

    ruff check . && ruff format --check . && mypy
    TEST_DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/lecture_qa pytest

## Attribution

Lecture captions: MIT OpenCourseWare, 6.006 Introduction to Algorithms,
Spring 2020 (Erik Demaine, Jason Ku, Justin Solomon), licensed
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
<https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/>
