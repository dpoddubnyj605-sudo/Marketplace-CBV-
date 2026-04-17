from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from .models import Product, User
from .forms import SignUpForm, ProductForm


# 1. Регистрация пользователя
def register(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Письмо при регистрации
            send_mail(
                'Добро пожаловать!',
                f'Привет, {user.username}! Вы успешно зарегистрированы на Apple Store.',
                'noreply@apple.com',
                [user.email],
                fail_silently=True,
            )
            login(request, user)
            return redirect('index')
    else:
        form = SignUpForm()
    return render(request, 'registration/register.html', {'form': form})


# 2. Главная страница (Витрина)
def index(request):
    products = Product.objects.all().order_by('-id')
    return render(request, 'index.html', {'products': products})


# 3. Подробное описание товара
def detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, 'detail.html', {'product': product})


# 4. Добавление и редактирование товара (только для продавца)
@login_required
def product_upsert(request, pk=None):
    if request.user.role != 'seller':
        return redirect('index')

    instance = get_object_or_404(Product, pk=pk) if pk else None

    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=instance)
        if form.is_valid():
            product = form.save(commit=False)
            product.seller = request.user
            product.save()
            return redirect('detail', pk=product.pk)
    else:
        form = ProductForm(instance=instance)

    return render(request, 'product_form.html', {'form': form, 'edit': pk is not None})


# 5. Удаление товара
@login_required
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    # Проверка, что удаляет именно владелец
    if product.seller == request.user:
        product.delete()
    return redirect('index')


# 6. Добавление/Удаление из избранного
@login_required
def toggle_fav(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.user in product.favorites.all():
        product.favorites.remove(request.user)
    else:
        product.favorites.add(request.user)
    return redirect(request.META.get('HTTP_REFERER', 'index'))


# 7. Страница избранного
@login_required
def favorites_list(request):
    products = request.user.fav_products.all()
    return render(request, 'index.html', {'products': products, 'title': 'Ваше избранное'})


# 8. Покупка товара (с уведомлениями)
@login_required
def buy(request, pk):
    product = get_object_or_404(Product, pk=pk)

    # Письмо покупателю
    send_mail(
        'Подтверждение покупки',
        f'Вы приобрели "{product.title}" за {product.price} $.',
        'sales@apple.com',
        [request.user.email],
        fail_silently=True,
    )

    # Письмо продавцу
    send_mail(
        'У вас новый заказ!',
        f'Пользователь {request.user.username} купил ваш товар: "{product.title}".',
        'sales@apple.com',
        [product.seller.email],
        fail_silently=True,
    )

    return render(request, 'success.html', {'product': product})
