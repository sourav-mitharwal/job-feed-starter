from pathlib import Path

from flask import Flask, jsonify, request

from jobfeed.feed import load, search


def create_app(jobs=None):
    app = Flask(__name__)

    if jobs is None:
        data_path = Path(__file__).resolve().parent.parent / "data" / "jobs.json"
        jobs = load(data_path)

    @app.get("/jobs")
    def get_jobs():
        city = request.args.get("city")
        role_contains = request.args.get("q")

        results = search(
            jobs,
            city=city,
            role_contains=role_contains,
        )

        return jsonify(results)

    return app
