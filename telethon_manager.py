# telethon_manager.py (Финальная, полная, отказоустойчивая версия)

import asyncio
import re
import random
from telethon.sync import TelegramClient
from telethon.tl.functions.account import UpdateProfileRequest, UpdateUsernameRequest, GetPrivacyRequest, SetPrivacyRequest
from telethon.tl.functions.photos import DeletePhotosRequest, GetUserPhotosRequest
from telethon.tl.functions.channels import LeaveChannelRequest
from telethon.tl.functions.stories import DeleteStoriesRequest
from telethon.tl.types import InputPrivacyKeyStatusTimestamp, InputPrivacyKeyPhoneNumber, InputPrivacyKeyForwards, InputPrivacyValueDisallowAll
from telethon import errors

# --- Функции очистки профиля ---

async def delete_all_profile_photos(client):
    try:
        photos = await client(GetUserPhotosRequest(user_id='me', offset=0, max_id=0, limit=100))
        if photos.photos:
            await client(DeletePhotosRequest(id=photos.photos))
            print("Все фотографии профиля удалены.")
        else:
            print("Фотографий профиля для удаления не найдено.")
        return True
    except Exception as e:
        print(f"Ошибка при удалении фотографий профиля: {e}")
        return False

async def clear_bio(client):
    try:
        await client(UpdateProfileRequest(about=""))
        print("Поле 'О себе' очищено.")
        return True
    except Exception as e:
        print(f"Ошибка при очистке 'О себе': {e}")
        return False

async def leave_all_dialogs(client):
    """
    Выходит из всех групп и каналов (игнорируя архив).
    Если FloodWait слишком долгий, прерывает операцию.
    """
    try:
        print("Начинаем выход из групп и каналов (игнорируя архив)...")
        dialogs_to_leave = []
        async for dialog in client.iter_dialogs():
            if not dialog.archived and (dialog.is_group or dialog.is_channel):
                dialogs_to_leave.append(dialog)
        
        if not dialogs_to_leave:
            print("Активных (не в архиве) групп/каналов для выхода не найдено.")
            return True

        print(f"Найдено {len(dialogs_to_leave)} активных групп/каналов для выхода. Начинаем...")
        
        for i, dialog in enumerate(dialogs_to_leave):
            try:
                print(f"({i+1}/{len(dialogs_to_leave)}) Попытка выхода из '{dialog.title}'...")
                await client(LeaveChannelRequest(channel=dialog.entity))
                await asyncio.sleep(random.uniform(3, 7))
            except errors.FloodWaitError as e:
                wait_time = e.seconds
                print(f"!!! Telegram попросил подождать {wait_time} секунд.")
                
                if wait_time > 600: # Если ждать больше 10 минут
                    print(f"!!! Ожидание слишком долгое. Прерываем выход из групп и идем дальше.")
                    return True 
                
                print(f"Уходим в спячку на {wait_time + 5} секунд...")
                await asyncio.sleep(wait_time + 5)
                await client(LeaveChannelRequest(channel=dialog.entity))
            except Exception as e:
                print(f"Не удалось покинуть '{dialog.title}': {e}. Пропускаем.")
        
        print("Выход из активных групп и каналов завершен.")
        return True
    except Exception as e:
        print(f"Критическая ошибка при выходе из групп/каналов: {e}")
        return False

async def delete_private_chats(client):
    """
    Удаляет все личные чаты, ИГНОРИРУЯ АРХИВ.
    """
    try:
        print("Начинаем удаление личных чатов (игнорируя архив)...")
        me = await client.get_me()
        
        dialogs_to_delete = []
        async for dialog in client.iter_dialogs():
            if not dialog.archived and dialog.is_user and not dialog.entity.is_self and dialog.entity.id != 777000:
                dialogs_to_delete.append(dialog)

        if not dialogs_to_delete:
            print("Активных (не в архиве) личных чатов для удаления не найдено.")
            return True

        print(f"Найдено {len(dialogs_to_delete)} активных чатов для удаления. Начинаем...")

        for i, dialog in enumerate(dialogs_to_delete):
            try:
                print(f"({i+1}/{len(dialogs_to_delete)}) Удаляем чат с '{dialog.name}'...")
                await client.delete_dialog(dialog.entity, revoke=True)
                await asyncio.sleep(random.uniform(2, 4))
            except errors.FloodWaitError as e:
                wait_time = e.seconds
                print(f"!!! Telegram попросил подождать {wait_time} секунд. Спим...")
                await asyncio.sleep(wait_time + 5)
                await client.delete_dialog(dialog.entity, revoke=True)
            except Exception as e:
                print(f"Не удалось удалить чат с '{dialog.name}': {e}")
        
        print("Удаление активных личных чатов завершено.")
        return True
    except Exception as e:
        print(f"Критическая ошибка при удалении личных чатов: {e}")
        return False

async def delete_all_stories(client):
    try:
        if not hasattr(client, 'get_stories'):
            print("Предупреждение: Работа с историями не поддерживается. Пропускаем.")
            return True
        stories = await client.get_stories('me')
        if not stories:
             print("Активных историй для удаления не найдено.")
             return True
        story_ids = [story.id for story in stories]
        if story_ids:
            await client(DeleteStoriesRequest(id=story_ids))
            print(f"Удалено {len(story_ids)} историй.")
        return True
    except Exception as e:
        print(f"Ошибка при удалении историй: {e}. Пропускаем этот шаг.")
        return True

async def set_privacy_to_nobody(client):
    try:
        rules = [InputPrivacyKeyStatusTimestamp(), InputPrivacyKeyPhoneNumber(), InputPrivacyKeyForwards()]
        for rule in rules:
            await client(SetPrivacyRequest(key=rule, rules=[InputPrivacyValueDisallowAll()]))
            await asyncio.sleep(1)
        print("Настройки приватности установлены на 'Никто'.")
        return True
    except Exception as e:
        print(f"Ошибка при установке настроек приватности: {e}")
        return False

async def clear_last_name_explicitly(client):
    try:
        me = await client.get_me()
        await client(UpdateProfileRequest(first_name=me.first_name, last_name=""))
        print("Поле 'Фамилия' очищено.")
        return True
    except Exception as e:
        print(f"Ошибка при очистке фамилии: {e}")
        return False

# --- Функция обновления профиля ---
async def update_profile(client, first_name, last_name, username):
    try:
        await client(UpdateProfileRequest(first_name=first_name, last_name=last_name))
        await asyncio.sleep(1)
        await client(UpdateUsernameRequest(username=username))
        print("Профиль успешно обновлен.")
        return True
    except errors.UsernameOccupiedError:
        print(f"Ошибка: Юзернейм @{username} уже занят.")
        return False
    except Exception as e:
        print(f"Ошибка при обновлении профиля: {e}")
        return False

# --- Логика активации реферальной ссылки (ВАША ВЕРСИЯ) ---
async def activate_bot_via_link(client, bot_username, full_bot_link):
    """
    Имитирует действия пользователя: отправляет ссылку в "Избранное",
    затем находит бота и отправляет ему "чистую" команду /start.
    """
    try:
        print(f"Отправляем ссылку {full_bot_link} в 'Избранное'...")
        link_message = await client.send_message('me', full_bot_link)
        await asyncio.sleep(random.uniform(2, 4))

        bot_entity = await client.get_entity(bot_username)

        print(f"Имитируем нажатие кнопки 'Start' и отправляем боту чистую команду '/start'...")
        start_message = await client.send_message(bot_entity, '/start')
        await asyncio.sleep(random.uniform(3, 5))

        print("Удаляем сообщение со ссылкой из 'Избранного'...")
        await link_message.delete()
        
        print("Удаляем команду '/start' из чата с ботом...")
        await start_message.delete()
        
        print("Имитация активации (с чистым /start) завершена.")
        return True
    except Exception as e:
        print(f"Произошла ошибка во время имитации активации: {e}")
        return False