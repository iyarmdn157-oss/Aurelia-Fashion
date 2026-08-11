from django.shortcuts import render, redirect
from django.http import JsonResponse
from .forms import OrderForm
import datetime
import json
from .models import Order, Payment, OrderProduct
from store.models import Product
from carts.models import Cart, CartItem
from carts.views import _cart_id, _get_buy_now_cart_items, _clear_buy_now
from django.core.mail import EmailMessage
from django.template.loader import render_to_string


def payments(request):
    if request.method == 'POST':
        try:
            raw_body = request.body
            print('PAYMENTS RAW BODY:', raw_body)
            if isinstance(raw_body, bytes):
                raw_body = raw_body.decode('utf-8')
            print('PAYMENTS RAW BODY DECODED:', raw_body)

            body = json.loads(raw_body)
            print('PAYMENTS PARSED BODY:', body)

            order = Order.objects.get(
                user=request.user,
                is_ordered=False,
                order_number=body['orderID']
            )
        except json.JSONDecodeError as e:
            print('JSON decode error in payments():', e)
            return JsonResponse({'error': 'Invalid JSON'}, status=400)
        except Order.DoesNotExist:
            print('Order not found for orderID:', body.get('orderID') if isinstance(body, dict) else None)
            return JsonResponse({'error': 'Order tidak ditemukan'}, status=400)
        except Exception as e:
            import traceback
            traceback.print_exc()
            return JsonResponse({'error': str(e)}, status=400)

        cart_items = _get_current_order_items(request)

        if not cart_items:
            return JsonResponse({'error': 'Cart kosong'}, status=400)

        payment_method = body['payment_method']
        payment = Payment.objects.create(
            user=request.user,
            payment_id=body['transID'],
            payment_method=payment_method,
            amount_id=str(order.order_total),
            status=body['status'],
        )

        order.payment = payment
        order.is_ordered = True
        order.save()

        for item in cart_items:
            item_product = item.product
            item_quantity = item.quantity

            orderproduct = OrderProduct.objects.create(
                order=order,
                payment=payment,
                user=request.user,
                product=item_product,
                quantity=item_quantity,
                product_price=item_product.price,
                ordered=True,
            )

            product_variation = item.variation.all() if hasattr(item.variation, 'all') else item.variation
            if product_variation:
                orderproduct.variation.set(product_variation)

            item_product.stock -= item_quantity
            item_product.save()

        if request.session.get('buy_now'):
            _clear_buy_now(request)
        else:
            CartItem.objects.filter(user=request.user).delete()

        try:
            mail_subject = 'Pesanan berhasil dibuat'

            body = render_to_string(
                'orders/order_recieved_email.html',
                {
                    'user': request.user,
                    'order': order,
                }
            )

            to_email = request.user.email

            send_email = EmailMessage(
                mail_subject,
                body,
                to=[to_email]
            )

            send_email.send()

        except Exception as e:
            print("Email gagal dikirim:", e)

        data = {
            'order_number': order.order_number,
            'transID': payment.payment_id,
        }
        return JsonResponse(data)

    order_number = request.GET.get('order_number')
    order = Order.objects.filter(user=request.user, is_ordered=False, order_number=order_number).first()
    if not order:
        return redirect('checkout')

    cart_items = _get_current_order_items(request)
    total = 0
    for cart_item in cart_items:
        total += cart_item.product.price * cart_item.quantity

    context = {
        'order': order,
        'cart_items': cart_items,
        'total': total,
        'tax': 0,
        'grand_total': order.order_total,
    }

    return render(request, 'orders/payments.html', context)


# Create your views here.
def _get_current_order_items(request):
    buy_now_items = _get_buy_now_cart_items(request)
    if buy_now_items:
        return buy_now_items

    if request.user.is_authenticated:
        return CartItem.objects.filter(user=request.user, is_active=True)

    try:
        cart = Cart.objects.get(cart_id=_cart_id(request))
        return CartItem.objects.filter(cart=cart, is_active=True)
    except Cart.DoesNotExist:
        return CartItem.objects.none()


def place_order(request, total=0, quantity=0):
    current_user = request.user
    buy_now_items = _get_buy_now_cart_items(request)

    if buy_now_items is not None:
        cart_items = buy_now_items
        cart_count = len(cart_items)
    else:
        cart_items = CartItem.objects.filter(user=current_user)
        cart_count = cart_items.count()

    if cart_count <= 0:
        return redirect('store')

    tax = 0
    grand_total = total

    for cart_item in cart_items:
        total += (cart_item.product.price * cart_item.quantity)
        quantity += cart_item.quantity

    tax = 0
    grand_total = total

    if request.method == 'POST':
        form = OrderForm(request.POST)

        if form.is_valid():
            if not form.is_valid():
                print(form.errors)

            data = Order()
            data.user = current_user
            data.first_name = form.cleaned_data['first_name']
            data.last_name = form.cleaned_data['last_name']
            data.phone = form.cleaned_data['phone']
            data.email = form.cleaned_data['email']
            data.address_line_1 = form.cleaned_data['address_line_1']
            data.address_line_2 = form.cleaned_data['address_line_2']
            data.country = form.cleaned_data['country']
            data.city = form.cleaned_data['city']
            data.state = form.cleaned_data['state']
            data.order_note = form.cleaned_data['order_note']
            data.payment_method = request.POST.get('payment_method', 'Transfer Bank')
            data.order_total = grand_total
            data.tax = tax
            data.ip = request.META.get('REMOTE_ADDR')
            data.save()

            # Membuat nomor pesanan
            current_date = datetime.date.today().strftime("%Y%m%d")
            order_number = current_date + str(data.id)
            data.order_number = order_number
            data.save()

            order = Order.objects.get(
                user=current_user,
                is_ordered=False,
                order_number=order_number
            )

            context = {
                'order': order,
                'cart_items': cart_items,
                'total': total,
                'grand_total': grand_total,
            }
            return render(request, 'orders/payments.html', context)

        # Jika form tidak valid
        print(form.errors)

        return render(request, 'store/checkout.html', {
            'cart_items': cart_items,
            'total': total,
            'tax': tax,
            'grand_total': grand_total,
        })

    return redirect('checkout')

def order_complete(request):
    order_number = request.GET.get('order_number')
    transID = request.GET.get('payment_id')

    try:
        order = Order.objects.get(order_number=order_number, is_ordered=True)
        ordered_products = OrderProduct.objects.filter(order_id=order.id)

        subtotal = 0
        for i in ordered_products:
            subtotal += i.product_price*i.quantity

        payment = Payment.objects.get(payment_id=transID)

        context = {
            'order': order,
            'ordered_products': ordered_products,
            'order_number': order.order_number,
            'transID': payment.payment_id,
            'payment': payment,
            'subtotal': subtotal,
        }

        return render(request, 'orders/order_complete.html', context)

    except(Payment.DoesNotExist, Order.DoesNotExist):
        return redirect('home')
