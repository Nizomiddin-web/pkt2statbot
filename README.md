# 📊 Telegram Kanal Statistikasi Bot

Bu bot Telegram kanallaringiz statistikasini kuzatish uchun mo'ljallangan. Bot postlar soni, muhokamalar va boshqa ko'rsatkichlarni kunlik, haftalik, oylik va yillik hisobda taqdim etadi.

## ✨ Imkoniyatlari

- 📢 Bir nechta kanallarni qo'shish va boshqarish
- 📊 Kunlik, haftalik, oylik va yillik statistika
- 💬 Muhokamali va muhokamasi postlarni kuzatish
- 📈 Jami muhokama xabarlari sonini hisoblash
- 🔄 Real vaqtda yangilanish

## 🛠 O'rnatish

### 1. Talablar

- Python 3.10+
- PostgreSQL 12+

### 2. Loyihani yuklab olish

```bash
git clone <repository-url>
cd telegram_stats_bot
```

### 3. Virtual muhit yaratish

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# yoki
venv\Scripts\activate  # Windows
```

### 4. Kutubxonalarni o'rnatish

```bash
pip install -r requirements.txt
```

### 5. PostgreSQL bazasini yaratish

```sql
CREATE DATABASE telegram_stats;
```

### 6. Sozlamalarni o'rnatish

`.env.example` faylini `.env` nomiga o'zgartiring va quyidagi ma'lumotlarni kiriting:

```bash
cp .env.example .env
```

`.env` fayli:

```env
# Telegram Bot Token (@BotFather dan oling)
BOT_TOKEN=your_bot_token_here

# PostgreSQL ulanish manzili
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/telegram_stats

# Admin foydalanuvchilar ID'lari (vergul bilan ajratilgan)
ADMIN_IDS=123456789,987654321
```

### 7. Botni ishga tushirish

```bash
python bot.py
```

## 📱 Foydalanish

### Buyruqlar

| Buyruq | Tavsifi |
|--------|---------|
| `/start` | Botni ishga tushirish |
| `/help` | Yordam |
| `/stats` | Statistika ko'rish |
| `/channels` | Kanallar ro'yxati |
| `/add` | Kanal qo'shish |

### Kanal qo'shish

1. Botni kanalingizga **admin** sifatida qo'shing
2. Botga `/add` buyrug'ini yuboring
3. Kanaldan biror xabarni botga **forward** qiling
4. Bot kanalni avtomatik qo'shadi

### Statistika ko'rish

1. `/stats` buyrug'ini yuboring yoki "📊 Statistika" tugmasini bosing
2. Kanalni tanlang
3. Kerakli davrni tanlang (kunlik, haftalik, oylik, yillik)

## 📊 Statistika ko'rsatkichlari

- **Jami postlar** - tanlangan davrdagi barcha postlar soni
- **Muhokamali postlar** - izohga ega postlar soni
- **Muhokamasi postlar** - izohsiz postlar soni
- **Jami muhokama xabarlari** - barcha izohlar soni
- **O'rtacha muhokama/post** - har bir postga to'g'ri keladigan o'rtacha izohlar

## 🔧 Texnik ma'lumotlar

### Texnologiyalar

- **aiogram 3.x** - Telegram Bot API uchun asinxron kutubxona
- **SQLAlchemy 2.x** - ORM va ma'lumotlar bazasi bilan ishlash
- **asyncpg** - PostgreSQL uchun asinxron driver
- **PostgreSQL** - Ma'lumotlar bazasi

### Loyiha tuzilishi

```
telegram_stats_bot/
├── bot.py              # Asosiy bot fayli
├── config.py           # Sozlamalar
├── database.py         # Ma'lumotlar bazasi ulanishi
├── models.py           # SQLAlchemy modellari
├── repositories.py     # Ma'lumotlar bazasi operatsiyalari
├── handlers.py         # Foydalanuvchi handlerlari
├── channel_handlers.py # Kanal post handlerlari
├── keyboards.py        # Inline klaviaturalar
├── requirements.txt    # Python kutubxonalari
├── .env.example        # Sozlamalar namunasi
└── README.md           # Hujjat
```

## ⚠️ Muhim eslatmalar

1. Bot kanalda **admin** bo'lishi shart
2. Discussion (muhokama) funksiyasi ishlashi uchun kanalda discussion group yoqilgan bo'lishi kerak
3. Bot faqat qo'shilgandan keyingi postlarni kuzatadi

## 🐛 Muammolar va yechimlar

### Bot postlarni kuzatmayapti
- Bot kanalda admin ekanligini tekshiring
- Kanaldan botga yangi xabar forward qilib ko'ring

### Muhokama soni noto'g'ri
- Discussion group botga ham qo'shilganligini tekshiring
- Bot discussion groupda ham admin bo'lishi kerak

## 📝 Litsenziya

MIT License

## 👨‍💻 Muallif

Telegram bot statistikasi loyihasi
