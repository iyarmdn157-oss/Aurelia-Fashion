from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.admin.sites import AdminSite
from django.db.models import Sum, Count
from django.db.models.functions import TruncDate
from django.utils import timezone
from datetime import timedelta
import json
from .models import Account, UserProfile
from django.utils.html import format_html
from django.contrib import admin

admin.site.site_header = "Aurelia Fashion"
admin.site.site_title = "Admin Aurelia Fashion"
admin.site.index_title = "Dashboard Administrator"


# ---------------------------------------------------------------------------
# Tambahkan statistik ringkas (total order, pendapatan, produk, pelanggan)
# ke context setiap halaman admin, supaya bisa ditampilkan di dashboard
# (templates/admin/index.html) tanpa perlu membuat AdminSite kustom baru.
# ---------------------------------------------------------------------------
_original_each_context = AdminSite.each_context


def _each_context_with_stats(self, request):
    context = _original_each_context(self, request)
    try:
        from orders.models import Order, OrderProduct
        from store.models import Product

        paid_orders = Order.objects.filter(is_ordered=True)

        # --- Tren pendapatan & jumlah pesanan 14 hari terakhir ---
        today = timezone.localdate()
        start_date = today - timedelta(days=13)
        daily_qs = (
            paid_orders.filter(created_at__date__gte=start_date)
            .annotate(hari=TruncDate('created_at'))
            .values('hari')
            .annotate(total=Sum('order_total'), jumlah=Count('id'))
        )
        daily_map = {row['hari']: row for row in daily_qs}

        chart_labels, chart_revenue, chart_orders = [], [], []
        for i in range(14):
            d = start_date + timedelta(days=i)
            row = daily_map.get(d)
            chart_labels.append(d.strftime('%d/%m'))
            chart_revenue.append(round(row['total'], 0) if row and row['total'] else 0)
            chart_orders.append(row['jumlah'] if row else 0)

        # --- Distribusi status pesanan ---
        status_display = dict(Order.STATUS)
        status_rows = Order.objects.values('status').annotate(jumlah=Count('id')).order_by('-jumlah')
        status_labels = [status_display.get(row['status'], row['status']) for row in status_rows]
        status_values = [row['jumlah'] for row in status_rows]

        # --- 5 produk terlaris (berdasarkan total qty terjual) ---
        top_qs = (
            OrderProduct.objects.values('product__product_name')
            .annotate(total_qty=Sum('quantity'))
            .order_by('-total_qty')[:5]
        )
        top_labels = [row['product__product_name'] for row in top_qs]
        top_values = [row['total_qty'] or 0 for row in top_qs]

        context.update({
            'af_total_orders': paid_orders.count(),
            'af_pending_orders': Order.objects.filter(status='New').count(),
            'af_total_revenue': paid_orders.aggregate(total=Sum('order_total'))['total'] or 0,
            'af_total_products': Product.objects.count(),
            'af_total_customers': Account.objects.filter(is_superadmin=False).count(),
            'af_recent_orders': Order.objects.order_by('-created_at')[:5],
            'af_chart_labels': json.dumps(chart_labels),
            'af_chart_revenue': json.dumps(chart_revenue),
            'af_chart_orders': json.dumps(chart_orders),
            'af_status_labels': json.dumps(status_labels),
            'af_status_values': json.dumps(status_values),
            'af_top_labels': json.dumps(top_labels),
            'af_top_values': json.dumps(top_values),
        })
    except Exception:
        # Jangan sampai dashboard error hanya karena statistik gagal dihitung
        # (misalnya saat migrasi belum lengkap).
        pass
    return context


AdminSite.each_context = _each_context_with_stats


class AccountAdmin(UserAdmin):

    def pengguna(self, obj):
        initial = (obj.first_name or obj.email or '?')[:1].upper()
        return format_html(
            '<div class="af-cell">'
            '<div class="af-avatar-fallback">{}</div>'
            '<div><div class="af-cell-title">{}</div>'
            '<div class="af-cell-sub">{}</div></div>'
            '</div>',
            initial, obj.full_name(), obj.email,
        )
    pengguna.short_description = 'Pengguna'
    pengguna.admin_order_field = 'first_name'

    def status_akun(self, obj):
        if obj.is_superadmin:
            return format_html('<span class="af-badge af-badge-blue">Superadmin</span>')
        if obj.is_active:
            return format_html('<span class="af-badge af-badge-green">Aktif</span>')
        return format_html('<span class="af-badge af-badge-red">Nonaktif</span>')
    status_akun.short_description = 'Status'
    status_akun.admin_order_field = 'is_active'

    def bergabung(self, obj):
        return format_html(
            '<span class="af-cell-title" style="font-weight:500;">{}</span>',
            obj.date_joinded.strftime('%d %b %Y'),
        )
    bergabung.short_description = 'Bergabung'
    bergabung.admin_order_field = 'date_joinded'

    list_display = ('pengguna', 'username', 'phone_number', 'bergabung', 'status_akun')
    search_fields = ('email', 'first_name', 'last_name', 'username', 'phone_number')
    readonly_fields = ('last_login', 'date_joinded')
    ordering = ('-date_joinded',)
    list_per_page = 20

    filter_horizontal = ()
    list_filter = ('is_active', 'is_superadmin', 'is_staff')
    fieldsets = ()


class UserProfileAdmin(admin.ModelAdmin):
    def thumbnail(self, obj):
        if obj.profile_picture:
            return format_html('<img src="{}" class="af-thumb af-thumb-round">', obj.profile_picture.url)
        initial = (obj.user.first_name or '?')[:1].upper()
        return format_html('<div class="af-avatar-fallback">{}</div>', initial)
    thumbnail.short_description = 'Foto'

    def pengguna(self, obj):
        return format_html(
            '<div class="af-cell-title">{}</div><div class="af-cell-sub">{}</div>',
            obj.user.full_name(), obj.user.email,
        )
    pengguna.short_description = 'Pengguna'
    pengguna.admin_order_field = 'user__first_name'

    def alamat(self, obj):
        bagian = [b for b in [obj.full_address().strip(), obj.city, obj.state, obj.country] if b]
        if not bagian:
            return format_html('<span class="af-cell-sub">Belum diisi</span>')
        return format_html(
            '<div class="af-cell-title">{}</div><div class="af-cell-sub">{}</div>',
            bagian[0] or '-', ', '.join(bagian[1:]) or '-',
        )
    alamat.short_description = 'Alamat'

    list_display = ('thumbnail', 'pengguna', 'alamat')
    search_fields = ('user__first_name', 'user__last_name', 'user__email', 'city', 'state', 'country')
    list_per_page = 20


# Register your models here.
admin.site.register(Account, AccountAdmin)
admin.site.register(UserProfile, UserProfileAdmin)
