from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone


class Book(models.Model):
    """图书模型"""
    title = models.CharField('书名', max_length=200)
    author = models.CharField('作者', max_length=100)
    isbn = models.CharField('ISBN', max_length=13, unique=True)
    publisher = models.CharField('出版社', max_length=100)
    publish_date = models.DateField('出版日期')
    total_copies = models.IntegerField('总册数', validators=[MinValueValidator(1)])
    available_copies = models.IntegerField('可借册数', validators=[MinValueValidator(0)])

    class Meta:
        indexes = [
            models.Index(fields=['title']),
        ]
        verbose_name = '图书'
        verbose_name_plural = '图书'

    def __str__(self):
        return self.title

    def is_available(self):
        """检查是否可借"""
        return self.available_copies > 0


class BorrowRecord(models.Model):
    """借阅记录模型"""
    book = models.ForeignKey(Book, on_delete=models.CASCADE, verbose_name='图书')
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='借阅人')
    borrow_date = models.DateTimeField('借阅日期', auto_now_add=True)
    due_date = models.DateTimeField('应还日期')
    return_date = models.DateTimeField('实际归还日期', null=True, blank=True)

    STATUS_CHOICES = (
        ('borrowed', '借出中'),
        ('returned', '已归还'),
        ('overdue', '逾期'),
    )
    status = models.CharField('状态', max_length=10, choices=STATUS_CHOICES, default='borrowed')

    class Meta:
        ordering = ['-borrow_date']
        verbose_name = '借阅记录'
        verbose_name_plural = '借阅记录'

    def __str__(self):
        return f"{self.user.username} - {self.book.title}"

    def is_overdue(self):
        """检查是否逾期"""
        if self.status == 'borrowed' and timezone.now() > self.due_date:
            return True
        return False

    def save(self, *args, **kwargs):
        # 如果是新借阅记录，设置应还日期为14天后
        if not self.id and not self.due_date:
            self.due_date = timezone.now() + timezone.timedelta(days=14)
        super().save(*args, **kwargs)