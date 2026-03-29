from django.contrib import admin
from .models import Book, BorrowRecord

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'isbn', 'total_copies', 'available_copies']
    list_filter = ['author', 'publisher']
    search_fields = ['title', 'author', 'isbn']
    list_editable = ['available_copies']
    list_per_page = 20

@admin.register(BorrowRecord)
class BorrowRecordAdmin(admin.ModelAdmin):
    list_display = ['book', 'user', 'borrow_date', 'due_date', 'status']
    list_filter = ['status', 'borrow_date']
    search_fields = ['book__title', 'user__username']
    date_hierarchy = 'borrow_date'
    list_per_page = 20
    raw_id_fields = ['book', 'user']  # 优化外键查询