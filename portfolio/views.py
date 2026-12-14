from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.decorators import api_view
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from .models import Customer, Investment, Stock
from .serializers import (
    CustomerSerializer,
    InvestmentSerializer,
    RegisterSerializer,
    StockSerializer,
    UserSerializer,
)


def visible_customers(user):
    return Customer.objects.all() if user.is_superuser else Customer.objects.filter(agent=user)


def visible_investments(user):
    return Investment.objects.all() if user.is_superuser else Investment.objects.filter(customer__agent=user)


def visible_stocks(user):
    return Stock.objects.all() if user.is_superuser else Stock.objects.filter(customer__agent=user)


@api_view(['GET', 'POST'])
def customer_list(request):
    if request.method == 'GET':
        serializer = CustomerSerializer(visible_customers(request.user), context={'request': request}, many=True)
        return Response({'data': serializer.data})

    serializer = CustomerSerializer(data=request.data, context={'request': request})
    if serializer.is_valid():
        serializer.save(agent=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'DELETE'])
def getCustomer(request, pk):
    customer = get_object_or_404(visible_customers(request.user), pk=pk)
    if request.method == 'GET':
        return Response(CustomerSerializer(customer, context={'request': request}).data)
    if request.method == 'DELETE':
        customer.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    serializer = CustomerSerializer(customer, data=request.data, context={'request': request})
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'POST'])
def investment_list(request):
    if request.method == 'GET':
        serializer = InvestmentSerializer(visible_investments(request.user), context={'request': request}, many=True)
        return Response({'data': serializer.data})

    serializer = InvestmentSerializer(data=request.data, context={'request': request})
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'DELETE'])
def getInvestment(request, pk):
    investment = get_object_or_404(visible_investments(request.user), pk=pk)
    if request.method == 'GET':
        return Response(InvestmentSerializer(investment, context={'request': request}).data)
    if request.method == 'DELETE':
        investment.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    serializer = InvestmentSerializer(investment, data=request.data, context={'request': request})
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'POST'])
def stock_list(request):
    if request.method == 'GET':
        serializer = StockSerializer(visible_stocks(request.user), context={'request': request}, many=True)
        return Response({'data': serializer.data})

    serializer = StockSerializer(data=request.data, context={'request': request})
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'DELETE'])
def getStock(request, pk):
    stock = get_object_or_404(visible_stocks(request.user), pk=pk)
    if request.method == 'GET':
        return Response(StockSerializer(stock, context={'request': request}).data)
    if request.method == 'DELETE':
        stock.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    serializer = StockSerializer(stock, data=request.data, context={'request': request})
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    permission_classes = (AllowAny,)
    serializer_class = RegisterSerializer


@api_view(['GET', 'POST'])
def my_customer_list(request):
    # Preserve the older URL while enforcing the same ownership rules.
    if request.method == 'GET':
        serializer = CustomerSerializer(visible_customers(request.user), context={'request': request}, many=True)
        return Response({'data': serializer.data})

    serializer = CustomerSerializer(data=request.data, context={'request': request})
    if serializer.is_valid():
        serializer.save(agent=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
def getUser(request):
    user = get_object_or_404(User, pk=request.user.id)
    return Response(UserSerializer(user, context={'request': request}).data)
