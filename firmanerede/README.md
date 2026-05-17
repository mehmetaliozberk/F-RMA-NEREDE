# Firma Nerede

Hatay ili için Django 5 tabanlı yerel işletme rehberi iskeleti.

## Kurulum

```powershell
cd firmanerede
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Veri İçe Aktarma

Overpass Turbo JSON çıktısını içe aktarmak için:

```powershell
python manage.py import_data .\data\hatay-overpass.json --district Antakya
```

Kayıt oluşturmadan kontrol etmek için:

```powershell
python manage.py import_data .\data\hatay-overpass.json --dry-run
```

## Ana Modüller

- `core.models.Category`: kategori adı, Tailwind sınıfı ve slug.
- `core.models.District`: Hatay ilçeleri için isim ve slug.
- `core.models.Business`: firma bilgileri, koordinatlar, kategori/ilçe ilişkileri ve otomatik slug.
- `core.views.index`: kategori kartları ve son 6 firma.
- `core.views.business_list`: kategori, ilçe ve arama filtresi.
- `core.views.business_detail`: firma detayı ve Leaflet haritası.
