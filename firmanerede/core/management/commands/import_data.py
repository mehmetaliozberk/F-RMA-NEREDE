import json
from decimal import Decimal, InvalidOperation
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.utils.text import slugify

from core.models import Business, Category, District


CATEGORY_LABELS = {
    "Agro": "Tarım",
    "agrarian": "Tarım İşletmesi",
    "alpine_hut": "Dağ Evi",
    "alternative": "Alternatif Sağlık",
    "appliance": "Beyaz Eşya",
    "apartments": "Apart Otel",
    "artwork": "Sanat Eseri",
    "atm": "ATM",
    "attraction": "Turistik Nokta",
    "bakery": "Fırın",
    "bank": "Banka",
    "bar": "Bar",
    "bathroom_furnishing": "Banyo Mobilyası",
    "beauty": "Güzellik Salonu",
    "bicycle": "Bisiklet",
    "blood_donation": "Kan Bağış Merkezi",
    "butcher": "Kasap",
    "bus_station": "Otogar",
    "cafe": "Kafe",
    "camp_site": "Kamp Alanı",
    "car": "Oto Galeri",
    "car_parts": "Oto Yedek Parça",
    "car_repair": "Oto Tamir",
    "car_wash": "Oto Yıkama",
    "caravan_site": "Karavan Alanı",
    "caterer": "Yemek Hizmeti",
    "charging_station": "Şarj İstasyonu",
    "cleaning": "Temizlik Hizmeti",
    "clinic": "Klinik",
    "clothes": "Giyim",
    "coffee": "Kahveci",
    "commercial": "Ticari Bina",
    "company": "Şirket",
    "computer": "Bilgisayar",
    "consulting": "Danışmanlık",
    "convenience": "Bakkal",
    "copyshop": "Fotokopi",
    "cosmetics": "Kozmetik",
    "courthouse": "Adliye",
    "craft": "Zanaat",
    "dance": "Dans",
    "dentist": "Diş Hekimi",
    "diplomatic": "Diplomatik Temsilcilik",
    "dairy": "Süt Ürünleri",
    "department_store": "Mağaza",
    "deli": "Şarküteri",
    "district registry office": "Nüfus Müdürlüğü",
    "disused": "Kullanım Dışı",
    "doityourself": "Yapı Market",
    "drinking_water": "İçme Suyu",
    "electrician": "Elektrikçi",
    "educational_institution": "Eğitim Kurumu",
    "electronics_repair": "Elektronik Tamiri",
    "events_venue": "Etkinlik Alanı",
    "factory": "Fabrika",
    "financial": "Finans",
    "fast_food": "Hızlı Yemek",
    "flagpole": "Bayrak Direği",
    "fitness_centre": "Spor Salonu",
    "florist": "Çiçekçi",
    "food_court": "Yemek Alanı",
    "fuel": "Akaryakıt",
    "furniture": "Mobilya",
    "general": "Genel Mağaza",
    "government": "Kamu Kurumu",
    "grave_yard": "Mezarlık",
    "greengrocer": "Manav",
    "grocery": "Market",
    "guest_house": "Pansiyon",
    "hairdresser": "Kuaför",
    "health_food": "Sağlıklı Gıda",
    "hospital": "Hastane",
    "hostel": "Hostel",
    "hotel": "Otel",
    "ice_cream": "Dondurmacı",
    "industrial": "Sanayi",
    "interior_decoration": "İç Dekorasyon",
    "jewelry": "Kuyumcu",
    "kiosk": "Büfe",
    "library": "Kütüphane",
    "lawyer": "Avukatlık Bürosu",
    "mall": "Alışveriş Merkezi",
    "marina": "Marina",
    "marketplace": "Pazar Yeri",
    "mast": "Verici Direği",
    "medical_supply": "Medikal",
    "mobile_phone": "Telefoncu",
    "monitoring_station": "İzleme İstasyonu",
    "motorcycle": "Motosiklet",
    "motorcycle_repair": "Motosiklet Tamiri",
    "museum": "Müze",
    "ngo": "Sivil Toplum Kuruluşu",
    "nuts": "Kuruyemişçi",
    "nutrition_supplements": "Besin Takviyesi",
    "observatory": "Gözlemevi",
    "park": "Park",
    "parking": "Otopark",
    "pastry": "Pastane",
    "pharmacy": "Eczane",
    "photo": "Fotoğrafçı",
    "picnic_site": "Piknik Alanı",
    "pier": "İskele",
    "pitch": "Spor Sahası",
    "place_of_worship": "İbadethane",
    "playground": "Çocuk Parkı",
    "police": "Emniyet",
    "post_office": "Postane",
    "pottery": "Çömlekçilik",
    "prison": "Cezaevi",
    "public": "Kamu Binası",
    "resort": "Tatil Köyü",
    "research": "Araştırma Kurumu",
    "restaurant": "Restoran",
    "school": "Okul",
    "shoes": "Ayakkabı",
    "shoemaker": "Ayakkabı Tamircisi",
    "signmaker": "Tabelacı",
    "sports": "Spor Mağazası",
    "sport": "Spor",
    "sports_hall": "Spor Salonu",
    "stadium": "Stadyum",
    "stationery": "Kırtasiye",
    "storage_tank": "Depolama Tankı",
    "survey_point": "Ölçüm Noktası",
    "supermarket": "Süpermarket",
    "tailor": "Terzi",
    "tea": "Çay Evi",
    "tobacco": "Tütüncü",
    "trade": "Ticaret",
    "truck_repair": "Kamyon Tamiri",
    "townhall": "Belediye",
    "train_station": "Tren İstasyonu",
    "university": "Üniversite",
    "tyres": "Lastikçi",
    "veterinary": "Veteriner",
    "viewpoint": "Seyir Noktası",
    "warehouse": "Depo",
    "weighbridge": "Kantar",
    "works": "Sanayi Tesisi",
    "yes": "Genel İşletme",
}

CATEGORY_KEYS = (
    "amenity",
    "shop",
    "tourism",
    "office",
    "leisure",
    "craft",
    "healthcare",
    "emergency",
    "club",
    "sport",
    "industrial",
    "man_made",
    "building",
)

HATAY_DISTRICTS = {
    "Altınözü",
    "Antakya",
    "Arsuz",
    "Belen",
    "Defne",
    "Dörtyol",
    "Erzin",
    "Hassa",
    "İskenderun",
    "Kırıkhan",
    "Kumlu",
    "Payas",
    "Reyhanlı",
    "Samandağ",
    "Yayladağı",
}


class Command(BaseCommand):
    help = "Overpass Turbo JSON çıktısından toplu firma verisi içe aktarır."

    def add_arguments(self, parser):
        parser.add_argument("json_path", type=str, help="Overpass Turbo JSON dosyasının yolu")
        parser.add_argument(
            "--category",
            default="Genel",
            help="Etiketlerden kategori bulunamazsa kullanılacak varsayılan kategori",
        )
        parser.add_argument(
            "--district",
            default="Hatay",
            help="Etiketlerde ilçe bilgisi yoksa kullanılacak varsayılan ilçe",
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Kayıt oluşturmadan kaç firmanın içe aktarılacağını gösterir",
        )

    def handle(self, *args, **options):
        json_path = Path(options["json_path"])
        if not json_path.exists():
            raise CommandError(f"Dosya bulunamadı: {json_path}")

        with json_path.open(encoding="utf-8") as data_file:
            payload = json.load(data_file)

        elements = payload.get("elements", [])
        imported = 0
        skipped = 0

        for element in elements:
            tags = element.get("tags", {})
            name = tags.get("name", "").strip()
            lat, lon = self._extract_coordinates(element)

            if not name or lat is None or lon is None:
                skipped += 1
                continue

            category = self._get_category(tags, options["category"])
            district = self._get_district(tags, options["district"])
            address = self._build_address(tags, district.name)
            description = self._build_description(tags, category.name, district.name)
            image_data = self._get_image_data(tags, name)

            if options["dry_run"]:
                imported += 1
                continue

            defaults = {
                "address": address,
                "phone": self._get_phone(tags),
                "website": self._get_website(tags),
                "description": description,
                "category": category,
                "district": district,
            }
            if image_data:
                defaults.update(image_data)

            Business.objects.update_or_create(
                name=name,
                latitude=lat,
                longitude=lon,
                defaults=defaults,
            )
            imported += 1

        action = "İçe aktarılabilir" if options["dry_run"] else "İçe aktarıldı"
        self.stdout.write(self.style.SUCCESS(f"{action}: {imported}, atlandı: {skipped}"))

    def _extract_coordinates(self, element):
        lat = element.get("lat") or element.get("center", {}).get("lat")
        lon = element.get("lon") or element.get("center", {}).get("lon")

        try:
            return Decimal(str(lat)), Decimal(str(lon))
        except (InvalidOperation, TypeError):
            return None, None

    def _get_category(self, tags, fallback):
        raw_value = self._get_raw_category(tags, fallback)
        name = CATEGORY_LABELS.get(raw_value, raw_value.replace("_", " ").title())
        slug = slugify(name, allow_unicode=True)
        category, _ = Category.objects.get_or_create(
            slug=slug,
            defaults={
                "name": name,
                "icon_class": "bg-sky-100 text-sky-700",
            },
        )
        updates = []
        if category.name != name:
            category.name = name
            updates.append("name")
        if not category.icon_class:
            category.icon_class = "bg-sky-100 text-sky-700"
            updates.append("icon_class")
        if updates:
            category.save(update_fields=updates)
        return category

    def _get_raw_category(self, tags, fallback):
        for key in CATEGORY_KEYS:
            if tags.get(key):
                return tags[key]
        return fallback

    def _get_district(self, tags, fallback):
        candidates = [
            tags.get("addr:district"),
            tags.get("addr:suburb"),
            tags.get("addr:town"),
            tags.get("addr:city"),
        ]
        name = self._normalize_hatay_district(candidates) or fallback
        slug = slugify(name, allow_unicode=True)
        return District.objects.get_or_create(slug=slug, defaults={"name": name})[0]

    def _normalize_hatay_district(self, candidates):
        for candidate in candidates:
            if not candidate:
                continue
            candidate = candidate.strip()
            for district in HATAY_DISTRICTS:
                if candidate.casefold() == district.casefold() or district.casefold() in candidate.casefold():
                    return district
        return None

    def _build_address(self, tags, district_name):
        exact_parts = [
            tags.get("addr:street"),
            tags.get("addr:housenumber"),
            tags.get("addr:neighbourhood"),
            self._normalize_hatay_district([tags.get("addr:district"), tags.get("addr:suburb"), tags.get("addr:town")]),
        ]
        parts = [*exact_parts, "Hatay"]
        address = ", ".join(dict.fromkeys(part for part in parts if part))
        if any(exact_parts):
            return address

        if tags.get("address"):
            return tags["address"]

        location = district_name if district_name != "Hatay" else "Hatay"
        return f"Yaklaşık konum: {location}, Türkiye"

    def _build_description(self, tags, category_name, district_name):
        if tags.get("description"):
            return tags["description"].strip()

        location = district_name if district_name != "Hatay" else "Hatay"
        details = [f"{category_name} kategorisinde {location} bölgesinde kayıtlı işletme."]

        detail_map = [
            ("brand", "Marka"),
            ("operator", "İşletmeci"),
            ("opening_hours", "Çalışma saatleri"),
            ("cuisine", "Mutfak"),
            ("email", "E-posta"),
        ]
        for key, label in detail_map:
            value = tags.get(key)
            if value:
                details.append(f"{label}: {value}.")

        wheelchair = tags.get("wheelchair")
        if wheelchair:
            wheelchair_labels = {
                "yes": "tekerlekli sandalye erişimine uygun",
                "limited": "tekerlekli sandalye erişimi kısıtlı",
                "no": "tekerlekli sandalye erişimine uygun değil",
            }
            details.append(wheelchair_labels.get(wheelchair, f"Erişilebilirlik: {wheelchair}") + ".")

        return " ".join(details)

    def _get_phone(self, tags):
        return (
            tags.get("phone")
            or tags.get("contact:phone")
            or tags.get("mobile")
            or tags.get("contact:mobile")
            or ""
        )

    def _get_website(self, tags):
        website = (
            tags.get("website")
            or tags.get("contact:website")
            or tags.get("url")
            or tags.get("contact:facebook")
            or ""
        ).strip()

        if website and not website.startswith(("http://", "https://")):
            return f"https://{website}"
        return website

    def _get_image_data(self, tags, business_name):
        image_url = self._get_image_url(tags)
        if not image_url:
            return {}

        return {
            "image_url": image_url,
            "image_caption": tags.get("image:caption") or business_name,
            "image_source": self._get_image_source(tags),
        }

    def _get_image_url(self, tags):
        image = (tags.get("image") or tags.get("logo") or "").strip()
        if image.startswith(("http://", "https://")):
            return image

        commons = (tags.get("wikimedia_commons") or "").strip()
        if commons.startswith("File:"):
            filename = commons.removeprefix("File:").replace(" ", "_")
            return f"https://commons.wikimedia.org/wiki/Special:FilePath/{filename}"

        return ""

    def _get_image_source(self, tags):
        if tags.get("image") or tags.get("logo"):
            return "OpenStreetMap görsel etiketi"
        if tags.get("wikimedia_commons"):
            return "Wikimedia Commons"
        return ""
