Mezo Drop - تشغيل المشروع

1) ثبّت بايثون و ffmpeg على السيرفر/الجهاز.
2) pip install -r requirements.txt
3) python app.py
4) افتح http://localhost:5000

للاستضافة الحقيقية: gunicorn app:app --bind 0.0.0.0:$PORT
(تصلح على VPS أو Render أو Railway، وتحتاج ffmpeg).

حدّث yt-dlp بانتظام: pip install -U yt-dlp
