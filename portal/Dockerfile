FROM nginx:1.27-alpine

# Özel nginx yönlendirme ve APK indirme yapılandırması
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Web indirme sayfası ve görseller
COPY html/ /usr/share/nginx/html/

# İmzalı Android APK dosyası
COPY apk/ /usr/share/nginx/html/download/

EXPOSE 80
