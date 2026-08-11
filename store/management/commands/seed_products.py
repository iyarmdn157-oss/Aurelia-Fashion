import random

from django.core.management.base import BaseCommand
from django.utils.text import slugify

from store.models import Product
from category.models import Category


DESCRIPTION = (
    "Produk fashion premium dari Aurelia Fashion dengan material berkualitas tinggi, "
    "desain modern, nyaman digunakan untuk aktivitas sehari-hari maupun acara formal."
)


class Command(BaseCommand):
    help = 'Delete existing Product objects and seed 30 new fashion products.'

    def handle(self, *args, **options):
        self.stdout.write(self.style.WARNING('Deleting all existing Product objects...'))
        Product.objects.all().delete()

        category_names = ['Wanita', 'Pria', 'Sepatu', 'Tas']
        categories = {}
        for name in category_names:
            slug = slugify(name)
            cat, created = Category.objects.get_or_create(category_name=name, defaults={'slug': slug})
            categories[name] = cat
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created category: {name}'))

        products = [
            # WANITA
            ('Dress Satin Elegance', 349000, 'Wanita'),
            ('Korean Blouse Cream', 199000, 'Wanita'),
            ('Oversized Shirt White', 229000, 'Wanita'),
            ('Pleated Skirt Black', 249000, 'Wanita'),
            ('High Waist Jeans Blue', 329000, 'Wanita'),
            ('Floral Midi Dress', 379000, 'Wanita'),
            ('Knit Cardigan Beige', 289000, 'Wanita'),
            ('Crop Blazer Soft Pink', 419000, 'Wanita'),
            # PRIA
            ('Oxford Shirt White', 279000, 'Pria'),
            ('Slim Fit Chino Pants', 329000, 'Pria'),
            ('Hoodie Basic Black', 359000, 'Pria'),
            ('Polo Shirt Navy', 249000, 'Pria'),
            ('Denim Jacket Vintage', 499000, 'Pria'),
            ('Cargo Pants Army', 379000, 'Pria'),
            ('Linen Shirt Beige', 299000, 'Pria'),
            ('Oversized T-Shirt Premium', 189000, 'Pria'),
            # SEPATU
            ('Sneakers Urban White', 699000, 'Sepatu'),
            ('Running Shoes Pro', 799000, 'Sepatu'),
            ('Heels Classic Nude', 459000, 'Sepatu'),
            ('Loafers Leather Brown', 649000, 'Sepatu'),
            ('Sandal Casual Black', 259000, 'Sepatu'),
            ('Flat Shoes Elegant', 339000, 'Sepatu'),
            ('Boots Premium Black', 859000, 'Sepatu'),
            # TAS
            ('Tote Bag Canvas', 219000, 'Tas'),
            ('Sling Bag Premium', 399000, 'Tas'),
            ('Mini Handbag Black', 499000, 'Tas'),
            ('Backpack Daily', 459000, 'Tas'),
            ('Shoulder Bag Luxury', 589000, 'Tas'),
            ('Crossbody Bag Brown', 429000, 'Tas'),
            ('Leather Office Bag', 699000, 'Tas'),
        ]

        created_count = 0
        self.stdout.write(self.style.NOTICE('Seeding products...'))
        for name, price, cat_name in products:
            slug = slugify(name)
            stock = random.randint(20, 80)
            category = categories.get(cat_name)
            product, created = Product.objects.get_or_create(
                product_name=name,
                defaults={
                    'slug': slug,
                    'description': DESCRIPTION,
                    'price': price,
                    'stock': stock,
                    'is_available': True,
                    'category': category,
                    'images': 'photos/products/placeholder.jpg',
                }
            )
            if created:
                created_count += 1
                self.stdout.write(self.style.SUCCESS(f'Created product: {name}'))
            else:
                # update fields in case product existed but was retained
                product.slug = slug
                product.description = DESCRIPTION
                product.price = price
                product.stock = stock
                product.is_available = True
                product.category = category
                if not product.images:
                    product.images = 'photos/products/placeholder.jpg'
                product.save()

        self.stdout.write(self.style.SUCCESS(f'Done. {created_count} products created/updated.'))
