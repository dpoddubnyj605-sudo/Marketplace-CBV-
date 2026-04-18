from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, TemplateView, View
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import get_object_or_404, redirect
from django.core.mail import send_mail
from django.contrib.auth import login
from .models import Product, User
from .forms import SignUpForm, ProductForm

# 1. Регистрация (CreateView)
class RegisterView(CreateView):
    form_class = SignUpForm
    template_name = 'registration/register.html'
    success_url = reverse_lazy('index')

    def form_valid(self, form):
        response = super().form_valid(form)
        user = self.object
        # Отправка письма
        send_mail(
            'Добро пожаловать!',
            f'Привет, {user.username}! Вы успешно зарегистрированы.',
            'noreply@apple.com',
            [user.email],
            fail_silently=True,
        )
        login(self.request, user)
        return response

# 2. Главная страница (ListView)
class ProductListView(ListView):
    model = Product
    template_name = 'index.html'
    context_object_name = 'products'
    ordering = ['-id']

# 3. Детальная страница (DetailView)
class ProductDetailView(DetailView):
    model = Product
    template_name = 'detail.html'
    context_object_name = 'product'

# 4. Добавление товара (CreateView + Проверка на продавца)
class ProductCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = Product
    form_class = ProductForm
    template_name = 'product_form.html'
    success_url = reverse_lazy('index')

    def test_func(self):
        return self.request.user.role == 'seller'

    def form_valid(self, form):
        form.instance.seller = self.request.user
        return super().form_valid(form)

# 5. Редактирование товара (UpdateView)
class ProductUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Product
    form_class = ProductForm
    template_name = 'product_form.html'

    def test_func(self):
        product = self.get_object()
        return self.request.user == product.seller

    def get_success_url(self):
        return reverse_lazy('detail', kwargs={'pk': self.object.pk})

# 6. Удаление товара (DeleteView)
class ProductDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Product
    success_url = reverse_lazy('index')

    def test_func(self):
        product = self.get_object()
        return self.request.user == product.seller

    def get(self, request, *args, **kwargs):
        return self.post(request, *args, **kwargs)

# 7. Избранное (ListView с фильтрацией)
class FavoriteListView(LoginRequiredMixin, ListView):
    template_name = 'index.html'
    context_object_name = 'products'

    def get_queryset(self):
        return self.request.user.fav_products.all()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Ваше избранное'
        return context

# 8. Покупка (Action View)
class BuyProductView(LoginRequiredMixin, DetailView):
    model = Product
    template_name = 'success.html'

    def get(self, request, *args, **kwargs):
        product = self.get_object()
        # Логика отправки писем
        send_mail('Покупка', f'Вы купили {product.title}', 'sales@apple.com', [request.user.email])
        send_mail('Продажа', f'Товар {product.title} продан', 'sales@apple.com', [product.seller.email])
        return super().get(request, *args, **kwargs)

# 9. Переключение лайка (View)
class ToggleFavoriteView(LoginRequiredMixin, View):
    def get(self, request, pk):
        product = get_object_or_404(Product, pk=pk)
        if request.user in product.favorites.all():
            product.favorites.remove(request.user)
        else:
            product.favorites.add(request.user)
        return redirect(request.META.get('HTTP_REFERER', 'index'))
