import json
from pathlib import Path
from tempfile import TemporaryDirectory

from django.core.management import call_command
from django.test import TestCase

from .models import Business, Category, District


class SmokeTests(TestCase):
    def test_index_loads(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)


class ImportDataCommandTests(TestCase):
    def test_same_name_and_address_with_different_coordinates_creates_branches(self):
        payload = {
            "elements": [
                {
                    "type": "node",
                    "id": 1,
                    "lat": 36.201100,
                    "lon": 36.161100,
                    "tags": {"name": "Hatay Market", "shop": "supermarket"},
                },
                {
                    "type": "node",
                    "id": 2,
                    "lat": 36.202200,
                    "lon": 36.162200,
                    "tags": {"name": "Hatay Market", "shop": "supermarket"},
                },
            ]
        }

        with TemporaryDirectory() as tmp_dir:
            data_path = Path(tmp_dir) / "businesses.json"
            data_path.write_text(json.dumps(payload), encoding="utf-8")
            call_command("import_data", str(data_path), district="Hatay")

        self.assertEqual(Business.objects.filter(name="Hatay Market").count(), 2)

    def test_non_hatay_address_city_uses_fallback_district(self):
        payload = {
            "elements": [
                {
                    "type": "node",
                    "id": 1,
                    "lat": 36.201100,
                    "lon": 36.161100,
                    "tags": {
                        "name": "Hatay Firma",
                        "shop": "supermarket",
                        "addr:city": "Gaziantep",
                    },
                }
            ]
        }

        with TemporaryDirectory() as tmp_dir:
            data_path = Path(tmp_dir) / "businesses.json"
            data_path.write_text(json.dumps(payload), encoding="utf-8")
            call_command("import_data", str(data_path), district="Hatay")

        self.assertTrue(Business.objects.filter(name="Hatay Firma", district__name="Hatay").exists())
        self.assertFalse(District.objects.filter(name="Gaziantep").exists())

    def test_import_adds_turkish_category_fallback_address_and_description(self):
        payload = {
            "elements": [
                {
                    "type": "node",
                    "id": 1,
                    "lat": 36.201100,
                    "lon": 36.161100,
                    "tags": {
                        "name": "Hatay Danışmanlık",
                        "office": "consulting",
                        "operator": "Örnek Operatör",
                        "opening_hours": "Mo-Fr 09:00-18:00",
                    },
                }
            ]
        }

        with TemporaryDirectory() as tmp_dir:
            data_path = Path(tmp_dir) / "businesses.json"
            data_path.write_text(json.dumps(payload), encoding="utf-8")
            call_command("import_data", str(data_path), district="Hatay")

        business = Business.objects.get(name="Hatay Danışmanlık")
        self.assertEqual(business.category.name, "Danışmanlık")
        self.assertEqual(business.address, "Yaklaşık konum: Hatay, Türkiye")
        self.assertIn("Örnek Operatör", business.description)
        self.assertIn("Mo-Fr 09:00-18:00", business.description)

    def test_import_adds_commons_file_image(self):
        payload = {
            "elements": [
                {
                    "type": "node",
                    "id": 1,
                    "lat": 36.201100,
                    "lon": 36.161100,
                    "tags": {
                        "name": "Görselli Firma",
                        "shop": "supermarket",
                        "wikimedia_commons": "File:Example.jpg",
                    },
                }
            ]
        }

        with TemporaryDirectory() as tmp_dir:
            data_path = Path(tmp_dir) / "businesses.json"
            data_path.write_text(json.dumps(payload), encoding="utf-8")
            call_command("import_data", str(data_path), district="Hatay")

        business = Business.objects.get(name="Görselli Firma")
        self.assertEqual(
            business.image_url,
            "https://commons.wikimedia.org/wiki/Special:FilePath/Example.jpg",
        )
        self.assertEqual(business.image_source, "Wikimedia Commons")


class BusinessCoverTests(TestCase):
    def test_generated_cover_loads(self):
        category = Category.objects.create(name="Kafe", slug="kafe")
        district = District.objects.create(name="İskenderun", slug="iskenderun")
        business = Business.objects.create(
            name="Kapaklı Firma",
            address="İskenderun, Hatay",
            latitude="36.590000",
            longitude="36.170000",
            category=category,
            district=district,
        )

        response = self.client.get(f"/firma/{business.slug}/kapak.svg")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "image/svg+xml")
        self.assertContains(response, "Kapaklı Firma")
