import os
from db_manager import setup_database, add_services, get_pending_services, update_service_data
from content_generator import generate_content_for_service
from video_processor import find_and_download_video, generate_audio, combine_video_audio_subtitles
from publisher import publish_to_social_media
from dotenv import load_dotenv

import datetime

def main():
    load_dotenv()

    # 1. Настройка базы данных и добавление сервисов
    setup_database()
    initial_services = [
        # Week 1: Text and Chat-bots
        "ChatGPT (OpenAI)",
        "Google Gemini Advanced",
        "Claude (Anthropic)",
        "Perplexity AI",
        "Character.AI",
        "Mistral AI",
        "Microsoft Copilot",

        # Week 2: Images and Design
        "Midjourney",
        "DALL-E 3 (OpenAI)",
        "Stable Diffusion",
        "Kandinsky (Сбер)",
        "Leonardo.Ai",
        "Fotor AI",
        
        # Week 3: Video and Animation
        "Runway (Gen-2)",
        "Pika Labs",
        "Visper (Сбер)",
        "Synthesia",
        "HeyGen",
        "CapCut AI",
        "Opus Clip",

        # Week 4: Audio and Music
        "Suno",
        "Udio",
        "ElevenLabs",
        "Lalal.ai",
        "Riffusion",
        "AIVA",

        # Additional: Development and Other
        "GitHub Copilot",
        "DeepSeek",
        "Grok (xAI)"
    ]
    add_services(initial_services)

    # 2. Получение списка сервисов для обзора
    services_to_process = get_pending_services()

    # Calculate which service to process today
    today = datetime.date.today()
    start_date = datetime.date(2025, 9, 19)  # Assuming today is the start date
    days_passed = (today - start_date).days

    if days_passed < 0 or days_passed >= len(services_to_process):
        print("🎉 Все сервисы уже обработаны или дата начала не достигнута!")
        return

    service_name = services_to_process[days_passed]
    print(f"\n--- Начало обработки для сервиса: {service_name} (День {days_passed + 1}) ---")

    # 3. Генерация контента с Mistral (тексты, субтитры, пост)
    try:
        script, subs, post = generate_content_for_service(service_name)
        print(f"✅ Контент для '{service_name}' сгенерирован.")
    except Exception as e:
        print(f"❌ Ошибка генерации контента для '{service_name}': {e}")
        return

    # 4. Обработка видео и аудио
    video_local_path = f"videos/{service_name}.mp4"
    audio_local_path = f"audio/{service_name}.wav"

    os.makedirs(os.path.dirname(video_local_path), exist_ok=True)
    os.makedirs(os.path.dirname(audio_local_path), exist_ok=True)

    try:
        video_url, video_path = find_and_download_video(service_name, video_local_path)
        if not video_path:
            return
        update_service_data(service_name, 'video_source_url', video_url)
        update_service_data(service_name, 'local_video_path', video_path)

        audio_path = generate_audio(script, audio_local_path)
        update_service_data(service_name, 'local_audio_path', audio_path)

        srt_path = f"subtitles_{service_name}.srt"
        with open(srt_path, "w", encoding="utf-8") as srt_file:
            srt_file.write(subs)

        final_video_path = f"final_videos/{service_name}_final.mp4"
        os.makedirs(os.path.dirname(final_video_path), exist_ok=True)

        final_video = combine_video_audio_subtitles(video_path, audio_path, srt_path, final_video_path)
        update_service_data(service_name, 'final_video_path', final_video)

        if final_video:
            publish_to_social_media(final_video, post)

    except Exception as e:
        print(f"❌ Ошибка обработки видео для '{service_name}': {e}")

if __name__ == '__main__':
    main()