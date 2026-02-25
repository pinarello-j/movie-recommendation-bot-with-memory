from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Sequence, Set


@dataclass
class MovieRecommendationBot:
    """사용자 취향과 시청 이력을 기억하는 영화 추천 챗봇."""

    messages: List[Dict[str, str]] = field(default_factory=list)
    liked_genres: Set[str] = field(default_factory=set)
    watched_movies: Set[str] = field(default_factory=set)

    # 과제 데모에 맞춰 SF 데이터를 충분히 제공한다.
    movie_catalog: Dict[str, List[str]] = field(
        default_factory=lambda: {
            "SF": [
                "블레이드 러너 2049",
                "매트릭스",
                "듄",
                "엣지 오브 투모로우",
                "어라이벌",
            ],
            "액션": [
                "다크 나이트",
                "존 윅 4",
                "매드 맥스: 분노의 도로",
                "미션 임파서블: 폴아웃",
            ],
            "드라마": [
                "포레스트 검프",
                "쇼생크 탈출",
                "그린 북",
                "헤어질 결심",
            ],
            "애니메이션": [
                "스파이더맨: 뉴 유니버스",
                "코코",
                "엘리멘탈",
                "소울",
            ],
        }
    )

    genre_aliases: Dict[str, Set[str]] = field(
        default_factory=lambda: {
            "SF": {"sf", "sci-fi", "science fiction", "공상과학", "과학소설"},
            "액션": {"action"},
            "드라마": {"drama"},
            "애니메이션": {"animation", "anime"},
        }
    )

    def chat(self, user_message: str) -> str:
        """대화 메시지를 저장하고, 의도에 맞는 응답을 반환한다."""
        cleaned_message = user_message.strip()
        self._append_message("user", cleaned_message)

        detected_genres = self._extract_genres(cleaned_message)
        if detected_genres:
            self.liked_genres.update(detected_genres)

        detected_movies = self._extract_movies(cleaned_message)
        if detected_movies:
            self.watched_movies.update(detected_movies)

        if self._is_memory_question(cleaned_message):
            response = self._build_memory_response()
        elif self._is_recommendation_request(cleaned_message):
            response = self._build_recommendation_response()
        elif detected_movies:
            response = self._build_watched_ack_response(detected_movies)
        elif detected_genres:
            response = self._build_genre_ack_response(detected_genres)
        else:
            response = (
                "좋아하는 장르나 이미 본 영화를 알려주시면 맞춤 추천을 도와드릴게요. "
                "예: 'SF 좋아해', '인셉션은 이미 봤어'"
            )

        self._append_message("assistant", response)
        return response

    def _append_message(self, role: str, content: str) -> None:
        self.messages.append({"role": role, "content": content})

    def _extract_genres(self, text: str) -> Set[str]:
        lowered = text.lower()
        found: Set[str] = set()
        for genre, aliases in self.genre_aliases.items():
            if genre in text or any(alias in lowered for alias in aliases):
                found.add(genre)
        return found

    def _extract_movies(self, text: str) -> Set[str]:
        known_titles = {
            title for titles in self.movie_catalog.values() for title in titles
        } | {"인셉션", "인터스텔라"}
        return {title for title in known_titles if title in text}

    def _is_recommendation_request(self, text: str) -> bool:
        keywords = ("추천", "볼까", "뭐 볼", "무슨 영화")
        return any(keyword in text for keyword in keywords)

    def _is_memory_question(self, text: str) -> bool:
        keywords = ("뭐라고 했지", "기억", "좋아하는 장르", "이미 본 영화")
        return any(keyword in text for keyword in keywords)

    def _build_genre_ack_response(self, genres: Set[str]) -> str:
        genre_text = ", ".join(sorted(genres))
        return (
            f"좋은 취향이시네요! {genre_text} 장르를 좋아하신다고 기억해둘게요. "
            "이미 본 영화도 알려주시면 겹치지 않게 추천해드릴게요."
        )

    def _build_watched_ack_response(self, movies: Set[str]) -> str:
        movie_text = ", ".join(sorted(movies))
        return (
            f"확인했어요. {movie_text}는 이미 보신 영화로 저장했습니다. "
            "다음 추천에서는 제외할게요."
        )

    def _build_recommendation_response(self) -> str:
        preferred_genres: Sequence[str]
        if self.liked_genres:
            preferred_genres = sorted(self.liked_genres)
        else:
            preferred_genres = sorted(self.movie_catalog.keys())

        candidates: List[str] = []
        for genre in preferred_genres:
            for movie in self.movie_catalog.get(genre, []):
                if movie not in self.watched_movies and movie not in candidates:
                    candidates.append(movie)

        if not candidates:
            return (
                "기억된 취향 기준으로는 아직 추천 가능한 새 영화가 없어요. "
                "다른 장르를 알려주시면 추천 폭을 넓혀볼게요."
            )

        top_recommendations = candidates[:3]
        genre_text = ", ".join(preferred_genres)
        watched_text = (
            ", ".join(sorted(self.watched_movies))
            if self.watched_movies
            else "아직 없음"
        )
        recommend_text = ", ".join(top_recommendations)

        return (
            f"{genre_text} 취향을 반영했고, 이미 본 영화({watched_text})를 제외해서 "
            f"추천드리면: {recommend_text}"
        )

    def _build_memory_response(self) -> str:
        genres_text = (
            ", ".join(sorted(self.liked_genres)) if self.liked_genres else "아직 없음"
        )
        watched_text = (
            ", ".join(sorted(self.watched_movies))
            if self.watched_movies
            else "아직 없음"
        )
        return (
            f"기억하고 있어요. 좋아하는 장르는 {genres_text}, "
            f"이미 본 영화는 {watched_text}입니다."
        )


def run_sample_conversation() -> None:
    bot = MovieRecommendationBot()
    conversation = [
        "나는 SF 영화를 좋아해",
        "인셉션이랑 인터스텔라는 이미 봤어",
        "오늘 밤에 뭐 볼지 추천해 줄래?",
        "내가 좋아하는 장르랑 이미 본 영화가 뭐라고 했지?",
    ]

    print("=== 챗봇 테스트 대화 ===")
    for user_text in conversation:
        print(f"User: {user_text}")
        assistant_text = bot.chat(user_text)
        print(f"AI: {assistant_text}")
    print("\n저장된 messages 길이:", len(bot.messages))


if __name__ == "__main__":
    run_sample_conversation()
