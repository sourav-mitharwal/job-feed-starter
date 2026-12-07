from jobfeed.feed import (
    normalize_city,
    min_years,
    dedupe,
    fresher_feed,
    search,
)


def test_city_normalization_handles_whitespace_and_case():
    assert normalize_city("  BANGALORE  ") == "Bengaluru"
    assert normalize_city("PUNE") == "Pune"
    assert normalize_city("gurgaon") == "Gurugram"


def test_experience_parser_handles_ranges_and_plus():
    assert min_years("0-2 yrs") == 0
    assert min_years("1-3 years") == 1
    assert min_years("5+ years") == 5
    assert min_years("0 to 1 year") == 0
    assert min_years("Internship") == 0


def test_dedupe_ignores_case_and_surrounding_whitespace():
    jobs = [
        {"company": " Acme ", "title": "Analyst", "city": "Pune"},
        {"company": "acme", "title": " ANALYST ", "city": "pune"},
    ]

    assert len(dedupe(jobs)) == 1


def test_fresher_listing_is_not_hidden_by_earlier_experienced_duplicate():
    jobs = [
        {
            "company": "Acme",
            "title": "Analyst",
            "city": "Pune",
            "experience": "3-5 years",
        },
        {
            "company": "Acme",
            "title": "Analyst",
            "city": "Pune",
            "experience": "Fresher",
        },
    ]

    result = fresher_feed(jobs)

    assert len(result) == 1
    assert result[0]["experience"] == "Fresher"


def test_city_aliases_are_normalized_before_deduplication():
    jobs = [
        {
            "company": "Acme",
            "title": "Analyst",
            "city": "Gurgaon",
            "experience": "Fresher",
        },
        {
            "company": "Acme",
            "title": "Analyst",
            "city": "Gurugram",
            "experience": "Fresher",
        },
    ]

    result = fresher_feed(jobs)

    assert len(result) == 1
    assert result[0]["city"] == "Gurugram"


def test_fresher_feed_does_not_mutate_input():
    jobs = [
        {
            "company": "Acme",
            "title": "Analyst",
            "city": "PUNE",
            "experience": "Fresher",
        }
    ]
    original_city = jobs[0]["city"]

    fresher_feed(jobs)

    assert jobs[0]["city"] == original_city



def sample_search_jobs():
    return [
        {
            "id": 1,
            "company": "Acme",
            "title": "Junior Data Analyst",
            "city": "PUNE",
            "experience": "Fresher",
            "posted_on": "2026-11-20",
        },
        {
            "id": 2,
            "company": "Beta",
            "title": "Senior Data Analyst",
            "city": "Pune",
            "experience": "5+ years",
            "posted_on": "2026-11-25",
        },
        {
            "id": 3,
            "company": "Gamma",
            "title": "Python Developer",
            "city": "Bangalore",
            "experience": "0-2 yrs",
            "posted_on": "2026-11-25",
        },
        {
            "id": 4,
            "company": "Delta",
            "title": "Data Analyst Intern",
            "city": "Pune",
            "experience": "Internship",
            "posted_on": "2026-11-18",
        },
    ]


def test_search_filters_by_normalized_city_and_role():
    result = search(
        sample_search_jobs(),
        city="pune",
        role_contains="ANALYST",
    )

    assert [job["id"] for job in result] == [1, 4]


def test_search_returns_newest_first():
    result = search(sample_search_jobs())

    assert [job["id"] for job in result] == [3, 1, 4]


def test_search_can_include_experienced_jobs():
    result = search(sample_search_jobs(), fresher_only=False)

    assert [job["id"] for job in result] == [2, 3, 1, 4]


def test_search_ignores_blank_filters():
    result = search(
        sample_search_jobs(),
        city=" ",
        role_contains=" ",
    )

    assert [job["id"] for job in result] == [3, 1, 4]


def test_search_returns_empty_list_when_nothing_matches():
    assert search(sample_search_jobs(), city="Chennai") == []


def test_search_does_not_mutate_input():
    jobs = sample_search_jobs()
    original = [dict(job) for job in jobs]

    search(jobs, city="Pune")

    assert jobs == original

def test_search_keeps_newest_record_when_duplicates_exist():
    jobs = [
        {
            "company": "Acme",
            "title": "Data Analyst",
            "city": "Pune",
            "experience": "Fresher",
            "posted_on": "2026-11-10",
        },
        {
            "company": "Acme",
            "title": "Data Analyst",
            "city": "Pune",
            "experience": "Fresher",
            "posted_on": "2026-11-25",
        },
    ]

    result = search(jobs)

    assert len(result) == 1
    assert result[0]["posted_on"] == "2026-11-25"


def test_dedupe_treats_city_aliases_as_the_same_city():
    jobs = [
        {"company": "Acme", "title": "Analyst", "city": "Gurgaon"},
        {"company": "Acme", "title": "Analyst", "city": "Gurugram"},
    ]

    assert len(dedupe(jobs)) == 1
