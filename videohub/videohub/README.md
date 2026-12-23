# VideoHub

Faqat sayt egasi video joylaydi, qolganlar ko'radi va fikr qoldiradi.

## Ishga tushirish
    pip install -r requirements.txt
    python manage.py migrate
    python manage.py seed_demo        # egasi: admin / admin12345 + namuna video
    python manage.py runserver

Brauzerda: http://127.0.0.1:8000

Parolni darhol almashtiring: http://127.0.0.1:8000/admin/ (Users -> admin).
Boshqa odamni "ega" qilish uchun admin panelda unga "Staff status" belgisini qo'ying.
Internetga chiqarishdan oldin config/settings.py da SECRET_KEY, DEBUG=False va ALLOWED_HOSTS ni sozlang.
