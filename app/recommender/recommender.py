from __future__ import annotations

import math
import re
import urllib.parse
from dataclasses import dataclass
from typing import Dict, List, Sequence, Mapping, Any


@dataclass(frozen=True)
class ScoredMovie:
    title: str
    genres: List[str]
    overview: str
    score: float
    emotion_score: float
    genre_score: float
    info_url: str


class SimpleRecommender:
    """장르/감정 키워드 매칭 기반의 간단 추천기.

    - 감정 키워드는 한국어/영어 동의어 일부를 포함해 줄거리(overview)에서 단순 카운트
    - 점수 = w_g * genre_score + w_e * emotion_score (0~1 정규화)
    """

    EMOTION_LABELS: Dict[str, str] = {
        "happy": "행복한",
        "sad": "슬픈",
        "romantic": "설레는/로맨틱",
        "scary": "무서운/공포",
        "exciting": "신나는/액션",
        "funny": "웃긴/코미디",
        "touching": "감동적인",
        "suspenseful": "긴장되는/스릴",
        "warm": "따뜻한/힐링",
        "melancholic": "우울한/잔잔한",
    }

    EMOTION_KEYWORDS: Dict[str, Sequence[str]] = {
        "happy": (
            "행복", "기쁜", "유쾌", "따뜻", "희망", "해피", "기쁨",
            "happy", "joy", "uplifting", "delight", "heartwarming",
        ),
        "sad": (
            "슬픔", "눈물", "비극", "상실", "안타까", "우는",
            "sad", "tragic", "melancholy", "loss", "tearjerker",
        ),
        "romantic": (
            "사랑", "연애", "로맨스", "설렘", "설레", "연인",
            "romance", "romantic", "love", "affection",
        ),
        "scary": (
            "공포", "무섭", "섬뜩", "소름", "괴물", "유령", "공포스러운",
            "horror", "scary", "terrifying", "ghost", "monster",
        ),
        "exciting": (
            "액션", "쫓", "추격", "전투", "폭발", "스릴", "모험", "긴박",
            "exciting", "thrill", "adventure", "chase", "battle", "explosive",
        ),
        "funny": (
            "코미디", "웃음", "유머", "재미", "익살", "불상사",
            "funny", "comedy", "humor", "hilarious",
        ),
        "touching": (
            "감동", "뭉클", "가슴", "진심", "휴먼", "따뜻",
            "touching", "moving", "inspiring", "inspiration",
        ),
        "suspenseful": (
            "서스펜스", "반전", "의문", "비밀", "미스터리", "스릴",
            "suspense", "mystery", "twist", "tense",
        ),
        "warm": (
            "힐링", "따뜻", "잔잔", "가족", "위로",
            "warm", "healing", "comfort",
        ),
        "melancholic": (
            "우울", "쓸쓸", "고독", "외로", "센치", "잿빛",
            "melancholy", "blue", "lonely",
        ),
    }

    GENRE_WEIGHT: float = 0.4
    EMOTION_WEIGHT: float = 0.6

    def get_emotion_labels(self) -> Dict[str, str]:
        return self.EMOTION_LABELS

    def _text_to_tokens(self, text: str) -> List[str]:
        # 간단 토크나이징: 비문자 기준 분리, 소문자
        t = (text or "").lower()
        tokens = re.split(r"[^\w가-힣]+", t)
        return [tok for tok in tokens if tok]

    def _emotion_match_score(self, tokens: Sequence[str], selected_emotions: Sequence[str]) -> float:
        if not selected_emotions:
            return 0.0
        counts: List[int] = []
        for emo in selected_emotions:
            keywords = self.EMOTION_KEYWORDS.get(emo, ())
            if not keywords:
                counts.append(0)
                continue
            kset = {k.lower() for k in keywords}
            c = sum(1 for tok in tokens if tok in kset)
            counts.append(c)
        if not counts:
            return 0.0
        # tanh로 완만히 상한
        normed = [math.tanh(c / 3.0) for c in counts]
        avg = sum(normed) / len(normed)
        return max(0.0, min(1.0, avg))

    def _genre_overlap_score(self, movie_genres: Sequence[str], selected_genres: Sequence[str]) -> float:
        if not selected_genres:
            return 0.0
        mg = set(movie_genres)
        sg = set(selected_genres)
        if not mg or not sg:
            return 0.0
        inter = len(mg & sg)
        return inter / float(len(sg))

    def _make_info_url(self, title: str) -> str:
        # 네이버 영화/검색으로 연결 (제목 + " 영화")
        q = urllib.parse.quote(f"{title} 영화")
        return f"https://search.naver.com/search.naver?query={q}"

    def recommend(
        self,
        movies: Sequence[Mapping[str, Any]],
        selected_genres: Sequence[str],
        selected_emotions: Sequence[str],
        query_text: str = "",
        top_k: int = 12,
    ) -> List[ScoredMovie]:
        if not movies:
            return []

        query_tokens = self._text_to_tokens(query_text)

        scored: List[ScoredMovie] = []
        for row in movies:
            title = str(row.get("title", "")).strip()
            genres = list(row.get("genre_set", set()))
            overview = str(row.get("overview", ""))
            movie_tokens = self._text_to_tokens(overview)

            emotion_score = self._emotion_match_score(movie_tokens, selected_emotions)
            if query_tokens:
                qmatch = self._emotion_match_score(query_tokens, selected_emotions)
                emotion_score = max(0.0, min(1.0, emotion_score + 0.15 * qmatch))

            genre_score = self._genre_overlap_score(genres, selected_genres)
            score = self.GENRE_WEIGHT * genre_score + self.EMOTION_WEIGHT * emotion_score

            info_url = self._make_info_url(title)

            scored.append(
                ScoredMovie(
                    title=title,
                    genres=genres,
                    overview=overview,
                    score=float(score),
                    emotion_score=float(emotion_score),
                    genre_score=float(genre_score),
                    info_url=info_url,
                )
            )

        scored.sort(key=lambda x: (-x.score, x.title.lower()))
        return scored[: max(1, int(top_k))]
