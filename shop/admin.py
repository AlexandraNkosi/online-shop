from django.contrib import admin
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from .models import Category, Product

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug']
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ['name']

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'display_price', 'on_sale', 'display_old_price', 'created_at', 'image_preview']
    list_filter = ['category', 'on_sale', 'created_at']
    search_fields = ['name']
    list_editable = ['on_sale']
    readonly_fields = ['created_at', 'image_preview', 'thumbnail_preview']
   
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'slug', 'description', 'category')
        }),
        ('Pricing (Emalangeni)', {
            'fields': ('price', 'old_price', 'on_sale'),
            'description': 'For sale items: Enter original price in "Old Price", sale price in "Price", and check "On Sale"'
        }),
        ('Images', {
            'fields': ('main_image', 'secondary_image', 'thumbnail_preview', 'image_preview')
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
   
    def display_price(self, obj):
        """Display price with Emalangeni symbol"""
        try:
            return f'E {float(obj.price):,.2f}'
        except:
            return f'E {obj.price}'
    display_price.short_description = 'Price (E)'
   
    def display_old_price(self, obj):
        """Display old price with Emalangeni symbol if on sale"""
        if obj.on_sale and obj.old_price:
            try:
                old_price_value = float(obj.old_price)
                return mark_safe(f'<del>E {old_price_value:,.2f}</del>')
            except:
                return mark_safe(f'<del>E {obj.old_price}</del>')
        return '-'
    display_old_price.short_description = 'Old Price (E)'
   
    def thumbnail_preview(self, obj):
        if obj.thumbnail:
            return format_html('<img src="{}" width="50" height="50" style="object-fit: cover; border-radius: 5px;" />', obj.thumbnail.url)
        return 'No thumbnail'
    thumbnail_preview.short_description = 'Thumbnail'
   
    def image_preview(self, obj):
        if obj.main_image:
            return format_html('<img src="{}" width="100" height="100" style="object-fit: cover; border-radius: 5px;" />', obj.main_image.url)
        return 'No Image'
    image_preview.short_description = 'Image Preview'
   
    def save_model(self, request, obj, form, change):
        """Auto-clear old_price when on_sale is unchecked"""
        if not obj.on_sale:
            obj.old_price = None
        super().save_model(request, obj, form, change)