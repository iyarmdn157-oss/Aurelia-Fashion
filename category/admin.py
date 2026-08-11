from django.contrib import admin
from django.utils.html import format_html
from .models import Category

# Register your models here.

class CategoryAdmin(admin.ModelAdmin):

    def kategori(self, obj):
        thumb = format_html('<img src="{}" class="af-thumb">', obj.cat_image.url) if obj.cat_image else ''
        return format_html(
            '<div class="af-cell">{}<div><div class="af-cell-title">{}</div>'
            '<div class="af-cell-sub">{}</div></div></div>',
            thumb, obj.category_name, obj.description[:60] or '—',
        )
    kategori.short_description = 'Kategori'
    kategori.admin_order_field = 'category_name'

    def jumlah_produk(self, obj):
        total = obj.product_set.count()
        badge = 'af-badge-gray' if total == 0 else 'af-badge-blue'
        return format_html('<span class="af-badge {}">{} produk</span>', badge, total)
    jumlah_produk.short_description = 'Produk'

    prepopulated_fields = {'slug': ('category_name',)}
    list_display = ('kategori', 'slug', 'jumlah_produk')
    search_fields = ('category_name', 'description')



admin.site.register(Category, CategoryAdmin)
