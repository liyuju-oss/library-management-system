import os
import django
import time

# ⭐ 先设置 Django 环境（必须放在最前面）
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'library_project.settings')
django.setup()

# 现在才能导入模型
from books.models import Book


def test_search_performance():
    """测试图书搜索性能"""

    print("=" * 60)
    print("📊 性能测试：按书名搜索图书")
    print("=" * 60)

    # 先看看有多少本书
    total_books = Book.objects.count()
    print(f"\n📚 当前数据库中有 {total_books} 本书")

    # 如果书太少，先创建一些测试数据
    if total_books < 500:
        print("\n📝 创建测试数据...")
        for i in range(500):
            Book.objects.get_or_create(
                title=f'测试书籍_{i:04d}',
                author='测试作者',
                isbn=f'978712135{i:04d}',
                publisher='测试出版社',
                publish_date='2024-01-01',
                total_copies=1,
                available_copies=1
            )
        print(f"✅ 创建了 500 本测试书籍")
        print(f"📚 现在共有 {Book.objects.count()} 本书")

    # 测试搜索
    search_term = '测试书籍_0001'

    print(f"\n🔍 搜索 '{search_term}'")

    # 测量搜索时间（重复10次取平均）
    times = []
    for i in range(10):
        start = time.time()
        results = Book.objects.filter(title=search_term)
        count = results.count()
        end = time.time()
        times.append((end - start) * 1000)

    avg_time = sum(times) / len(times)

    print(f"   找到 {count} 本书")
    print(f"   平均耗时: {avg_time:.2f} 毫秒")
    print(f"   最快: {min(times):.2f} 毫秒")
    print(f"   最慢: {max(times):.2f} 毫秒")

    print("\n" + "=" * 60)
    print("💡 提示：")
    print("   - 如果还没有加索引，速度会慢一些")
    print("   - 加索引后运行 'python manage.py migrate'")
    print("   - 再次运行测试，对比速度提升！")
    print("=" * 60)


if __name__ == '__main__':
    test_search_performance()
