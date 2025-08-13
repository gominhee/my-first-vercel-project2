from __future__ import annotations

from flask import Flask, render_template, request

from .recommender.data_loader import MovieDataLoader
from .recommender.recommender import SimpleRecommender


def create_app() -> Flask:
    app = Flask(__name__, template_folder="templates", static_folder="static")

    # 데이터 로더 및 추천기 초기화 (앱 시작 시 1회)
    data_loader = MovieDataLoader()
    recommender = SimpleRecommender()

    # 전역에 바인딩해 라우트에서 접근 가능하도록 저장
    app.config["DATA_LOADER"] = data_loader
    app.config["RECOMMENDER"] = recommender

    @app.route("/", methods=["GET"]) 
    def index():
        loader: MovieDataLoader = app.config["DATA_LOADER"]
        rec: SimpleRecommender = app.config["RECOMMENDER"]
        available_genres = loader.get_unique_genres()
        emotion_options = rec.get_emotion_labels()
        return render_template(
            "index.html",
            available_genres=available_genres,
            emotion_options=emotion_options,
        )

    @app.route("/recommend", methods=["POST"]) 
    def recommend():
        loader: MovieDataLoader = app.config["DATA_LOADER"]
        rec: SimpleRecommender = app.config["RECOMMENDER"]

        selected_genres = request.form.getlist("genres")
        selected_emotions = request.form.getlist("emotions")
        query_text = request.form.get("query", "")

        recs = rec.recommend(
            movies=loader.movies,
            selected_genres=selected_genres,
            selected_emotions=selected_emotions,
            query_text=query_text,
            top_k=12,
        )

        return render_template(
            "results.html",
            recommendations=recs,
            selected_genres=selected_genres,
            selected_emotions=selected_emotions,
            query_text=query_text,
        )

    return app


# flask run 을 위한 엔트리포인트
app = create_app()
