import os
import json
import re
import time
from mistralai import Mistral
from googlesearch import search as google_search_scraper
from pytube import YouTube
from youtube_search import YoutubeSearch
from db_manager import update_service_data
from dotenv import load_dotenv

load_dotenv()

MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY")
client = Mistral(api_key=MISTRAL_API_KEY)

def google_search(query: str):
    print(f"-> Поиск в Google: '{query}'")
    try:
        results = list(google_search_scraper(query, num_results=5, advanced=True))
        if not results:
            print("-> Google не вернул результатов. Пробую другой запрос.")
            results = list(google_search_scraper(f"{query} обзор 2025", num_results=5, advanced=True))
        return "\n".join(results)
    except Exception as e:
        print(f"Ошибка при поиске в Google: {e}")
        return ""

def youtube_search(query: str):
    print(f"-> Поиск видео на YouTube: '{query}'")
    try:
        results = YoutubeSearch(query, max_results=3).to_dict()
        video_urls = [f"https://www.youtube.com{result['url_suffix']}" for result in results]
        return video_urls
    except Exception as e:
        print(f"Ошибка при поиске на YouTube: {e}")
        return []

def download_video(query: str, max_duration: int = 60):
    print(f"-> Поиск видео по запросу: '{query}'")
    video_urls = youtube_search(f"{query} обзор")
    if not video_urls:
        print("-> Видео на YouTube не найдено.")
        return None

    for url in video_urls:
        try:
            yt = YouTube(url)
            if yt.length <= max_duration:
                print(f"-> Нашёл подходящее видео: {yt.title} ({yt.length} сек)")
                video = yt.streams.filter(progressive=True, file_extension='mp4').order_by('resolution').desc().first()
                video_path = video.download(output_path="videos")
                print(f"-> Видео успешно скачано: {video_path}")
                return video_path
            else:
                print(f"-> Видео слишком длинное: {yt.title} ({yt.length} сек)")
        except Exception as e:
            print(f"Ошибка при обработке видео: {e}")

    print("-> Подходящее видео не найдено.")
    return None

def generate_content_for_service(service_name: str):
    # Шаг 1: Поиск актуальной информации о сервисе
    search_query = f"{service_name} последний обзор 2025 новые функции"
    search_results = google_search(search_query)
    print(f"-> Найдена информация:\n{search_results}")

    if not search_results:
        print("-> Актуальная информация не найдена. Используем базовый запрос.")
        search_results = f"Базовая информация о {service_name}."

    # Шаг 2: Генерация контента с учётом найденной информации
    messages = [
        {
            "role": "system",
            "content": f"""
            Ты — помощник по созданию сценариев для видеообзоров.
            На основе информации:
            {search_results}

            Напиши:
            1. **Сценарий для озвучки** (только текст, транскрибируй английские термины фонетически, например, "ChatGPT" → "чат джипити").
            2. **Субтитры с тайм-кодами** (формат: 00:00 - 00:05: Текст).
            3. **Пост для публикации** (коротко и по делу, без эмодзи).
            """
        },
        {
            "role": "user",
            "content": f"Сгенерируй контент для видеообзора сервиса {service_name}."
        }
    ]

    print("-> Запрос к Mistral API...")
    try:
        response = client.chat.complete(
            model="mistral-small-latest",
            messages=messages
        )
        print(f"-> Ответ от Mistral:\n{response.choices[0].message.content}")

        # Разбор ответа
        raw_text = response.choices[0].message.content
        parts = re.split(r'\*\*(Сценарий для озвучки|Субтитры с тайм-кодами|Пост для публикации):\*\*', raw_text)

        if len(parts) >= 7:
            script_text = parts[2].strip()
            subtitles_text = parts[4].strip()
            post_text = parts[6].strip()
        else:
            script_text = "Сценарий не найден."
            subtitles_text = "Субтитры не найдены."
            post_text = "Пост не найден."

        update_service_data(service_name, 'mistral_script', script_text)
        update_service_data(service_name, 'subtitles', subtitles_text)
        update_service_data(service_name, 'post_text', post_text)

        # Шаг 3: Поиск и скачивание видео
        video_path = download_video(service_name)
        if video_path:
            update_service_data(service_name, 'video_path', video_path)

        return script_text, subtitles_text, post_text

    except Exception as e:
        print(f"Ошибка при запросе к Mistral API: {e}")
        return "Ошибка генерации контента.", "Ошибка генерации контента.", "Ошибка генерации контента."
