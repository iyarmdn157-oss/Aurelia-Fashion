from django.contrib import admin
from django.utils.html import format_html
from .models import Payment, Order, OrderProduct


# Register your models here.
class OrderProductInline(admin.TabularInline):
    model = OrderProduct
    readonly_fields = ('payment', 'user', 'product', 'quantity', 'product_price', 'ordered')
    extra = 0


class OrderAdmin(admin.ModelAdmin):

    STATUS_BADGE = {
        'New': 'af-badge-blue',
        'Accepted': 'af-badge-orange',
        'Completed': 'af-badge-green',
        'Cancelled': 'af-badge-red',
    }

    def pesanan(self, obj):
        return format_html(
            '<div class="af-cell-title af-mono">{}</div><div class="af-cell-sub">{}</div>',
            obj.order_number, obj.created_at.strftime('%d %b %Y, %H:%M'),
        )
    pesanan.short_description = 'No. Pesanan'
    pesanan.admin_order_field = 'created_at'

    def pelanggan(self, obj):
        return format_html(
            '<div class="af-cell-title">{}</div><div class="af-cell-sub">{} · {}</div>',
            obj.full_name(), obj.phone, obj.email,
        )
    pelanggan.short_description = 'Pelanggan'
    pelanggan.admin_order_field = 'first_name'

    def total(self, obj):
        return format_html('<span class="af-amount">Rp {}</span>', '{:,.0f}'.format(obj.order_total).replace(',', '.'))
    total.short_description = 'Total'
    total.admin_order_field = 'order_total'

    def status_pesanan(self, obj):
        badge = self.STATUS_BADGE.get(obj.status, 'af-badge-gray')
        return format_html('<span class="af-badge {}">{}</span>', badge, obj.get_status_display())
    status_pesanan.short_description = 'Status'
    status_pesanan.admin_order_field = 'status'

    def pembayaran(self, obj):
        if obj.is_ordered:
            return format_html('<span class="af-badge af-badge-green">Lunas</span>')
        return format_html('<span class="af-badge af-badge-orange">Menunggu</span>')
    pembayaran.short_description = 'Pembayaran'
    pembayaran.admin_order_field = 'is_ordered'

    list_display = ['pesanan', 'pelanggan', 'city', 'total', 'status_pesanan', 'pembayaran']
    list_filter = ['status', 'is_ordered']
    search_fields = ['order_number', 'first_name', 'last_name', 'phone', 'email']
    list_per_page = 20
    inlines = [OrderProductInline]


admin.site.register(Payment)
admin.site.register(Order, OrderAdmin)
admin.site.register(OrderProduct)
