from django.contrib import admin
from django.utils.html import format_html
from .models import Cart, CartItem


# Register your models here.
class CartAdmin(admin.ModelAdmin):

    def kode_keranjang(self, obj):
        return format_html('<span class="af-mono">{}</span>', obj.cart_id)
    kode_keranjang.short_description = 'ID Keranjang'
    kode_keranjang.admin_order_field = 'cart_id'

    def jumlah_item(self, obj):
        total = obj.cartitem_set.count()
        badge = 'af-badge-gray' if total == 0 else 'af-badge-blue'
        return format_html('<span class="af-badge {}">{} item</span>', badge, total)
    jumlah_item.short_description = 'Isi'

    def dibuat(self, obj):
        return obj.date_added.strftime('%d %b %Y')
    dibuat.short_description = 'Tanggal Dibuat'
    dibuat.admin_order_field = 'date_added'

    list_display = ('kode_keranjang', 'jumlah_item', 'dibuat')
    search_fields = ('cart_id',)
    list_per_page = 25


class CartItemAdmin(admin.ModelAdmin):

    def produk(self, obj):
        thumb = ''
        if obj.product.images:
            thumb = format_html('<img src="{}" class="af-thumb">', obj.product.images.url)
        return format_html(
            '<div class="af-cell">{}<div><div class="af-cell-title">{}</div>'
            '<div class="af-cell-sub">Rp {}</div></div></div>',
            thumb, obj.product.product_name, '{:,.0f}'.format(obj.product.price).replace(',', '.'),
        )
    produk.short_description = 'Produk'
    produk.admin_order_field = 'product__product_name'

    def pengguna(self, obj):
        if obj.user:
            return format_html(
                '<div class="af-cell-title">{}</div><div class="af-cell-sub">{}</div>',
                obj.user.full_name(), obj.user.email,
            )
        return format_html('<span class="af-cell-sub">Tamu / belum login</span>')
    pengguna.short_description = 'Pengguna'

    def jumlah(self, obj):
        return format_html('<span class="af-qty-pill">×{}</span>', obj.quantity)
    jumlah.short_description = 'Qty'
    jumlah.admin_order_field = 'quantity'

    def subtotal(self, obj):
        return format_html('<span class="af-amount">Rp {}</span>', '{:,.0f}'.format(obj.sub_total()).replace(',', '.'))
    subtotal.short_description = 'Subtotal'

    def status(self, obj):
        if obj.is_active:
            return format_html('<span class="af-badge af-badge-green">Aktif</span>')
        return format_html('<span class="af-badge af-badge-gray">Nonaktif</span>')
    status.short_description = 'Status'
    status.admin_order_field = 'is_active'

    list_display = ('produk', 'pengguna', 'cart', 'jumlah', 'subtotal', 'status')
    list_filter = ('is_active',)
    search_fields = ('product__product_name', 'user__email', 'user__first_name', 'cart__cart_id')
    list_per_page = 25


admin.site.register(Cart, CartAdmin)
admin.site.register(CartItem, CartItemAdmin)
