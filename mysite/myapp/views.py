from django.shortcuts import render,get_object_or_404,reverse,redirect
from .models import Product,OrderDetail
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views import View
from django.http import JsonResponse,HttpResponseNotFound
import json
from .forms import ProductForm,UserRegistrationForm
from django.db.models import Sum
import datetime
from .services import OrderService

# Create your views here.
class IndexView(View):
    """Home page showing available products."""
    def get(self, request):
        products = Product.objects.all()
        return render(request,'myapp/index.html',{'products':products})

class ProductDetailView(LoginRequiredMixin, View):
    """Display a single product and provide checkout entry point."""
    def get(self, request, id):
        product = get_object_or_404(Product, id=id)
        stripe_publishable_key = settings.STRIPE_PUBLISHABLE_KEY
        return render(request, 'myapp/detail.html',{'product':product,'stripe_publishable_key':stripe_publishable_key})
    
    
@method_decorator(csrf_exempt, name='dispatch')
class CheckoutSessionView(LoginRequiredMixin, View):
    """Start a Stripe Checkout session and persist the local order."""
    def post(self, request, id):
        product = get_object_or_404(Product, id=id)
        service = OrderService()
        result = service.start_checkout(
            product=product,
            customer_email=request.user.email,
            success_url=request.build_absolute_uri(reverse('success')) + "?session_id={CHECKOUT_SESSION_ID}",
            cancel_url=request.build_absolute_uri(reverse('failed')),
        )
        return JsonResponse(result)
    
class PaymentSuccessView(LoginRequiredMixin, View):
    """Handle the return from Stripe and update order state."""
    def get(self, request):
        session_id = request.GET.get('session_id')
        if session_id is None:
            return HttpResponseNotFound()
        service = OrderService()
        order = service.mark_order_paid_from_session(session_id)
        return render(request,'myapp/payment_success.html',{'order':order})
    
class PaymentFailedView(View):
    """Render a failure page if checkout is cancelled or fails."""
    def get(self, request):
        return render(request,'myapp/failed.html')

class ProductCreateView(LoginRequiredMixin, View):
    """Create a new product for the signed-in seller."""
    def get(self, request):
        product_form = ProductForm()
        return render(request, 'myapp/create_product.html',{'product_form':product_form})
    
    def post(self, request):
        product_form = ProductForm(request.POST,request.FILES)
        if product_form.is_valid():
            new_product = product_form.save(commit=False)
            new_product.seller = request.user
            new_product.save()
            return redirect('index')
        return render(request, 'myapp/create_product.html',{'product_form':product_form})

class ProductEditView(LoginRequiredMixin, View):
    """Edit an existing product owned by the signed-in seller."""
    def get(self, request, id):
        product = get_object_or_404(Product, id=id)
        if product.seller != request.user:
            return redirect('invalid')
        product_form = ProductForm(instance=product)
        return render(request,'myapp/product_edit.html',{'product_form':product_form,'product':product})
    
    def post(self, request, id):
        product = get_object_or_404(Product, id=id)
        if product.seller != request.user:
            return redirect('invalid')
        product_form = ProductForm(request.POST, request.FILES, instance=product)
        if product_form.is_valid():
            product_form.save()
            return redirect('index')
        return render(request,'myapp/product_edit.html',{'product_form':product_form,'product':product})


class ProductDeleteView(LoginRequiredMixin, View):
    """Confirm and delete an existing product owned by the user."""
    def get(self, request, id):
        product = get_object_or_404(Product, id=id)
        if product.seller != request.user:
            return redirect('invalid')
        return render(request, 'myapp/delete.html',{'product':product})
    
    def post(self, request, id):
        product = get_object_or_404(Product, id=id)
        if product.seller != request.user:
            return redirect('invalid')
        product.delete()
        return redirect('index')

class DashboardView(LoginRequiredMixin, View):
    """Seller dashboard with product and sales summaries."""
    def get(self, request):
        products = Product.objects.filter(seller=request.user)
        return render(request, 'myapp/dashboard.html',{'products':products})

class RegisterView(View):
    """User registration with password validation."""
    def get(self, request):
        user_form = UserRegistrationForm()
        return render(request,'myapp/register.html',{'user_form':user_form})
    
    def post(self, request):
        user_form = UserRegistrationForm(request.POST)
        if user_form.is_valid():
            new_user = user_form.save(commit=False)
            new_user.set_password(user_form.cleaned_data['password'])
            new_user.save()
            return redirect('index')
        return render(request,'myapp/register.html',{'user_form':user_form})

class InvalidView(View):
    """Shown when the user attempts an unauthorised action."""
    def get(self, request):
        return render(request, 'myapp/invalid.html')

class PurchasesView(LoginRequiredMixin, View):
    """List of purchases for the signed-in user."""
    def get(self, request):
        orders = OrderDetail.objects.filter(customer_email=request.user.email)
        return render(request, 'myapp/purchases.html',{'orders':orders})

class SalesView(LoginRequiredMixin, View):
    """Sales analytics summary for the signed-in seller."""
    def get(self, request):
        orders = OrderDetail.objects.filter(product__seller=request.user)
        total_sales = orders.aggregate(Sum('amount'))
        
        #365 day sales sum
        last_year = datetime.date.today() - datetime.timedelta(days=365)
        data = OrderDetail.objects.filter(product__seller=request.user,created_on__gt=last_year)
        yearly_sales = data.aggregate(Sum('amount'))
        
        #30 day sales sum
        last_month = datetime.date.today() - datetime.timedelta(days=30)
        data = OrderDetail.objects.filter(product__seller=request.user,created_on__gt=last_month)
        monthly_sales = data.aggregate(Sum('amount'))
        
        #7 day sales sum
        last_week = datetime.date.today() - datetime.timedelta(days=7)
        data = OrderDetail.objects.filter(product__seller=request.user,created_on__gt=last_week)
        weekly_sales = data.aggregate(Sum('amount'))
        
        #Everday sum for the past 30 days
        daily_sales_sums = OrderDetail.objects.filter(product__seller=request.user).values('created_on__date').order_by('created_on__date').annotate(sum=Sum('amount'))
        
        product_sales_sums = OrderDetail.objects.filter(product__seller=request.user).values('product__name').order_by('product__name').annotate(sum=Sum('amount'))

        return render(request, 'myapp/sales.html',{'total_sales':total_sales,'yearly_sales':yearly_sales,'monthly_sales':monthly_sales,'weekly_sales':weekly_sales,'daily_sales_sums':daily_sales_sums,'product_sales_sums':product_sales_sums})