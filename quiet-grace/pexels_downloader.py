#!/usr/bin/env python3
"""
Pexels Media Downloader
========================
Скачивает фото и видео с Pexels по теме и сохраняет в папку на рабочем столе.

УСТАНОВКА (один раз):
    pip install requests

НАСТРОЙКА:
    1. Получи бесплатный API-ключ: https://www.pexels.com/api/
       (регистрация → мгновенно получаешь ключ)
    2. Впиши ключ в переменную PEXELS_API_KEY ниже,
       или установи переменную окружения:
       export PEXELS_API_KEY="твой_ключ"

ИСПОЛЬЗОВАНИЕ:
    python pexels_downloader.py "morning prayer sunrise" --count 15 --type both
    python pexels_downloader.py "peaceful nature clouds" --count 10 --type video
    python pexels_downloader.py "candle light church" --count 20 --type photo

Файлы сохраняются в:
    ~/Desktop/PexelsDownloads/<тема>/
"""

import os
import re
import sys
import time
import argparse
from pathlib import Path

try:
    import requests
except ImportError:
    print("Нужна библиотека 'requests'. Установи: pip install requests")
    sys.exit(1)

# ============================================================
# НАСТРОЙКА — впиши свой ключ сюда, если не используешь env var
# ============================================================
PEXELS_API_KEY = os.environ.get("PEXELS_API_KEY", "BVzX1UMKGgjBbMhtg3M6qZIyVCrafCOrll3xsUK8LSwKbOkuIqsEmj9e")

PHOTO_SEARCH_URL = "https://api.pexels.com/v1/search"
VIDEO_SEARCH_URL = "https://api.pexels.com/videos/search"

# Куда сохранять — по умолчанию рабочий стол пользователя
DESKTOP_PATH = Path.home() / "Desktop" / "PexelsDownloads"


def sanitize_folder_name(topic: str) -> str:
    """Превращает тему поиска в безопасное имя папки."""
    name = topic.strip().lower()
    name = re.sub(r"[^\w\s-]", "", name)
    name = re.sub(r"[\s]+", "_", name)
    return name[:60]  # ограничение длины


def get_headers():
    if not PEXELS_API_KEY or PEXELS_API_KEY == "ВСТАВЬ_СВОЙ_КЛЮЧ_СЮДА":
        print("\n❌ ОШИБКА: API-ключ не настроен.")
        print("Получи бесплатный ключ на https://www.pexels.com/api/")
        print("и впиши его в переменную PEXELS_API_KEY в начале файла,")
        print("или установи переменную окружения PEXELS_API_KEY.\n")
        sys.exit(1)
    return {"Authorization": PEXELS_API_KEY}


def download_file(url: str, dest_path: Path, chunk_size: int = 8192) -> bool:
    """Скачивает файл по URL с прогресс-баром в консоли."""
    try:
        with requests.get(url, stream=True, timeout=30) as r:
            r.raise_for_status()
            total = int(r.headers.get("content-length", 0))
            downloaded = 0
            with open(dest_path, "wb") as f:
                for chunk in r.iter_content(chunk_size=chunk_size):
                    f.write(chunk)
                    downloaded += len(chunk)
                    if total:
                        pct = downloaded / total * 100
                        print(f"\r    Загрузка: {pct:.0f}%", end="", flush=True)
            print()  # перевод строки после прогресса
        return True
    except Exception as e:
        print(f"\n    ⚠️  Ошибка скачивания: {e}")
        return False


def search_and_download_photos(topic: str, count: int, out_dir: Path, orientation: str = None):
    """Ищет и скачивает фото по теме."""
    print(f"\n📷 Поиск фото: '{topic}' (нужно {count})")
    headers = get_headers()
    photos_dir = out_dir / "photos"
    photos_dir.mkdir(parents=True, exist_ok=True)

    attribution_lines = []
    downloaded = 0
    page = 1
    per_page = min(count, 80)  # Pexels max 80 per page

    while downloaded < count:
        params = {"query": topic, "per_page": per_page, "page": page}
        if orientation:
            params["orientation"] = orientation  # landscape / portrait / square

        resp = requests.get(PHOTO_SEARCH_URL, headers=headers, params=params, timeout=15)
        if resp.status_code != 200:
            print(f"  ⚠️  API вернул ошибку {resp.status_code}: {resp.text[:200]}")
            break

        data = resp.json()
        photos = data.get("photos", [])
        if not photos:
            print("  Больше результатов нет.")
            break

        for photo in photos:
            if downloaded >= count:
                break
            photo_id = photo["id"]
            photographer = photo.get("photographer", "Unknown")
            photo_url = photo.get("photographer_url", "")
            # large2x — хорошее качество без огромного веса; можно заменить на "original"
            img_url = photo["src"].get("large2x") or photo["src"].get("original")

            filename = f"{sanitize_folder_name(topic)}_{photo_id}.jpg"
            dest = photos_dir / filename

            if dest.exists():
                print(f"  ⏭️  Уже скачано: {filename}")
                downloaded += 1
                continue

            print(f"  ⬇️  [{downloaded + 1}/{count}] {filename}")
            if download_file(img_url, dest):
                downloaded += 1
                attribution_lines.append(
                    f"Photo by {photographer} ({photo_url}) on Pexels — file: {filename}"
                )
            time.sleep(0.3)  # вежливая пауза между скачиваниями

        page += 1

    # Сохраняем attribution (Pexels просит указывать авторство, хотя не обязательно юридически)
    if attribution_lines:
        with open(photos_dir / "attribution.txt", "a", encoding="utf-8") as f:
            f.write("\n".join(attribution_lines) + "\n")

    print(f"✅ Фото готово: {downloaded} файлов в {photos_dir}")


def search_and_download_videos(topic: str, count: int, out_dir: Path, orientation: str = None, min_width: int = 1280):
    """Ищет и скачивает видео по теме, выбирая файл подходящего разрешения."""
    print(f"\n🎬 Поиск видео: '{topic}' (нужно {count})")
    headers = get_headers()
    videos_dir = out_dir / "videos"
    videos_dir.mkdir(parents=True, exist_ok=True)

    attribution_lines = []
    downloaded = 0
    page = 1
    per_page = min(count, 80)

    while downloaded < count:
        params = {"query": topic, "per_page": per_page, "page": page}
        if orientation:
            params["orientation"] = orientation

        resp = requests.get(VIDEO_SEARCH_URL, headers=headers, params=params, timeout=15)
        if resp.status_code != 200:
            print(f"  ⚠️  API вернул ошибку {resp.status_code}: {resp.text[:200]}")
            break

        data = resp.json()
        videos = data.get("videos", [])
        if not videos:
            print("  Больше результатов нет.")
            break

        for video in videos:
            if downloaded >= count:
                break
            video_id = video["id"]
            user = video.get("user", {})
            author = user.get("name", "Unknown")
            author_url = user.get("url", "")

            # Выбираем файл: HD, ближайший к min_width, но не 4K (экономим место)
            video_files = video.get("video_files", [])
            # сортируем по ширине, берём первый >= min_width, иначе самый большой доступный
            candidates = sorted(video_files, key=lambda f: f.get("width") or 0)
            chosen = None
            for f in candidates:
                if f.get("width") and f["width"] >= min_width:
                    chosen = f
                    break
            if not chosen and candidates:
                chosen = candidates[-1]  # берём максимальное доступное, если ничего не подошло

            if not chosen:
                continue

            filename = f"{sanitize_folder_name(topic)}_{video_id}.mp4"
            dest = videos_dir / filename

            if dest.exists():
                print(f"  ⏭️  Уже скачано: {filename}")
                downloaded += 1
                continue

            print(f"  ⬇️  [{downloaded + 1}/{count}] {filename} ({chosen.get('width')}x{chosen.get('height')})")
            if download_file(chosen["link"], dest):
                downloaded += 1
                attribution_lines.append(
                    f"Video by {author} ({author_url}) on Pexels — file: {filename}"
                )
            time.sleep(0.5)

        page += 1

    if attribution_lines:
        with open(videos_dir / "attribution.txt", "a", encoding="utf-8") as f:
            f.write("\n".join(attribution_lines) + "\n")

    print(f"✅ Видео готово: {downloaded} файлов в {videos_dir}")


def process_topic(topic: str, count: int, media_type: str, orientation: str, min_width: int, output: str):
    """Обрабатывает одну тему целиком (фото и/или видео)."""
    folder_name = sanitize_folder_name(topic)
    out_dir = Path(output) if output else DESKTOP_PATH / folder_name
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"\n{'=' * 60}")
    print(f"📁 Тема: '{topic}'  →  {out_dir}")
    print(f"{'=' * 60}")

    if media_type in ("photo", "both"):
        search_and_download_photos(topic, count, out_dir, orientation)

    if media_type in ("video", "both"):
        search_and_download_videos(topic, count, out_dir, orientation, min_width)


def main():
    parser = argparse.ArgumentParser(
        description="Скачивает фото/видео с Pexels по одной или нескольким темам в папки на рабочем столе.",
        epilog=(
            "Примеры:\n"
            "  Одна тема:\n"
            "    python pexels_downloader.py \"misty foggy field\" --count 15 --type both\n\n"
            "  Несколько тем за один запуск (через запятую):\n"
            "    python pexels_downloader.py \"misty foggy field, cliff coastal edge, rocky mountains landscape\" "
            "--count 15 --type both\n\n"
            "  Несколько тем из текстового файла (по одной теме на строку):\n"
            "    python pexels_downloader.py --topics-file topics.txt --count 15 --type both\n"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "topic", nargs="?", default=None,
        help="Тема(ы) поиска. Несколько тем — через запятую: \"fog field, rocky cliffs, coastal storm\""
    )
    parser.add_argument(
        "--topics-file", type=str, default=None,
        help="Путь к .txt файлу со списком тем (одна тема на строку) — удобно для больших батчей"
    )
    parser.add_argument("--count", type=int, default=15, help="Сколько файлов скачать НА КАЖДУЮ тему (по умолчанию 15)")
    parser.add_argument(
        "--type", choices=["photo", "video", "both"], default="both",
        help="Что скачивать: photo, video, или both (по умолчанию both)"
    )
    parser.add_argument(
        "--orientation", choices=["landscape", "portrait", "square"], default=None,
        help="Ориентация (для Shorts используй portrait, для обычных видео — landscape)"
    )
    parser.add_argument(
        "--min-width", type=int, default=1280,
        help="Минимальная ширина видео в пикселях (по умолчанию 1280 = HD)"
    )
    parser.add_argument(
        "--output", type=str, default=None,
        help="Своя базовая папка вывода (по умолчанию ~/Desktop/PexelsDownloads/<тема>). "
             "При нескольких темах для каждой создаётся своя подпапка."
    )
    parser.add_argument(
        "--delay", type=float, default=1.0,
        help="Пауза в секундах между темами, чтобы не упираться в rate limit (по умолчанию 1.0)"
    )

    args = parser.parse_args()

    # Собираем список тем: из позиционного аргумента (через запятую) и/или из файла
    topics = []

    if args.topic:
        topics.extend([t.strip() for t in args.topic.split(",") if t.strip()])

    if args.topics_file:
        topics_file_path = Path(args.topics_file)
        if not topics_file_path.exists():
            print(f"❌ Файл с темами не найден: {topics_file_path}")
            sys.exit(1)
        with open(topics_file_path, "r", encoding="utf-8") as f:
            file_topics = [line.strip() for line in f if line.strip() and not line.strip().startswith("#")]
        topics.extend(file_topics)

    if not topics:
        parser.error("Укажи тему поиска (позиционным аргументом или через --topics-file). См. --help для примеров.")

    # Убираем дубликаты, сохраняя порядок
    seen = set()
    unique_topics = []
    for t in topics:
        if t.lower() not in seen:
            seen.add(t.lower())
            unique_topics.append(t)
    topics = unique_topics

    print(f"🎯 Тем к обработке: {len(topics)}")
    for i, t in enumerate(topics, 1):
        print(f"   {i}. {t}")

    for i, topic in enumerate(topics, 1):
        process_topic(topic, args.count, args.type, args.orientation, args.min_width, args.output)
        if i < len(topics):
            time.sleep(args.delay)

    print(f"\n🎉 Готово! Обработано тем: {len(topics)}")
    if not args.output:
        print(f"   Все папки лежат в: {DESKTOP_PATH}")


if __name__ == "__main__":
    main()
