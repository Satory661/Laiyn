import re

from app.database.storage import get_memories


STOP_WORDS = {
    "я", "ты", "мы", "мой", "моя", "мое",
    "мне", "меня", "твой", "это", "как",
    "что", "какой", "какая", "какие",
    "который", "ли", "и", "в", "на", "о"
}


def tokenize(text):
    words = re.findall(
        r"[^\W_]+",
        text.lower().replace("ё", "е")
    )

    return {
        word for word in words
        if word not in STOP_WORDS
        and len(word) >= 3
    }


def search_memories(query, limit=5):
    query_words = tokenize(query)
    ranked = []

    for memory in get_memories(limit=-1):
        memory_words = tokenize(
            memory["content"] + " " + memory["key"]
        )

        score = 0

        for word in query_words:
            if word in memory_words:
                score += 2

            elif len(word) >= 4 and any(
                len(candidate) >= 4
                and word[:4] == candidate[:4]
                for candidate in memory_words
            ):
                score += 1

        if score > 0:
            ranked.append((score, memory))

    ranked.sort(
        key=lambda item: item[0],
        reverse=True
    )

    return [
        memory
        for score, memory in ranked[:limit]
    ]
