from app.storage.run_store import RunStore


def test_create_and_complete_run(tmp_path):

    database = tmp_path / "test.sqlite3"

    store = RunStore(database)

    store.create_run(
        run_id="run-001",
        project_id="homelab",
        task="Analyze infrastructure",
        provider="openai",
        service="hormouz",
        profile="balanced",
        model="deepseek/deepseek-v4.1-flash",
    )

    run = store.get_run("run-001")

    assert run is not None
    assert run["status"] == "RUNNING"

    store.complete_run(
        run_id="run-001",
        duration_ms=5000,
        result={
            "project_id": "homelab",
            "tasks": [],
        },
        llm_requests=1,
        input_tokens=1000,
        output_tokens=500,
        usage_reported=True,
    )

    run = store.get_run("run-001")

    assert run["status"] == "SUCCEEDED"
    assert run["duration_ms"] == 5000
    assert run["input_tokens"] == 1000
    assert run["output_tokens"] == 500
    assert run["total_tokens"] == 1500
    assert run["result"]["project_id"] == "homelab"


def test_fail_run(tmp_path):

    store = RunStore(
        tmp_path / "test.sqlite3"
    )

    store.create_run(
        run_id="run-002",
        project_id="sspr",
        task="Analyze backend",
        provider="openai",
        service="hormouz",
        profile="balanced",
        model="deepseek/deepseek-v4.1-flash",
    )

    store.fail_run(
        run_id="run-002",
        duration_ms=2000,
        error_type="APIError",
        error_message="Provider unavailable",
    )

    run = store.get_run("run-002")

    assert run["status"] == "FAILED"
    assert run["error_type"] == "APIError"


def test_list_runs(tmp_path):

    store = RunStore(
        tmp_path / "test.sqlite3"
    )

    for number in range(3):

        store.create_run(
            run_id=f"run-{number}",
            project_id="homelab",
            task=f"Task {number}",
            provider="openai",
            service="hormouz",
            profile="balanced",
            model="deepseek/deepseek-v4.1-flash",
        )

    runs = store.list_runs(
        limit=10,
        project_id="homelab",
    )

    assert len(runs) == 3