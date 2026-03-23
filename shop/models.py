from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from PIL import Image
import os
from io import BytesIO
from django.core.files.base import ContentFile
from django.core.files.uploadedfile import InMemoryUploadedFile

class Category(models.Model):
    name = models.CharField(max_length=200, unique=True)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
   
    class Meta:
        verbose_name_plural = "Categories"
        ordering = ['name']
   
    def __str__(self):
        return self.name
   
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)
   
    def get_absolute_url(self):
        return reverse('shop:category', args=[self.slug])


class Product(models.Model):
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    description = models.TextField(blank=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products')
   
    # Pricing
    price = models.DecimalField(max_digits=10, decimal_places=2)
    old_price = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    on_sale = models.BooleanField(default=False)
   
    # Images
    main_image = models.ImageField(upload_to='products/', verbose_name="Main Image")
    secondary_image = models.ImageField(upload_to='products/', blank=True, null=True, verbose_name="Secondary Image")
   
    # Thumbnail for fast loading
    thumbnail = models.ImageField(upload_to='products/thumbnails/', blank=True, null=True)
   
    # Timestamp
    created_at = models.DateTimeField(auto_now_add=True)
   
    class Meta:
        ordering = ['-created_at']
   
    def __str__(self):
        return self.name
   
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
       
        # Save the model first to get the instance
        super().save(*args, **kwargs)
       
        # Optimize main image
        if self.main_image:
            self.optimize_image(self.main_image, is_main=True)
       
        # Optimize secondary image
        if self.secondary_image:
            self.optimize_image(self.secondary_image, is_main=False)
   
    def optimize_image(self, image_field, is_main=True):
        """Optimize image: resize, compress, convert to WebP"""
        try:
            # Open the image
            img = Image.open(image_field.path)
           
            # Convert RGBA to RGB if needed
            if img.mode == 'RGBA':
                rgb_img = Image.new('RGB', img.size, (255, 255, 255))
                rgb_img.paste(img, mask=img.split()[3])
                img = rgb_img
           
            # Set quality based on image type
            quality = 85 if is_main else 80
           
            # Resize main image to max 800x800 (product detail)
            if is_main:
                if img.width > 800 or img.height > 800:
                    img.thumbnail((800, 800), Image.Resampling.LANCZOS)
               
                # Create thumbnail (200x200 for cards)
                thumb = img.copy()
                thumb.thumbnail((200, 200), Image.Resampling.LANCZOS)
               
                # Save thumbnail as WebP
                thumb_io = BytesIO()
                thumb.save(thumb_io, format='WEBP', quality=70, optimize=True)
                thumb_filename = f"{os.path.splitext(os.path.basename(image_field.name))[0]}_thumb.webp"
                self.thumbnail.save(thumb_filename, ContentFile(thumb_io.getvalue()), save=False)
           
            # Resize secondary image to max 400x400
            else:
                if img.width > 400 or img.height > 400:
                    img.thumbnail((400, 400), Image.Resampling.LANCZOS)
           
            # Save optimized image as WebP
            output_io = BytesIO()
            img.save(output_io, format='WEBP', quality=quality, optimize=True)
           
            # Create new filename with .webp extension
            base_name = os.path.splitext(os.path.basename(image_field.name))[0]
            webp_filename = f"{base_name}.webp"
           
            # Save the optimized image
            image_field.save(webp_filename, ContentFile(output_io.getvalue()), save=False)
           
        except Exception as e:
            print(f"Error optimizing image: {e}")
   
    def get_absolute_url(self):
        return reverse('shop:product_detail', args=[self.slug])
   
    def get_price_display(self):
        """Returns formatted price with currency"""
        if self.on_sale and self.old_price:
            return f'E {self.price:,.2f}'
        return f'E {self.price:,.2f}'
   
    def get_old_price_display(self):
        """Returns formatted old price with currency if on sale"""
        if self.on_sale and self.old_price:
            return f'E {self.old_price:,.2f}'
        return None
   
    def get_price_raw(self):
        """Returns raw price for calculations"""
        return self.price
   
    def get_old_price_raw(self):
        """Returns raw old price for calculations"""
        return self.old_price if self.old_price else None
   
    def get_discount_percentage(self):
        """Calculate discount percentage if on sale"""
        if self.on_sale and self.old_price and self.old_price > 0:
            discount = ((self.old_price - self.price) / self.old_price) * 100
            return round(discount)
        return 0