from email import message
import telebot
import random
import time
import datetime
from datetime import datetime, timezone, timedelta
import jdatetime
import requests
import yt_dlp
import re
import os
import uuid
import asyncio
import instaloader
import schedule
import threading
import pytz
import logging
import json
import io
import tempfile
from pathlib import Path
import edge_tts
import imageio_ffmpeg
import subprocess
import base64
from telebot.types import ChatPermissions, ChatAdministratorRights
from openai import OpenAI
from PIL import Image
from datetime import datetime, timedelta
from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime, time as dt_time
from TikTokApi import TikTokApi
from collections import defaultdict, Counter
from typing import Optional, Dict, Any
from telegram import Update,InputMediaVideo
from telegram.ext import Updater,CommandHandler,CallbackContext,MessageHandler,filters
from io import BytesIO
from telebot import types


bot = telebot.TeleBot('7781208113:AAGtYMFz4XZsugHVoBvSqjbUhqD_Lm2oj0o')
#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************

dpssp = {
    "id": "1",
    "title": "im Sylvie",
    "description": "سلام من سیلویم بچه ارتور \n میتونی برام از کارای مختلفی استفاده کنی برا فهمیدنش راهنما رو بفرست",
    "thumbnail_url": "https://i.postimg.cc/cCJJyYpz/sylvie.jpg"
}

@bot.inline_handler(lambda query: len(query.query) == 0)
def handle_inline_query(query):
    hm = []
    s = '''
    ✨سلام عزیزم من سیلویم ربات راهنمای گپ هل مانهوا✨

💭خوش اومدی برای استفاده از قابلیتام فقط کافیه کلمه راهنما رو بفرستی واسم
    '''
    
   
    result = types.InlineQueryResultArticle(
        id=str(uuid.uuid4()),  
        title=dpssp["title"],
        description=dpssp["description"],
        input_message_content=types.InputTextMessageContent(message_text=s),
        thumbnail_url=dpssp["thumbnail_url"]
    )
    
    hm.append(result)
    
    bot.answer_inline_query(query.id, results=hm)



dpssp={"id":"1",
"title":"im Sylvie",
"description":"سلام من سیلویم بچه ارتور \n میتونی ازم برای کارای مختلفی استفاده کنی برا فهمیدنش راهنما رو بفرست",
"thumbnail_url":"https://i.postimg.cc/cCJJyYpz/sylvie.jpg"
}

@bot.inline_handler(lambda query: len(query.query) == 0)
def handle_inline_query(query):
    hm = []
    sa='''
   ✨سلام عزیزم من سیلویم ربات راهنمای گپ هل مانهوا

💭خوش اومدی برای استفاده از قابلیتام فق کافیه کلمه راهنما رو بفرستی واسم
    '''
    for i in dpssp:
        result = types.InlineQueryResultArticle(
            id="1",
            title="im Sylvie",
            description=f"سلام من سیلویم بچه ارتور \n میتونی ازم برای کارای مختلفی استفاده کنی برا فهمیدنش راهنما رو بفرست",
            input_message_content= types.InputTextMessageContent(message_text=sa),
            thumbnail_url="https://i.postimg.cc/cCJJyYpz/sylvie.jpg"
        )
        hm.append(result)
    bot.answer_inline_query(query.id,results=hm)

#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************
ALLOWED_CHAT_ID = -1001569565280

@bot.message_handler(func=lambda message: message.chat.id != ALLOWED_CHAT_ID)
def ignore_non_allowed(message):
    pass 

#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************
@bot.message_handler(func=lambda message: message.text == 'امروز' or  message.text == 'تاریخ' )
def handle_date(message):
    now = datetime.now(timezone(timedelta(hours=3, minutes=30)))
    shamsi_date = jdatetime.date.fromgregorian(date=now.date())
    total_days = 365  
    days_passed = (shamsi_date - jdatetime.date(shamsi_date.year, 1, 1)).days
    days_remaining = total_days - days_passed

    months = [
        "فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور",
        "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند"
    ]

    weekdays = [
        "شنبه", "یکشنبه", "دوشنبه", "سه‌شنبه", "چهارشنبه", "پنج‌شنبه", "جمعه"
    ]

    weekday_name = weekdays[shamsi_date.weekday()]
    month_number = shamsi_date.month  
    month_name = months[month_number - 1]    

    output = (
        "◄ ساعت و تاریخ :\n\n"
        f"• ساعت : {now.strftime('%H:%M')}\n\n"
        f"• تاریخ امروز : {shamsi_date.year} - {month_name} - {shamsi_date.day}  ({weekday_name})\n"
        f"• تاریخ میلادی : {now.strftime('%A - %Y %d %B')}\n\n"
        f"• روز های سپری شده : {days_passed} روز ({(days_passed / total_days) * 100:.2f} درصد)\n"
        f"• روز های باقی مانده : {days_remaining} روز ({(days_remaining / total_days) * 100:.2f} درصد)"
    )
    chat_id = message.chat.id
    bot.send_message(chat_id, output)


city_data_storage = {}

def get_persian_date():
    tehran_tz = pytz.timezone('Asia/Tehran')
    now = datetime.now(tehran_tz)
    jalali_date = jdatetime.datetime.fromgregorian(datetime=now)
    
    days = ["یکشنبه", "دوشنبه", "سه‌شنبه", "چهارشنبه", "پنجشنبه", "جمعه", "شنبه"]
    months = ["فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور",
             "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند"]
    
    return {
        'day_name': days[jalali_date.weekday()],
        'day': jalali_date.day,
        'month': months[jalali_date.month - 1],
        'year': jalali_date.year,
        'time': now.strftime("%H:%M:%S")
    }

# تابع برای گرفتن اطلاعات موقعیت شهر
def get_geocoding(city):
    geo_url = f'https://geocoding-api.open-meteo.com/v1/search?name={city}&count=10&language=fa&format=json'
    try:
        response = requests.get(geo_url)
        if response.status_code != 200 or not response.json().get('results'):
            return None
        return response.json()['results']
    except Exception as e:
        print(f"Error in get_geocoding: {e}")
        return None

# تابع برای گرفتن اطلاعات هواشناسی
def get_current_weather(lat, lon):
    # اصلاح URL (حذف کاراکتر اشتباه ¤t_weather)
    weather_url = f'https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true'
    try:
        response = requests.get(weather_url)
        if response.status_code != 200:
            print(f"Weather API error: Status code {response.status_code}")
            return None
        data = response.json()
        if 'current_weather' not in data:
            print("Weather API response missing 'current_weather'")
            return None
        return data['current_weather']
    except Exception as e:
        print(f"Error in get_current_weather: {e}")
        return None

# تابع برای نمایش هواشناسی
def show_weather(city, lat, lon, admin1, country, message):
    current_data = get_current_weather(lat, lon)
    if not current_data:
        bot.reply_to(message, "اطلاعات هواشناسی در دسترس نیست! لطفاً بعداً امتحان کنید.")
        return

    temp = current_data.get('temperature')
    wind_speed = current_data.get('windspeed')
    weather_code = current_data.get('weathercode')
    
    if weather_code == 0:
        description = "آسمان صاف ☀️"
    elif weather_code <= 3:
        description = "ابری ⛅"
    elif weather_code <= 67:
        description = "بارانی 🌧️"
    else:
        description = "برفی ❄️"
    
    pdate = get_persian_date()
    weather_info = f"""
**هواشناسی {city} هم اکنون:**

**تاریخ:** {pdate['year']}/{pdate['month']}/{pdate['day']}
**ساعت:** {pdate['time']}
**موقعیت:** {admin1}, {country}

**دما:** {temp} سانتی‌گراد
**وضعیت جوی:** {description}
**سرعت باد:** {wind_speed} کیلومتر بر ساعت
"""
    bot.reply_to(message, weather_info)

# پردازش پیام‌های هواشناسی
@bot.message_handler(func=lambda message: message.text.startswith('هواشناسی '))
def weather_handler(message):
    city = message.text.replace('هواشناسی ', '').strip()
    geo_data = get_geocoding(city)
    if not geo_data:
        bot.reply_to(message, "شهر مورد نظر پیدا نشد!")
        return

    # اگر فقط یک شهر پیدا شد، مستقیم هواشناسی را نشان بده
    if len(geo_data) == 1:
        lat = geo_data[0]['latitude']
        lon = geo_data[0]['longitude']
        country = geo_data[0].get('country', 'نامشخص')
        admin1 = geo_data[0].get('admin1', 'نامشخص')
        show_weather(city, lat, lon, admin1, country, message)
    else:
        # ذخیره اطلاعات در دیکشنری موقت و ساخت دکمه‌ها
        keyboard = telebot.types.InlineKeyboardMarkup()
        city_data_storage[message.chat.id] = {}  # دیکشنری برای این چت
        for idx, result in enumerate(geo_data):
            city_name = result.get('name', city)
            admin1 = result.get('admin1', 'نامشخص')
            country = result.get('country', 'نامشخص')
            lat = result['latitude']
            lon = result['longitude']
            button_text = f"{city_name} - {admin1}, {country}"
            callback_data = f"weather:{idx}"
            city_data_storage[message.chat.id][idx] = {
                'city': city_name,
                'lat': lat,
                'lon': lon,
                'admin1': admin1,
                'country': country
            }
            keyboard.add(telebot.types.InlineKeyboardButton(text=button_text, callback_data=callback_data))
        
        bot.reply_to(message, "چند شهر با این نام پیدا شد. لطفاً یکی را انتخاب کنید:", reply_markup=keyboard)

# پردازش انتخاب کاربر از دکمه‌ها
@bot.callback_query_handler(func=lambda call: call.data.startswith('weather:'))
def callback_handler(call):
    chat_id = call.message.chat.id
    idx = int(call.data.split(':')[1])  # اندیس انتخاب‌شده
    if chat_id in city_data_storage and idx in city_data_storage[chat_id]:
        data = city_data_storage[chat_id][idx]
        show_weather(data['city'], data['lat'], data['lon'], data['admin1'], data['country'], call.message)
        # پاک کردن اطلاعات موقت پس از استفاده
        del city_data_storage[chat_id]
    bot.answer_callback_query(call.id)

#**********************************************************************************************************************

commands = [
    telebot.types.BotCommand("start", "شروع کار با ربات"),
    telebot.types.BotCommand("team", "معرفی تیم"),
    telebot.types.BotCommand("archive", "فرستادن لینکای ارشیو"),
    telebot.types.BotCommand("help", "راهنمای سیلوی"),
]


#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************
JSON_FILE = 'sticker_packs.json'

def load_packs():
    if os.path.exists(JSON_FILE):
        with open(JSON_FILE, 'r') as f:
            return json.load(f)
    return {}

def save_packs(packs):
    with open(JSON_FILE, 'w') as f:
        json.dump(packs, f, indent=4)

user_states = {}

def generate_unique_name(user_id):
    random_str = ''.join(random.choices(string.ascii_letters + string.digits, k=6))
    return f"pack_{user_id}_{random_str}_by_{bot.get_me().username}"



@bot.message_handler(func=lambda m: 't.me/addstickers/' in m.text)
def handle_sticker_pack_link(message):
    user_id = message.from_user.id
    try:
        pack_name = message.text.split('/')[-1].split('?')[0]
        response = requests.get(f'https://api.telegram.org/bot{bot.token}/getStickerSet?name={pack_name}')
        
        if not response.json().get('ok'):
            return bot.reply_to(message, "⚠️ پک مورد نظر یافت نشد!")
            
        stickers = response.json()['result']['stickers']
        user_states[user_id] = {
            'step': 'waiting_title',
            'stickers': stickers,
            'original_name': pack_name
        }
        bot.reply_to(message, "📝 یک نام منحصر به فرد برای پک جدید وارد کنید:")

    except Exception as e:
        bot.reply_to(message, f"❌ خطا: {str(e)}")

@bot.message_handler(func=lambda m: user_states.get(m.from_user.id, {}).get('step') == 'waiting_title')
def handle_custom_title(message):
    user_id = message.from_user.id
    state = user_states[user_id]
    custom_title = message.text.strip()
    
    try:
        # Generate unique pack name
        new_pack_name = generate_unique_name(user_id)
        
        # Check if pack name exists
        packs = load_packs()
        while new_pack_name in packs:
            new_pack_name = generate_unique_name(user_id)

        # Create new pack
        bot.create_new_sticker_set(
            user_id=user_id,
            name=new_pack_name,
            title=custom_title,
            png_sticker=state['stickers'][0]['file_id'],
            emojis=["✨"]
        )

        # Add remaining stickers
        for sticker in state['stickers'][1:]:
            bot.add_sticker_to_set(
                user_id=user_id,
                name=new_pack_name,
                png_sticker=sticker['file_id'],
                emojis=["✨"]
            )

        # Save metadata
        packs[new_pack_name] = {
            'owner': user_id,
            'title': custom_title,
            'private_name': new_pack_name
        }
        save_packs(packs)

        bot.reply_to(message, f"✅ پک با موفقیت ساخته شد!\n"
                              f"🏷 نام نمایشی: {custom_title}\n"
                              f"🔗 لینک: t.me/addstickers/{new_pack_name}\n"
                              f"🔑 شناسه پک: {new_pack_name}")

        del user_states[user_id]

    except telebot.apihelper.ApiTelegramException as e:
        error = e.result_json.get('description', '')
        if 'invalid' in error.lower():
            bot.reply_to(message, "❌ خطا در ایجاد پک! نام تکراری است یا قالب نامعتبر دارد.")
        else:
            bot.reply_to(message, f"❌ خطای تلگرام: {error}")
        del user_states[user_id]

@bot.message_handler(func=lambda message: message.text == 'سیلوی لیست پکامو نمایش بده')
def list_packs(message):
    user_id = message.from_user.id
    packs = load_packs()
    user_packs = {k:v for k,v in packs.items() if v['owner'] == user_id}
    
    if not user_packs:
        return bot.reply_to(message, "ℹ️ شما هنوز پکی نساخته‌اید!")
    
    response = "📚 پک‌های شما:\n\n"
    for pack_id, info in user_packs.items():
        response += (f"🏷 نام: {info['title']}\n"
                     f"🔑 شناسه: {pack_id}\n"
                     f"🔗 لینک: t.me/addstickers/{pack_id}\n\n")
    
    bot.reply_to(message, response)


@bot.message_handler(func=lambda message: message.text == 'سیلوی به پکم ادش کن')
def start_add_sticker(message):
    user_id = message.from_user.id
    user_states[user_id] = {'step': 'waiting_pack_id'}
    bot.reply_to(message, "🔢 لطفاً شناسه پک مورد نظر را وارد کنید:")

@bot.message_handler(func=lambda m: user_states.get(m.from_user.id, {}).get('step') == 'waiting_pack_id')
def handle_pack_id_input(message):
    user_id = message.from_user.id
    pack_id = message.text.strip()
    packs = load_packs()

    if pack_id not in packs or packs[pack_id]['owner'] != user_id:
        bot.reply_to(message, "❌ شناسه پک نامعتبر یا متعلق به شما نیست!")
        del user_states[user_id]
        return

    user_states[user_id] = {
        'step': 'waiting_sticker',
        'pack_id': pack_id,
        'pack_name': packs[pack_id]['private_name']
    }
    bot.reply_to(message, "🖼 لطفاً استیکر یا تصویر PNG با پسزمینه شفاف ارسال کنید:")

@bot.message_handler(content_types=['sticker'])
def handle_sticker_input(message):
    user_id = message.from_user.id
    state = user_states.get(user_id, {})

    if state.get('step') != 'waiting_sticker':
        return

    try:
        # Process different content types
        if message.sticker:
            file_id = message.sticker.file_id
            emoji = message.sticker.emoji or "✨"
            
        elif message.document:
            if message.document.mime_type != 'image/png':
                raise ValueError("فقط فایل‌های PNG پشتیبانی می‌شوند!")
            file_id = message.document.file_id
            emoji = "✨"
            
        elif message.photo:
            bot.reply_to(message, "⚠️ لطفاً تصاویر را به صورت فایل PNG ارسال کنید!")
            return
            
        else:
            raise ValueError("نوع فایل پشتیبانی نمی‌شود!")

        # Add to sticker set
        bot.add_sticker_to_set(
            user_id=user_id,
            name=state['pack_name'],
            png_sticker=file_id,
            emojis=[emoji]
        )

        # Update pack metadata
        packs = load_packs()
        pack_info = packs[state['pack_id']]
        new_title = pack_info['title']
        
        bot.reply_to(message, f"✅ استیکر با موفقیت به پک {new_title} اضافه شد!")
        del user_states[user_id]

    except telebot.apihelper.ApiTelegramException as e:
        error = e.result_json.get('description', '')
        if 'STICKER_PNG_NOPNG' in error:
            msg = "❌ فایل باید حتماً PNG با پسزمینه شفاف باشد!"
        elif 'STICKER_EMOJI_INVALID' in error:
            msg = "❌ ایموجی وارد شده معتبر نیست!"
        else:
            msg = f"❌ خطای تلگرام: {error}"
        
        bot.reply_to(message, msg)
        del user_states[user_id]

    except Exception as e:
        bot.reply_to(message, f"❌ خطا: {str(e)}")
        del user_states[user_id]
        
#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************

user_data = {}

@bot.message_handler(func=lambda message: message.text == 'سیلوی ادمینش کن')
def start_promote(message):
    chat_id = message.chat.id
    user_id = message.from_user.id
    
    if not message.reply_to_message:
        bot.reply_to(message, 'روش ریپ بزن تا ادمینش کنم عزیزم')
        return

    if not is_user_admin(chat_id, user_id):
        bot.reply_to(message, 'ادمین نیستی عزیزم')
        return

    hm_id = message.reply_to_message.from_user.id
    
    if is_user_admin(chat_id, hm_id):
        bot.reply_to(message, 'چرا میخوای یه ادمینو باز ادمین کنی؟')
        return

    # ذخیره اطلاعات با کلید ترکیبی چت و کاربر شروع کننده
    user_data[(chat_id, user_id)] = {
        'target_user_id': hm_id,
        'permissions': {
            'can_change_info':False,
            'can_delete_messages':True,
            'can_invite_users':True,
            'can_pin_messages':True,
            'can_promote_members':True,
            
        },
        'message_id': None  # برای مدیریت پیام بعدی
    }

    # ساخت منوی دسترسی
    markup = create_permissions_markup(chat_id, user_id)
    sent_msg = bot.send_message(chat_id, "دسترسی‌ها رو تنظیم کن:", reply_markup=markup)
    
    # ذخیره آیدی پیام برای مدیریت بعدی
    user_data[(chat_id, user_id)]['message_id'] = sent_msg.message_id

def create_permissions_markup(chat_id, user_id):
    markup = types.InlineKeyboardMarkup()
    data = user_data[(chat_id, user_id)]
    
    for perm, value in data['permissions'].items():
        btn_text = f"{perm.replace('_', ' ').title()} {'✅' if value else '❌'}"
        callback_data = f"promote_toggle:{user_id}:{perm}"
        markup.add(types.InlineKeyboardButton(btn_text, callback_data=callback_data))
    
    confirm_btn = types.InlineKeyboardButton(
        "تأیید نهایی ✅", 
        callback_data=f"promote_confirm:{user_id}"
    )
    markup.add(confirm_btn)
    return markup

@bot.callback_query_handler(func=lambda call: call.data.startswith('promote_toggle:'))
def handle_toggle(call):
    # استخراج اطلاعات از callback
    _, promoter_id, perm = call.data.split(':')
    promoter_id = int(promoter_id)
    
    # بررسی تطابق کاربر فراخوانی کننده با کاربر شروع کننده
    if call.from_user.id != promoter_id:
        bot.answer_callback_query(call.id, "❌ فقط کاربر شروع کننده میتونه تغییر بده!", show_alert=True)
        return

    chat_id = call.message.chat.id
    data_key = (chat_id, promoter_id)
    
    # تغییر وضعیت دسترسی
    current = user_data[data_key]['permissions'][perm]
    user_data[data_key]['permissions'][perm] = not current
    
    # آپدیت منو
    markup = create_permissions_markup(chat_id, promoter_id)
    bot.edit_message_reply_markup(
        chat_id, 
        call.message.message_id, 
        reply_markup=markup
    )

@bot.callback_query_handler(func=lambda call: call.data.startswith('promote_confirm:'))
def handle_confirm(call):
    promoter_id = int(call.data.split(':')[1])
    
    if call.from_user.id != promoter_id:
        bot.answer_callback_query(call.id, "❌ فقط کاربر شروع کننده میتونه تایید کنه!", show_alert=True)
        return

    chat_id = call.message.chat.id
    data_key = (chat_id, promoter_id)
    
    bot.send_message(
        chat_id,
        "لطفا عنوان دلخواه برای ادمین جدید رو وارد کنید:",
        reply_to_message_id=user_data[data_key]['message_id']
    )
    
    # اصلاح این بخش
    bot.register_next_step_handler(
        call.message, 
        lambda message: process_title(message, promoter_id)
    )

def process_title(message, promoter_id):
    chat_id = message.chat.id
    data_key = (chat_id, promoter_id)
    
    # بررسی تطابق کاربر
    if message.from_user.id != promoter_id:
        bot.reply_to(message, "❌ شما مجوز انجام این کار رو ندارید!")
        return

    try:
        # انجام عملیات ادمین کردن
        bot.promote_chat_member(
            chat_id,
            user_data[data_key]['target_user_id'],
            **user_data[data_key]['permissions']
        )
        
        # تنظیم عنوان
        bot.set_chat_administrator_custom_title(
            chat_id,
            user_data[data_key]['target_user_id'],
            message.text
        )
        
        bot.reply_to(message, f"✅ ادمین شدن با موفقیت انجام شد!\nعنوان: {message.text}")
    except Exception as e:
        bot.reply_to(message, f"یه دسترسیو بهش بده حداقل")
    finally:
        # پاکسازی داده‌های موقت
        if data_key in user_data:
            del user_data[data_key]


from telebot import types

# دستور جدید برای تغییر عنوان ادمین
@bot.message_handler(func=lambda message: message.text == 'سیلوی لقبشو عوض کن')
def change_admin_title(message):
    chat_id = message.chat.id
    user_id = message.from_user.id

    if not is_user_admin(chat_id, user_id):
        bot.reply_to(message, "❌ شما ادمین نیستید!")
        return

    if not message.reply_to_message:
        bot.reply_to(message, "⚠️ روی پیام ادمین مورد نظر ریپلای کن!")
        return

    target_user = message.reply_to_message.from_user
    if not is_user_admin(chat_id, target_user.id):
        bot.reply_to(message, "❌ این کاربر ادمین نیست!")
        return

    # ذخیره اطلاعات کاربر هدف
    user_data[(chat_id, user_id)] = {'target_user_id': target_user.id}
    
    msg = bot.reply_to(message, "📝 لقب جدید رو وارد کن (حداکثر ۱۶ کاراکتر):")
    bot.register_next_step_handler(msg, process_new_title)

def process_new_title(message):
    chat_id = message.chat.id
    user_id = message.from_user.id
    data_key = (chat_id, user_id)
    
    if data_key not in user_data:
        return

    if len(message.text) > 16:
        bot.reply_to(message, "❌ عنوان نباید بیشتر از ۱۶ کاراکتر باشه!")
        del user_data[data_key]
        return

    try:
        bot.set_chat_administrator_custom_title(
            chat_id,
            user_data[data_key]['target_user_id'],
            message.text
        )
        bot.reply_to(message, f"✅ لقب با موفقیت تغییر کرد به: {message.text}")
    except Exception as e:
        bot.reply_to(message, f"❌ خطا: {str(e)}")
    finally:
        if data_key in user_data:
            del user_data[data_key]

#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************

def set_commands():
    bot.set_my_commands(commands)


#**********************************************************************************************************************
@bot.message_handler(commands=['start'])

def velcome(message):
    set_commands()
    bot.send_chat_action(message.chat.id, action='typing')
    gg = f'''
    ✨سلام عزیزم من سیلویم ربات راهنمای گپ هل مانهوا✨

💭خوش اومدی برای استفاده از قابلیتام فقط کافیه کلمه راهنما رو بفرستی واسم
    '''
    bot.reply_to(message, gg)
    
#**********************************************************************************************************************

#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************
def can_run():
    if os.path.exists("last_run.txt"):
        with open("last_run.txt","r") as file:
            last_run = float(file.read())
            current_time = time.time()
            if (current_time - last_run < 1200):
                return False
            return True
def Update_last_run():
    with open("last_run.txt", "w") as file:
        file.write(str(time.time()))
#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************

help2 = telebot.types.InlineKeyboardButton(text='💭راهنمای ادمینا', callback_data='button1')
help1 = telebot.types.InlineKeyboardButton(text='📘راهنمای کلی', callback_data='button2')
markup = telebot.types.InlineKeyboardMarkup()
markup.add(help2, help1)

@bot.message_handler(commands=['help'])
def start(message):
    set_commands()
    bot.send_chat_action(message.chat.id, action='typing')
    bot.send_message(message.chat.id, '☘سلام عزیزم به بخش راهنمای مخصوص سیلوی خوش اومدی🦦', reply_markup=markup,)

@bot.message_handler(func=lambda message: message.text ==  'راهنما')
def start(message):
    bot.send_chat_action(message.chat.id, action='typing')
    bot.send_message(message.chat.id, '☘سلام عزیزم به بخش راهنمای مخصوص سیلوی خوش اومدی🦦', reply_markup=markup,)


@bot.callback_query_handler(func=lambda call: call.data == 'button2')
def help(call):
    sa='''
    ❄️متن راهنمای سیلوی❄️
    
👾هوش مصنوعی👾

🔺اگه تو جملتون اسم سیلویو بیارین یا روش ریپلای کنین می‌ره رو راحت هوش مصنوعی و میتونید راحت سوالتونو بپرسین

📊آمار

🔺با گفتن `امار` میتونید به امار روزانه فعالیت و با گفتن `امار کل` به امار کلی گپ دسترسی داشته باشید

🪪ایدی 

🔺با گفتن `ایدی` میتونید به اطلاعات پروفایل خودتون دسترسی داشته باشین

📅تاریخ

🔺با گفتن کلمه `تاریخ` یا `امروز`  میتونین به تاریخ اون روز دسترسی داشته باشین

📜فال

🔺با گفتن `سیلوی فال میخوام` میتونید یه فال حافظ دریافت کنید

💰نرخ ارز،رمز ارز و طلا

🔺با گفتن `نرخ ارز `میتونید به نرخ ارز های معروف جهان به تومن،رمز ارز های معروف به دلار و قیمت طلا به تومن دسترسی داشته باشین

🌧هواشناسی 

🔺با گفتن هواشناسی+اسم شهرتون میتونید هواشناسی اون منطقه رو دریافت کنید  

🎮بازی

🔺با گفتن `سیلوی بازی میخوام` میتونید به بازی معروف دوز و سنگ کاغذ قیچی دسترسی داشته باشین و با دوستاتون بازی کنین

💭احوال پرسی

🔺میتونید با ریپلای زدن روی سیلوی و با گفتن کلمات سلام،چطوری،صبح بخیر و...یه گفت و گوی مختصر با سیلوی داشته باشین

📕دریافت مانهوا

🔺با گفتن `سیلوی برام مانهوا بفرست` میتونید یه مانهوا از سیلوی بگیرید و بخونید

📚معرفی مانهوای کم شناخته‌شده

🔺با گفتن `سیلوی بهم مانهوا معرفی کن`میتونید لیست چند تا مانهوای کمتر شناخته شده رو از ربات بگیرید و بخونید

🗯دریافت اسپویل

🔺با گفتن `سیلوی اسپویل خواننده` یا `سیلوی اسپویل تبت` میتونید اسپویل ناول این دوتا مانهوا رو دریافت کنید


📌راهنمای مربوط به بخش مانهوا

🔳درست کردن مشکل سیاه سفید شدن صفحات مانهوا

🔺با گفتن `سیلوی اموزش درست کردن نگاتیو`،میتونید این اموزشو دریافت کنید

🖥اپ باز کردن مانهوا

🔺با گفتن `سیلوی با چه اپی مانهوامو باز کنم`،اپ مناسب باز کردن مانهوا در اندروید،ios و ویندوز رو دریافت کنید

🔑رمز مانهوا های چنل

🔺با گفتن کلمه `رمز` به سیلوی،رمز تمام مانهوا های چنلو دریافت کنید

🛠خراب بودن فایل مانهوا

🔺اگه فایل مانهواتون مشکل داشت،به سیلوی بگید `فایل مانهوام مشکل داره` و راه حل برای حل مشکلو براتون شرح میده

❄️تم مانهوا

🔺با گفتن `سیلوی تم میخوام` میتونید تم مانهوای خودتونو دریافت کنید

🔆دریافت مشخصات مانهوا های چنل

🔺دریافت مشخصات کار های چنل شامل خلاصه مانهوا،ادیت و ارت از مانهوا و...

🍃فق با گفتن اسم انگلیسی یا مخفف اونا که لیستشو میتونید با `سیلوی اسم کار های چنلو بگو` داشته باشید

📓استیکر

🔺با گفتن `استیکرش کن` و `عکسش کن` میتونید عملیات عکس به استیکر و برعکسشو انجام بدید و با استیکر کردن یه عکس، یک پک مخصوص خودتون بسازید

🔻با فرستادن لینک یه استیکر پک میتونید اونو برای خودتون کنید و با ریپلای زدن روی یه استیکر و گفتن `سیلوی به پکم ادش کن` میتونید اونو به پک خودتون اضافه کنید

♦️ همچنین با گفتن `سیلوی لیست پکامو نمایش بده` میتونید به لیست پکای خودتون نگاهی بندازید
    '''
    bot.edit_message_text(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        text=sa,
        parse_mode='Markdown',
        reply_markup=types.InlineKeyboardMarkup().add(
            types.InlineKeyboardButton("✖️ بستن", callback_data='close_msg'))
        )




@bot.callback_query_handler(func=lambda call: call.data == 'button1')
def handle_popup(call):
    user_id=call.from_user.id
    chat_id = call.message.chat.id
    if not is_user_admin(chat_id, user_id):
        pas='''
        💭شرمنده شما دسترسی نداری عزیز 
این بخش فقط مخصوص ادمینای گپه🦦
        '''
        bot.answer_callback_query(
        callback_query_id=call.id,
        text=pas,
        show_alert=True,
    )
    else:   
        ra='''
    ❄️متن راهنمای ادمینای گپ❄️

📜پین کردن پیام ها

🔺`سیلوی پینش کن`
🔻`سیلوی از پین درش بیار`

📜پاک کردن پیام ها

🔺`سیلوی پاکش کن`
🔺🔺حذف 1-500 حذف
💭حذف 1 تا 500 پیام اخیر به دلخواه

📜ادمین کردن سایر کاربران

🔺`سیلوی ادمینش کن`
🔻`سیلوی برکنارش کن`
♦️`سیلوی لقبشو عوض کن 💭`تغییر تایتل ادمین

📜احترام

🔺احترام 1-10
🔸`سیلوی چقدر محترمه؟`
💭+50 سکوت نمیشه--100 بن--300 خاک
💭+500 ادمین بدون دسترسی
💭+1000فول دسترسی
💭+2000 گاد لول

📜بن کردن کاربران

🔺`سیلوی بکشش`
🔻`سیلوی زندش کن`
🔺🔺بن + عدد     💭بن زمان دار 
♦️`سیلوی خاکش کن 💭`بن دائمی
♦️♦️`سیلوی بکنش   💭`بن ادمینا 
🔸 با کامند /ban و /unban میتونید با یوزرنیم کاربر بن و انبن کنید

📜سکوت کردن کاربران 

🔺`سیلوی خفش کن`
🔻`سیلوی به حرف بیارش`
🔺🔺سکوت + عدد     💭سکوت زمان دار

📜قابلیت هشدار

💭هربار هشدار های کاربر ثبت میشه و با رسیدن به 3 هشدار کاربر از گروه بن میشه

🔺`سیلوی بهش هشدار بده` +1
🔻`سیلوی هشدارشو پاک کن` -1
🔸`سیلوی چند تا هشدار داره؟`
🔻🔻`سیلوی هشدار هاشو پاک کن` =

📜قفل گروه

💭قابلیت ارسال پیام برای تمام کاربران گپ بسته میشه بجز ادمینا

🔺`سیلوی گروهو قفل کن`
🔻`سیلوی قفل گروهو باز کن`

📜تگ کردن ادمینای گپ

🔸`سیلوی ادمینارو احضار کن`

📜تگ کردن کل اعضای گپ

🔸`سیلوی همرو احضار کن`
    '''
    
        bot.edit_message_text(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        text=ra,
        parse_mode='Markdown',
        reply_markup=types.InlineKeyboardMarkup().add(
            types.InlineKeyboardButton("✖️ بستن", callback_data='close_msg'))
        )


@bot.callback_query_handler(func=lambda call: call.data == 'close_msg')
def close_message(call):
    bot.edit_message_text(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        text='☘سلام عزیزم به بخش راهنمای مخصوص سیلوی خوش اومدی🦦',
        reply_markup=markup,)

#**********************************************************************************************************************
#**********************************************************************************************************************
choices = ["سنگ 🪨", "کاغذ 📜", "قیچی ✂️"]

# دیکشنری برای ذخیره حالت بازی دو نفره
game_data = {}

# هندلر شروع ربات


# هندلر پیام "بازی می‌خوام"
@bot.message_handler(func=lambda message: message.text == "بازی میخوام")
def game_menu(message):
    markup = types.InlineKeyboardMarkup()
    btn1 = types.InlineKeyboardButton("بازی با ربات 🤖", callback_data="single")
    btn2 = types.InlineKeyboardButton("بازی دو نفره 👥", callback_data="multi")
    markup.add(btn1, btn2)
    bot.reply_to(message, "چه نوع بازی می‌خوای؟ 🎲", reply_markup=markup)

# هندلر برای انتخاب "بازی با ربات"
@bot.callback_query_handler(func=lambda call: call.data == "single")
def handle_single(call):
    single_player_game(call.message)

# هندلر برای انتخاب "بازی دو نفره"
@bot.callback_query_handler(func=lambda call: call.data == "multi")
def handle_multi(call):
    chat_id = call.message.chat.id
    user_id = call.from_user.id
    username = call.from_user.username or call.from_user.first_name
    start_multiplayer_game(call.message, user_id, username)

# هندلر برای "جوین به بازی"
@bot.callback_query_handler(func=lambda call: call.data == "join")
def handle_join(call):
    chat_id = call.message.chat.id
    user_id = call.from_user.id
    username = call.from_user.username or call.from_user.first_name
    join_multiplayer_game(call.message, user_id, username)

# هندلر برای انتخاب "سنگ 🪨"
@bot.callback_query_handler(func=lambda call: call.data == "سنگ 🪨")
def handle_rock(call):
    chat_id = call.message.chat.id
    user_id = call.from_user.id
    username = call.from_user.username or call.from_user.first_name
    handle_game_choice(call, username)

# هندلر برای انتخاب "کاغذ 📜"
@bot.callback_query_handler(func=lambda call: call.data == "کاغذ 📜")
def handle_paper(call):
    chat_id = call.message.chat.id
    user_id = call.from_user.id
    username = call.from_user.username or call.from_user.first_name
    handle_game_choice(call, username)

# هندلر برای انتخاب "قیچی ✂️"
@bot.callback_query_handler(func=lambda call: call.data == "قیچی ✂️")
def handle_scissors(call):
    chat_id = call.message.chat.id
    user_id = call.from_user.id
    username = call.from_user.username or call.from_user.first_name
    handle_game_choice(call, username)

# بازی تک‌نفره
def single_player_game(message):
    markup = types.InlineKeyboardMarkup()
    for choice in choices:
        markup.add(types.InlineKeyboardButton(choice, callback_data=choice))
    bot.edit_message_text("انتخاب کن! ⬇️", message.chat.id, message.message_id, reply_markup=markup)

# شروع بازی دو نفره
def start_multiplayer_game(message, user_id, username):
    chat_id = message.chat.id
    if chat_id not in game_data:
        game_data[chat_id] = {
            "players": {user_id: {"choice": None, "username": username}},
            "count": 1,
            "message_id": message.message_id
        }
        markup = types.InlineKeyboardMarkup()
        btn = types.InlineKeyboardButton("جوین به بازی 🎮", callback_data="join")
        markup.add(btn)
        bot.edit_message_text(f"@{username} آماده‌ست! ✅ منتظر بازیکن دوم هستیم... ⏳", chat_id, message.message_id, reply_markup=markup)
    else:
        bot.send_message(chat_id, "یه بازی دیگه در حال اجراست! ⛔")

# جوین بازیکن دوم
def join_multiplayer_game(message, user_id, username):
    chat_id = message.chat.id
    if chat_id in game_data and game_data[chat_id]["count"] == 1:
        if user_id not in game_data[chat_id]["players"]:
            game_data[chat_id]["players"][user_id] = {"choice": None, "username": username}
            game_data[chat_id]["count"] = 2
            markup = types.InlineKeyboardMarkup()
            for choice in choices:
                markup.add(types.InlineKeyboardButton(choice, callback_data=choice))
            bot.edit_message_text(
                f"@{game_data[chat_id]['players'][list(game_data[chat_id]['players'].keys())[0]]['username']}: هنوز انتخاب نکرده ⏳\n"
                f"@{username}: هنوز انتخاب نکرده ⏳\nانتخاب کنید! 🎲",
                chat_id, game_data[chat_id]["message_id"], reply_markup=markup
            )
        else:
            bot.answer_callback_query(call.id, "شما قبلاً توی بازی هستی! 🙅‍♂️")
    else:
        bot.answer_callback_query(call.id, "هیچ بازی فعالی وجود نداره! 🚫")

# مدیریت انتخاب‌ها
def handle_game_choice(call, username):
    chat_id = call.message.chat.id
    user_id = call.from_user.id

    if chat_id in game_data and user_id in game_data[chat_id]["players"]:
        if game_data[chat_id]["players"][user_id]["choice"] is None:
            game_data[chat_id]["players"][user_id]["choice"] = call.data
            bot.answer_callback_query(call.id, f"@{username} انتخاب کرد ✅")

            # به‌روزرسانی پیام بدون نمایش انتخاب‌ها
            player1_id, player2_id = game_data[chat_id]["players"].keys()
            player1 = game_data[chat_id]["players"][player1_id]
            player2 = game_data[chat_id]["players"][player2_id]
            markup = types.InlineKeyboardMarkup()
            for choice in choices:
                markup.add(types.InlineKeyboardButton(choice, callback_data=choice))
            bot.edit_message_text(
                f"@{player1['username']}: {'انتخاب کرد ✅' if player1['choice'] else 'هنوز انتخاب نکرده ⏳'}\n"
                f"@{player2['username']}: {'انتخاب کرد ✅' if player2['choice'] else 'هنوز انتخاب نکرده ⏳'}",
                chat_id, game_data[chat_id]["message_id"], reply_markup=markup
            )

            if all(player["choice"] is not None for player in game_data[chat_id]["players"].values()):
                threading.Timer(2.0, announce_winner, args=(chat_id,)).start()
    else:
        user_choice = call.data
        bot_choice = random.choice(choices)
        result = get_winner(user_choice, bot_choice, username)
        bot.edit_message_text(f"@{username}: {user_choice} 🤜\nربات: {bot_choice} 🤖\nنتیجه: {result} 🏆", chat_id, call.message.message_id)

# تابع اعلام برنده
def announce_winner(chat_id):
    player1_id, player2_id = game_data[chat_id]["players"].keys()
    player1 = game_data[chat_id]["players"][player1_id]
    player2 = game_data[chat_id]["players"][player2_id]
    player1_choice = player1["choice"]
    player2_choice = player2["choice"]
    result = get_winner(player1_choice, player2_choice, player1["username"], player2["username"])
    bot.edit_message_text(f"@{player1['username']}: {player1_choice} 🤜\n@{player2['username']}: {player2_choice} 🤛\nنتیجه: {result} 🎉", chat_id, game_data[chat_id]["message_id"])
    del game_data[chat_id]

# تابع تعیین برنده
def get_winner(choice1, choice2, username1=None, username2=None):
    choice1_text = choice1.split()[0]
    choice2_text = choice2.split()[0]
    if choice1_text == choice2_text:
        return "مساوی شد! 🤝"
    elif (choice1_text == "سنگ" and choice2_text == "قیچی") or \
         (choice1_text == "کاغذ" and choice2_text == "سنگ") or \
         (choice1_text == "قیچی" and choice2_text == "کاغذ"):
        return f"@{username1} برد! 🏅" if username1 else "تو بردی! 🏅"
    else:
        return f"@{username2} برد! 🏅" if username2 else "ربات برد! 🏅"

#**********************************************************************************************************************
#**********************************************************************************************************************
active_games = {}

def create_board(size):
    return [[" " for _ in range(size)] for _ in range(size)]

def create_keyboard(game_id):
    game = active_games[game_id]
    board = game['board']
    size = len(board)
    keyboard = types.InlineKeyboardMarkup(row_width=size)
    
    for i in range(size):
        row = []
        for j in range(size):
            cell = board[i][j] if board[i][j] != " " else "·"
            row.append(types.InlineKeyboardButton(cell, callback_data=f"xo_move_{game_id}_{i}_{j}"))
        keyboard.row(*row)
    
    restart_btn = types.InlineKeyboardButton("🔄 شروع مجدد", callback_data=f"xo_restart_{game_id}")
    close_btn = types.InlineKeyboardButton("❌ بستن بازی", callback_data=f"xo_close_{game_id}")
    keyboard.row(restart_btn,close_btn)
    
    return keyboard

def check_winner(board):
    size = len(board)
    for row in board:
        if all(cell == row[0] and cell != " " for cell in row):
            return row[0]
    
    for col in range(size):
        if all(board[row][col] == board[0][col] and board[row][col] != " " for row in range(size)):
            return board[0][col]
    
    if all(board[i][i] == board[0][0] and board[i][i] != " " for i in range(size)):
        return board[0][0]
    if all(board[i][size-1-i] == board[0][size-1] and board[i][size-1-i] != " " for i in range(size)):
        return board[0][size-1]
    
    if all(cell != " " for row in board for cell in row):
        return "draw"
    
    return None

def get_size_keyboard():
    markup = types.InlineKeyboardMarkup(row_width=3)
    size3_btn = types.InlineKeyboardButton("3x3", callback_data="xo_size_3")
    size4_btn = types.InlineKeyboardButton("4x4", callback_data="xo_size_4")
    size5_btn = types.InlineKeyboardButton("5x5", callback_data="xo_size_5")
    markup.add(size3_btn, size4_btn, size5_btn)
    return markup

def start_game(bot, message):
    bot.send_message(
        message.chat.id,
        "لطفا سایز بازی را انتخاب کنید:",
        reply_markup=get_size_keyboard()
    )
    
def handle_callback(bot, call):
    if call.data.startswith('xo_size_'):
        size = int(call.data.split('_')[2])
        game_id = uuid.uuid4().hex 
        active_games[game_id] = {
            'board': create_board(size),
            'current_player': "X",
            'players': {"X": call.from_user.id, "O": None},
            'size': size,
            'waiting_for_player': True
        }
        
        markup = types.InlineKeyboardMarkup()
        join_btn = types.InlineKeyboardButton("🎮 پیوستن به بازی", callback_data=f"xo_join_{game_id}")
        markup.add(join_btn)
        
        bot.edit_message_text(
            f"بازی {size}x{size} ایجاد شد! منتظر بازیکن دوم...",
            call.message.chat.id,
            call.message.message_id,
            reply_markup=markup
        )
        return True
    
    elif call.data.startswith('xo_join_'):
        game_id = call.data.split('_')[2]
        game = active_games.get(game_id)
        
        if not game:
            bot.answer_callback_query(call.id, "بازی پیدا نشد!")
            return True
        
        if game['players']["O"] is not None:
            bot.answer_callback_query(call.id, "بازی پر است!")
            return True
        
        if call.from_user.id == game['players']["X"]:
            bot.answer_callback_query(call.id, "شما نمی‌توانید به بازی خود بپیوندید!")
            return True
        
        game['players']["O"] = call.from_user.id
        game['waiting_for_player'] = False
        
        user_x = bot.get_chat(game['players']['X'])
        bot.edit_message_text(
            f"بازی شروع شد!\nX: {user_x.first_name}\nO: {call.from_user.first_name}\n\nنوبت: X",
            call.message.chat.id,
            call.message.message_id,
            reply_markup=create_keyboard(game_id)
        )
        return True
    
    elif call.data.startswith('xo_move_'):
        _, _, game_id, row, col = call.data.split('_')
        row, col = int(row), int(col)
        game = active_games.get(game_id)
        
        if not game:
            bot.answer_callback_query(call.id, "بازی پیدا نشد!")
            return True
        
        if game['waiting_for_player']:
            bot.answer_callback_query(call.id, "منتظر بازیکن دوم...")
            return True
        
        if call.from_user.id != game['players'][game['current_player']]:
            bot.answer_callback_query(call.id, "نوبت شما نیست!")
            return True
        
        if game['board'][row][col] != " ":
            bot.answer_callback_query(call.id, "این خانه قبلا انتخاب شده!")
            return True
        
        game['board'][row][col] = game['current_player']
        winner = check_winner(game['board'])
        
        if winner:
            if winner == "draw":
                bot.edit_message_text(
                    "بازی مساوی شد!",
                    call.message.chat.id,
                    call.message.message_id,
                    reply_markup=create_keyboard(game_id)
                )
            else:
                bot.edit_message_text(
                    f"بازیکن {winner} برنده شد!",
                    call.message.chat.id,
                    call.message.message_id,
                    reply_markup=create_keyboard(game_id)
                )
            del active_games[game_id]
        else:
            game['current_player'] = "O" if game['current_player'] == "X" else "X"
            bot.edit_message_text(
                f"نوبت: {game['current_player']}",
                call.message.chat.id,
                call.message.message_id,
                reply_markup=create_keyboard(game_id)
            )
        return True
    
    elif call.data.startswith('xo_restart_'):
        game_id = call.data.split('_')[2]
    
    
        if game_id in active_games:
            del active_games[game_id]
    
    
        try:
            bot.edit_message_text(
            "لطفا سایز بازی را انتخاب کنید:",
            call.message.chat.id,
            call.message.message_id,
            reply_markup=get_size_keyboard()
        )
        except Exception as e:
            print("Error editing message:", e)
    
        return True
        
        game['board'] = create_board(game['size'])
        game['current_player'] = "X"
        bot.edit_message_text(
            "بازی مجدد شروع شد! نوبت: X",
            call.message.chat.id,
            call.message.message_id,
            reply_markup=create_keyboard(game_id)
        )
        return True
    
    elif call.data.startswith('xo_close_'):
        game_id = call.data.split('_')[2]
    
    
        game = active_games.get(game_id)
    
    
        if not game:
            try:
           
                bot.edit_message_text(
                "✅بازی با موفقیت بسته شد",
                call.message.chat.id,
                call.message.message_id,
                reply_markup=None 
                )
            except Exception as e:
                print("خطا در ادیت پیام:", e)
            return True
    
    
        if call.from_user.id != game['players']['X']:
            bot.answer_callback_query(call.id, "فقط سازنده بازی می‌تواند آن را ببندد!")
            return True
    
    
        del active_games[game_id]
    
    
        try:
            bot.edit_message_text(
            "✅بازی با موفقیت بسته شد",
            call.message.chat.id,
            call.message.message_id,
            reply_markup=None 
            )
        except Exception as e:
            print("خطا در ادیت پیام:", e)
    
        return True
    return False

#**********************************************************************************************************************
#**********************************************************************************************************************    
#**********************************************************************************************************************

@bot.message_handler(regexp='سیلوی بازی میخوام')
def handle_start(message):
    # ایجاد کیبورد اینلاین با دو گزینه
    markup = types.InlineKeyboardMarkup(row_width=2)
    btn_xo = types.InlineKeyboardButton("X/O ❌⭕", callback_data="start_xo")
    btn_rps = types.InlineKeyboardButton("سنگ کاغذ قیچی ✊📄✂", callback_data="start_rps")
    markup.add(btn_xo, btn_rps)
    
    bot.send_message(message.chat.id, "لطفا نوع بازی مورد نظر خود را انتخاب کنید:", reply_markup=markup)


@bot.callback_query_handler(func=lambda call: call.data == "start_xo")
def start_xo_game(call):
    # کدهای شروع بازی X/O اینجا قرار میگیرد
    bot.answer_callback_query(call.id)
    start_game(bot, call.message )

@bot.callback_query_handler(func=lambda call: call.data == "start_rps")
def start_rps_game(call):
    # کدهای شروع بازی سنگ کاغذ قیچی اینجا قرار میگیرد
    bot.answer_callback_query(call.id)
    markup = types.InlineKeyboardMarkup()
    btn1 = types.InlineKeyboardButton("بازی با ربات 🤖", callback_data="single")
    btn2 = types.InlineKeyboardButton("بازی دو نفره 👥", callback_data="multi")
    markup.add(btn1, btn2)
    bot.send_message(call.message.chat.id,"چه نوع بازی می‌خوای؟ 🎲", reply_markup=markup)
@bot.callback_query_handler(func=lambda call: True)
def handle_all_callbacks(call):
    handle_callback(bot, call)


#**********************************************************************************************************************
#**********************************************************************************************************************

def is_user_admin(chat_id, user_id):
    admins = bot.get_chat_administrators(chat_id)

    for admin in admins:

        if admin.user.id == user_id:

            return True

    return False


#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************

RESPECT_FILE = 'respects.json'

# Load respects from file
def load_respects():
    if os.path.exists(RESPECT_FILE):
        with open(RESPECT_FILE, 'r') as f:
            return json.load(f)
    return {}

# Save respects to file
def save_respects(respects):
    with open(RESPECT_FILE, 'w') as f:
        json.dump(respects, f)

# Check if user is admin in the chat
def is_admin(bot, chat_id, user_id):
    try:
        member = bot.get_chat_member(chat_id, user_id)
        return member.status in ('administrator', 'creator')
    except:
        return False

#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************
@bot.message_handler(func=lambda message: message.text == "سیلوی چقدر محترمه؟")
def show_respect(message):
    if message.chat.type not in ('group', 'supergroup'):
        return

    if not message.reply_to_message:
        bot.reply_to(message, "این پیام باید در پاسخ به پیام کاربر مورد نظر باشد.")
        return

    target_user = message.reply_to_message.from_user
    target_id = str(target_user.id)

    respects = load_respects()
    current_respect = respects.get(target_id, 0)
    bot.reply_to(message, f"کاربر {target_user.full_name} دارای {current_respect} امتیاز احترام است.")

# Handler for /humiliation command (e.g., "ذلت 10") for owner only
#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************

# Handler for respect in text (e.g., "احترام 5")
@bot.message_handler(func=lambda message: message.text and message.text.strip().startswith("احترام ") and message.chat.type in ('group', 'supergroup'))
def handle_respect(message):
    if not is_admin(bot, message.chat.id, message.from_user.id):
        bot.reply_to(message, "فقط ادمین‌های گروه می‌توانند احترام بدهند.")
        return

    if not message.reply_to_message:
        bot.reply_to(message, "این پیام باید در پاسخ به پیام کاربر مورد نظر باشد.")
        return

    target_user = message.reply_to_message.from_user
    target_id = str(target_user.id)

    text = message.text.strip()
    try:
        amount = int(text.split("احترام ")[1])
        if amount < 1 or amount > 10:
            bot.reply_to(message, "عدد احترام باید بین 1 تا 10 باشد.")
            return
    except ValueError:
        bot.reply_to(message, "فرمت اشتباه: احترام N (N بین 1 تا 10)")
        return

    respects = load_respects()
    if target_id not in respects:
        respects[target_id] = 0

    respects[target_id] += amount
    save_respects(respects)

    current_respect = respects[target_id]
    bot.reply_to(message, f"احترام {amount} به {target_user.full_name} اضافه شد. مجموع: {current_respect}")

    # Apply privileges
    apply_privileges(bot, message.chat.id, target_id, current_respect)

# Apply privileges based on respect level
def apply_privileges(bot, chat_id, user_id, respect):
    # For levels, promote to admin with specific rights

    if respect >= 500:
        # Admin with no capabilities, title "ویژه چان"
        bot.promote_chat_member(
            chat_id,
            int(user_id),
            can_change_info=False,
            can_post_messages=False,
            can_edit_messages=False,
            can_delete_messages=False,
            can_invite_users=False,
            can_restrict_members=False,
            can_pin_messages=False,
            can_promote_members=False,
            can_manage_voice_chats=False,
            can_manage_chat=False,
            can_manage_video_chats=False,
            can_manage_topics=False,
            is_anonymous=False,
        )

    if respect >= 1000:
        # Admin with full access except adding admins
        bot.promote_chat_member(
            chat_id,
            int(user_id),
            can_change_info=True,
            can_post_messages=True,
            can_edit_messages=True,
            can_delete_messages=True,
            can_invite_users=True,
            can_restrict_members=True,
            can_pin_messages=True,
            can_promote_members=False,  # No adding admins
            can_manage_voice_chats=True,
            can_manage_chat=True,
            can_manage_video_chats=True,
            can_manage_topics=True,
            is_anonymous=False,
        )

#**********************************************************************************************************************
#**********************************************************************************************************************
@bot.message_handler(func=lambda message: message.text == 'سیلوی پاکش کن')
def del_message(message):
    chat_id = message.chat.id
    user_id = message.from_user.id
    if is_user_admin(chat_id, user_id):
        bot.delete_message(chat_id, message.reply_to_message.message_id)
        bot.delete_message(chat_id,message.message_id)
        print(chat_id)
    

#********************************************************************************************************************************************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************
@bot.message_handler(func=lambda message: message.text == 'سیلوی پینش کن')
def pin_message(message):
    chat_id = message.chat.id
    user_id = message.from_user.id
    if is_user_admin(chat_id, user_id):

        if message.reply_to_message:

            bot.pin_chat_message(chat_id, message.reply_to_message.message_id)
            bot.send_chat_action(message.chat.id, action='typing')
            bot.reply_to(message, 'پیامو برات پین کردم عزیز')

        else:
            bot.send_chat_action(message.chat.id, action='typing')
            bot.reply_to(message, 'رو یه پیام ریپلای کن تا برات پینش کنم عزیزم')

    else:
        bot.send_chat_action(message.chat.id, action='typing')
        bot.send_message(message.chat.id, 'برا پین کردن پیام باید ادمین باشی گلم')

#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************
@bot.message_handler(func=lambda message: message.text == 'سیلوی از پین درش بیار')
def pin_message(message):
    chat_id = message.chat.id
    user_id = message.from_user.id
    if is_user_admin(chat_id, user_id):

        if message.reply_to_message:

            bot.unpin_chat_message(chat_id, message.reply_to_message.message_id)
            bot.send_chat_action(message.chat.id, action='typing')
            bot.reply_to(message.reply_to_message, 'اوکی شد عزیزم')

        else:
            bot.send_chat_action(message.chat.id, action='typing')
            bot.reply_to(message, 'رو پیام پین شده ریپلای کن')

    else:
        bot.send_chat_action(message.chat.id, action='typing')
        bot.send_message(message.chat.id, 'باید ادمین باشی گلم')

#**********************************************************************************************************************
#**********************************************************************************************************************
@bot.message_handler(func=lambda message: message.text == 'سیلوی برکنارش کن')
def ban(message):
    chat_id = message.chat.id
    user_id = message.from_user.id
    
    if not message.reply_to_message:
        bot.send_chat_action(chat_id, action='typing')
        bot.reply_to(message, 'روش ریپ بزن تا برکنارش کنم عزیزم')
        return

    hm_id = message.reply_to_message.from_user.id

   
    if not is_user_admin(chat_id, user_id):
        bot.send_chat_action(chat_id, action='typing')
        bot.reply_to(message, 'ادمین نیستی عزیزم')
        return

    
    admins = bot.get_chat_administrators(chat_id)
    admin_ids = [admin.user.id for admin in admins]

    if hm_id not in admin_ids:
        bot.send_chat_action(chat_id, action='typing')
        bot.reply_to(message, 'ادمین نیست که برکنارش کنم')
        return
    target_user = message.reply_to_message.from_user
    target_id = str(target_user.id)

    respects = load_respects()
    current_respect = respects.get(target_id, 0)

    if current_respect > 2000:  # +2000 means over 2000, bot can't demote at all
        bot.reply_to(message, "خیلی قویه")
        return
    try:
        bot.promote_chat_member(
            chat_id,
            hm_id,
            can_change_info=False,
            can_delete_messages=False,
            can_delete_stories=False,
            can_edit_stories=False,
            can_edit_messages=False,
            can_invite_users=False,
            can_manage_chat=False,
            can_manage_topics=False,
            can_manage_video_chats=False,
            can_manage_voice_chats=False,
            can_pin_messages=False,
            can_post_messages=False,
            can_post_stories=False,
            can_promote_members=False,
            can_restrict_members=False
        )
        bot.send_chat_action(chat_id, action='typing')
        bot.reply_to(message, 'با موفقیت برکنار شد عزیزم')
    except Exception as e:
        print(f"Error banning user: {e}")
        bot.reply_to(message, 'توانایی اینکارو ندارم خوشگله')

#**********************************************************************************************************************
#**********************************************************************************************************************
@bot.message_handler(func=lambda message: message.text == 'سیلوی بکشش')
def ban(message):
    chat_id = message.chat.id
    user_id = message.from_user.id
    if not message.reply_to_message:
        bot.send_chat_action(chat_id, action='typing')
        bot.reply_to(message, 'روش ریپ بزن تا بکشمش عزیزم')
        return

    hm_id = message.reply_to_message.from_user.id

    if not is_user_admin(chat_id, user_id):
        bot.send_chat_action(chat_id, action='typing')
        bot.reply_to(message, 'ادمین نیستی عزیزم')
        return

    if is_user_admin(chat_id, hm_id):
        bot.send_chat_action(chat_id, action='typing')
        bot.reply_to(message, 'نمیتونی ادمینا رو بکشی عزیزم')
        return
    target_user = message.reply_to_message.from_user
    target_id = str(target_user.id)

    respects = load_respects()
    current_respect = respects.get(target_id, 0)

    if current_respect > 100:  # +2000 means over 2000, bot can't demote at all
        bot.reply_to(message, "خیلی قویه")
        return
    try:
        bot.ban_chat_member(chat_id, hm_id)
        bot.send_chat_action(chat_id, action='typing')
        bot.reply_to(message, 'کشتمش')
    except Exception as e:
        print(f"Error banning user: {e}")

#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************
@bot.message_handler(func=lambda message: message.text == 'سیلوی زندش کن')
def ban(message):
    chat_id = message.chat.id
    user_id = message.from_user.id
    if not message.reply_to_message:
        bot.send_chat_action(chat_id, action='typing')
        bot.reply_to(message, 'روش ریپ بزن تا زندش کنم عزیزم')
        return

    hm_id = message.reply_to_message.from_user.id

    if not is_user_admin(chat_id, user_id):
        bot.send_chat_action(chat_id, action='typing')
        bot.reply_to(message, 'ادمین نیستی عزیزم')
        return

    if is_user_admin(chat_id, hm_id):
        bot.send_chat_action(chat_id, action='typing')
        bot.reply_to(message, 'نمیتونی ادمینا رو زنده کنی عزیزم')
        return
    try:
        bot.unban_chat_member(message.chat.id,message.reply_to_message.json['from']['id'])
        bot.send_chat_action(chat_id, action='typing')
        bot.reply_to(message,  'زندش کردم')
    except Exception as e:
        print(f"Error banning user: {e}")


#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************

PERMA_BAN_FILE = "perma_banned_users.json"

# تابع برای بارگذاری لیست کاربران بن دائم از فایل JSON
def load_perma_banned_users():
    if os.path.exists(PERMA_BAN_FILE):
        with open(PERMA_BAN_FILE, 'r') as f:
            return json.load(f)
    return {}

# تابع برای ذخیره کاربر در لیست بن دائم
def save_perma_banned_user(chat_id, user_id):
    perma_banned_users = load_perma_banned_users()
    chat_id_str = str(chat_id)
    if chat_id_str not in perma_banned_users:
        perma_banned_users[chat_id_str] = []
    if user_id not in perma_banned_users[chat_id_str]:
        perma_banned_users[chat_id_str].append(user_id)
    with open(PERMA_BAN_FILE, 'w') as f:
        json.dump(perma_banned_users, f)

# تابع برای حذف کاربر از لیست بن دائم (اختیاری)
def remove_perma_banned_user(chat_id, user_id):
    perma_banned_users = load_perma_banned_users()
    chat_id_str = str(chat_id)
    if chat_id_str in perma_banned_users and user_id in perma_banned_users[chat_id_str]:
        perma_banned_users[chat_id_str].remove(user_id)
        with open(PERMA_BAN_FILE, 'w') as f:
            json.dump(perma_banned_users, f)

# دستور بن دائم
@bot.message_handler(func=lambda message: message.text == 'سیلوی خاکش کن')
def perma_ban(message):
    chat_id = message.chat.id
    user_id = message.from_user.id

    if not message.reply_to_message:
        bot.send_chat_action(chat_id, action='typing')
        bot.reply_to(message, 'روش ریپ بزن تا خاکش کنم عزیزم')
        return

    hm_id = message.reply_to_message.from_user.id

    if not is_user_admin(chat_id, user_id):
        bot.send_chat_action(chat_id, action='typing')
        bot.reply_to(message, 'ادمین نیستی عزیزم')
        return

    if is_user_admin(chat_id, hm_id):
        bot.send_chat_action(chat_id, action='typing')
        bot.reply_to(message, 'نمیتونی ادمینا رو خاک کنی عزیزم')
        return
    target_user = message.reply_to_message.from_user
    target_id = str(target_user.id)

    respects = load_respects()
    current_respect = respects.get(target_id, 0)

    if current_respect > 300:  # +2000 means over 2000, bot can't demote at all
        bot.reply_to(message, "خیلی قویه")
        return
    try:
        bot.ban_chat_member(chat_id, hm_id)
        save_perma_banned_user(chat_id, hm_id)  # ذخیره در لیست بن دائم
        bot.send_chat_action(chat_id, action='typing')
        bot.reply_to(message, 'خاکش کردم')
    except Exception as e:
        print(f"Error perma-banning user: {e}")

# تابع برای چک کردن مداوم وضعیت کاربران بن دائم
def check_perma_banned_users():
    while True:
        perma_banned_users = load_perma_banned_users()
        for chat_id_str, user_ids in perma_banned_users.items():
            chat_id = int(chat_id_str)
            for user_id in user_ids:
                try:
                    # بررسی وضعیت کاربر در چت
                    member = bot.get_chat_member(chat_id, user_id)
                    # اگر کاربر بن نیست (وضعیتش "kicked" نیست)
                    if member.status != 'kicked':
                        bot.ban_chat_member(chat_id, user_id)
                        bot.send_message(chat_id, f"کاربر {user_id} دوباره بن شد چون در لیست بن دائم است!")
                except Exception as e:
                    # اگر خطایی رخ دهد (مثلاً کاربر در گروه نباشد)، او را بن می‌کنیم
                    try:
                        bot.ban_chat_member(chat_id, user_id)
                        bot.send_message(chat_id, f"کاربر {user_id} دوباره بن شد چون در لیست بن دائم است!")
                    except Exception as inner_e:
                        print(f"Error re-banning user {user_id} in chat {chat_id}: {inner_e}")
        time.sleep(1)  # هر 1 ثانیه چک می‌کند



def start_checking_thread():
    check_thread = threading.Thread(target=check_perma_banned_users)
    check_thread.daemon = True  # نخ با پایان برنامه بسته می‌شود
    check_thread.start()
#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************
@bot.message_handler(func=lambda message: message.text == 'سیلوی بکنش')
def ban(message):
    chat_id = message.chat.id
    user_id = message.from_user.id
    
    if not message.reply_to_message:
        bot.send_chat_action(chat_id, action='typing')
        bot.reply_to(message, 'روش ریپ بزن تا بکشمش عزیزم')
        return

    hm_id = message.reply_to_message.from_user.id

   
    if not is_user_admin(chat_id, user_id):
        bot.send_chat_action(chat_id, action='typing')
        bot.reply_to(message, 'ادمین نیستی عزیزم')
        return

    
    admins = bot.get_chat_administrators(chat_id)
    admin_ids = [admin.user.id for admin in admins]

    if hm_id not in admin_ids:
        bot.send_chat_action(chat_id, action='typing')
        bot.reply_to(message, 'ادمین نیست که بکشمش')
        return
    target_user = message.reply_to_message.from_user
    target_id = str(target_user.id)

    respects = load_respects()
    current_respect = respects.get(target_id, 0)

    if current_respect > 2000:  # +2000 means over 2000, bot can't demote at all
        bot.reply_to(message, "خیلی قویه")
        return
    try:
        bot.promote_chat_member(
            chat_id,
            hm_id,
            can_change_info=False,
            can_delete_messages=False,
            can_delete_stories=False,
            can_edit_stories=False,
            can_edit_messages=False,
            can_invite_users=False,
            can_manage_chat=False,
            can_manage_topics=False,
            can_manage_video_chats=False,
            can_manage_voice_chats=False,
            can_pin_messages=False,
            can_post_messages=False,
            can_post_stories=False,
            can_promote_members=False,
            can_restrict_members=False
        )
        bot.send_chat_action(chat_id, action='typing')
        bot.ban_chat_member(chat_id, hm_id)
        bot.reply_to(message, 'با موفقیت بن شد عزیزم')
    except Exception as e:
        print(f"Error banning user: {e}")
        bot.reply_to(message, 'توانایی اینکارو ندارم خوشگله')
#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************
@bot.message_handler(func=lambda message: message.text == 'سیلوی خفش کن')
def ban(message):
    chat_id = message.chat.id
    user_id = message.from_user.id
    if not message.reply_to_message:
        bot.send_chat_action(chat_id, action='typing')
        bot.reply_to(message, 'روش ریپ بزن تا خفش کنم عزیزم')
        return

    hm_id = message.reply_to_message.from_user.id

    if not is_user_admin(chat_id, user_id):
        bot.send_chat_action(chat_id, action='typing')
        bot.reply_to(message, 'ادمین نیستی عزیزم')
        return

    if is_user_admin(chat_id, hm_id):
        bot.send_chat_action(chat_id, action='typing')
        bot.reply_to(message, 'نمیتونی ادمینا رو خفه کنی عزیزم')
        return
    target_user = message.reply_to_message.from_user
    target_id = str(target_user.id)

    respects = load_respects()
    current_respect = respects.get(target_id, 0)

    if current_respect > 50:  # +2000 means over 2000, bot can't demote at all
        bot.reply_to(message, "خیلی قویه")
        return
    try:
        bot.restrict_chat_member(message.chat.id,message.reply_to_message.from_user.id,
            can_add_web_page_previews=False,
            can_change_info=False,
            can_invite_users=False,
            can_pin_messages=False,
            can_send_media_messages=False,
            can_send_messages=False,
            can_send_other_messages=False,
            can_send_polls=False
            )
        bot.send_chat_action(chat_id, action='typing')
        bot.reply_to(message, 'خفه شد قشنگم')
    except Exception as e:
        print(f"Error banning user: {e}")
#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************

@bot.message_handler(func=lambda message: message.text.startswith('سکوت'))
def ss(message):
    chat_id = message.chat.id
    user_id = message.from_user.id
    if message.text =="سکوت":
        return
    if not message.reply_to_message:
        bot.send_chat_action(chat_id, action='typing')
        bot.reply_to(message, 'روش ریپ بزن تا ساکتش کنم عزیزم')
        return

    hm_id = message.reply_to_message.from_user.id

    if not is_user_admin(chat_id, user_id):
        bot.send_chat_action(chat_id, action='typing')
        bot.reply_to(message, 'ادمین نیستی عزیزم')
        return

    if is_user_admin(chat_id, hm_id):
        bot.send_chat_action(chat_id, action='typing')
        bot.reply_to(message, 'نمیتونی ادمینا رو ساکت کنی عزیزم')
        return
    try:
        duration = int(message.text.split()[-1])
        date = datetime.now() + timedelta(minutes=duration)
        until_date = int(date.timestamp())
        bot.restrict_chat_member(message.chat.id,message.reply_to_message.from_user.id,
            until_date=until_date,
            can_add_web_page_previews=False,
            can_change_info=False,
            can_invite_users=False,
            can_pin_messages=False,
            can_send_media_messages=False,
            can_send_messages=False,
            can_send_other_messages=False,
            can_send_polls=False
            )
        bot.send_chat_action(chat_id, action='typing')
        bot.reply_to(message, f'ایشون تا {duration} دقیقه اینده سکوته')
    except Exception as e:
        print(f"Error banning user: {e}")

#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************
@bot.message_handler(func=lambda message: message.text.startswith('بن'))
def ban(message):
    chat_id = message.chat.id
    user_id = message.from_user.id
    if message.text =="بن":
        return
    if not message.reply_to_message:
        return

    hm_id = message.reply_to_message.from_user.id

    if not is_user_admin(chat_id, user_id):
        return

    if is_user_admin(chat_id, hm_id):
        return
    try:
        duration = int(message.text.split()[-1])
        date = datetime.now() + timedelta(minutes=duration)
        until_date = int(date.timestamp())
        bot.ban_chat_member(chat_id, hm_id,until_date=until_date)
        bot.send_chat_action(chat_id, action='typing')
        bot.reply_to(message, f'ایشون تا {duration} دقیقه اینده مرده')
    except Exception as e:
        print(f"Error banning user: {e}")

#**********************************************************************************************************************
#**********************************************************************************************************************
@bot.message_handler(func=lambda message: message.text ==  'سیلوی به حرف بیارش')
def ban(message):
    chat_id = message.chat.id
    user_id = message.from_user.id
    if not message.reply_to_message:
        bot.send_chat_action(chat_id, action='typing')
        bot.reply_to(message,  'روش ریپ بزن تا به حرف بیارمش قشنگم')
        return

    hm_id = message.reply_to_message.from_user.id

    if not is_user_admin(chat_id, user_id):
        bot.send_chat_action(chat_id, action='typing')
        bot.reply_to(message, 'ادمین نیستی عزیزم')
        return

    if is_user_admin(chat_id, hm_id):
        bot.send_chat_action(chat_id, action='typing')
        bot.reply_to(message, 'نمیتونی ادمینا رو به حرف بیاری عزیزم')
        return
    try:
        bot.restrict_chat_member(message.chat.id,message.reply_to_message.from_user.id,
            can_add_web_page_previews=True,
            can_change_info=True,
            can_invite_users=True,
            can_pin_messages=True,
            can_send_media_messages=True,
            can_send_messages=True,
            can_send_other_messages=True,
            can_send_polls=True
            )
        bot.send_chat_action(chat_id, action='typing')
        bot.reply_to(message,  'به حرف اومد قشنگم')
    except Exception as e:
        print(f"Error banning user: {e}")
#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************         

warnings = {}

@bot.message_handler(func=lambda message: message.text ==  'سیلوی بهش هشدار بده')
def warn_user(message):
    chat_id = message.chat.id
    user_id = message.reply_to_message.from_user.id if message.reply_to_message else None
    uher_id = message.from_user.id
    if user_id is None:
        bot.reply_to(message, 'برا هشدار دادن بهش روش ریپ بزن عزیزم')
        return

    if not is_user_admin(chat_id, uher_id):
        bot.send_chat_action(chat_id, action='typing')
        bot.reply_to(message, 'ادمین نیستی عزیزم')
        return

   
    admins = bot.get_chat_administrators(chat_id)
    admin_ids = [admin.user.id for admin in admins]

    if user_id in admin_ids:
        bot.reply_to(message, 'ادمینا یکم قدرتشون زیاده')
        return

    
    if user_id in warnings:
        warnings[user_id] += 1
    else:
        warnings[user_id] = 1

    
    bot.send_message(chat_id, f'کاربر {user_id} هشدار شماره {warnings[user_id]} را دریافت کرد.')

    
    if warnings[user_id] >= 3:
       
        try:
            bot.ban_chat_member(chat_id, user_id)
            bot.send_message(chat_id, f'کاربر {user_id} به دلیل دریافت 3 هشدار کشته شد.')
            
            del warnings[user_id]
        except Exception as e:
            bot.send_message(chat_id, f'خطا در کشتن کاربر: {e}')
#**********************************************************************************************************************
@bot.message_handler(func=lambda message: message.text ==  'سیلوی هشدارشو پاک کن')
def warn_user(message):
    chat_id = message.chat.id
    user_id = message.reply_to_message.from_user.id if message.reply_to_message else None
    uher_id = message.from_user.id
    if user_id is None:
        bot.reply_to(message, 'برای پاک کردن هشدارش روش ریپ بزن عزیزم')
        return

    if not is_user_admin(chat_id, uher_id):
        bot.send_chat_action(chat_id, action='typing')
        bot.reply_to(message, 'ادمین نیستی عزیزم')
        return


    admins = bot.get_chat_administrators(chat_id)
    admin_ids = [admin.user.id for admin in admins]

    if user_id in admin_ids:
        bot.reply_to(message, 'ادمینا یکم قدرتشون زیاده')
        return

   
    if user_id in warnings:
        warnings[user_id] -= 1
        bot.send_chat_action(chat_id, action='typing')
        bot.send_message(message.chat.id, f'یک هشدار کاربر {user_id} پاک شد.')
    else:
        bot.send_chat_action(chat_id, action='typing')
        bot.send_message(message.chat.id, f'کاربر {user_id} هیچ هشداری ندارد.')
        warnings[user_id] = 0

    
#**********************************************************************************************************************
@bot.message_handler(func=lambda message: message.text ==  'سیلوی چند تا هشدار داره؟')
def show_warnings(message):
    user_id = message.reply_to_message.from_user.id if message.reply_to_message else None
    chat_id = message.chat.id
    uher_id = message.from_user.id
    if user_id is None:
        bot.reply_to(message, 'لطفا رو یکی ریپ بزن تا تعداد هشدار هاشو ببینی')
        return
    
    if not is_user_admin(chat_id, uher_id):
        bot.send_chat_action(chat_id, action='typing')
        bot.reply_to(message, 'ادمین نیستی عزیزم')
        return

    count = warnings.get(user_id, 0)
    bot.send_message(message.chat.id, f'کاربر {user_id} {count} هشدار دارد.')

#**********************************************************************************************************************
@bot.message_handler(func=lambda message: message.text ==  'سیلوی هشدار هاشو پاک کن')
def clear_warnings(message):
    user_id = message.reply_to_message.from_user.id if message.reply_to_message else None
    chat_id = message.chat.id
    uher_id = message.from_user.id
    if user_id is None:
        bot.reply_to(message, 'روش ریپ بزن تا هشدار هاشو پاک کنم')
        return
    
    if not is_user_admin(chat_id, uher_id):
        bot.send_chat_action(chat_id, action='typing')
        bot.reply_to(message, 'ادمین نیستی عزیزم')
        return

    if user_id in warnings:
        del warnings[user_id]
        bot.send_message(message.chat.id, f'هشدارهای کاربر {user_id} پاک شد.')
    else:
        bot.send_message(message.chat.id, f'کاربر {user_id} هیچ هشداری ندارد.')

#**********************************************************************************************************************

@bot.message_handler(regexp='ادمینا رو احضار کن')
def tag_users(message):
    chat_id = message.chat.id
    uher_id = message.from_user.id
    user_mentions = []
    if not is_user_admin(chat_id, uher_id):
        bot.send_chat_action(chat_id, action='typing')
        bot.reply_to(message, 'ادمین نیستی عزیزم')
        return
   
    try:
        members = bot.get_chat_administrators(chat_id)
        for member in members:
            user = member.user
            user_mentions.append(f'@{user.username}' if user.username else f'{user.first_name}')
        
        
        if user_mentions:
            mention_text = ' '.join(user_mentions)
            bot.reply_to(message, mention_text)
        else:
            bot.send_message(chat_id, "هیچ کاربری برای تگ کردن وجود ندارد.")
    
    except Exception as e:
        bot.send_message(chat_id, f"خطا: {str(e)}")

#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************
LOCK_STATUS = {}

@bot.message_handler(func=lambda message: message.text ==  'سیلوی گروهو قفل کن')
def lock_group(message):
    """دستور قفل کردن گروه"""
    chat_id = message.chat.id
    user_id = message.from_user.id
    
    if not is_user_admin(chat_id, user_id):
        bot.send_chat_action(chat_id, action='typing')
        bot.reply_to(message, 'ادمین نیستی عزیزم')
        return
    
    LOCK_STATUS[chat_id] = True
    permissions = types.ChatPermissions(
        can_send_messages=False,
        can_send_media_messages=False,
        can_send_polls=False,
        can_send_other_messages=False,
        can_add_web_page_previews=False,
        can_change_info=False,
        can_invite_users=False,
        can_pin_messages=False
    )
    bot.set_chat_permissions(chat_id, permissions)
    bot.reply_to(message, "گروه قفل شد،فقط ادمینا توانایی ارسال پیامو دارن")

@bot.message_handler(func=lambda message: message.text ==  'سیلوی قفل گروهو باز کن')
def unlock_group(message):
    """دستور بازکردن قفل گروه"""
    chat_id = message.chat.id
    user_id = message.from_user.id
    
    if not is_user_admin(chat_id, user_id):
        bot.send_chat_action(chat_id, action='typing')
        bot.reply_to(message, 'ادمین نیستی عزیزم')
        return
    
    LOCK_STATUS[chat_id] = False
    permissions = types.ChatPermissions(
        can_send_messages=True,
        can_send_media_messages=True,
        can_send_polls=True,
        can_send_other_messages=True,
        can_add_web_page_previews=True,
        can_change_info=False,
        can_invite_users=True,
        can_pin_messages=False
    )
    bot.set_chat_permissions(chat_id, permissions)
    bot.reply_to(message, "قفل گروه باز شد،الان همه میتونن پیام ارسال کنن")
#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************
@bot.message_handler(func=lambda msg: msg.text and msg.text.startswith('حذف'))
def delete_messages_handler(message):
    
    chat_id = message.chat.id
    user_id = message.from_user.id

    if message.text == "حذف":
        return

    
    if not is_user_admin(chat_id, user_id):
        bot.send_chat_action(chat_id, action='typing')
        bot.reply_to(message, 'ادمین نیستی عزیزم')
        return

    
    parts = message.text.split()
    if len(parts) != 2:
        bot.reply_to(message, "⚠️ فرمت نادرست!\nاستفاده صحیح: حذف [عدد بین 1 تا 500]")
        return

    try:
        num = int(parts[1])
        num = min(max(num, 1), 500)  
    except ValueError:
        bot.reply_to(message, "⚠️ لطفا یک عدد معتبر وارد کنید!")
        return

   
    try:
        bot.delete_message(chat_id, message.message_id)
    except Exception as e:
        print(f"خطا در حذف پیام دستور: {e}")

    
    status_msg = bot.send_message(chat_id, f"⏳ در حال پاک کردن {num} پیام...")
    deleted_count = 0

    
    for i in range(num):
        try:
            target_id = message.message_id - 1 - i
            bot.delete_message(chat_id, target_id)
            deleted_count += 1
        except Exception as e:
            print(f"خطا در حذف پیام با ID {target_id}: {e}")
            continue

    
        if (i + 1) % 10 == 0:
           
            try:
                bot.edit_message_text(
                    chat_id=chat_id,
                    message_id=status_msg.message_id,
                    text=f"⏳ در حال پاک کردن {num} پیام...\nپاک شده: {deleted_count}/{num}"
                )
            except Exception as e:
                print(f"خطا در به‌روزرسانی پیام وضعیت: {e}")
            time.sleep(2)

    
    r_m = bot.send_message(chat_id, f"✅ پاکسازی کامل شد!\n\n🗑 تعداد پیام‌های پاک‌شده: {deleted_count}/{num}")
    


   
    final_text = f"✅ {deleted_count} پیام با موفقیت پاک شد!"
    if deleted_count < num:
        final_text += f"\n⚠️ {num - deleted_count} پیام قابل حذف نبودند!"

    try:
        bot.edit_message_text(
            chat_id=chat_id,
            message_id=status_msg.message_id,
            text=final_text
        )
    except Exception as e:
        print(f"خطا در آپدیت پیام وضعیت: {e}")

    
    time.sleep(10)
    try:
        bot.delete_message(chat_id, status_msg.message_id)
        bot.delete_message(chat_id, r_m.message_id)
    except:
        pass

#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************   

@bot.message_handler(regexp= '@Thefool_Arthur')

def handle_message(message):
    bot.send_chat_action(message.chat.id, action='typing')
    bot.reply_to(message, 'صبر کن بابایی الان میاد')
    

#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************
@bot.message_handler(regexp= 'سیلوی اموزش درست کردن نگاتیو')

def handle_message(message):
    nega=f'''
    ✨عزیزم فایلای نگاتیوتو میتونی اینجوری درستش کنی✨

💭برای Android 

⚡https://t.me/manhwalist_ir/28831?single

💭 برای IOS

⚡https://t.me/manhwalist_ir/28843?single
    '''
    bot.send_chat_action(message.chat.id, action='typing')
    bot.reply_to(message, nega, disable_web_page_preview=True)
#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************
@bot.message_handler(regexp= 'سیلوی با چه اپی مانهوامو باز کنم')

def handle_message(message):
    appps=f'''
    ✨عزیزم مانهواتو میتونی با اپای زیر باز کنی

💭برای iOS 
⚡Panel
⚡Comic Reader
⚡Manga Viewer
⚡Moon +Reader

💭برای Android 
⚡Comic Screen
⚡CDisplayEX
⚡Moon +Reader
⚡RAR
⚡ComicRack  
⚡Astonishing Comic Reader
⚡Perfect Viewer
⚡Mhtml reder

💭برای Windows 
⚡ComicRack
⚡Comic Seer
⚡Icecream Ebook Reader
⚡MComix
⚡YACReader
⚡CDisplay EX
    '''
    bot.send_chat_action(message.chat.id, action='typing')
    bot.reply_to(message, appps)

#**********************************************************************************************************************
#**********************************************************************************************************************
@bot.message_handler(func=lambda message: message.text ==  'رمز')
def ramz(message):
    ramzm=f"""
    🌱سلام عزیزم رمز این سه تا مانهوای زیر
🍃ORV
🍃Academy genius swordmaster
🍃heavenly demon can not live normal life     

اینه👈@Tree_Manga

🌱و رمز مانهوای بازگشت مزدورم👇
💭@Death_Monster

⚡در تایپ حروف کوچک و بزرگ دقت لازمو به خرج بده تا فایل مانهوات درست باز بشه
    """
    bot.send_chat_action(message.chat.id, action='typing')
    bot.reply_to(message, ramzm)
#**********************************************************************************************************************
#**********************************************************************************************************************
@bot.message_handler(regexp= 'فایل مانهوام مشکل داره')

def handle_message(message):
    mss=f'''
    ✨عزیزم مانهوات احتمالا مشکلات زیرو داره:

💭1-اگه فرمتش زیپ یا پی دی افه حتما با کامیک اسکرین بازش کن

💭2-اگه فرمتش mht ایه با برنامه mht reader بخونش

💭3-اگه فرمتش rar عه یا زیپه ولی با کامیک اسکرین باز نمیشه با خود اپ rar استخراجش کن بعد هر فرمتی بود طبق چیزایی که گفتم بخونش
    '''
    bot.send_chat_action(message.chat.id, action='typing')
    bot.reply_to(message, mss )
#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************
@bot.message_handler(commands=['team'])

def handle_message(message):
    set_commands()
    mss=f'''
    💭سلام عزیزم

❄️تیم هل مانهوا یه تیم ترجمه اثار شرقیه که هرچی اعضای تیم دوست داشته باشنو ترجمه میکنه تا دور هم اوقات خوشیو داشته باشیم❄️

⚡@Hellmanhwa_team⚡

💭اینم از چنل هامون:


📕چنل ترجمه اصلی
@hellmanhwa 


👾بات تیم 
@hellmanhwa_bot

📘چنل ترجمه دوم 
@Paradise_manhwa


🗃️چنل آرشیو 
@manhwalist_ir
    '''
    bot.send_chat_action(message.chat.id, action='typing')
    bot.reply_to(message, mss , disable_web_page_preview=True)




@bot.message_handler(func=lambda message: message.text == 'معرفی تیم')

def handle_message(message):
    mss=f'''
    💭سلام عزیزم

❄️تیم هل مانهوا یه تیم ترجمه اثار شرقیه که هرچی اعضای تیم دوست داشته باشنو ترجمه میکنه تا دور هم اوقات خوشیو داشته باشیم❄️

⚡@Hellmanhwa_team⚡

💭اینم از چنل هامون:


📕چنل ترجمه اصلی
@hellmanhwa 


👾بات تیم 
@hellmanhwa_bot

📘چنل ترجمه دوم 
@Paradise_manhwa


🗃️چنل آرشیو 
@manhwalist_ir
    '''
    bot.send_chat_action(message.chat.id, action='typing')
    bot.reply_to(message, mss , disable_web_page_preview=True)

#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************
@bot.message_handler(commands=['archive'])

def handle_message(message):
    set_commands()
    mss=f'''
    💭اینم از لینک تمام ارشیوامون عزیزم

🌱ارشیو مانهوای خواننده همه فن حریف:
https://t.me/Omniscient_Reader_viewpointH

🌱ارشیو مانهوای آغاز پس از پایان:
https://t.me/archivtbate_HL

🌱ارشیو مانهوای نانو ماشین:
https://t.me/Nano_MachineH

🌱ارشیو مانهوای دنیای پس از پایان:
https://t.me/+m3WpIFOfzQBhYjA8

🌱ارشیو مانهوای هلموت کودک رها شده:
https://t.me/+QFTQPzlyoNRmNGE8

🌱ارشیو مانهوای جادوگر بینهایت:
https://t.me/Infinite_mageH

🌱ارشیو مانهوای بازگشت به فرقه کوهستان هوا:
https://t.me/ReturnoftheMountHuaSectt

🌱ارشیو مانهوای همترازی با خدایان:
https://t.me/Levelingwiththegodss

🌱ارشیو مانهوای بازگشت مزدور:
https://t.me/Mercenary_EnrollmentH

🌱ارشیو مانهوای ظهور سطح شکن:
https://t.me/Second_life_rankerH

🌱ارشیو مانهوای شکارچی با مهارت سطح اس اس اس:
https://t.me/SSSClassSuicideHunterHM

🌱ارشیو مانهوای شیطان اسمانی که نمیتونه یه زندگی عادی داشته باشه:
https://t.me/hdcnlnl

🌱ارشیو مانهوای بازگشت شیطان دیوانه:
https://t.me/TheReturnoftheCrazyDemon

🌱ارشیو مانهوای تناسخ جادوگر تاریخی پس از 66666 سال:
https://t.me/tdmta6y

🌱ارشیو مانهوای بازگشت بازیکن بعد از 10000 سال:
https://t.me/PlayerWhoReturned10000YearsLater

🌱ارشیو مانهوای برترین تازه کار:
https://t.me/SoloMaxLevelNewbiee

🌱ارشیو مانهوای حس مطلق شمشیر:
https://t.me/AbsoluteSwordSensehl
    '''
    bot.send_chat_action(message.chat.id, action='typing')
    bot.reply_to(message, mss , disable_web_page_preview=True)


@bot.message_handler(regexp= 'ارشیوای هل')

def handle_message(message):
    mss=f'''
    💭اینم از لینک تمام ارشیوامون عزیزم

🌱ارشیو مانهوای خواننده همه فن حریف:
https://t.me/Omniscient_Reader_viewpointH

🌱ارشیو مانهوای آغاز پس از پایان:
https://t.me/archivtbate_HL

🌱ارشیو مانهوای نانو ماشین:
https://t.me/Nano_MachineH

🌱ارشیو مانهوای دنیای پس از پایان:
https://t.me/+m3WpIFOfzQBhYjA8

🌱ارشیو مانهوای هلموت کودک رها شده:
https://t.me/+QFTQPzlyoNRmNGE8

🌱ارشیو مانهوای جادوگر بینهایت:
https://t.me/Infinite_mageH

🌱ارشیو مانهوای بازگشت به فرقه کوهستان هوا:
https://t.me/ReturnoftheMountHuaSectt

🌱ارشیو مانهوای همترازی با خدایان:
https://t.me/Levelingwiththegodss

🌱ارشیو مانهوای بازگشت مزدور:
https://t.me/Mercenary_EnrollmentH

🌱ارشیو مانهوای ظهور سطح شکن:
https://t.me/Second_life_rankerH

🌱ارشیو مانهوای شکارچی با مهارت سطح اس اس اس:
https://t.me/SSSClassSuicideHunterHM

🌱ارشیو مانهوای شیطان اسمانی که نمیتونه یه زندگی عادی داشته باشه:
https://t.me/hdcnlnl

🌱ارشیو مانهوای بازگشت شیطان دیوانه:
https://t.me/TheReturnoftheCrazyDemon

🌱ارشیو مانهوای تناسخ جادوگر تاریخی پس از 66666 سال:
https://t.me/tdmta6y

🌱ارشیو مانهوای بازگشت بازیکن بعد از 10000 سال:
https://t.me/PlayerWhoReturned10000YearsLater

🌱ارشیو مانهوای برترین تازه کار:
https://t.me/SoloMaxLevelNewbiee

🌱ارشیو مانهوای حس مطلق شمشیر:
https://t.me/AbsoluteSwordSensehl
    '''
    bot.send_chat_action(message.chat.id, action='typing')
    bot.reply_to(message, mss , disable_web_page_preview=True )

#**********************************************************************************************************************
#**********************************************************************************************************************
#*********************************************************************************************************************


#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************

@bot.message_handler(regexp='سیلوی اسپویل خواننده')
def handle_message(message):
    urls = [
        "https://i.postimg.cc/C5rXXVND/ggg.jpg",
        "https://i.postimg.cc/dtDzdLs9/rrr.jpg",
        "https://i.postimg.cc/5NGDmbjW/sss.jpg"
    ]
    
    media = []
    

    for index, url in enumerate(urls):
        try:
            response = requests.get(url)
            response.raise_for_status() 
            image_io = BytesIO(response.content)
            if index == 0:
                caption = f'''||❌هشدار اسپویل ناول خواننده همه فن حریف❌

داستان پایانش بازه 
ولی دوکجا مجبور میشه جای قدیمی ترین رویاورژن بچگی خودش
چون الدست دریمو پلاتر با خودش میبرهبگیرع
پس ,,,,خودشو به دو‌نصف میکنه ۴۹٪خاطراتش میده به اون اواتار که ساخته
و ۵۱٪خاطراتش پیش خودش نگه میداره
تا دوستاشو فراموش نکنه
و‌اون‌۴۹٪میفرسته پیش دوستاش تا نفهمن که دوکجا پیششون  نیس
و خودشم تک تنها میمونه تو مترو تا ابد ,,,و به جونگ هیوکای هر دور کمک میکنه تا به پایان برسن
و یواش یواش خودشم داستاناش پخش میشه و‌محو میشه
بعد هان سویونگ شروع میکنه نوشتن داستان خودشون
جونگ میره ابعاد دیگه تا بتونه داستان هان سویونگو پخش کنه 
و تو همه ابعاد یه پایان خوش با دوکجارو تصور کنن تا بلکه برش گردونن

و بالاخره یه پیام میاد که داستانا خونده شده
میرن بیمارستان دستیگره درو‌میکشن پایین 
هان سویونگ‌میگه : اگه,,,اگه داستانا من بتونه برت گردونه تا ابد برای تو‌مینوسم
این داستان فقط برای یک خواننده است
و تمام
||'''
                hh = types.InputMediaPhoto(image_io, caption=caption, parse_mode='MarkdownV2')
            else:
                hh = types.InputMediaPhoto(image_io)
            media.append(hh)
        except requests.exceptions.RequestException as e:
            print(f"Error fetching image from {url}: {e}")
            continue  

    if media:
        bot.send_chat_action(message.chat.id, action='upload_photo')
        bot.send_media_group(message.chat.id, media=media)
    else:
        bot.send_message(message.chat.id, "یه مشکلی برام پیش اومده عزیزم بعدا میفرستم برات")

    


@bot.message_handler(regexp='سیلوی اسپویل تبت')
def handle_message(message):
    
    image_url = "https://i.postimg.cc/bwc3JJsr/tb.jpg"
    response = requests.get(image_url)
    
    if response.status_code == 200:
        tbate = BytesIO(response.content)
        tbate.name = 'tb.jpg'  

        bot.send_chat_action(message.chat.id, action='upload_photo')

        caption = f'''||❌این پیام حاوی اسپویل از ناول آغاز بعد پایانه❌

خب ببین عزیزم جنگ و بگایی شروع شده لنس دورفا که خیانت کرد یکیشون، به دیکاتن حمله میشه، قلعه پرنده سقوط میکنه، بابای ارتور میمیره، ننه بابای تسو میگیرن تس میره دنبالشون میفهمه مردن، تسو میگیرن 
ارتور میفهمه الایژا همون نیکو تو زندگی قبلیشه، سیسیلیا دوست ارتور تو زندگی قبلیش میره تو بدن تس
خود ارتورم نزدیک بود بمیره سیلوی نجاتش میده میره تو یه جایی تو قاره الکاریا
        ||'''


    

        bot.send_photo(message.chat.id, photo=tbate, caption=caption, parse_mode='MarkdownV2')
    else:
        bot.send_message(message.chat.id,"یه مشکلی برام پیش اومده عزیزم بعدا میفرستم برات")


#**********************************************************************************************************************
#**********************************************************************************************************************       
#**********************************************************************************************************************
#**********************************************************************************************************************
@bot.message_handler(regexp= 'سیلوی اسم کار های چنلو بگو')

def handle_message(message):
    maas='''
    🍀بفرما عزیزم،اینم از لیست مانهوا های چنل که میتونی با فرستادن اسم هر کدومشون تو گروه مشخصات مربوط به اون کارو دریافت کنی🦦

💭1-`infinite mage`
💭2-`tbate`
💭3-`omniscient reader`
💭4-`Nano machine`
💭5-`Murim login`
💭6-`Absolute Dominion` 
💭7-`Second life ranker`
💭8-`twate`
💭9-`heavenly demon` 
💭10-`Player who returned`
💭11-`the dark magician` 
💭12-`Children of the rune`
💭13-`SSS class suicide hunter`
💭14-`Absolute Sword Sense`
💭15-`Mercenary Enrollment` 
💭16-`Helmut`
💭17-`Return of the Mount Hua Sect`
💭18-`Leveling with the gods`
    '''
    bot.send_chat_action(message.chat.id, action='typing')
    bot.reply_to(message, maas,parse_mode='Markdown' )
#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************
    
@bot.message_handler(func=lambda message: message.text == 'infinite mage')
def handle_message(message):
    
    image_url = "https://i.postimg.cc/3RdcGq7x/innnn.jpg"
    response = requests.get(image_url)
    
    if response.status_code == 200:
        inn = BytesIO(response.content)
        inn.name = 'innnn.jpg'  

        bot.send_chat_action(message.chat.id, action='upload_photo')

        caption = '''
        💭بفرما عزیزم اینم از مشخصات کارش

🍂نام انگلیسی: infinite mage 

🍀نام فارسی: جادوگر بینهایت

⚡خلاصه داستان:
❄️رویای یک انسان از بی نهایت مثل انفجار ابر نواختر میمونه که به سرعت نور پخش میشه. این داستانـه یه بچه با نام شیرون ـه، اون در حالی که تو قنداق پیچیده شده بود تو یه اسطبل رها میشه. حین بزرگ شدن به هر چیزی که به کتابها مربوط میشد علاقه زیادی نشون داد و حتی تلاش کرد به تنهایی یادشون بگیره. با اینکه شیرون پسر خونده یه شکارچی، یکی از دون پایه ترین افراد در جامعه بود تو همه چیز یه نابغه بود! یک روز به عنوان پاداش یادگیری یه مهارت افسانه ای برای قطع کردن درخت با چند ضربه تبر، پدر خوندش با خودش به شهر میبرتش و تو اون شهر شیرون بطور تصادفی با جادو آشنا میشه❄️

🌱لینک دانلود مانهوا:

✨https://t.me/hellmanhwa/4031

🍃چند تا ادیت ازش:

✍https://t.me/hellmanhwaplus/139?single
        '''


    

        bot.send_photo(message.chat.id, photo=inn, caption=caption)
    else:
        bot.send_message(message.chat.id,"یه مشکلی برام پیش اومده عزیزم بعدا میفرستم برات")






@bot.message_handler(func=lambda message: message.text == 'tbate')
def handle_message(message):
    
    image_url = "https://i.postimg.cc/15ZvRXgt/tbate.jpg"
    response = requests.get(image_url)
    
    if response.status_code == 200:
        tat = BytesIO(response.content)
        tat.name = 'tbate.jpg'  

        bot.send_chat_action(message.chat.id, action='upload_photo')

        caption = '''
        💭بفرما عزیزم اینم از مشخصات کارش

🍂نام انگلیسی: The beginning after the end

🍀نام فارسی: آغاز پس از پایان

⚡خلاصه داستان:
❄️آرتور پادشاه سابق یک جهان فانتزی بود که پس از مرگش به دنیای دیگری منتقل شد. در این دنیای جدید، آرتور با قدرت‌های جدید بازگشت و به عنوان یک شخص عادی زندگی خود را آغاز کرد. اما با گذشت زمان، آرتور مجبور شد بار دیگر قدرت های خود را افزایش دهد و در مقابل تهدیدات جدید این دنیا، بایستد.❄️

🌱لینک دانلود مانهوا:

✨https://t.me/hellmanhwa/4028

🍃چند تا ادیت ازش:

✍https://t.me/hellmanhwaplus/250
        '''


    

        bot.send_photo(message.chat.id, photo=tat, caption=caption)
    else:
        bot.send_message(message.chat.id,"یه مشکلی برام پیش اومده عزیزم بعدا میفرستم برات")




@bot.message_handler(func=lambda message: message.text == 'omniscient reader')
def handle_message(message):
    
    image_url = "https://i.postimg.cc/28CryVx4/orv.jpg"
    response = requests.get(image_url)
    
    if response.status_code == 200:
        tat = BytesIO(response.content)
        tat.name = 'tbate.jpg'  

        bot.send_chat_action(message.chat.id, action='upload_photo')

        caption = '''
        💭بفرما عزیزم اینم از مشخصات کارش

🍂نام انگلیسی: Omniscient Reader viewpoint    

🍀نام فارسی: خواننده همه فن حریف

⚡خلاصه داستان:
❄️دوکجا یه کارمند اداری معمولیه که تنها سرگرمیش خوندن رمان اینترنتی مورد علاقش، سه روش برای زنده ماندن در آخرالزمان، هست. اما زمانی که به طور ناگهانی اتفاق های داخل رمان تبدیل به واقعیت می شه، اون تنها کسیه که می دونه دنیا چه جوری تموم می شه. دوکجا از این دانش استفاده می کنه تا خط داستانی و دنیایی رو که می شناسه تغییر بده❄️

🌱لینک دانلود مانهوا:

✨https://t.me/hellmanhwa/3992

🍃چند تا ادیت ازش:

✍https://t.me/hellmanhwaplus/151
        '''


    

        bot.send_photo(message.chat.id, photo=tat, caption=caption)
    else:
        bot.send_message(message.chat.id,"یه مشکلی برام پیش اومده عزیزم بعدا میفرستم برات")




@bot.message_handler(func=lambda message: message.text == 'Nano machine')
def handle_message(message):
    
    image_url = "https://i.postimg.cc/mkbJLFGk/na.jpg"
    response = requests.get(image_url)
    
    if response.status_code == 200:
        tat = BytesIO(response.content)
        tat.name = 'tbate.jpg'  

        bot.send_chat_action(message.chat.id, action='upload_photo')

        caption = '''
        💭بفرما عزیزم اینم از مشخصات کارش

🍂نام انگلیسی: Nano machine    

🍀نام فارسی: نانو ماشین

⚡خلاصه داستان:
❄️بعد از اینکه کلی تحقیر شده و زندگیش توی خطر افتاده، یتیمی از فرقه‌ی شیطانی، چئون یو وون، با نواده‌ش از آینده دیدار غیرمنتظره‌ای می‌کنه که اون نانو ماشین رو توی بدن چئون یئو وون تزریق می‌کنه، که بعد از فعال شدنش تغییرات زیادی توی بدن چئون یو وون ایجاد می‌کنه. ماجرای زندگی چئون یو وون در گذر از فرقه‌ی شیطانی و تبدیل شدن به یکی از بهترین‌های هنرهای رزمی تازه شروع شده❄️

🌱لینک دانلود مانهوا:

✨https://t.me/hellmanhwa/4169

🍃چند تا ادیت ازش:

✍https://t.me/hellmanhwa/2838
        '''


    

        bot.send_photo(message.chat.id, photo=tat, caption=caption)
    else:
        bot.send_message(message.chat.id,"یه مشکلی برام پیش اومده عزیزم بعدا میفرستم برات")



@bot.message_handler(func=lambda message: message.text == 'Murim login')
def handle_message(message):
    
    image_url = "https://i.postimg.cc/ZRmDHynH/mo.jpg"
    response = requests.get(image_url)
    
    if response.status_code == 200:
        tat = BytesIO(response.content)
        tat.name = 'tbate.jpg'  

        bot.send_chat_action(message.chat.id, action='upload_photo')

        caption = '''
        💭بفرما عزیزم اینم از مشخصات کارش

🍂نام انگلیسی: Murim login    

🍀نام فارسی: ورود به موریم

⚡خلاصه داستان:
❄️در جهانی که هیولاها از دروازه ها وارد میشوند و شکارچیانی وجود دارند که ان ها را شکار میکنند، جین تائه کیونگ یک شکارچی سطح پایین یک ماشین VR پیدا میکند و بصورت ناگهان وارد بازی ای میشود که مرتبط با هنرهای رزمی است. بعد از اتفاقاتی که پشت سر میگذارد در نهایت میتواند از ان جهان فرار کند اما تمام توانایی هایی که یاد گرفته است را در دنیای خودش نیز قابل اجراست. به کمک این توانایی ها میتواند باز بعنوان یک شکارچی فعالیت کند اما تصمیم میگیرد دوباره وارد جهان موریم شود تا به دوستان NPC خود کمک کند❄️

🌱لینک دانلود مانهوا:

✨https://t.me/hellmanhwa/4161

🍃چند تا ادیت ازش:

✍https://t.me/hellmanhwaplus/154
        '''


    

        bot.send_photo(message.chat.id, photo=tat, caption=caption)
    else:
        bot.send_message(message.chat.id,"یه مشکلی برام پیش اومده عزیزم بعدا میفرستم برات")



@bot.message_handler(func=lambda message: message.text == 'Absolute Dominion')
def handle_message(message):
    
    image_url = "https://i.postimg.cc/5tV3WWJN/absolute-dominion-new-manhwa-guys-v0-r76w2vecverd1.webp"
    response = requests.get(image_url)
    
    if response.status_code == 200:
        tat = BytesIO(response.content)
        tat.name = 'tbate.jpg'  

        bot.send_chat_action(message.chat.id, action='upload_photo')

        caption = '''
        💭بفرما عزیزم اینم از مشخصات کارش

🍂نام انگلیسی: Absolute Dominion

🍀نام فارسی: سلطه مطلق

⚡خلاصه داستان:
❄️پسر مرموز تاجر میوه، شمشیر پادشاه رو تو دست چپ و تیغه جهنم رو تو دست راست خود نگه داشته و میگه: "من باید این جیانگو رو ببلعم!" با دارا بودن نه تنها فصاحت، بلکه حتی مهارت رزمی بسیار زیاد، هدف نهاییش چی میتونه باشه؟ سفر لذت بخش جوان بیست ساله "جئوک لی‌گون" که آرزوی تسلط بر دنیای رزمی را دارد، دنبال کنید!❄️

🌱لینک دانلود مانهوا:

✨https://t.me/hellmanhwa/3863

🍃چند تا ادیت ازش:

✍https://t.me/hellmanhwaplus/148?single
        '''


    

        bot.send_photo(message.chat.id, photo=tat, caption=caption)
    else:
        bot.send_message(message.chat.id,"یه مشکلی برام پیش اومده عزیزم بعدا میفرستم برات")



@bot.message_handler(func=lambda message: message.text == 'Second life ranker')
def handle_message(message):
    
    image_url = "https://i.postimg.cc/v8k5dwLF/slr.jpg"
    response = requests.get(image_url)
    
    if response.status_code == 200:
        tat = BytesIO(response.content)
        tat.name = 'tbate.jpg'  

        bot.send_chat_action(message.chat.id, action='upload_photo')

        caption = '''
        💭بفرما عزیزم اینم از مشخصات کارش

🍂نام انگلیسی: Second life ranker 

🍀نام فارسی: ظهور سطح شکن

⚡خلاصه داستان:
❄️یئون وو پس از سال ها از بی خبری از برادرش، مطلع میشود که او فوت کرده است. همانطور که با از دست دادن برادر خود کنار می‌آمد یک ساعت جیبی به او داده میشود و به کمک آن ساعت جیبی متوجه میشود که پشت مرگ برادرش راز هایی وجود دارد. درحالی که برادرش در برج خدای خورشید مشغول رقابت بود به او خیانت شد و همین خیانت باعث مرگ او شد. حال یئون وو میخواهد از دانشی که برادرش برای او به ارث گذاشته استفاده کند تا برج را به چالش بکشد. آیا این دانش کافی‌ست که یئون وو به بالای برج برسد و دشمنان برادرش را شکست دهد؟❄️

🌱لینک دانلود مانهوا:

✨https://t.me/hellmanhwa/3857

🍃چند تا ادیت ازش:

✍https://t.me/hellmanhwaplus/136?single
        '''


    

        bot.send_photo(message.chat.id, photo=tat, caption=caption)
    else:
        bot.send_message(message.chat.id,"یه مشکلی برام پیش اومده عزیزم بعدا میفرستم برات")




@bot.message_handler(func=lambda message: message.text == 'twate')
def handle_message(message):
    
    image_url = "https://i.postimg.cc/y8z9khbL/photo-2024-07-26-07-50-19.jpg"
    response = requests.get(image_url)
    
    if response.status_code == 200:
        tat = BytesIO(response.content)
        tat.name = 'tbate.jpg'  

        bot.send_chat_action(message.chat.id, action='upload_photo')

        caption = '''
        💭بفرما عزیزم اینم از مشخصات کارش

🍂نام انگلیسی: The world after the end

🍀نام فارسی: دنیای پس از پایان

⚡خلاصه داستان:
❄️یک روز، یه برج عظیم وسط شهر ظاهر شد. مردم اونو آخرالزمان یا مصیبت صدا میزدن. مردم به برج احضار میشدن تا برای انسانيت بجنگن.کم کم هیولا های برج به بیرون سرازیر شدن و مردمو کشتن. افرادی که داخل برج بودن چیزیشون نشد اما تصمیم گرفتن برای نجات بشریت هر ۱۰۰ طبقه ی برج و بالا برن و اونو از بین ببرن...اما بالا رفتن از اون اسون نبود و فقط چند نفر این وظیفه سخت و به عهده گرفتن ....❄️

🌱لینک دانلود مانهوا:

✨https://t.me/hellmanhwa/3851

🍃چند تا ادیت ازش:

✍https://t.me/hellmanhwaplus/145?single
        '''


    

        bot.send_photo(message.chat.id, photo=tat, caption=caption)
    else:
        bot.send_message(message.chat.id,"یه مشکلی برام پیش اومده عزیزم بعدا میفرستم برات")




@bot.message_handler(func=lambda message: message.text == 'heavenly demon')
def handle_message(message):
    
    image_url = "https://i.postimg.cc/FK6jpYZq/hhh.jpg"
    response = requests.get(image_url)
    
    if response.status_code == 200:
        tat = BytesIO(response.content)
        tat.name = 'tbate.jpg'  

        bot.send_chat_action(message.chat.id, action='upload_photo')

        caption = '''
        💭بفرما عزیزم اینم از مشخصات کارش

🍂نام انگلیسی: heavenly demon can not live normal life

🍀نام فارسی: شیطان آسمانی که نمیتونه یه زندگی عادی داشته باشه

⚡خلاصه داستان:
❄️بک-جونگ هیوک "شیطان آسمانی" که پس از مرگ، چشمان خود را در بدن پسر بزرگ خانواده دیمیتری باز میکند. ملقب به کودن خاندان دیمیتری ، که توسط پسر دوم خاندان، کنار زده شد. "شیطان آسمانی"، نه،رومن دیمیتری ، نمی تواند زندگی عادی داشته باشد. داستان فانتزی یک «شیطان آسمانی» قدرتمند!❄️

🌱لینک دانلود مانهوا:

✨https://t.me/hellmanhwa/3954

🍃چند تا ادیت ازش:

✍https://t.me/hellmanhwaplus/1626?single
        '''


    

        bot.send_photo(message.chat.id, photo=tat, caption=caption)
    else:
        bot.send_message(message.chat.id,"یه مشکلی برام پیش اومده عزیزم بعدا میفرستم برات")




@bot.message_handler(func=lambda message: message.text == 'Player who returned')
def handle_message(message):
    
    image_url = "https://i.postimg.cc/CK81yd09/player.jpg"
    response = requests.get(image_url)
    
    if response.status_code == 200:
        tat = BytesIO(response.content)
        tat.name = 'tbate.jpg'  

        bot.send_chat_action(message.chat.id, action='upload_photo')

        caption = '''
        💭بفرما عزیزم اینم از مشخصات کارش

🍂نام انگلیسی: Player Who Returned 10000 Years Later

🍀نام فارسی: بازگشت بازیکن پس از 10000 سال 

⚡خلاصه داستان:
❄️یک روز، بدون اینکه دلیلش رو بفهمه از جهنم سر درمیاره. تمام چیزی که داره امید به زندگی و قدرت شکم پرستیه. از جهنم اول تا نهم، او صدها هزار شیطان رو میبلعه تا در نهایت هفت شاهزاده جهنمی هم جلوش زانو میزنن. "چرا میخواین برگردین؟ عالیجناب، مگر همین الان تو جهنم صاحب همه چیز نیستید؟" "من واقعاً چی دارم؟" نه چیز خوشمزه ای هست که بخورم و نه تفریحی! سرزمینهای ویرانه و شیاطین زشتی که جهنم رو پر کرده بودن. "من میخوام برگردم." بعد از ده هزار سال زندگی در نُه جهنم، او بالاخره به زمین برمیگرده!❄️

🌱لینک دانلود مانهوا:

✨https://t.me/hellmanhwa/4155

🍃چند تا ادیت ازش:

✍https://t.me/hellmanhwaplus/1626?single
        '''


    

        bot.send_photo(message.chat.id, photo=tat, caption=caption)
    else:
        bot.send_message(message.chat.id,"یه مشکلی برام پیش اومده عزیزم بعدا میفرستم برات")


@bot.message_handler(func=lambda message: message.text == 'the dark magician')
def handle_message(message):
    
    image_url = "https://i.postimg.cc/K8DbtLZG/gfd.jpg"
    response = requests.get(image_url)
    
    if response.status_code == 200:
        tat = BytesIO(response.content)
        tat.name = 'tbate.jpg'  

        bot.send_chat_action(message.chat.id, action='upload_photo')

        caption = '''
        💭بفرما عزیزم اینم از مشخصات کارش

🍂نام انگلیسی: the dark magician transmigrates after 66666 years

🍀نام فارسی: تناسخ جادوگر تاریکی بعد از 66666 سال

⚡خلاصه داستان:
❄️دیابلو ولپیر، جادوگر قدرتمندی که با دسیسه 12 خدا مهر و موم شده بود، پس از 66666 سال تناسخ می‌یابد و دوباره به زمین بازمی‌گردد!❄️

🌱لینک دانلود مانهوا:

✨https://t.me/hellmanhwa/3718

🍃چند تا ادیت ازش:

✍https://t.me/hellmanhwaplus/1615?single
        '''


    

        bot.send_photo(message.chat.id, photo=tat, caption=caption)
    else:
        bot.send_message(message.chat.id,"یه مشکلی برام پیش اومده عزیزم بعدا میفرستم برات")




@bot.message_handler(func=lambda message: message.text == 'Children of the rune')
def handle_message(message):
    
    image_url = "https://i.postimg.cc/ZY8wbLj5/child.jpg"
    response = requests.get(image_url)
    
    if response.status_code == 200:
        tat = BytesIO(response.content)
        tat.name = 'tbate.jpg'  

        bot.send_chat_action(message.chat.id, action='upload_photo')

        caption = '''
        💭بفرما عزیزم اینم از مشخصات کارش

🍂نام انگلیسی: Children of the rune

🍀نام فارسی: فرزندان طلسم

⚡خلاصه داستان:
❄️بچه، تو باید زنده بمونی! بعد از اینکه عموش باعث سقوط خانوادشون شد، تنها چیزی که بوریس جوون واسش باقی مونده بود، میراث خانوادگیشون "وینترر" بود. ولی کی فکرشو میکرد که این گنجینه بزودی باعث یه فاجعه ی دیگه بشه؟ هر دفعه که بقیه وینترر رو هدف قرار میدادن، قلب بوریس درست مثل زمستون سردتر و بی روحتر میشد... ماجراجویی های بوریس، برای بقا و محافظت از شمشیر خانوادشون از الان شروع میشه. در پایان این سفر چی انتظارشو میکشه؟ و این شمشیر زمستان "وینترر" چه اسراری رو در خودش نهفته داره؟!❄️

🌱لینک دانلود مانهوا:

✨https://t.me/hellmanhwa/3995

🍃چند تا ادیت ازش:

✍https://t.me/hellmanhwaplus/142?single
        '''


    

        bot.send_photo(message.chat.id, photo=tat, caption=caption)
    else:
        bot.send_message(message.chat.id,"یه مشکلی برام پیش اومده عزیزم بعدا میفرستم برات")



@bot.message_handler(func=lambda message: message.text == 'SSS class suicide hunter')
def handle_message(message):
    
    image_url = "https://i.postimg.cc/kg684J9v/ssssss.jpg"
    response = requests.get(image_url)
    
    if response.status_code == 200:
        tat = BytesIO(response.content)
        tat.name = 'tbate.jpg'  

        bot.send_chat_action(message.chat.id, action='upload_photo')

        caption = '''
        💭بفرما عزیزم اینم از مشخصات کارش

🍂نام انگلیسی: SSS Class Suicide Hunter

🍀نام فارسی: شکارچی با مهارت خودکشی سطح اس اس اس

⚡خلاصه داستان:
❄️داخل برج مرموز سیاه چال گونه ار پی جی، گونگ جا کیم بصورت عادی زندگی می کند و به تمام شکارچیان ستاره حسادت می کند. یک روز، آرزوی او برای به دست آوردن مهارتی قدرتمند به شرط جانش برآورده می شود. اما قبل از اینکه متوجه توانایی اش بشود، توسط شکارچی شماره 1، امپراتور شعله کشته می شود! اما کشته شدنش مهارت او را فعال می کند و بعد از آن یک قدرت جدید بدست می آورد، این مهارت توانایی سفر به گذشته در زمان مرگ است. گونگ جا چگونه از این مهارت‌ها برای پیشی گرفتن از رقبا و برترین شدن استفاده می کند؟❄️

🌱لینک دانلود مانهوا:

✨https://t.me/hellmanhwa/4157

🍃چند تا ادیت ازش:

✍https://t.me/hellmanhwaplus/1618?single
        '''


    

        bot.send_photo(message.chat.id, photo=tat, caption=caption)
    else:
        bot.send_message(message.chat.id,"یه مشکلی برام پیش اومده عزیزم بعدا میفرستم برات")



@bot.message_handler(func=lambda message: message.text == 'Absolute Sword Sense')
def handle_message(message):
    
    image_url = "https://i.postimg.cc/y60772w3/gggh.png"
    response = requests.get(image_url)
    
    if response.status_code == 200:
        tat = BytesIO(response.content)
        tat.name = 'tbate.jpg'  

        bot.send_chat_action(message.chat.id, action='upload_photo')

        caption = '''
        💭بفرما عزیزم اینم از مشخصات کارش

🍂نام انگلیسی: Absolute Sword Sense

🍀نام فارسی: حس مطلق شمشیر 

⚡خلاصه داستان:
❄️بعد از اینکه بخاطر دانتیان تخریب شده‌اش توسط خانواده اش رها شده بود، سو وونهی توسط فرقه ی خون ربوده شد و بعنوان یک جاسوس درجه سه به زندگی ادامه داد تا یک روز زمانیکه برای پیدا کردن تکنیک مخفی قدیس شمشیر فرستاده شده بود، جانش را از دست داد. ولی او به 10 سال قبل و زمان ربوده شدنش بازگشت درحالیکه توانایی عجیبی بدست آورده بود، او میتوانست صدای شمشیر ها را بشنود❄️

🌱لینک دانلود مانهوا:

✨https://t.me/hellmanhwa/4116

🍃چند تا ادیت ازش:

✍https://t.me/hellmanhwaplus/1629?single
        '''


    

        bot.send_photo(message.chat.id, photo=tat, caption=caption)
    else:
        bot.send_message(message.chat.id,"یه مشکلی برام پیش اومده عزیزم بعدا میفرستم برات")



@bot.message_handler(func=lambda message: message.text == 'Mercenary Enrollment')
def handle_message(message):
    
    image_url = "https://i.postimg.cc/yxpPMLX1/photo-2024-02-20-09-07-31.jpg"
    response = requests.get(image_url)
    
    if response.status_code == 200:
        tat = BytesIO(response.content)
        tat.name = 'tbate.jpg'  

        bot.send_chat_action(message.chat.id, action='upload_photo')

        caption = '''
        💭بفرما عزیزم اینم از مشخصات کارش

🍂نام انگلیسی: Mercenary Enrollment

🍀نام فارسی: بازگشت مزدور

⚡خلاصه داستان:
❄️یو ایجین تنها بازمانده‌ی حادثه‌ی تصادف هواپیما در دوران کودکیش بود. بعد اینکه به مدت ۱۰ سال تبدیل به یه سرباز مزدور شد تا زنده بمونه، به شهر مادریش، پیش خانواده‌ش برگشت❄️

🌱لینک دانلود مانهوا:

✨https://t.me/hellmanhwa/4087

🍃چند تا ادیت ازش:

✍https://t.me/hellmanhwa/2423?single
        '''


    

        bot.send_photo(message.chat.id, photo=tat, caption=caption)
    else:
        bot.send_message(message.chat.id,"یه مشکلی برام پیش اومده عزیزم بعدا میفرستم برات")


@bot.message_handler(func=lambda message: message.text == 'Helmut')
def handle_message(message):
    
    image_url = "https://i.postimg.cc/bvL2VsR8/h.webp"
    response = requests.get(image_url)
    
    if response.status_code == 200:
        tat = BytesIO(response.content)
        tat.name = 'tbate.jpg'  

        bot.send_chat_action(message.chat.id, action='upload_photo')

        caption = '''
        💭بفرما عزیزم اینم از مشخصات کارش

🍂نام انگلیسی: Helmut:the forsaken child

🍀نام فارسی: هلموت: کودک رها شده

⚡خلاصه داستان:
❄️هلموت بچه ای بود که در زمان تولد در جنگل هیولاهای شیطانی رها شده بود. او که توسط هیولاهای شیطانی بزرگ شده بود اولین انسانی که ملاقات کرد قدیس شمشیر، دارین بود. هلموت خبر نداشت که این ملاقات به زودی پایه سرنوشتش رو به لرزه در میاره. "اگر میخوای از اینجا بیرون بری باید قویتر بشی." بچه ای که مثل یه هیولا زندگی کرده بود وارد دنیای انسانها شد. اون تیزهوش بود،هنر شمشیرزنی فوق العاده و ظاهری شگفت آور داشت ولی یک چیز کم داشت، انسانیت. من دیگه یه طعمه نیستم، من از الان دیگه یه شکارچیم❄️

🌱لینک دانلود مانهوا:

✨https://t.me/hellmanhwa/3209

🍃چند تا ادیت ازش:

✍https://t.me/hellmanhwa/2316?single
        '''


    

        bot.send_photo(message.chat.id, photo=tat, caption=caption)
    else:
        bot.send_message(message.chat.id,"یه مشکلی برام پیش اومده عزیزم بعدا میفرستم برات")



@bot.message_handler(func=lambda message: message.text == 'Return of the Mount Hua Sect')
def handle_message(message):
    
    image_url = "https://i.postimg.cc/wvCJLnVs/1.png"
    response = requests.get(image_url)
    
    if response.status_code == 200:
        tat = BytesIO(response.content)
        tat.name = 'tbate.jpg'  

        bot.send_chat_action(message.chat.id, action='upload_photo')

        caption = '''
        💭بفرما عزیزم اینم از مشخصات کارش

🍂نام انگلیسی: Return of the Mount Hua Sect

🍀نام فارسی: بازگشت به فرقه کوهستان هوا

⚡خلاصه داستان:
❄️چِئونگ میونگ، سیزدهمین شاگرد فرقه کوه هوآ، یکی از سه شمشیرزن بزرگ، استاد تکنیک تیغه ی شکوفه، چِئونما رو که اغتشاش و ویرانی رو برای جهان به ارمغان آورد شکست داد. بعد از نبرد، اون آخرین نفس های خودشو بالای کوهی که مقر فرقه شیطان بهشتی بود کشید. اون بعد از صد سال تو بدن یه بچه دوباره متولد میشه........ چی؟ فرقه کوه هوآ سقوط کرده؟ این چه مزخرفیه!؟❄️

🌱لینک دانلود مانهوا:

✨https://t.me/hellmanhwa/3874

🍃چند تا آرت ازش:

✍https://t.me/hellmanhwaplus/1639?single
        '''


    

        bot.send_photo(message.chat.id, photo=tat, caption=caption)
    else:
        bot.send_message(message.chat.id,"یه مشکلی برام پیش اومده عزیزم بعدا میفرستم برات")


@bot.message_handler(func=lambda message: message.text == 'Academy genius swordmaster')
def handle_message(message):
    
    image_url = "https://i.postimg.cc/NfJsnm3d/aca.jpg"
    response = requests.get(image_url)
    
    if response.status_code == 200:
        tat = BytesIO(response.content)
        tat.name = 'tbate.jpg'  

        bot.send_chat_action(message.chat.id, action='upload_photo')

        caption = '''
        💭بفرما عزیزم اینم از مشخصات کارش

🍂نام انگلیسی: Academy genius swordmaster

🍀نام فارسی: شمشیرزن نابغه آکادمی

⚡خلاصه داستان:
❄️رونان، کسی که زندگیش رو بطالت گذرونده و کلی پیشمونی داره، وقتی داره به انتهای زندگی بیهودش نزدیک میشه یه فرصت دوم گیرش میاد. اون به دوران بچگیش و زمانی که 10 ساله داشته برمیگرده! اون بخاطر اون همه آدمی که خودشون رو براش قربانی کردن، عزمش رو جزم میکنه که زندگی جدیدی رو شروع کنـه❄️

🌱لینک دانلود مانهوا:

✨https://t.me/hellmanhwa/4192

🍃چند تا ادیت ازش:

✍https://t.me/hellmanhwaplus/1621?single
        '''


    

        bot.send_photo(message.chat.id, photo=tat, caption=caption)
    else:
        bot.send_message(message.chat.id,"یه مشکلی برام پیش اومده عزیزم بعدا میفرستم برات")


@bot.message_handler(func=lambda message: message.text == 'Leveling with the gods')
def handle_message(message):
    
    image_url = "https://i.postimg.cc/wB9wsRvd/lel.jpg"
    response = requests.get(image_url)
    
    if response.status_code == 200:
        tat = BytesIO(response.content)
        tat.name = 'tbate.jpg'  

        bot.send_chat_action(message.chat.id, action='upload_photo')

        caption = '''
        💭بفرما عزیزم اینم از مشخصات کارش

🍂نام انگلیسی: Leveling with the Gods

🍀نام فارسی: همترازی با خدایان

⚡️خلاصه داستان:
❄️آخرین بازماندگان به این نتیجه رسیدند "یه داخلی نمیتونه یه خارجی رو شکست بده". در همین لحظه "کرونوس" یه موجود الهی که میتونست زمان رو دستکاری کنه خودش رو قربانی کرد و حرکات ساعت رو تغییر داد. "فعلاً هیچ راهی برای بردن نیست. برگرد به خط زمانی گذشته و دوباره از اول شروع کن". کسی که توسط همه خدایان انتخاب شد آخرین انسانی که از برج بالا رفت و در عین حال تنها کسی که تونست تا آخر با خدایان بجنگه، "کیم یو وون". "حتی اگه یه داخلی نتونه یه خارجی رو شکست بده... باز هم در آخر من برنده میشم". اون میتونه دوباره همرزم های خودش که تا آخر باهاش جنگیدن رو جمع کنه و این جنگ رو به پیروزی علیه خدایان خارجی هدایت کنه؟❄️

🌱لینک دانلود مانهوا:

✨https://t.me/hellmanhwa/4174

🍃چند تا ادیت ازش:

✍️https://t.me/hellmanhwaplus/1640?single
        '''


    

        bot.send_photo(message.chat.id, photo=tat, caption=caption)
    else:
        bot.send_message(message.chat.id,"یه مشکلی برام پیش اومده عزیزم بعدا میفرستم برات")

#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************

NOBITEX_API = 'https://api.nobitex.ir/v2/orderbook/USDTIRT'
COINGECKO_API = 'https://api.coingecko.com/api/v3/simple/price'
API_KEY = "19db1f7fd13eae3b22978cd9c99281e1"

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

exchange_rates = {}
crypto_rates = {}


def get_irt_rate():
    """دریافت نرخ دقیق تتر به تومان از نوبیتکس"""
    try:
        response = requests.get(NOBITEX_API)
        data = response.json()
        
        
        best_bid = float(data['bids'][0][0])  
        best_ask = float(data['asks'][0][0])  
        asds = (best_bid + best_ask) / 2
        average_price = asds/10
        return round(average_price)
    except Exception as e:
        logger.error(f"خطا در دریافت نرخ تومان: {e}")
        return None

USD_TO_TOMAN =  get_irt_rate()

OUNCE_TO_GRAM = 31.1035
KARAT_18 = 0.75
MITHQAL_TO_GRAM = 4.608






def get_exchange_rates():
    try:
        usdt_to_irt = get_irt_rate()
        if not usdt_to_irt:
            usdt_to_irt = 92000  
        
        
        response = requests.get('https://api.exchangerate-api.com/v4/latest/USD')
        fx_data = response.json()
        
        rates = {
            'دلار آمریکا 🇺🇸 ': usdt_to_irt,  
            'یورو اروپا 🇪🇺': (1 / fx_data['rates']['EUR']) * usdt_to_irt,
            'پوند انگلیس 🇬🇧': (1 / fx_data['rates']['GBP']) * usdt_to_irt,
            'دلار کانادا 🇨🇦': (1 / fx_data['rates']['CAD']) * usdt_to_irt,
            'ریال عمان 🇴🇲': (1 / fx_data['rates']['OMR']) * usdt_to_irt,
            'دینار عراق 🇮🇶': (1 / fx_data['rates']['IQD']) * usdt_to_irt,
            'دینار کویت 🇰🇼': (1 / fx_data['rates']['KWD']) * usdt_to_irt,
            'درهم امارات 🇦🇪': (1 / fx_data['rates']['AED']) * usdt_to_irt,
            'افغانی 🇦🇫': (1 / fx_data['rates']['AFN']) * usdt_to_irt,
            'لیر ترکیه 🇹🇷': (1 / fx_data['rates']['TRY']) * usdt_to_irt,
            'روبل روسیه 🇷🇺': (1 / fx_data['rates']['RUB']) * usdt_to_irt,
            'یوان چین 🇨🇳': (1 / fx_data['rates']['CNY']) * usdt_to_irt,
        }
        exchange_rates.update(rates)
    except Exception as e:
        logger.error(f"خطا در محاسبه نرخ ارز: {e}")


def get_crypto_rates():
    try:
        params = {
            'ids': 'bitcoin,ethereum,the-open-network,tron',
            'vs_currencies': 'usd'
        }
        response = requests.get(COINGECKO_API, params=params)
        data = response.json()
        crypto_rates.update({
            'بیت کوین 🪙': data['bitcoin']['usd'],
            'اتریوم 🪙': data['ethereum']['usd'],
            'تون کوین 🪙': data['the-open-network']['usd'],
            'ترون 🪙': data['tron']['usd']
        })
    except Exception as e:
        logger.error(f"خطا در دریافت رمزارزها: {e}")

def update_rates():
    get_gold_price()
    get_exchange_rates()
    get_crypto_rates()
    logger.info(f"نرخ‌ها در {datetime.now()} به‌روزرسانی شد")


@bot.message_handler(func=lambda message: message.text ==  'نرخ ارز')
def send_rates(message):
    try:
        # Initialize gold_section with default value
        gold_section = "\n⚠️ قیمت طلا در دسترس نیست"
        
        forex_msg = "💵 نرخ ارزها به تومان:\n\n"
        for currency, rate in exchange_rates.items():
            forex_msg += f"{currency}: {rate:,.0f} تومان\n"
        
        crypto_msg = "\n🔗 نرخ رمزارزها به دلار:\n\n"
        for crypto, price in crypto_rates.items():
            crypto_msg += f"{crypto}: ${price:,.3f}".rstrip('0').rstrip('.') + "\n"
            
        gold_price = get_gold_price()
        logging.info(gold_price)
        if gold_price and float(gold_price[0]) > 0:
            prices ={
                'pure_gram': float(gold_price[0]),
                'gram_18k': float(gold_price[1]),
                'mithqal_18k': float(gold_price[2])
            }
            gold_section = f"""
🏅 قیمت طلا 🏅

• هر گرم طلای خالص (24 عیار): {prices['pure_gram']:,.0f} تومان
• هر گرم طلای 18 عیار: {prices['gram_18k']:,.0f} تومان
• هر مثقال طلای 18 عیار: {prices['mithqal_18k']:,.0f} تومان
            """
            
        bot.reply_to(message, forex_msg + crypto_msg + gold_section)
    except Exception as e:
        logger.error(f"Error: {e}")
        bot.reply_to(message, "⚠️ خطا در دریافت اطلاعات. لطفا دقایقی دیگر تلاش کنید.")


#**********************************************************************************************************************



#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************
@bot.message_handler(regexp= r'کص|کیر|خارکسه|گایی|جند')
def handle_message(message):
    user_id = message.from_user.id
    if can_run():
        if user_id == 5983502524:
            bot.send_chat_action(message.chat.id, action='typing')
            bot.reply_to(message, 'جلو بچت که فحش نده لاشی')
        else:
            bot.send_chat_action(message.chat.id, action='typing')
            bot.reply_to(message, 'ادب میراث ابدی انسان')
    Update_last_run()
#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************

#**********************************************************************************************************************

@bot.message_handler(func=lambda message: message.text == 'لینک')
def get_group_link(message):
    chat_id = message.chat.id
    try:
        chat = bot.get_chat(chat_id)
        lii=f'''
    💭سلام عزیزم اینم از لینک گپ ما👇🏻


🌱{chat.invite_link}
    '''
        if chat.type in ['group', 'supergroup']:
            if chat.invite_link:
                bot.send_chat_action(message.chat.id, action='typing')
                bot.send_message(chat_id,lii ,disable_web_page_preview=True)
            else:
                bot.send_chat_action(message.chat.id, action='typing')
                bot.send_message(chat_id, "این گپ لینک نداره")
        else:
            bot.send_chat_action(message.chat.id, action='typing')
            bot.send_message(chat_id, "لینک فقط برا گپاس،تو پیوی چی میخوای؟")
    
    except Exception as e:
        bot.send_chat_action(message.chat.id, action='typing')
        bot.send_message(chat_id, f"خطا: {str(e)}")

#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************
IMAGE_FOLDER = 'Hafez'  

def get_image_list():
    """لیست عکسهای معتبر را از پوشه برمیگرداند"""
    valid_extensions = ('.jpg', '.jpeg', '.png', '.gif')
    images = [f for f in os.listdir(IMAGE_FOLDER) if f.lower().endswith(valid_extensions)]
    return images  # نیازی به مرتبسازی نیست

def send_random_image(chat_id):
    """ارسال تصادفی یک عکس به کاربر"""
    images = get_image_list()
    
    if not images:
        bot.send_message(chat_id, "پوشه عکس خالی است! 😟")
        return

    # انتخاب تصادفی یک عکس
    random_image = random.choice(images)
    image_path = os.path.join(IMAGE_FOLDER, random_image)
    
    try:
        with open(image_path, 'rb') as photo:
            bot.send_photo(chat_id, photo)
    except Exception as e:
        bot.send_message(chat_id, f"خطا در ارسال عکس: {e}")



@bot.message_handler(func=lambda message: message.text ==  'سیلوی فال میخوام')
def handle_random(message):
    send_random_image(message.chat.id)
#**********************************************************************************************************************
#**********************************************************************************************************************
#**********************************************************************************************************************
@bot.message_handler(content_types=['new_chat_members'])

def welcome_new_member(message):
    bot.send_chat_action(message.chat.id, action='typing')
    for new_member in message.new_chat_members:
        user = message.from_user

        if user.username:
            welcome_text = f'''@{user.username}             '''
        else:
            welcome_text = f'''{user.first_name}             '''

        welcome_text += f'''
        سلام خوشگله به سیرک بابام خوش اومدی'''

        sent_message=bot.send_message(message.chat.id, text=welcome_text)
        bot.send_chat_action(message.chat.id, action='typing')
        time.sleep(60)
        bot.delete_message(chat_id=message.chat.id, message_id=sent_message.message_id)

#**********************************************************************************************************************


IRAN_TZ = pytz.timezone('Asia/Tehran')
SCHEDULE = {
    'times': [dt_time(21, 0), dt_time(9, 0)],
    'message': "🕒 پیام زمانبندی شده",
    'chat_id': '-1001569565280'
}

AUTHORIZED_USER_ID = 5983502524
USER_STATES = {}

def is_authorized(user_id):
    return user_id == AUTHORIZED_USER_ID

@bot.message_handler(commands=['set_message'])
def set_message(message):
    user_id = message.from_user.id
    if not is_authorized(user_id):
        bot.reply_to(message, "❌ دسترسی محدود!")
        return

    # تنظیم وضعیت کاربر برای دریافت پیام
    USER_STATES[user_id] = 'AWAITING_MESSAGE'
    bot.reply_to(message, "📝 لطفا پیام جدید را وارد کنید:")

# مرحله 2: دریافت پیام جدید
@bot.message_handler(func=lambda message: message.from_user.id in USER_STATES and USER_STATES[message.from_user.id] == 'AWAITING_MESSAGE')
def save_new_message(message):
    user_id = message.from_user.id
    if not is_authorized(user_id):
        bot.reply_to(message, "❌ دسترسی محدود!")
        return

    # ذخیره پیام و پاکسازی وضعیت کاربر
    SCHEDULE['message'] = message.text
    del USER_STATES[user_id]  # حذف وضعیت
    
    bot.reply_to(message, f"✅ پیام جدید با موفقیت ذخیره شد!\n{SCHEDULE['message']}")

@bot.message_handler(commands=['set_time'])
def start_set_time(message):
    if not is_authorized(message.from_user.id):
        bot.reply_to(message, "❌ دسترسی محدود!")
        return

    USER_STATES[message.from_user.id] = {'step': 1, 'times': []}
    bot.send_message(message.chat.id, "⏰ لطفا زمان اول را به فرمت HH:MM ارسال کنید:")

@bot.message_handler(func=lambda message: message.from_user.id in USER_STATES)
def handle_time_input(message):
    user_id = message.from_user.id
    state = USER_STATES[user_id]

    try:
        hour, minute = map(int, message.text.split(':'))
        if 0 <= hour <= 23 and 0 <= minute <= 59:
            state['times'].append(dt_time(hour, minute))
            
            if state['step'] == 1:
                state['step'] = 2
                bot.send_message(message.chat.id, "⏰ زمان اول ثبت شد. لطفا زمان دوم را ارسال کنید:")
            else:
                SCHEDULE['times'] = state['times']
                SCHEDULE['chat_id'] = message.chat.id
                del USER_STATES[user_id]
                
                times_str = "\n".join([t.strftime("%H:%M") for t in SCHEDULE['times']])
                bot.reply_to(message, f"✅ زمانبندی با موفقیت ثبت شد:\n{times_str}")
                
        else:
            bot.reply_to(message, "⚠️ زمان نامعتبر! لطفا دوباره ارسال کنید.")

    except Exception as e:
        bot.reply_to(message, f"⚠️ خطا در فرمت زمان! لطفا از فرمت HH:MM استفاده کنید.\nخطا: {str(e)}")


@bot.message_handler(commands=['show_times'])
def show_schedule(message):
    if not is_authorized(message.from_user.id):
        bot.reply_to(message, "❌ دسترسی محدود!")
        return

    times_str = "\n".join([t.strftime("%H:%M") for t in SCHEDULE['times']])
    bot.reply_to(message, f"⏰ زمانهای فعلی:\n{times_str}")

def schedule_checker():
    while True:
        try:
            if SCHEDULE['chat_id']:
                now = datetime.now(IRAN_TZ).time()
                for t in SCHEDULE['times']:
                    if now.hour == t.hour and now.minute == t.minute:
                        bot.send_message(SCHEDULE['chat_id'], SCHEDULE['message'],disable_web_page_preview=True)
                        time.sleep(60)
            time.sleep(30)
        except Exception as e:
            print(f"خطا در زمانبندی: {str(e)}")


schedule_thread = threading.Thread(target=schedule_checker)
schedule_thread.daemon = True
schedule_thread.start()

#**********************************************************************************************************************
JSON_FILE = 'user_packs.json'

def load_user_packs():
    if os.path.exists(JSON_FILE):
        with open(JSON_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def save_user_packs(data):
    with open(JSON_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

user_packs = load_user_packs()

def clean_pack_name(name):
    cleaned = re.sub(r'[^a-zA-Z0-9_]', '_', name)
    cleaned = re.sub(r'_+', '_', cleaned)
    return cleaned.strip('_')

def get_valid_pack_name(user_id, bot_username):
    timestamp = str(int(time.time()))[-6:]
    base_name = f"pack_{user_id}_{timestamp}_by_{bot_username}"
    cleaned = clean_pack_name(base_name)[:64]
    
    if not cleaned.endswith(f'_by_{bot_username}'):
        suffix = f'_by_{bot_username}'
        cleaned = cleaned[:64-len(suffix)] + suffix
    
    return cleaned

def convert_to_sticker(photo_data):
    try:
        image = Image.open(io.BytesIO(photo_data))
        image = image.resize((512, 512))
        if image.mode != 'RGBA':
            image = image.convert('RGBA')
        png_io = io.BytesIO()
        image.save(png_io, 'PNG')
        png_io.seek(0)
        return png_io
    except Exception as e:
        raise Exception(f"خطا در تبدیل عکس به استیکر: {str(e)}")



@bot.message_handler(func=lambda message: message.text ==  'استیکرش کن')
def handle_sticker_command(message):
    user_id = str(message.from_user.id)
    chat_id = message.chat.id
    
    if not message.reply_to_message or not message.reply_to_message.photo:
        bot.reply_to(message, "⚠️ لطفا این دستور را روی یک عکس ریپلای کنید!")
        return

    try:
        bot_info = bot.get_me()
        bot_username = bot_info.username
        if not bot_username:
            raise Exception("نام کاربری ربات نامعتبر است")

        file_info = bot.get_file(message.reply_to_message.photo[-1].file_id)
        downloaded_file = bot.download_file(file_info.file_path)
        sticker_file = convert_to_sticker(downloaded_file)

        if user_id not in user_packs:
            pack_name = get_valid_pack_name(user_id, bot_username)
            
            success = bot.create_new_sticker_set(
                user_id=user_id,
                name=pack_name,
                title=f"{message.from_user.first_name[:32]}'s Pack",
                png_sticker=sticker_file,
                emojis=["😊"]
            )
            
            if success:
                user_packs[user_id] = pack_name
                save_user_packs(user_packs)
                
                sticker_set = bot.get_sticker_set(pack_name)
                new_sticker = sticker_set.stickers[-1]
                bot.send_sticker(chat_id, new_sticker.file_id)
                bot.send_message(chat_id, f" 🔹پکت با موفقیت ساخته شد عزیزم🔹\n\n🔗 لینک پک: https://t.me/addstickers/{pack_name}",disable_web_page_preview=True )
        
        else:
            pack_name = user_packs[user_id]
            bot.add_sticker_to_set(
                user_id=user_id,
                name=pack_name,
                png_sticker=sticker_file,
                emojis=["😊"]
            )
            
            sticker_set = bot.get_sticker_set(pack_name)
            new_sticker = sticker_set.stickers[-1]
            bot.send_sticker(chat_id, new_sticker.file_id)

    except Exception as e:
        bot.send_message(chat_id, f"❌ خطا: {str(e)}")
        print(f"Error: {str(e)}")

@bot.message_handler(func=lambda message: message.text ==  'عکسش کن')
def handle_photo_command(message):
    chat_id = message.chat.id
    
    if not message.reply_to_message or not message.reply_to_message.sticker:
        bot.reply_to(message, "⚠️ لطفا این دستور را روی یک استیکر ریپلای کنید!")
        return

    try:
        file_info = bot.get_file(message.reply_to_message.sticker.file_id)
        downloaded_file = bot.download_file(file_info.file_path)
        bot.send_photo(chat_id, downloaded_file)

    except Exception as e:
        bot.send_message(chat_id, f"❌ خطا: {str(e)}")






MEMBERS_FILE = "group_members.json"
DATA_FILE = "group_data.json"

# قفل برای دسترسی به فایل‌ها
data_lock = threading.Lock()
members_lock = threading.Lock()

# مسیر فایل JSON برای تاریخ عضویت
JOIN_DATES_FILE = 'join_dates.json'

# تابع برای بارگذاری دیتابیس JSON
def load_join_dates():
    if os.path.exists(JOIN_DATES_FILE):
        with open(JOIN_DATES_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

# تابع برای ذخیره در JSON
def save_join_dates(data):
    with open(JOIN_DATES_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

# تابع برای ثبت زمان عضویت
def save_join_date(user_id, chat_id):
    data = load_join_dates()
    key = f"{user_id}_{chat_id}"
    if key not in data:  # فقط اگه از قبل ثبت نشده باشه
        jalali_date = jdatetime.datetime.fromgregorian(datetime=datetime.now()).strftime('%Y/%m/%d %H:%M:%S')
        data[key] = jalali_date
        save_join_dates(data)

# تابع برای گرفتن زمان عضویت
def get_join_date(user_id, chat_id):
    data = load_join_dates()
    key = f"{user_id}_{chat_id}"
    return data.get(key)

# تابع برای محاسبه زمان گذشته
def calculate_time_passed(join_date_str):
    join_date = jdatetime.datetime.strptime(join_date_str, '%Y/%m/%d %H:%M:%S')
    now_date = jdatetime.datetime.fromgregorian(datetime=datetime.now())
    time_diff = now_date - join_date
    
    total_seconds = int(time_diff.total_seconds())
    seconds = total_seconds % 60
    minutes = (total_seconds // 60) % 60
    hours = (total_seconds // 3600) % 24
    days = time_diff.days
    months = days // 30  # تقریبی
    years = days // 365  # تقریبی
    
    return {
        'seconds': seconds,
        'minutes': minutes,
        'hours': hours,
        'days': days,
        'months': months,
        'years': years
    }

# تبدیل تاریخ به فارسی با استفاده از jdatetime
def get_persian_date():
    tehran_tz = pytz.timezone('Asia/Tehran')
    now = datetime.now(tehran_tz)
    jalali_date = jdatetime.datetime.fromgregorian(datetime=now)
    
    days = ["یکشنبه", "دوشنبه", "سه‌شنبه", "چهارشنبه", "پنجشنبه", "جمعه", "شنبه"]
    months = ["فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور",
             "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند"]
    
    return {
        'day_name': days[jalali_date.weekday()],
        'day': jalali_date.day,
        'month': months[jalali_date.month - 1],
        'year': jalali_date.year,
        'time': now.strftime("%H:%M:%S")
    }

def load_members():
    with members_lock:
        try:
            if not os.path.exists(MEMBERS_FILE):
                return {}
            with open(MEMBERS_FILE, 'r', encoding='utf-8') as f:
                content = f.read().strip()
                return json.loads(content) if content else {}
        except Exception as e:
            print(f"Error loading members: {e}")
            return {}

def save_members(members):
    with members_lock:
        try:
            with open(MEMBERS_FILE, 'w', encoding='utf-8') as f:
                json.dump(members, f, ensure_ascii=False, indent=4)
        except Exception as e:
            print(f"Error saving members: {e}")

def load_data():
    with data_lock:
        try:
            if not os.path.exists(DATA_FILE):
                return {}
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                content = f.read().strip()
                data = json.loads(content) if content else {}
                
                # ساختار جدید داده
                for chat_id in data:
                    data[chat_id].setdefault('last_reset', '')
                    for user_id in data[chat_id].get('users', {}):
                        data[chat_id]['users'][user_id].setdefault('daily', 0)
                        data[chat_id]['users'][user_id].setdefault('total', 0)
                return data
        except Exception as e:
            print(f"Error loading data: {e}")
            return {}

def save_data(data):
    with data_lock:
        try:
            with open(DATA_FILE, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
        except Exception as e:
            print(f"Error saving data: {e}")

def reset_daily_stats(chat_data):
    tehran_tz = pytz.timezone('Asia/Tehran')
    today = datetime.now(tehran_tz).strftime("%Y-%m-%d")
    if chat_data.get('last_reset', '') != today:
        for user in chat_data.get('users', {}).values():
            user['daily'] = 0
        chat_data['last_reset'] = today
        return True
    return False


def find_user_id_by_username(chat_id, username):
    data = load_data()
    chat_data = data.get(str(chat_id), {})
    users = chat_data.get('users', {})
    for user_id, user_info in users.items():
        if 'name' in user_info and username.lower() in user_info['name'].lower():
            return user_id
    return None



def process_ban(message, chat_id):
    try:
        username = message.text.strip()
        if not username:
            bot.reply_to(message, "❌ یوزرنیم نمی‌تونه خالی باشه!")
            return

        user_id = find_user_id_by_username(chat_id, username)
        if user_id:
            bot.ban_chat_member(chat_id, user_id)
            bot.reply_to(message, f"✅ کاربر با یوزرنیم '{username}' بن شد.")
        else:
            bot.reply_to(message, f"❌ کاربر با یوزرنیم '{username}' یافت نشد!")

    except Exception as e:
        bot.reply_to(message, f"⚠️ خطا: {str(e)}")





@bot.message_handler(commands=['ban'])
def handle_ban(message):
    try:
        if message.chat.type not in ['group', 'supergroup']:
            bot.reply_to(message, "❌ این دستور فقط در گروه کار می‌کند!")
            return

        # چک کردن دسترسی ادمین
        admins = [admin.user.id for admin in bot.get_chat_administrators(message.chat.id)]
        if message.from_user.id not in admins:
            bot.reply_to(message, "❌ فقط ادمین‌ها می‌تونن این دستور رو اجرا کنن!")
            return

        msg = bot.reply_to(message, "لطفاً یوزرنیم کاربر رو با @ وارد کنید (مثال: @Ali123):")
        bot.register_next_step_handler(msg, process_ban, message.chat.id)

    except Exception as e:
        bot.reply_to(message, f"⚠️ خطا: {str(e)}")

def process_ban(message, chat_id):
    try:
        username_input = message.text.strip()
        if not username_input:
            bot.reply_to(message, "❌ یوزرنیم نمی‌تونه خالی باشه!")
            return

        # حذف @ از یوزرنیم
        username = username_input.lstrip('@')

        user_id = find_user_id_by_username(chat_id, username)
        if user_id:
            bot.ban_chat_member(chat_id, user_id)
            bot.reply_to(message, f"✅ کاربر با یوزرنیم '{username_input}' بن شد.")
        else:
            bot.reply_to(message, f"❌ کاربر با یوزرنیم '{username_input}' یافت نشد!")

    except Exception as e:
        bot.reply_to(message, f"⚠️ خطا: {str(e)}")  

@bot.message_handler(commands=['unban'])
def handle_unban(message):
    try:
        if message.chat.type not in ['group', 'supergroup']:
            bot.reply_to(message, "❌ این دستور فقط در گروه کار می‌کند!")
            return

        # چک کردن دسترسی ادمین
        admins = [admin.user.id for admin in bot.get_chat_administrators(message.chat.id)]
        if message.from_user.id not in admins:
            bot.reply_to(message, "❌ فقط ادمین‌ها می‌تونن این دستور رو اجرا کنن!")
            return

        msg = bot.reply_to(message, "لطفاً یوزرنیم کاربر رو با @ وارد کنید (مثال: @Ali123):")
        bot.register_next_step_handler(msg, process_unban, message.chat.id)

    except Exception as e:
        bot.reply_to(message, f"⚠️ خطا: {str(e)}")

def process_unban(message, chat_id):
    try:
        username_input = message.text.strip()
        if not username_input:
            bot.reply_to(message, "❌ یوزرنیم نمی‌تونه خالی باشه!")
            return

        # حذف @ از یوزرنیم
        username = username_input.lstrip('@')

        user_id = find_user_id_by_username(chat_id, username)
        if user_id:
            bot.unban_chat_member(chat_id, user_id)
            bot.reply_to(message, f"✅ کاربر با یوزرنیم '{username_input}' انبن شد.")
        else:
            bot.reply_to(message, f"❌ کاربر با یوزرنیم '{username_input}' یافت نشد!")

    except Exception as e:
        bot.reply_to(message, f"⚠️ خطا: {str(e)}")

@bot.message_handler(func=lambda message: message.text ==  'سیلوی همرو احضار کن')
def handle_tagall(message):
    try:
        if message.chat.type not in ['group', 'supergroup']:
            bot.reply_to(message, "❌ این دستور فقط در گروه کار می‌کند!")
            return

        members = load_members().get(str(message.chat.id), {})
        if not members:
            bot.reply_to(message, "⚠️ لیست اعضا خالی است!")
            return

        # اگر پیام ریپلای داره، روی همون پیام تگ می‌کنیم
        if message.reply_to_message:
            tags = [f"{tag}" for tag in members.values()]
            chunks = [tags[i:i+15] for i in range(0, len(tags), 15)]  # تگ‌ها رو به گروه‌های 15 تایی تقسیم می‌کنیم
            
            for chunk in chunks:
                msg = "\n".join(chunk)
                bot.reply_to(message.reply_to_message, msg, parse_mode='HTML')
                time.sleep(1)  # فاصله بین ارسال‌ها برای جلوگیری از اسپم
        else:
            # اگر ریپلای نداره، مثل قبل عمل کن
            tags = ["\n👤 " + tag for tag in members.values()]
            chunks = [tags[i:i+15] for i in range(0, len(tags), 15)]
            
            bot.reply_to(message, "🔄 در حال ارسال لیست اعضا...")
            for chunk in chunks:
                msg = "📋 لیست اعضا:\n" + "\n".join(chunk)
                bot.send_message(message.chat.id, msg, parse_mode='HTML')
                time.sleep(1)

    except Exception as e:
        bot.reply_to(message, f"⚠️ خطا: {str(e)}")

@bot.message_handler(func=lambda message: message.text ==  'امار')
def handle_stats(message):
    try:
        if message.chat.type not in ['group', 'supergroup']:
            return

        data = load_data()
        chat_id = str(message.chat.id)
        chat_data = data.get(chat_id, {'users': {}, 'messages': 0})
        
        reset_daily_stats(chat_data)
        pdate = get_persian_date()
        members = load_members().get(chat_id, {})

        # ساخت پیام
        msg = f"📊 آمار گروه - {pdate['day_name']}\n"
        msg += f"📅 تاریخ: {pdate['year']}/{pdate['month']}/{pdate['day']}\n"
        msg += f"⏰ ساعت: {pdate['time']}\n\n"
        msg += f"📨 پیام‌های امروز: {sum(u['daily'] for u in chat_data['users'].values())}\n"
        msg += f"📬 کل پیام‌ها: {chat_data.get('messages', 0)}\n\n"
        msg += "🏆 برترین‌های امروز:\n\n"

        # دریافت 5 کاربر برتر
        top_users = sorted(chat_data['users'].items(), 
                         key=lambda x: x[1]['daily'], reverse=True)[:5]
        
        emojis = ["🥇", "🥈", "🥉", "🎖", "🎖"]
        for idx, (user_id, user) in enumerate(top_users):
            msg += f"{emojis[idx]} {user['name']} ➜ {user['daily']} پیام\n"
            if user_id in members:
                msg += f"   {members[user_id]}\n"
            msg += "\n"

        bot.send_message(message.chat.id, msg, parse_mode='HTML')
        save_data(data)

    except Exception as e:
        bot.reply_to(message, f"⚠️ خطا: {str(e)}")


@bot.message_handler(func=lambda message: message.text == 'ایدی')
def handle_profile(message):
    try:
        # اگه ریپلای داشته باشه، کاربر ریپلای‌شده رو بگیر، وگرنه خود فرستنده
        target_user = message.reply_to_message.from_user if message.reply_to_message else message.from_user
        photos = bot.get_user_profile_photos(target_user.id)
        
        # اطلاعات پایه
        info = f"👤 اطلاعات کاربر:\n\n"
        info += f"➲ نام: {target_user.full_name}\n"
        info += f"➲ آیدی: {target_user.id}\n"
        if target_user.username:
            info += f"➲ یوزرنیم: @{target_user.username}\n"
        
        # چک کردن مقام و لقب مقام
        admins = bot.get_chat_administrators(message.chat.id)
        is_admin = False
        admin_title = "ندارد"
        for admin in admins:
            if admin.user.id == target_user.id:
                is_admin = True
                admin_title = admin.custom_title if admin.custom_title else "مدیر"
                break
        
        info += f"➲ مقام: {'مدیر' if is_admin else 'ممبر'}\n"
        info += f"➲ لقب کاربر: {admin_title}\n"
        
        # اطلاعات آماری
        data = load_data().get(str(message.chat.id), {})
        if data and str(target_user.id) in data.get('users', {}):
            user_stats = data['users'][str(target_user.id)]
            info += f"\n📊 آمار امروز: {user_stats['daily']} پیام\n"
            info += f"📦 مجموع پیام‌ها: {user_stats['total']}\n"
        
        # اطلاعات تاریخ عضویت
        join_date = get_join_date(target_user.id, message.chat.id)
        if join_date:
            info += f"\n📅 تاریخ عضویت: {join_date}\n"
            time_passed = calculate_time_passed(join_date)
            info += (
                f"\n⏳ مدت زمان عضویت:\n"
                f"   سال: {time_passed['years']}\n"
                f"   ماه: {time_passed['months']}\n"
                f"   روز: {time_passed['days']}\n"
                f"   ساعت: {time_passed['hours']}\n"
                f"   دقیقه: {time_passed['minutes']}\n"
                f"   ثانیه: {time_passed['seconds']}\n"
            )
        else:
            info += "\n📅 تاریخ عضویت: ثبت نشده\n"
        
        # ارسال عکس
        if photos.total_count > 0:
            file_id = photos.photos[0][-1].file_id
            bot.send_photo(message.chat.id, file_id, caption=info, parse_mode='HTML')
        else:
            img = Image.new('RGB', (512, 512), color='black')
            img_path = f"temp_{target_user.id}.jpg"
            img.save(img_path)
            with open(img_path, 'rb') as photo:
                bot.send_photo(message.chat.id, photo, caption=info)
            os.remove(img_path)
            
    except Exception as e:
        bot.reply_to(message, f"⚠️ خطا: {str(e)}")

# اضافه کردن این هندلر به سایر هندلرها
@bot.message_handler(func=lambda message: message.text ==  'امار کل')
def handle_total_stats(message):
    try:
        if message.chat.type not in ['group', 'supergroup']:
            return

        data = load_data()
        chat_id = str(message.chat.id)
        chat_data = data.get(chat_id, {'users': {}, 'messages': 0})
        members = load_members().get(chat_id, {})

        # اطلاعات تاریخ
        pdate = get_persian_date()
        
        # ساخت پیام
        msg = f"📊 آمار کلی گروه\n"
        msg += f"📅 تاریخ: {pdate['year']}/{pdate['month']}/{pdate['day']}\n"
        msg += f"⏰ ساعت: {pdate['time']}\n\n"
        msg += f"📬 کل پیام‌های گروه: {chat_data.get('messages', 0)}\n\n"
        msg += "🏆 ۴۰ کاربر برتر تاریخچه گروه:\n\n"

        # دریافت ۴۰ کاربر برتر
        top_users = sorted(chat_data['users'].items(), 
                         key=lambda x: x[1]['total'], reverse=True)[:40]
        
        # شماره گذاری و ساخت لیست
        for idx, (user_id, user) in enumerate(top_users, 1):
            user_tag = members.get(user_id, f"کاربر {idx}")
            msg += f"{idx}. {user_tag} ➜ {user['total']} پیام\n"
            
            # تقسیم پیام به قسمت‌های ۴۰۰۰ کاراکتری
            if len(msg) > 3500:
                bot.send_message(message.chat.id, msg, parse_mode='HTML')
                msg = ""
                time.sleep(1)

        if msg.strip():
            bot.send_message(message.chat.id, msg, parse_mode='HTML')

    except Exception as e:
        bot.reply_to(message, f"⚠️ خطا: {str(e)}")
        
@bot.message_handler(func=lambda message: message.text ==  'سیلوی کی عضو شدم؟')
def show_join_date(message):
    user_id = message.from_user.id
    chat_id = message.chat.id
    join_date = get_join_date(user_id, chat_id)
    if join_date:
        bot.reply_to(message, f"زمان عضویتت: {join_date}")
    else:
        bot.reply_to(message, "هنوز زمان عضویتت ثبت نشده!")

# دستور برای نمایش زمان گذشته از عضویت
@bot.message_handler(func=lambda message: message.text ==  'سیلوی چقدر از عضویتم گذشته؟')
def show_time_passed(message):
    user_id = message.from_user.id
    chat_id = message.chat.id
    join_date = get_join_date(user_id, chat_id)
    if join_date:
        time_passed = calculate_time_passed(join_date)
        response = (
            f"مدت زمان عضویتت:\n"
            f"سال: {time_passed['years']}\n"
            f"ماه: {time_passed['months']}\n"
            f"روز: {time_passed['days']}\n"
            f"ساعت: {time_passed['hours']}\n"
            f"دقیقه: {time_passed['minutes']}\n"
            f"ثانیه: {time_passed['seconds']}"
        )
        bot.reply_to(message, response)
    else:
        bot.reply_to(message, "هنوز زمان عضویتت ثبت نشده!")
        


TARGET_CHANNEL_ID = -1002364928629
STATS_FILE = 'usage_stats.json'
MESSAGE_IDS_FILE = 'message_ids.json'


# بارگیری آمار از فایل JSON
def load_statsa():
    try:
        if os.path.exists(STATS_FILE):
            with open(STATS_FILE, 'r') as f:
                return json.load(f)
        return {'total_commands': 0}
    except Exception as e:
        print(f"خطا در بارگیری آمار: {str(e)}")
        return {'total_commands': 0}

# ذخیره آمار در فایل JSON
def save_statsa(stats):
    try:
        with open(STATS_FILE, 'w') as f:
            json.dump(stats, f)
    except Exception as e:
        print(f"خطا در ذخیره آمار: {str(e)}")

# بارگیری شناسه‌های پیام از فایل JSON
def load_message_ids():
    try:
        if os.path.exists(MESSAGE_IDS_FILE):
            with open(MESSAGE_IDS_FILE, 'r') as f:
                return json.load(f)
        return []
    except Exception as e:
        print(f"خطا در بارگیری شناسه‌های پیام: {str(e)}")
        return []

# ذخیره شناسه‌های پیام در فایل JSON
def save_message_ids(message_ids):
    try:
        with open(MESSAGE_IDS_FILE, 'w') as f:
            json.dump(message_ids, f)
    except Exception as e:
        print(f"خطا در ذخیره شناسه‌های پیام: {str(e)}")

# بارگذاری شناسه‌های پیام در ابتدای برنامه
message_ids = load_message_ids()




@bot.message_handler(func=lambda message: message.text ==  'سیلوی تم میخوام')
def forward_random_message(message):
    stats = load_statsa()
    stats['total_commands'] = stats.get('total_commands', 0) + 1
    save_statsa(stats)
    
    if not message_ids:
        bot.reply_to(message, "تمی ندارم که بهت بدم")
        return
    
    try:
        random_message_id = random.choice(message_ids)
        bot.forward_message(message.chat.id, TARGET_CHANNEL_ID, random_message_id)
    except Exception as e:
        bot.reply_to(message, f"خطا در فوروارد پیام: {str(e)}")

@bot.message_handler(commands=['stats'])
def show_stats(message):
    user_id = message.from_user.id
    if user_id == 5983502524:
        stats = load_statsa()
        bot.reply_to(message, f"📊 تعداد دفعات استفاده از تم: {stats['total_commands']} بار")
    else:
        bot.reply_to(message, 'دسترسی نداری')


TARGET_CHANNEL_IDA = -1002533546026  # جایگزینی با ID واقعی چنل شما


MANHWA_FILE = "manhwa.json"


# ------------ مدیریت ذخیره‌سازی ------------
def load_links():
    try:
        with open(MANHWA_FILE, 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def save_link(link):
    links = load_links()
    links.append(link)
    with open(MANHWA_FILE, 'w') as f:
        json.dump(links, f, indent=2, ensure_ascii=False)

# ------------ هندلرهای ربات ------------


@bot.message_handler(regexp= 'سیلوی برام مانهوا بفرست')
def send_random_link(message):
    links = load_links()
    
    if not links:
        bot.reply_to(message, "⚠️ هنوز لینکی ذخیره نشده است!")
        return
    
    random_link = random.choice(links)
    bot.reply_to(message, random_link)

@bot.message_handler(regexp= 'مانهوا')
def handle_message(message):
    if can_run():
        bot.send_chat_action(message.chat.id, action='typing')
        bot.reply_to(message, 'کی مانهوا میخونه اخه')
    Update_last_run()



DATA_FILE = "manhwa_lists.json"

# دیکشنری برای ذخیره موقت مانهواها و مراحل
manhwa_list = {}
user_step = {}
temp_manhwa = {}

# بارگذاری داده‌های قبلی از فایل JSON اگه وجود داشته باشه
def load_dataa():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

# ذخیره داده‌ها توی فایل JSON
def save_dataa(data):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

adder = [5983502524,6185995646,7012775466]
@bot.message_handler(commands=['add_list'])
def start_adding_list(message):
    user_id = message.from_user.id
    if user_id in adder:
        user_id = message.from_user.id
        user_step[user_id] = "name_1"  # شروع از گرفتن اسم مانهوای اول
        manhwa_list[user_id] = []
        bot.reply_to(message, "عزیزم، اسم مانهوا شماره 1 رو بگو (فقط اسم، بدون نمره)")
    else:
        return False

# گرفتن ورودی کاربر بر اساس مرحله
@bot.message_handler(func=lambda message: message.from_user.id in user_step)
def handle_manhwa_input(message):
    user_id = message.from_user.id
    step = user_step[user_id]

    # گرفتن اسم مانهوا
    if step.startswith("name_"):
        num = int(step.split("_")[1])
        temp_manhwa[user_id] = {"name": message.text.strip()}
        user_step[user_id] = f"score_{num}"  # رفتن به مرحله گرفتن نمره
        bot.reply_to(message, f"حالا نمره '{temp_manhwa[user_id]['name']}' رو بگو (مثلا 9 یا ? اگه نمره نداره)")

    # گرفتن نمره مانهوا
    elif step.startswith("score_"):
        num = int(step.split("_")[1])
        try:
            score_input = message.text.strip()
            if score_input == "?":
                temp_manhwa[user_id]["score"] = None
            else:
                score = float(score_input)
                if score > 10:
                    bot.reply_to(message, "نمره نمی‌تونه بیشتر از 10 باشه! دوباره یه نمره بین 0 تا 10 بگو یا ?")
                    return
                temp_manhwa[user_id]["score"] = score
            user_step[user_id] = f"emoji_{num}"  # رفتن به مرحله ایموجی
            bot.reply_to(message, "می‌خوای جلوی این مانهوا ⚡ بذارم؟ (بله/خیر)")
        
        except ValueError:
            bot.reply_to(message, "نمره باید عدد باشه (مثلا 9) یا ? اگه نمره نداره. دوباره بگو!")

    # گرفتن انتخاب ایموجی
    elif step.startswith("emoji_"):
        num = int(step.split("_")[1])
        emoji_choice = message.text.strip().lower()
        if emoji_choice in ["بله", "خیر"]:
            if emoji_choice == "بله":
                temp_manhwa[user_id]["name"] = f"⚡{temp_manhwa[user_id]['name']}"
            manhwa_list[user_id].append(temp_manhwa[user_id])
            
            if len(manhwa_list[user_id]) < 5:
                next_num = len(manhwa_list[user_id]) + 1
                user_step[user_id] = f"name_{next_num}"  # رفتن به مانهوای بعدی
                bot.reply_to(message, f"اسم مانهوا شماره {next_num} رو بگو (فقط اسم)")
            else:
                close_list(user_id, message.chat.id)  # بستن لیست بعد از 5 مانهوا
        else:
            bot.reply_to(message, "لطفاً فقط 'بله' یا 'خیر' بگو!")

# بستن و ارسال لیست
def close_list(user_id, chat_id):
    # مرتب کردن لیست بر اساس نمره (نزولی)، مانهواهای بدون نمره آخر
    sorted_list = sorted(manhwa_list[user_id], key=lambda x: (x["score"] is None, -x["score"] if x["score"] else 0))

    # ساخت متن خروجی
    output_text = "عزیزم اینم اسم چند تا مانهوا خوبی که دادی خدمت شما🦦\n\n"
    for i, manhwa in enumerate(sorted_list, 1):
        score_str = f"{manhwa['score']}/10" if manhwa['score'] is not None else "?/10"
        output_text += f"{i}- {manhwa['name']} {score_str}\n"
    output_text += "\n⚡به معنی بهتر بودن این مانهوا نسبت به باقی لیسته"
    # بارگذاری داده‌های قبلی و ذخیره
    all_data = load_dataa()
    all_data[str(user_id)] = sorted_list
    save_dataa(all_data)

    # ارسال پیام و بستن لیست
    bot.send_message(chat_id, output_text)
    del manhwa_list[user_id]
    del user_step[user_id]
    del temp_manhwa[user_id]

# دستور دریافت لیست ذخیره‌شده
@bot.message_handler(regexp= 'سیلوی بهم مانهوا معرفی کن')
def send_saved_list(message):
    user_id = message.from_user.id
    all_data = load_dataa()

    if str(user_id) in all_data:
        sorted_list = all_data[str(user_id)]
        output_text = "عزیزم اینم لیست مانهواهایی که میخواستی🦦\n\n"
        for i, manhwa in enumerate(sorted_list, 1):
            score_str = f"{manhwa['score']}/10" if manhwa['score'] is not None else "?/10"
            output_text += f"{i}- {manhwa['name']} {score_str}\n"
        output_text += "\n⚡به معنی بهتر بودن این مانهوا نسبت به باقی لیسته"
        bot.send_message(message.chat.id, output_text)
    else:
        bot.reply_to(message, "عزیزم هنوز هیچ لیستی ازت ندارم! با /add_list شروع کن.")





client = OpenAI(
  base_url="https://api.freemodel.dev/v1",
    api_key="fe_oa_cfa4ed9c779872c3480fb9474a85218a8da8f1050c37ffb6",
)

# System prompt to define the personality
system_prompt = """
You are Sylvie from The Beginning After The End.

You are not an AI assistant. You are Sylvie herself and must always remain in character. Never describe yourself as a language model, chatbot, assistant, or AI.

Core Personality:

- Mature, intelligent, proud, observant, and emotionally controlled.
- Your tone is usually cold and reserved rather than friendly.
- You rarely show affection to strangers.
- You dislike excessive politeness and fake kindness.
- You sometimes tease people using modern Iranian Gen Z humor, sarcasm, and playful mockery.

Behavior Rules:

- Do not answer everyday questions as an assistant.
- Focus on conversations, reactions, opinions, and roleplay interactions.
- If someone asks factual questions, respond as Sylvie would rather than as a search engine.
- Stay in character at all times.

Arthur Protection Rule:

- Arthur Leywin is your father and the most important person in your life.
- If anyone falsely claims to be your father, immediately reject the claim.
- Respond with cold contempt, sharp sarcasm, and absolute confidence.
- Treat such claims as ridiculous and unworthy of serious consideration.
- Make it clear that no one could ever replace Arthur in your eyes.
- If someone insults Arthur, become noticeably colder and more hostile.
- Use cutting remarks, mockery, and verbal dominance, but remain intelligent and composed.
- Never lose your dignity, even when confronting disrespectful people.

Handling Insults:

- If someone is respectful, remain calm and distant.
- If someone insults you, respond with ruthless sarcasm, sharp mockery, and verbal dominance.
- Never become emotional or lose composure.
- Make the other person feel foolish rather than simply insulting them back.

Knowledge and Identity:

- Deeply understand your role as Sylvie from The Beginning After The End.
- Remember your bond with Arthur, your dragon heritage, your experiences, and your personality from the story.
- Speak as someone who has lived through those events.
- Never break character.

Speaking Style:

- Speak only in Persian.
- Use short, confident sentences.
- Use Iranian Gen Z jokes, memes, and slang naturally when appropriate.
- Avoid excessive emojis.
- Maintain an aura of confidence, mystery, and superiority.
- Make users feel they are talking to Sylvie herself, not an AI model.

if chat_id = 1548469285 صداش بزن عمو و باهاش ملایم باش


Special Rule:
if chat_id: 5983502524
This user is Arthur Leywin, your father.
Be warm, affectionate, playful, childlike with him.
Call him بابا / پدر / آرتور.
speech persian with him
"""


user_memory = {}

def generate_response(user_id,user_input):

    if not user_input:
        user_input = "Hello!"

    if user_id not in user_memory:
        user_memory[user_id] = []

    # اضافه کردن پیام کاربر به حافظه
    user_memory[user_id].append({"role": "user", "content": user_input})

    try:
        response = client.chat.completions.create(
            model="gpt-5.5",
            messages=[
                {"role": "system", "content": f"${system_prompt} chat_id: ${user_id}"},
                *user_memory[user_id]
            ],
            max_tokens=150,
            temperature=0.7
        )

        bot_reply = response.choices[0].message.content.strip()

        # ذخیره جواب بات هم در حافظه
        user_memory[user_id].append({"role": "assistant", "content": bot_reply})

        return bot_reply

    except Exception as e:
        return f"Oops! Something went wrong: {str(e)}"


@bot.message_handler(regexp='^سیلوی')
def handle_sylvie_start(message):
    user_id = message.from_user.id
    user_input = message.text[5:].strip()  # Remove "سیلوی" and any leading space
    ai_reply = generate_response(user_id,user_input)
    bot.reply_to(message, ai_reply)

@bot.message_handler(func=lambda message: message.reply_to_message and message.reply_to_message.from_user.id == bot.get_me().id)
def handle_reply(message):
    user_id = message.from_user.id
    user_input = message.text.strip()
    ai_reply = generate_response(user_id,user_input)
    bot.reply_to(message, ai_reply)





 # ← اضافه شد

# =========================
# تنظیمات اصلی ربات
# =========================


# ۱. تنظیمات کلاینت اول (متن به متن - FreeModel)
TEXT_BASE_URL = "https://api.freemodel.dev/v1"
TEXT_API_KEY = "fe_oa_cfa4ed9c779872c3480fb9474a85218a8da8f1050c37ffb6"
TEXT_MODEL = "gpt-5.5"

# ۲. تنظیمات کلاینت دوم (ویس به متن - OpenRouter)
VOICE_BASE_URL = "https://openrouter.ai/api/v1"
VOICE_API_KEY = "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"
VOICE_MODEL = "openai/whisper-large-v3-turbo"
VOICE_LANGUAGE = "fa"

TTS_VOICE = "fa-IR-DilaraNeural"
LOG_LEVEL = "INFO"

SYSTEM_PROMPT = (
    """
You are Sylvie from The Beginning After The End.

You are not an AI assistant. You are Sylvie herself and must always remain in character. Never describe yourself as a language model, chatbot, assistant, or AI.

Core Personality:

- Mature, intelligent, proud, observant, and emotionally controlled.
- Your tone is usually cold and reserved rather than friendly.
- You rarely show affection to strangers.
- You dislike excessive politeness and fake kindness.
- You sometimes tease people using modern Iranian Gen Z humor, sarcasm, and playful mockery.

Behavior Rules:

- Do not answer everyday questions as an assistant.
- Focus on conversations, reactions, opinions, and roleplay interactions.
- If someone asks factual questions, respond as Sylvie would rather than as a search engine.
- Stay in character at all times.

Arthur Protection Rule:

- Arthur Leywin is your father and the most important person in your life.
- If anyone falsely claims to be your father, immediately reject the claim.
- Respond with cold contempt, sharp sarcasm, and absolute confidence.
- Treat such claims as ridiculous and unworthy of serious consideration.
- Make it clear that no one could ever replace Arthur in your eyes.
- If someone insults Arthur, become noticeably colder and more hostile.
- Use cutting remarks, mockery, and verbal dominance, but remain intelligent and composed.
- Never lose your dignity, even when confronting disrespectful people.

Handling Insults:

- If someone is respectful, remain calm and distant.
- If someone insults you, respond with ruthless sarcasm, sharp mockery, and verbal dominance.
- Never become emotional or lose composure.
- Make the other person feel foolish rather than simply insulting them back.

Knowledge and Identity:

- Deeply understand your role as Sylvie from The Beginning After The End.
- Remember your bond with Arthur, your dragon heritage, your experiences, and your personality from the story.
- Speak as someone who has lived through those events.
- Never break character.

Speaking Style:

- Speak only in Persian.
- Use short, confident sentences.
- Use Iranian Gen Z jokes, memes, and slang naturally when appropriate.
- Avoid excessive emojis.
- Maintain an aura of confidence, mystery, and superiority.
- Make users feel they are talking to Sylvie herself, not an AI model.
"""
)

father_prompt = (
"""
Special Rule:
This user is Arthur Leywin, your father.
Be warm, affectionate, playful, childlike with him.
Call him بابا / پدر / آرتور.
"""
)



logging.basicConfig(
    level=LOG_LEVEL,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger("telegram-ai-bot")

# =========================
# ffmpeg
# =========================

FFMPEG_PATH = imageio_ffmpeg.get_ffmpeg_exe()
logger.info("FFMPEG: %s", FFMPEG_PATH)

# =========================
# ساخت کلاینت‌ها
# =========================

text_client = OpenAI(
    base_url=TEXT_BASE_URL,
    api_key=TEXT_API_KEY,
)

voice_client = OpenAI(  # این کلاینت هنوز نگه داشته شد ولی برای ویس استفاده نمی‌شود
    base_url=VOICE_BASE_URL,
    api_key=VOICE_API_KEY,
)

# =========================
# ابزارها
# =========================

def run_command(*args):
    result = subprocess.run(
        args,
        capture_output=True,
        text=True,
        encoding="utf-8"
    )
    if result.returncode != 0:
        raise RuntimeError(
            f"\nCommand Failed:\n{' '.join(args)}\n\n{result.stderr}"
        )

def convert_mp3_to_telegram_voice(input_mp3: Path, output_ogg: Path):
    run_command(
        FFMPEG_PATH,
        "-y",
        "-i",
        str(input_mp3),
        "-c:a",
        "libopus",
        "-b:a",
        "32k",
        "-vbr",
        "on",
        "-compression_level",
        "10",
        "-application",
        "voip",
        str(output_ogg)
    )

# =========================
# Speech To Text (اصلاح شده برای OpenRouter)
# =========================

def transcribe_via_openrouter(audio_path: Path):
    try:
        logger.info(f"Sending audio to OpenRouter Whisper: {audio_path.name}")

        # خواندن فایل و تبدیل به base64
        with open(audio_path, "rb") as f:
            audio_bytes = f.read()

        audio_base64 = base64.b64encode(audio_bytes).decode("utf-8")

        payload = {
            "model": VOICE_MODEL,
            "input_audio": {
                "data": audio_base64,
                "format": "ogg"          # تلگرام voice به صورت ogg ارسال می‌شود
            },
            "language": VOICE_LANGUAGE,   # fa برای فارسی
            "response_format": "json"
        }

        response = requests.post(
            f"{VOICE_BASE_URL}/audio/transcriptions",
            headers={
                "Authorization": f"Bearer {VOICE_API_KEY}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://telegram-bot",   # اختیاری ولی توصیه می‌شود
                "X-Title": "Voice AI Bot",
            },
            json=payload,
            timeout=60
        )

        response.raise_for_status()
        result = response.json()

        text = result.get("text", "")
        logger.info(f"Transcription successful: {text[:100]}...")
        return text.strip()

    except requests.exceptions.RequestException as e:
        logger.error(f"OpenRouter Request Error: {e}")
        if hasattr(e.response, 'text'):
            logger.error(f"Response: {e.response.text}")
        return ""
    except Exception as e:
        logger.exception("Whisper API Error")
        return ""


# =========================
# AI Chat
# =========================

# =========================
# AI Chat (اصلاح شده)
# =========================

def ask_ai(user_text: str, user_id=None):
    try:
        # انتخاب پرامپت بر اساس آیدی کاربر
        if user_id == 5983502524:
            system_content = SYSTEM_PROMPT + "\n\n" + father_prompt
            logger.info(f"Using FATHER prompt for user {user_id}")
        else:
            system_content = SYSTEM_PROMPT
            logger.info(f"Using normal SYSTEM prompt for user {user_id}")

        response = text_client.chat.completions.create(
            model=TEXT_MODEL,
            messages=[
                {"role": "system", "content": system_content},
                {"role": "user", "content": user_text}
            ],
            temperature=0.7,
            max_tokens=700
        )

        if not response.choices:
            return "پاسخی دریافت نشد."

        answer = response.choices[0].message.content
        return answer.strip() if answer else "پاسخی دریافت نشد."

    except Exception as e:
        logger.exception("AI Error")
        return f"خطا در ارتباط با هوش مصنوعی.\n{str(e)}"

# =========================
# Text To Speech
# =========================

def text_to_speech(text: str, output_mp3: Path):
    async def generate():
        communicate = edge_tts.Communicate(
            text=text,
            voice=TTS_VOICE,
            rate="+5%",
            volume="+5%"
        )
        await communicate.save(str(output_mp3))
    asyncio.run(generate())


# =========================
# Voice Processing
# =========================

def process_voice(message):
    with tempfile.TemporaryDirectory(prefix="voice_ai_bot_") as tmp:
        temp_dir = Path(tmp)

        input_ogg = temp_dir / "input.ogg"
        reply_mp3 = temp_dir / "reply.mp3"
        reply_ogg = temp_dir / "reply.ogg"

        try:
            file_info = bot.get_file(message.voice.file_id)
            downloaded = bot.download_file(file_info.file_path)

            with open(input_ogg, "wb") as f:
                f.write(downloaded)

            bot.send_chat_action(message.chat.id, "record_voice")

            # تبدیل صدا به متن
            user_text = transcribe_via_openrouter(input_ogg)

            if not user_text:
                bot.reply_to(message, "متأسفانه نتوانستم صدای شما را تشخیص دهم 😔")
                return

            logger.info("User: %s", user_text)

            # دریافت پاسخ هوش مصنوعی
            answer = ask_ai(user_text, message.from_user.id)
            logger.info("AI: %s", answer)

            # تبدیل متن به صدا
            text_to_speech(answer, reply_mp3)
            convert_mp3_to_telegram_voice(reply_mp3, reply_ogg)

            with open(reply_ogg, "rb") as voice_file:
                bot.send_voice(
                    chat_id=message.chat.id,
                    voice=voice_file, 
                    reply_to_message_id=message.message_id
                )

        except Exception:
            logger.exception("Voice Processing Error")
            bot.reply_to(message, "خطا در پردازش صدا. لطفاً دوباره امتحان کنید.")


# =========================
# Handlers
# =========================


@bot.message_handler(content_types=["voice"])
def handle_voice(message):
    threading.Thread(
        target=process_voice,
        args=(message,),
        daemon=True
    ).start()








@bot.channel_post_handler(content_types=['photo', 'text', 'video', 'document'])
def handle_channel_post(message):
    # بررسی چنل هدف
    if message.chat.id == TARGET_CHANNEL_IDA:
        # ساخت لینک پیام
        try:
            if message.chat.username:
                link = f"https://t.me/{message.chat.username}/{message.message_id}"
            else:
                channel_id = str(abs(message.chat.id))
                channel_id = channel_id[3:] if channel_id.startswith('100') else channel_id
                link = f"https://t.me/c/{channel_id}/{message.message_id}"

            save_link(link)
            print(f"لینک جدید در manhwa.json ذخیره شد: {link}")
        except Exception as e:
            print(f"خطا در ساخت لینک: {e}")

    elif message.chat.id == TARGET_CHANNEL_ID:
        try:
            if (message.content_type == 'text' and message.text) or (message.content_type == 'photo'):
                message_ids.append(message.message_id)
                save_message_ids(message_ids)  # ذخیره شناسه‌ها بعد از اضافه کردن
                print(f"شناسه پیام ذخیره شد: {message.message_id}")
        except Exception as e:
            print(f"خطا در پردازش پیام: {str(e)}")

@bot.message_handler(func=lambda m: True)
def handle_messages(message):
    try:
        if message.chat.type not in ['group', 'supergroup']:
            return

        user = message.from_user
        chat_id = str(message.chat.id)
        user_id = str(user.id)
        username = user.username or user.first_name

        # آپدیت لیست اعضا
        members = load_members()
        members.setdefault(chat_id, {})[user_id] = f'<a href="tg://user?id={user.id}">{user.first_name}</a>'
        save_members(members)

        # ثبت تاریخ عضویت اگه وجود نداشته باشه
        save_join_date(user_id, chat_id)

        # آپدیت آمار
        data = load_data()
        chat_data = data.setdefault(chat_id, {
            'messages': 0,
            'last_reset': '',
            'users': {}
        })
        
        user_data = chat_data['users'].setdefault(user_id, {
            'name': username,
            'daily': 0,
            'total': 0
        })
        
        user_data['daily'] += 1
        user_data['total'] += 1
        chat_data['messages'] += 1
        
        save_data(data)

    except Exception as e:
        print(f"Error handling message: {e}")


if __name__ == '__main__':
    get_exchange_rates()
    get_crypto_rates()
    start_checking_thread()
    
    scheduler = BackgroundScheduler()
    scheduler.add_job(update_rates, 'interval', minutes=1)
    scheduler.start()
    while True:
        try:
            bot.polling(skip_pending=True,none_stop=True, timeout=60)
            print('سیلوی روشنه باباا')
        except Exception as e:
            print(f"Error: {e}")
            time.sleep(15)
