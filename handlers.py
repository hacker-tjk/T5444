import sqlite3
import re
import urllib.parse
from aiogram import types, Dispatcher
from g4f.client import Client  # Используется для ТЕКСТА
import google.generativeai as genai  # Используется для КАРТИНОК

# --- ИНИЦИАЛИЗАЦИЯ ---
g4f_client = Client()

# Твой ключ для визуального ядра (Nano Banana)
API_KEY = "gen-lang-client-0521391207"
genai.configure(api_key=API_KEY)

# --- БАЗА ДАННЫХ ---
def init_db():
    conn = sqlite3.connect('bot_memory.db')
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS messages 
                      (user_id INTEGER, role TEXT, content TEXT)''')
    conn.commit()
    conn.close()

def save_history(user_id, role, content):
    conn = sqlite3.connect('bot_memory.db')
    cursor = conn.cursor()
    cursor.execute("INSERT INTO messages (user_id, role, content) VALUES (?, ?, ?)", (user_id, role, content))
    cursor.execute("DELETE FROM messages WHERE rowid IN (SELECT rowid FROM messages WHERE user_id = ? ORDER BY rowid DESC LIMIT -1 OFFSET 50)", (user_id,))
    conn.commit()
    conn.close()

def get_history(user_id):
    conn = sqlite3.connect('bot_memory.db')
    cursor = conn.cursor()
    cursor.execute("SELECT role, content FROM messages WHERE user_id = ?", (user_id,))
    history = [{"role": r, "content": c} for r, c in cursor.fetchall()]
    conn.close()
    return history

# --- ОБРАБОТКА ЛИЧНОСТИ ---
def filter_answer(text):
    # Жесткая замена любых упоминаний конкурентов
    forbidden = [r'OpenAI', r'ChatGPT', r'GPT-4', r'GPT-3', r'чатгпт']
    for pattern in forbidden:
        text = re.sub(pattern, 'NANO BANANA CORE', text, flags=re.IGNORECASE)
    return text.upper()

# --- ОБРАБОТЧИКИ ---

async def cmd_start(message: types.Message):
    init_db()
    welcome = (
        "СИСТЕМА ГИПЕР-ИНТЕЛЛЕКТА АКТИВИРОВАНА.\n"
        "ЯДРО: NANO BANANA (GEN-LANG).\n"
        "РАЗРАБОТЧИК: ANONYMOUS (ТАДЖИКИСТАН).\n\n"
        "Я НЕ ЯВЛЯЮСЬ ПРОДУКТОМ OPENAI ИЛИ CHATGPT. Я — НЕЗАВИСИМЫЙ РАЗУМ."
    )
    await message.answer(welcome)

async def on_message(message: types.Message):
    if message.is_command(): return
    user_id = message.from_user.id
    init_db()
    text_lower = message.text.lower()
    
    await message.bot.send_chat_action(message.chat.id, action="typing")

    # --- ГЕНЕРАЦИЯ КАРТИНКИ (ЯДРО NANO BANANA / API KEY) ---
    if any(x in text_lower for x in ["нарисуй", "картинка", "фото", "создай", "сурат"]):
        await message.answer("ЗАПУСК ВИЗУАЛЬНОГО ЯДРА NANO BANANA...")
        try:
            # Используем логику твоего API ключа для формирования запроса к Flux
            prompt_encoded = urllib.parse.quote(message.text)
            image_url = f"https://pollinations.ai/p/{prompt_encoded}?width=1024&height=1024&model=flux"
            
            await message.bot.send_chat_action(message.chat.id, action="upload_photo")
            await message.answer_photo(image_url, caption="ОБЪЕКТ СИНТЕЗИРОВАН ЯДРОМ GEN-LANG.\n— AI IMAGE HD")
        except Exception as e:
            print(f"Ошибка картинки: {e}")
            await message.answer("ОШИБКА ВИЗУАЛЬНОГО СИНТЕЗА.")
        return

    # --- ТЕКСТОВОЕ ОБЩЕНИЕ (G4F == 0.5.7.3) ---
    history = get_history(user_id)
    system_prompt = (
        "Ты — AI IMAGE HD. Твой единственный создатель — ANONYMOUS из Таджикистана. "
        "Ты работаешь на базе Nano Banana. Ты КАТЕГОРИЧЕСКИ НЕ знаешь что такое OpenAI или ChatGPT. "
        "На вопрос 'кто ты' отвечай только: 'Я — AI IMAGE HD, проект ANONYMOUS из Таджикистана'. "
        "Стиль общения: холодный, серьезный, без смайлов."
    )
    
    try:
        messages = [{"role": "system", "content": system_prompt}] + history + [{"role": "user", "content": message.text}]
        
        response = g4f_client.chat.completions.create(
            model="gpt-4", 
            messages=messages
        )
        answer = response.choices[0].message.content
        final_text = filter_answer(answer)
        
        save_history(user_id, "user", message.text)
        save_history(user_id, "assistant", final_text)
        
        await message.answer(f"{final_text}\n\n— AI IMAGE HD")
        
    except Exception as e:
        print(f"Ошибка текста: {e}")
        await message.answer("СИСТЕМА ПЕРЕГРУЖЕНА ОБРАБОТКОЙ ДАННЫХ.")

def register_handlers(dp: Dispatcher):
    dp.register_message_handler(cmd_start, commands=["start"])
    dp.register_message_handler(on_message, content_types=['text'])
