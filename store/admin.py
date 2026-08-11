from django.contrib import admin
from django.utils.html import format_html
from .models import Product, Variation, ReviewRating, ProductGallery
import admin_thumbnails


@admin_thumbnails.thumbnail('image')
class ProductGalleryInLine(admin.TabularInline):
    model = ProductGallery
    extra = 1


class ProductAdmin(admin.ModelAdmin):

    def produk(self, obj):
        thumb = format_html('<img src="{}" class="af-thumb">', obj.images.url) if obj.images else ''
        return format_html(
            '<div class="af-cell">{}<div><div class="af-cell-title">{}</div>'
            '<div class="af-cell-sub">{}</div></div></div>',
            thumb, obj.product_name, obj.category.category_name,
        )
    produk.short_description = 'Produk'
    produk.admin_order_field = 'product_name'

    def harga(self, obj):
        return format_html('<span class="af-amount">Rp {}</span>', '{:,.0f}'.format(obj.price).replace(',', '.'))
    harga.short_description = 'Harga'
    harga.admin_order_field = 'price'

    def stok(self, obj):
        if obj.stock <= 0:
            badge = 'af-badge-red'
        elif obj.stock <= 5:
            badge = 'af-badge-orange'
        else:
            badge = 'af-badge-green'
        return format_html('<span class="af-badge {}">{} pcs</span>', badge, obj.stock)
    stok.short_description = 'Stok'
    stok.admin_order_field = 'stock'

    def status(self, obj):
        if obj.is_available:
            return format_html('<span class="af-badge af-badge-green">Tersedia</span>')
        return format_html('<span class="af-badge af-badge-gray">Disembunyikan</span>')
    status.short_description = 'Status'
    status.admin_order_field = 'is_available'

    def diperbarui(self, obj):
        return obj.modified_date.strftime('%d %b %Y')
    diperbarui.short_description = 'Diperbarui'
    diperbarui.admin_order_field = 'modified_date'

    list_display = ('produk', 'harga', 'stok', 'diperbarui', 'status')
    list_filter = ('category', 'is_available')
    search_fields = ('product_name', 'category__category_name')
    prepopulated_fields = {'slug': ('product_name',)}
    inlines = [ProductGalleryInLine]
    list_per_page = 20


class VariationAdmin(admin.ModelAdmin):

    def status(self, obj):
        if obj.is_active:
            return format_html('<span class="af-badge af-badge-green">Aktif</span>')
        return format_html('<span class="af-badge af-badge-gray">Nonaktif</span>')
    status.short_description = 'Status'

    list_display = ('product', 'variation_category', 'variation_value', 'status')
    list_editable = ()
    list_filter = ('product', 'variation_category', 'variation_value', 'is_active')
    search_fields = ('product__product_name', 'variation_value')
    list_per_page = 25


admin.site.register(Product, ProductAdmin)
admin.site.register(Variation, VariationAdmin)
admin.site.register(ReviewRating)
admin.site.register(ProductGallery)
