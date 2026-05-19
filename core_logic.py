import configparser
import asyncio
import random
import os
import sqlite3
from telethon import TelegramClient, events
from telethon.errors.rpcerrorlist import FloodWaitError

# --- 1. ЗАГРУЗКА КОНФИГУРАЦИИ ---
config = configparser.ConfigParser()
config.read('config.ini', encoding='utf-8')

# API данные
API_ID = config.getint('API', 'api_id')
API_HASH = config.get('API', 'api_hash')

# Пути
SESSIONS_DIR = config.get('Directories', 'sessions_dir')

# Настройки монитора
MONITOR_SESSION = config.get('Monitor', 'monitor_session_name')
TARGET_CHANNELS = [channel.strip() for channel in config.get('Channels', 'target_channels').split(',')]

# Настройки поведения
REACTION_CHANCE = config.getfloat('Behavior', 'reaction_chance')
AVAILABLE_REACTIONS = [reaction.strip() for reaction in config.get('Behavior', 'available_reactions').split(',')]

# База данных
DB_NAME = 'processed_posts.db'

# --- 2. УПРАВЛЕНИЕ БАЗОЙ ДАННЫХ ---
def setup_database():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('CREATE TABLE IF NOT EXISTS processed_posts (message_id INTEGER PRIMARY KEY)')
    conn.commit()
    conn.close()

def is_post_processed(message_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('SELECT 1 FROM processed_posts WHERE message_id = ?', (message_id,))
    result = cursor.fetchone()
    conn.close()
    return result is not None

def mark_post_as_processed(message_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('INSERT OR IGNORE INTO processed_posts (message_id) VALUES (?)', (message_id,))
    conn.commit()
    conn.close()

# --- 3. ЛОГИКА РАБОТЫ АККАУНТОВ ---
async def perform_action(session_file, channel, message, should_react):
    client = TelegramClient(os.path.join(SESSIONS_DIR, session_file), API_ID, API_HASH)
    try:
        await client.connect()
        await client.get_messages(channel, ids=message.id)
        print(f"[ACTION] Аккаунт {session_file} просмотрел пост {message.id} в канале {channel}.")

        if should_react:
            await asyncio.sleep(random.uniform(5, 15))
            reaction = random.choice(AVAILABLE_REACTIONS)
            try:
                # Этот метод заработает после обновления telethon
                await client.send_reaction(channel, message, reaction)
                print(f"[ACTION] Аккаунт {session_file} поставил реакцию '{reaction}'.")
            except FloodWaitError as e:
                 print(f"[WARNING] Аккаунт {session_file} получил FloodWait на реакции ({e.seconds} сек).")
            except Exception as e:
                print(f"[INFO] Не удалось поставить реакцию ({session_file}): {e}")

    except FloodWaitError as e:
        print(f"[WARNING] Аккаунт {session_file} получил FloodWait ({e.seconds} сек) и пропускает действие.")
    except Exception as e:
        print(f"[ERROR] Критическая ошибка в аккаунте {session_file}: {e}")
    finally:
        if client.is_connected():
            await client.disconnect()

# --- 4. ОРКЕСТРАТОР/ПЛАНИРОВЩИК (ИЗМЕНЕНА ЛОГИКА) ---
async def schedule_post_processing(message):
    if is_post_processed(message.id):
        print(f"[SCHEDULER] Пост {message.id} уже в обработке, пропускаем.")
        return

    mark_post_as_processed(message.id)
    print(f"\n--- [NEW POST] Обнаружен новый пост ID: {message.id} в канале {message.chat.username}. Планируем на 20 минут. ---")

    all_sessions = [f for f in os.listdir(SESSIONS_DIR) if f.endswith('.session')]
    if not all_sessions:
        print("[SCHEDULER] В папке sessions не найдено файлов сессий. Нечего планировать.")
        return
        
    random.shuffle(all_sessions)
    tasks = []

    # НОВАЯ ЛОГИКА: цикл по всем сессиям с задержкой до 20 минут (1200 секунд)
    for session in all_sessions:
        delay = random.uniform(10, 1200) # Случайная задержка от 10 секунд до 20 минут
        should_react = random.random() < REACTION_CHANCE
        task = asyncio.create_task(run_with_delay(delay, session, message, should_react))
        tasks.append(task)

    print(f"[SCHEDULER] Запланировано {len(tasks)} задач для поста {message.id} в течение 20 минут.")


async def run_with_delay(delay, session, message, should_react):
    await asyncio.sleep(delay)
    await perform_action(session, message.chat.username, message, should_react)

# --- 5. ГЛАВНЫЙ КЛИЕНТ-НАБЛЮДАТЕЛЬ ---
async def main():
    print("Запускаем бота-наблюдателя...")
    setup_database()
    os.makedirs(SESSIONS_DIR, exist_ok=True)
    
    client = TelegramClient(MONITOR_SESSION, API_ID, API_HASH)

    @client.on(events.NewMessage(chats=TARGET_CHANNELS))
    async def handler(event):
        asyncio.create_task(schedule_post_processing(event.message))

    async with client:
        print("Наблюдатель запущен и ждет новых постов...")
        await client.run_until_disconnected()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (ValueError, configparser.NoSectionError, configparser.NoOptionError) as e:
        print(f"Критическая ошибка в файле конфигурации 'config.ini': {e}. Пожалуйста, проверьте его.")
    except Exception as e:
        print(f"Произошла непредвиденная ошибка: {e}")
