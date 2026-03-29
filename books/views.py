from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.db import transaction
from django.utils import timezone
from django.core.cache import cache
from .models import Book, BorrowRecord
from django.contrib.auth import authenticate, logout as auth_logout
from django.contrib.auth.forms import AuthenticationForm


# ==================== 首页：图书列表 ====================
def book_list(request):
    """显示所有图书"""
    books = Book.objects.all()
    return render(request, 'book_list.html', {'books': books})


# ==================== 图书详情 ====================
def book_detail(request, book_id):
    """显示单本图书的详情"""
    book = get_object_or_404(Book, id=book_id)
    return render(request, 'book_detail.html', {'book': book})


# ==================== 借书功能（核心亮点：事务+行锁）====================
@login_required
@transaction.atomic
def borrow_book(request, book_id):
    """
    借书功能 - 简历核心亮点！
    使用 select_for_update() 行锁，防止并发借书时超借
    """
    try:
        # select_for_update() 给这行记录加锁，其他请求必须等待
        book = get_object_or_404(Book.objects.select_for_update(), id=book_id)

        # 检查库存（使用 available_copies）
        if book.available_copies <= 0:
            messages.error(request, f'《{book.title}》库存不足，无法借阅')
            return redirect('book_detail', book_id=book_id)

        # 检查用户是否已经借了这本书还没还（status='borrowed' 表示未归还）
        existing_borrow = BorrowRecord.objects.filter(
            user=request.user,
            book=book,
            status='borrowed'
        ).exists()

        if existing_borrow:
            messages.error(request, f'你已经借了《{book.title}》，请先归还')
            return redirect('my_borrows')

        # 减少可借库存
        book.available_copies -= 1
        book.save()

        # 创建借阅记录（添加 due_date）
        BorrowRecord.objects.create(
            user=request.user,
            book=book,
            borrow_date=timezone.now(),
            due_date=timezone.now() + timezone.timedelta(days=14),  # 14天后应还
            status='borrowed'
        )

        messages.success(request, f'✅ 成功借阅《{book.title}》')
        return redirect('my_borrows')

    except Exception as e:
        messages.error(request, f'借书失败：{str(e)}')
        return redirect('book_detail', book_id=book_id)


# ==================== 还书功能 ====================
@login_required
@transaction.atomic
def return_book(request, borrow_id):
    """
    还书功能 - 状态变更 + 库存加回
    """
    try:
        # 获取未归还的借阅记录（status='borrowed'）
        borrow_record = get_object_or_404(
            BorrowRecord,
            id=borrow_id,
            user=request.user,
            status='borrowed'
        )

        book = borrow_record.book

        # 更新借阅记录：status改为'returned'（已归还）
        borrow_record.status = 'returned'
        borrow_record.return_date = timezone.now()
        borrow_record.save()

        # 增加可借库存
        book.available_copies += 1
        book.save()

        messages.success(request, f'✅ 成功归还《{book.title}》')
        return redirect('my_borrows')

    except Exception as e:
        messages.error(request, f'还书失败：{str(e)}')
        return redirect('my_borrows')


# ==================== 我的借阅 ====================
@login_required
def my_borrows(request):
    """查看当前用户的借阅记录"""
    # 正在借阅的书（status='borrowed' 未归还）
    current_borrows = BorrowRecord.objects.filter(
        user=request.user,
        status='borrowed'
    ).select_related('book')

    # 历史借阅（status='returned' 已归还）
    history_borrows = BorrowRecord.objects.filter(
        user=request.user,
        status='returned'
    ).select_related('book')[:20]  # 最近20条

    return render(request, 'my_borrows.html', {
        'current_borrows': current_borrows,
        'history_borrows': history_borrows
    })


# ==================== 用户注册 ====================
def register(request):
    """用户注册"""
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # 注册后自动登录
            messages.success(request, f'欢迎 {user.username} 加入！')
            return redirect('book_list')
    else:
        form = UserCreationForm()

    return render(request, 'register.html', {'form': form})


# ==================== 用户登录 ====================
def user_login(request):
    """用户登录"""
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'欢迎回来，{user.username}！')
            return redirect('book_list')
        else:
            messages.error(request, '用户名或密码错误')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})


# ==================== 用户登出 ====================
def user_logout(request):
    """用户登出"""
    auth_logout(request)
    messages.success(request, '您已成功退出登录')
    return redirect('book_list')


# ==================== 图书搜索 ====================
def search_books(request):
    """搜索图书 - 带索引优化"""
    query = request.GET.get('q', '')
    books = []

    if query:
        books = Book.objects.filter(title__icontains=query) | Book.objects.filter(author__icontains=query)

    return render(request, 'search.html', {
        'books': books,
        'query': query
    })
