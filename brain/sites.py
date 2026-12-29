# База популярных сайтов и голосовых кейвордов к ним.
# Формат: "домен или путь": ["ключевое слово 1", "ключевое слово 2", ...]

SITES = {
    # Соцсети и мессенджеры
    "vk.com": ["вк", "вконтакте", "в контакте", "vk", "викей", "века"],
    "x.com": ["твиттер", "твитер", "twitter", "икс", "x"],
    "instagram.com": ["инстаграм", "инста", "инсту", "instagram", "insta"],
    "web.telegram.org": ["телеграм веб", "веб телеграм", "телега в браузере", "telegram web"],
    "https://discord.com": ["дискорд веб", "дискорд в браузере", "discord web"],
    "reddit.com": ["реддит", "reddit"],
    "pinterest.com": ["пинтерест", "pinterest"],

    # Видео и музыка
    "youtube.com": ["ютуб", "youtube", "ютьюб", "ютубчик"],
    "twitch.tv": ["твич", "twitch", "стримы"],
    "rutube.ru": ["рутуб", "rutube"],
    "vkvideo.ru": ["вк видео", "vk video"],
    "kinopoisk.ru": ["кинопоиск", "kinopoisk", "фильмы"],
    "music.yandex.ru": ["яндекс музыка", "музыка", "yandex music"],
    "https://spotify.com": ["спотифай", "spotify"],

    # Поисковики и нейросети
    "google.com": ["гугл", "google", "поисковик"],
    "ya.ru": ["яндекс", "yandex", "я ру"],
    "chatgpt.com": ["чат гпт", "chatgpt", "гпт", "gpt"],
    "https://deepseek.com": ["дипсик", "deepseek"],

    # Разработка, маркетплейсы и сервисы
    "github.com": ["гитхаб", "github", "гит", "репозиторий"],
    "stackoverflow.com": ["стековерфлоу", "stackoverflow"],
    "habr.com": ["хабр", "habr"],
    "ozon.ru": ["озон", "ozon"],
    "wildberries.ru": ["вайлдберриз", "вб", "wildberries"],
    "avito.ru": ["авито", "avito"],

    # Почта и инструменты
    "mail.ru": ["почта", "мейл ру", "mail", "почта мейл"],
    "mail.yandex.ru": ["яндекс почта", "почта яндекс"],
    "https://google.com": ["гмейл", "gmail", "гугл почта"],
    "https://google.com": ["переводчик", "гугл переводчик", "translate"],
    "yandex.ru/maps": ["карты", "яндекс карты", "навигатор"],
    "gismeteo.ru": ["погода", "гисметео", "прогноз погоды"],
    "ru.wikipedia.org": ["википедия", "вики", "wikipedia"],
}


def resolve_site_url(query: str) -> str | None:
    """Ищет сайт по точному ключевому слову или вхождению в запрос."""
    q = query.lower().strip()
    for domain, keywords in SITES.items():
        if q == domain.lower() or q in keywords:
            return domain if domain.startswith(("http://", "https://")) else f"https://{domain}"

    for domain, keywords in SITES.items():
        for kw in keywords:
            if len(kw) >= 3 and kw in q:
                return domain if domain.startswith(("http://", "https://")) else f"https://{domain}"

    return None
