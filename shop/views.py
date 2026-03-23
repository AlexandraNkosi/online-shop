from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q
from .models import Category, Product
from .cart import Cart

def index(request):
    """Homepage - display all products"""
    products = Product.objects.all()
    categories = Category.objects.all()
    return render(request, 'shop/index.html', {
        'products': products,
        'categories': categories,
        'title': 'Home'
    })

def category(request, category_slug):
    """Display products by category"""
    category = get_object_or_404(Category, slug=category_slug)
    products = Product.objects.filter(category=category)
    categories = Category.objects.all()
    return render(request, 'shop/category.html', {
        'category': category,
        'products': products,
        'categories': categories,
        'title': category.name
    })

def product_detail(request, product_slug):
    """Display single product details"""
    product = get_object_or_404(Product, slug=product_slug)
    categories = Category.objects.all()
    
    # Get related products (same category, exclude current)
    related_products = Product.objects.filter(
        category=product.category
    ).exclude(id=product.id)[:4]
    
    return render(request, 'shop/product_detail.html', {
        'product': product,
        'categories': categories,
        'related_products': related_products,
        'title': product.name
    })

def search(request):
    """Search products by name"""
    query = request.GET.get('q', '')
    products = Product.objects.filter(name__icontains=query) if query else []
    categories = Category.objects.all()
    
    return render(request, 'shop/search.html', {
        'products': products,
        'categories': categories,
        'query': query,
        'title': f'Search: {query}'
    })

def cart_view(request):
    """Display cart contents"""
    cart = Cart(request)
    categories = Category.objects.all()
    total_price = cart.get_total_price()
    total_formatted = cart.get_total_price_formatted()
    
    return render(request, 'shop/cart.html', {
        'cart': cart,
        'categories': categories,
        'total_price': total_price,
        'total_formatted': total_formatted,
        'title': 'Shopping Cart'
    })

def add_to_cart(request, product_id):
    """Add product to cart"""
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    cart.add(product)
    return redirect('shop:cart_view')

def remove_from_cart(request, product_id):
    """Remove product from cart"""
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    cart.remove(product)
    return redirect('shop:cart_view')

def update_cart(request, product_id):
    """Update cart item quantity"""
    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))
        cart = Cart(request)
        cart.update_quantity(product_id, quantity)
    return redirect('shop:cart_view')
