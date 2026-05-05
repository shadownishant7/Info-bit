import logging
import requests
import json
import re
import html
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# ==================== CONFIG ====================
BOT_TOKEN = "8494378872:AAGRxuIhE3m56R_1ZU5fL4K0ZFOpQOcfPtA"  # ⚠️ YAHAN APNA TOKEN DAALEIN
OWNER_USERNAME = "@Shad0wNetw0rking"  # Apna username daalein

# Free APIs (bina key ke kaam karte hain)
IP_API_URL = "http://ip-api.com/json/"
WEATHER_API_URL = "https://wttr.in"
PHONE_API_URL = "http://apilayer.net/api/validate"

# Logging setup
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# ==================== HELPERS ====================

def format_user_info(user):
    """User object ko formatted text mein convert karein"""
    text = (
        f"👤 **User Information**\n\n"
        f"🆔 **ID:** `{user.id}`\n"
        f"📛 **Name:** {html.escape(user.first_name or '')}"
    )
    if user.last_name:
        text += f" {html.escape(user.last_name)}"
    text += f"\n"
    if user.username:
        text += f"📧 **Username:** @{html.escape(user.username)}\n"
    text += f"🌐 **Language:** {user.language_code or 'N/A'}\n"
    text += f"🤖 **Is Bot:** {'Haan ✅' if user.is_bot else 'Nahi ❌'}"
    return text

# ==================== COMMANDS ====================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Bot ka welcome message"""
    user = update.effective_user
    chat_type = update.effective_chat.type
    
    # Buttons ke saath welcome
    keyboard = [
        [InlineKeyboardButton("👤 Meri Info", callback_data="info"),
         InlineKeyboardButton("🆔 Mera ID", callback_data="id")],
        [InlineKeyboardButton("🌐 IP Lookup", callback_data="ip"),
         InlineKeyboardButton("📞 Phone Lookup", callback_data="phone")],
        [InlineKeyboardButton("🌦 Weather", callback_data="weather"),
         InlineKeyboardButton("🛠 Help", callback_data="help")],
        [InlineKeyboardButton("👨‍💻 Developer", url=f"https://t.me/{@Shad0wNetw0rking}")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    welcome_text = (
        f"🚀 **Namaste {html.escape(user.first_name)}!**\n\n"
        f"Main hoon ek **Professional Information Bot** 💀\n"
        f"Jo aapko har tarah ki information provide karta hoon.\n\n"
        f"📌 **Available Commands:**\n"
        f"├ /info → Aapki personal info\n"
        f"├ /id → Aapka Telegram ID\n"
        f"├ /whois @username → Kisi ki info\n"
        f"├ /ip 8.8.8.8 → IP address lookup\n"
        f"├ /phone +919876543210 → Phone lookup\n"
        f"├ /weather Delhi → Mausam ki jankari\n"
        f"├ /email test@gmail.com → Email verify\n"
        f"└ /help → Madad\n\n"
        f"⚡ **Powered by:** @{@Shad0wNetw0rking}\n"
        f"⚠️ **Disclaimer:** Sirf educational use ke liye!"
    )
    
    await update.message.reply_text(
        welcome_text,
        reply_markup=reply_markup,
        parse_mode="Markdown",
        disable_web_page_preview=True
    )
    
    # Owner ko notification
    if update.effective_user.id != 123456789:  # Apna ID yahan daalein
        try:
            await context.bot.send_message(
                chat_id=123456789,  # Owner ka ID
                text=f"🔔 **New User!**\n👤 {user.first_name} (@{user.username})\n🆔 `{user.id}`\n📌 {chat_type}"
            )
        except:
            pass

async def info_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """User ki personal info dikhaye"""
    user = update.effective_user
    chat = update.effective_chat
    
    # Profile photos count check
    photos = await user.get_profile_photos(limit=1)
    photo_count = photos.total_count if photos else 0
    
    # User ka join date (Telegram API nahi deta, isliye approx)
    join_date = "N/A (Telegram API limited)"
    
    text = (
        f"📋 **Aapki Complete Information**\n\n"
        f"{format_user_info(user)}\n"
        f"💬 **Chat ID:** `{chat.id}`\n"
        f"📌 **Chat Type:** `{chat.type}`\n"
        f"🖼 **Profile Photos:** {photo_count}\n"
        f"📅 **Joined:** {join_date}\n\n"
        f"🔍 Aur chahte ho? /whois @username use karein"
    )
    
    await update.message.reply_text(text, parse_mode="Markdown")

async def id_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Sirf ID dikhaye"""
    user = update.effective_user
    chat = update.effective_chat
    
    text = (
        f"🆔 **IDs**\n\n"
        f"👤 **Aapka User ID:** `{user.id}`\n"
        f"💬 **Chat ID:** `{chat.id}`\n"
        f"📌 **Type:** `{chat.type}`\n"
        f"🌐 **Language:** `{user.language_code or 'N/A'}`"
    )
    
    await update.message.reply_text(text, parse_mode="Markdown")

async def whois_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Kisi aur user ki limited info"""
    if not context.args:
        # Reply message se try karein
        if update.message.reply_to_message:
            target_user = update.message.reply_to_message.from_user
            text = format_user_info(target_user)
            text += f"\n\n📌 **Note:** Bot API doosre users ki private info nahi de sakta."
            await update.message.reply_text(text, parse_mode="Markdown")
            return
        else:
            await update.message.reply_text(
                "❌ **Usage:** `/whois @username` ya kisi message pe reply karke `/whois` use karein.",
                parse_mode="Markdown"
            )
            return
    
    username = context.args[0].replace("@", "").strip()
    
    await update.message.reply_text(
        f"🔍 **Searching for @{html.escape(username)}...**\n\n"
        f"📌 **Note:** Telegram Bot API limitations ki wajah se,\n"
        f"hum doosre users ki personal info directly nahi nikal sakte.\n\n"
        f"Sirf public info available hai:\n"
        f"├ **Username:** @{html.escape(username)}\n"
        f"├ **Info:** Bot API limited hai\n"
        f"└ **Suggestion:** Banda online ho to usse direct poochhein!\n\n"
        f"💡 Kisi message pe `/whois` reply karein to us user ki info dikhegi.",
        parse_mode="Markdown"
    )

async def ip_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """IP address lookup"""
    if not context.args:
        await update.message.reply_text(
            "❌ **Usage:** `/ip 8.8.8.8`\n"
            "Ya `/ip google.com` (domain se bhi kaam karega)",
            parse_mode="Markdown"
        )
        return
    
    query = context.args[0].strip()
    
    msg = await update.message.reply_text("⏳ **IP lookup ho raha hai...**", parse_mode="Markdown")
    
    try:
        # IP ya domain resolve
        if not re.match(r'^\d+\.\d+\.\d+\.\d+$', query):
            import socket
            try:
                ip = socket.gethostbyname(query)
                domain = query
            except:
                await msg.edit_text("❌ Domain resolve nahi ho paya.")
                return
        else:
            ip = query
            domain = ip
        
        # IP-API se data
        res = requests.get(f"{IP_API_URL}{ip}?fields=status,message,country,countryCode,region,regionName,city,zip,lat,lon,timezone,isp,org,as,asname,query,proxy,hosting,mobile", timeout=10)
        data = res.json()
        
        if data.get("status") == "fail":
            await msg.edit_text(f"❌ IP {html.escape(ip)} ke liye koi info nahi mili.")
            return
        
        # Proxy/VPN detection
        risk = "🟢 Safe"
        if data.get("proxy"):
            risk = "🟡 Proxy/VPN detected"
        if data.get("hosting"):
            risk = "🔴 Hosting/Data Center"
        
        text = (
            f"🌐 **IP Information**\n\n"
            f"📟 **IP:** `{html.escape(ip)}`\n"
            f"🌍 **Domain:** `{html.escape(domain)}`\n"
            f"━━━━━━━━━━━━━━━━\n"
            f"🏳 **Country:** {data.get('country', 'N/A')} ({data.get('countryCode', 'N/A')})\n"
            f"🏙 **City:** {data.get('city', 'N/A')}\n"
            f"📍 **Region:** {data.get('regionName', 'N/A')}\n"
            f"📮 **ZIP:** {data.get('zip', 'N/A')}\n"
            f"🌐 **Timezone:** {data.get('timezone', 'N/A')}\n"
            f"━━━━━━━━━━━━━━━━\n"
            f"🏢 **ISP:** {data.get('isp', 'N/A')}\n"
            f"🏛 **ORG:** {data.get('org', 'N/A')}\n"
            f"🔗 **ASN:** {data.get('as', 'N/A')}\n"
            f"🛡 **Risk:** {risk}\n"
            f"📱 **Mobile:** {'Haan ✅' if data.get('mobile') else 'Nahi ❌'}\n"
            f"━━━━━━━━━━━━━━━━\n"
            f"📍 **Location:** {data.get('lat', 'N/A')}, {data.get('lon', 'N/A')}\n"
            f"[View Map](https://www.google.com/maps?q={data.get('lat', '0')},{data.get('lon', '0')})"
        )
        
        await msg.edit_text(text, parse_mode="Markdown", disable_web_page_preview=True)
        
    except Exception as e:
        await msg.edit_text(f"❌ Error: {str(e)[:100]}")

async def phone_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Phone number lookup"""
    if not context.args:
        await update.message.reply_text(
            "❌ **Usage:** `/phone +919876543210`\n"
            "Country code ke saath number daalein.",
            parse_mode="Markdown"
        )
        return
    
    number = context.args[0].strip()
    
    # Basic validation
    if not number.startswith("+"):
        number = "+" + number
    
    if len(number) < 10:
        await update.message.reply_text("❌ Number sahi nahi hai. +91XXXXXXXXXX format mein daalein.")
        return
    
    msg = await update.message.reply_text("⏳ **Phone lookup ho raha hai...**", parse_mode="Markdown")
    
    try:
        # Free API - numverify (limited) ya alternative
        # Actually free mein bina key ke limited hai, isliye basic info
        
        # Country detect karne ke liye prefix
        country_codes = {
            "91": "🇮🇳 India", "1": "🇺🇸 USA/Canada", "44": "🇬🇧 UK",
            "92": "🇵🇰 Pakistan", "880": "🇧🇩 Bangladesh", "977": "🇳🇵 Nepal",
            "94": "🇱🇰 Sri Lanka", "93": "🇦🇫 Afghanistan", "966": "🇸🇦 Saudi Arabia",
            "971": "🇦🇪 UAE", "974": "🇶🇦 Qatar", "965": "🇰🇼 Kuwait",
            "973": "🇧🇭 Bahrain", "968": "🇴🇲 Oman"
        }
        
        # Country code extract
        cc = ""
        detected_country = "🌍 Unknown"
        for code, country in sorted(country_codes.items(), key=lambda x: -len(x[0])):
            if number.replace("+", "").startswith(code):
                cc = code
                detected_country = country
                break
        
        # Number format
        local_num = number.replace("+", "").replace(cc, "", 1) if cc else number.replace("+", "")
        
        text = (
            f"📞 **Phone Number Information**\n\n"
            f"📟 **Number:** `{html.escape(number)}`\n"
            f"🌍 **Country:** {detected_country}\n"
            f"📌 **Country Code:** `+{cc}`\n"
            f"🔢 **Local Number:** `{local_num}`\n"
            f"━━━━━━━━━━━━━━━━\n"
            f"📱 **Carrier:** N/A (API key required)\n"
            f"✅ **Valid:** Checking...\n"
            f"━━━━━━━━━━━━━━━━\n\n"
            f"💡 **Note:** Full phone lookup ke liye paid API (numverify.com) chahiye.\n"
            f"Yeh basic info hai."
        )
        
        await msg.edit_text(text, parse_mode="Markdown")
        
    except Exception as e:
        await msg.edit_text(f"❌ Error: {str(e)[:100]}")

async def weather_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Weather info"""
    city = " ".join(context.args) if context.args else None
    
    if not city:
        await update.message.reply_text(
            "❌ **Usage:** `/weather Delhi`\n"
            "Ya `/weather London`",
            parse_mode="Markdown"
        )
        return
    
    msg = await update.message.reply_text(f"⏳ **{html.escape(city)} ka mausam check ho raha hai...**", parse_mode="Markdown")
    
    try:
        # wttr.in se weather
        res = requests.get(f"{WEATHER_API_URL}/{city}?format=%C+|+%t+|+%h+|+%w+|+%p+|+%m", timeout=10)
        
        if res.status_code != 200 or "Unknown" in res.text:
            await msg.edit_text(f"❌ `{html.escape(city)}` ke liye weather info nahi mili. Sahi city name daalein.")
            return
        
        data = res.text.strip().split("|")
        conditions = data[0].strip() if len(data) > 0 else "N/A"
        temp = data[1].strip() if len(data) > 1 else "N/A"
        humidity = data[2].strip() if len(data) > 2 else "N/A"
        wind = data[3].strip() if len(data) > 3 else "N/A"
        precipitation = data[4].strip() if len(data) > 4 else "N/A"
        moon = data[5].strip() if len(data) > 5 else "N/A"
        
        # Weather emoji
        emoji = "🌤"
        if "rain" in conditions.lower() or "drizzle" in conditions.lower():
            emoji = "🌧"
        elif "cloud" in conditions.lower() or "overcast" in conditions.lower():
            emoji = "☁️"
        elif "sun" in conditions.lower() or "clear" in conditions.lower():
            emoji = "☀️"
        elif "snow" in conditions.lower() or "sleet" in conditions.lower():
            emoji = "❄️"
        elif "fog" in conditions.lower() or "mist" in conditions.lower():
            emoji = "🌫"
        elif "thunder" in conditions.lower() or "storm" in conditions.lower():
            emoji = "⛈"
        
        text = (
            f"{emoji} **Mausam: {html.escape(city.title())}**\n\n"
            f"🌡 **Temperature:** {temp}\n"
            f"☁️ **Conditions:** {conditions}\n"
            f"💧 **Humidity:** {humidity}\n"
            f"💨 **Wind:** {wind}\n"
            f"🌧 **Precipitation:** {precipitation}\n"
            f"🌙 **Moon:** {moon}\n\n"
            f"📅 **Time:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )
        
        await msg.edit_text(text, parse_mode="Markdown")
        
    except Exception as e:
        await msg.edit_text(f"❌ Error: {str(e)[:100]}")

async def email_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Email verification"""
    if not context.args:
        await update.message.reply_text(
            "❌ **Usage:** `/email test@gmail.com`",
            parse_mode="Markdown"
        )
        return
    
    email = context.args[0].strip()
    
    # Basic email regex
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    
    msg = await update.message.reply_text("⏳ **Email check ho raha hai...**", parse_mode="Markdown")
    
    try:
        valid_format = bool(re.match(email_pattern, email))
        
        # Domain extract
        domain = email.split("@")[1] if "@" in email else "N/A"
        
        # Common domain check
        common_domains = [
            "gmail.com", "yahoo.com", "outlook.com", "hotmail.com",
            "protonmail.com", "icloud.com", "aol.com", "zoho.com",
            "yandex.com", "mail.com", "gmx.com", "rediffmail.com"
        ]
        
        provider = "❓ Unknown"
        for d in common_domains:
            if domain.lower() == d:
                provider = d.split(".")[0].title() if d.split(".")[0] != "gmail" else "Google (Gmail)"
                break
        
        # Free email check
        is_free = "✅ Haan" if any(d == domain.lower() for d in common_domains) else "Nahi ❌ (Custom Domain)"
        
        text = (
            f"📧 **Email Information**\n\n"
            f"📧 **Email:** `{html.escape(email)}`\n"
            f"✅ **Valid Format:** {'Haan ✅' if valid_format else 'Nahi ❌'}\n"
            f"🏛 **Provider:** {provider}\n"
            f"🌐 **Domain:** `{html.escape(domain)}`\n"
            f"🆓 **Free Email:** {is_free}\n\n"
            f"━━━━━━━━━━━━━━━━\n"
            f"📌 **Note:** Email existence check ke liye SMTP verification chahiye\n"
            f"jo free hosting par kaam nahi karta. Format check ho gaya hai."
        )
        
        await msg.edit_text(text, parse_mode="Markdown")
        
    except Exception as e:
        await msg.edit_text(f"❌ Error: {str(e)[:100]}")

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Help menu"""
    keyboard = [
        [InlineKeyboardButton("👤 Meri Info", callback_data="info"),
         InlineKeyboardButton("🆔 Mera ID", callback_data="id")],
        [InlineKeyboardButton("🌐 IP Lookup", callback_data="ip"),
         InlineKeyboardButton("📞 Phone Lookup", callback_data="phone")],
        [InlineKeyboardButton("🌦 Weather", callback_data="weather"),
         InlineKeyboardButton("📧 Email Check", callback_data="email")],
        [InlineKeyboardButton("👨‍💻 Developer", url=f"https://t.me/{OWNER_USERNAME}")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    text = (
        f"🛠 **Help & Commands**\n\n"
        f"📌 **Basic Commands:**\n"
        f"├ /start - Bot restart\n"
        f"├ /info - Aapki personal info\n"
        f"├ /id - Aapka user ID\n"
        f"├ /help - Yeh menu\n\n"
        f"🔍 **Lookup Commands:**\n"
        f"├ /whois @username - Kisi ki info\n"
        f"├ /ip 8.8.8.8 - IP lookup\n"
        f"├ /phone +919876543210 - Phone lookup\n"
        f"├ /email test@gmail.com - Email check\n\n"
        f"🌤 **Utility Commands:**\n"
        f"├ /weather Delhi - Mausam\n"
        f"└ (Aur bhi features a rahe hain...)\n\n"
        f"━━━━━━━━━━━━━━━━\n"
        f"**Bot:** INFORMATION_BOT 💀\n"
        f"**Dev:** @Shad0wNetw0rking\n"
        f"⚡ **Version 2.0**"
    )
    
    await update.message.reply_text(text, reply_markup=reply_markup, parse_mode="Markdown")

# ==================== CALLBACKS (Button clicks) ====================

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Inline buttons handle karein"""
    query = update.callback_query
    await query.answer()
    
    data = query.data
    
    if data == "info":
        user = query.from_user
        text = format_user_info(user)
        await query.edit_message_text(text, parse_mode="Markdown")
    
    elif data == "id":
        user = query.from_user
        chat = update.effective_chat
        await query.edit_message_text(
            f"🆔 **User ID:** `{user.id}`\n"
            f"💬 **Chat ID:** `{chat.id}`",
            parse_mode="Markdown"
        )
    
    elif data == "ip":
        await query.edit_message_text(
            "🌐 **IP Lookup**\n\n"
            "Command use karein: `/ip 8.8.8.8`\n"
            "Ya kisi bhi IP address ke saath.",
            parse_mode="Markdown"
        )
    
    elif data == "phone":
        await query.edit_message_text(
            "📞 **Phone Lookup**\n\n"
            "Command use karein: `/phone +919876543210`\n"
            "Country code ke saath number daalein.",
            parse_mode="Markdown"
        )
    
    elif data == "weather":
        await query.edit_message_text(
            "🌦 **Weather**\n\n"
            "Command use karein: `/weather Delhi`\n"
            "Ya kisi bhi city ka naam daalein.",
            parse_mode="Markdown"
        )
    
    elif data == "help":
        # Re-send help
        text = (
            f"🛠 **Help & Commands**\n\n"
            f"📌 **Basic:** /start, /info, /id, /help\n"
            f"🔍 **Lookup:** /whois, /ip, /phone, /email\n"
            f"🌤 **Utility:** /weather\n\n"
            f"⚡ **Powered by:** @Shad0wNetw0rking"
        )
        await query.edit_message_text(text, parse_mode="Markdown")

# ==================== MESSAGE HANDLER ====================

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Koi bhi text message handle karein"""
    user = update.effective_user
    text = update.message.text
    
    # Auto commands detect (without /)
    if text.lower().startswith("ip "):
        await ip_command(update, context)
        return
    elif text.lower().startswith("phone ") or text.lower().startswith("+91") or text.lower().startswith("+1"):
        if text.startswith("+"):
            context.args = [text]
            await phone_command(update, context)
            return
    elif text.lower().startswith("weather "):
        context.args = text.split()[1:]
        await weather_command(update, context)
        return
    
    await update.message.reply_text(
        f"👋 **{html.escape(user.first_name)} ji!**\n\n"
        f"Aapne likha: \"{html.escape(text[:50])}\"\n\n"
        f"Commands ke liye /help use karein.\n"
        f"Ya upar ke buttons mein se koi select karein!",
        parse_mode="Markdown"
    )

# ==================== ERROR HANDLER ====================

async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Errors log karein aur user ko batayein"""
    logger.error(f"Update {update} caused error {context.error}")
    
    try:
        if update and update.effective_message:
            await update.effective_message.reply_text(
                "❌ Koi technical error aaya hai. Waapas /start karein."
            )
    except:
        pass

# ==================== MAIN ====================

def main():
    """Bot start karein"""
    # Application build
    app = Application.builder().token(BOT_TOKEN).build()
    
    # Command handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("info", info_command))
    app.add_handler(CommandHandler("id", id_command))
    app.add_handler(CommandHandler("whois", whois_command))
    app.add_handler(CommandHandler("ip", ip_command))
    app.add_handler(CommandHandler("phone", phone_command))
    app.add_handler(CommandHandler("weather", weather_command))
    app.add_handler(CommandHandler("email", email_command))
    app.add_handler(CommandHandler("help", help_command))
    
    # Callback handler (buttons)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # Callback query handler
    app.add_handler(CallbackQueryHandler(button_handler))
    
    # Error handler
    app.add_error_handler(error_handler)
    
    # Start
    print("🤖 Bot chal raha hai...")
    print(f"👨‍💻 Owner: @Shad0wNetw0rking")
    print("=" * 30)
    
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
