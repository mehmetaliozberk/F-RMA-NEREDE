from django.contrib import admin

from .models import Business, Category, District


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "icon_class")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name",)


@admin.register(District)
class DistrictAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name",)


@admin.register(Business)
class BusinessAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "district", "phone", "has_image", "created_at")
    list_filter = ("category", "district", "created_at")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name", "address", "phone")
    readonly_fields = ("created_at",)
    fieldsets = (
        (
            None,
            {
                "fields": (
                    "name",
                    "slug",
                    "category",
                    "district",
                    "description",
                    "address",
                    ("phone", "website"),
                    ("latitude", "longitude"),
                )
            },
        ),
        (
            "Görsel",
            {
                "fields": (
                    "image_url",
                    "image_caption",
                    "image_source",
                )
            },
        ),
        ("Kayıt", {"fields": ("created_at",)}),
    )

    @admin.display(boolean=True, description="Görsel")
    def has_image(self, obj):
        return bool(obj.image_url)
