from __future__ import annotations

import csv
from pathlib import Path
from typing import Dict, List, Set


class MovieDataLoader:
    """CSV 데이터 로딩 및 장르 유틸.

    - movies.csv는 프로젝트 루트의 data/ 아래에 위치
    - 컬럼: title, genres("Action|Adventure"), overview
    - self.movies: Dict 리스트 형태로 보관
    """

    def __init__(self) -> None:
        self.project_root = Path(__file__).resolve().parents[2]
        self.data_path = self.project_root / "data" / "movies.csv"
        self.movies: List[Dict[str, str]] = self._load_movies()

    def _load_movies(self) -> List[Dict[str, str]]:
        if not self.data_path.exists():
            raise FileNotFoundError(f"Dataset not found: {self.data_path}")
        records: List[Dict[str, str]] = []
        with self.data_path.open("r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                title = (row.get("title") or "").strip()
                genres_raw = (row.get("genres") or "").strip()
                overview = (row.get("overview") or "").strip()
                genre_set = set([g.strip() for g in genres_raw.split("|") if g.strip()])
                records.append({
                    "title": title,
                    "genres": genres_raw,
                    "genre_set": genre_set,
                    "overview": overview,
                })
        return records

    def get_unique_genres(self) -> List[str]:
        unique: Set[str] = set()
        for movie in self.movies:
            unique.update(movie.get("genre_set", set()))
        return sorted([g for g in unique if g])
