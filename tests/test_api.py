import pytest

pytest.importorskip("flask")

from jobfeed.api import create_app
from jobfeed.feed import is_fresher


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True

    with app.test_client() as client:
        yield client


def test_get_jobs_returns_json_list(client):
    response = client.get("/jobs")

    assert response.status_code == 200
    assert response.is_json
    jobs = response.get_json()
    assert isinstance(jobs, list)
    assert len(jobs) > 0


def test_city_and_role_filters(client):
    response = client.get("/jobs?city=Pune&q=analyst")

    assert response.status_code == 200
    jobs = response.get_json()

    assert len(jobs) > 0
    assert all(job["city"] == "Pune" for job in jobs)
    assert all("analyst" in job["title"].casefold() for job in jobs)


def test_city_alias_returns_same_results(client):
    bangalore = client.get("/jobs?city=bangalore").get_json()
    bengaluru = client.get("/jobs?city=Bengaluru").get_json()

    assert len(bengaluru) > 0
    assert bangalore == bengaluru


def test_results_are_newest_first(client):
    jobs = client.get("/jobs").get_json()
    dates = [job["posted_on"] for job in jobs]

    assert len(jobs) > 0
    assert dates == sorted(dates, reverse=True)


def test_api_returns_only_fresher_friendly_jobs_by_default(client):
    jobs = client.get("/jobs").get_json()

    assert len(jobs) > 0
    assert all(is_fresher(job) for job in jobs)


def test_blank_parameters_equal_missing_parameters(client):
    normal = client.get("/jobs").get_json()
    blank = client.get("/jobs?city=&q=").get_json()

    assert blank == normal


def test_repeated_parameters_use_first_value(client):
    expected = client.get("/jobs?city=Pune&q=analyst").get_json()
    repeated = client.get(
        "/jobs?city=Pune&city=Delhi&q=analyst&q=developer"
    ).get_json()

    assert len(expected) > 0
    assert repeated == expected


def test_no_match_returns_empty_list(client):
    response = client.get("/jobs?q=this-role-does-not-exist")

    assert response.status_code == 200
    assert response.get_json() == []


def test_post_is_not_allowed(client):
    response = client.post("/jobs")

    assert response.status_code == 405


def test_app_works_from_another_working_directory(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)

    app = create_app()
    app.config["TESTING"] = True

    with app.test_client() as client:
        response = client.get("/jobs")

    assert response.status_code == 200
    assert response.is_json
    assert len(response.get_json()) > 0


def test_requests_do_not_mutate_loaded_jobs():
    jobs = [
        {
            "id": "1",
            "city": "bangalore",
            "company": "Example",
            "experience": "Fresher",
            "title": "Data Analyst",
            "posted_on": "2026-12-01",
            "url": "https://example.com/job/1",
        }
    ]

    original = [dict(job) for job in jobs]

    app = create_app(jobs=jobs)
    app.config["TESTING"] = True

    with app.test_client() as client:
        client.get("/jobs?city=Bengaluru")
        client.get("/jobs?q=analyst")
        client.get("/jobs")

    assert jobs == original


def test_factory_accepts_custom_jobs():
    jobs = [
        {
            "id": "test-1",
            "city": "Pune",
            "company": "Example",
            "experience": "Fresher",
            "title": "Backend Engineer",
            "posted_on": "2026-12-01",
            "url": "https://example.com/job/test-1",
        }
    ]

    app = create_app(jobs=jobs)
    app.config["TESTING"] = True

    with app.test_client() as client:
        response = client.get("/jobs")

    assert response.status_code == 200
    assert response.get_json() == jobs
