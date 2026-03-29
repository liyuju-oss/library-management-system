import threading
import requests
import time

BASE_URL = 'http://127.0.0.1:8000'
BOOK_ID = 2  # 改成你的图书ID

# 用同一个用户的 sessionid
COOKIES = {
    'sessionid': '9e3jib0kl9isq5dvp4ylw9g2wxb0h3pm'  # 换成你的
}

success_count = 0
fail_count = 0


def borrow_book(user_id):
    global success_count, fail_count
    url = f'{BASE_URL}/borrow/{BOOK_ID}/'
    try:
        # 发送请求，不自动重定向
        response = requests.get(url, cookies=COOKIES, allow_redirects=False)

        print(f"用户{user_id}: 状态码={response.status_code}")

        # 302是成功重定向，200是失败（返回错误页面）
        if response.status_code == 302:
            print(f'✅ 用户{user_id}: 借书成功')
            success_count += 1
        elif response.status_code == 200:
            # 检查页面内容是否有错误提示
            if '已经借过' in response.text or '暂时没有可借' in response.text:
                print(f'❌ 用户{user_id}: 借书失败（重复借阅或库存不足）')
            else:
                print(f'❌ 用户{user_id}: 借书失败')
            fail_count += 1
        else:
            print(f'❌ 用户{user_id}: 未知状态码 {response.status_code}')
            fail_count += 1

    except Exception as e:
        print(f'❌ 用户{user_id}: 请求异常')
        fail_count += 1


print("=" * 50)
print("🚀 开始并发借书测试")
print(f"📚 测试图书ID: {BOOK_ID}")
print("=" * 50)

threads = []
for i in range(10):
    t = threading.Thread(target=borrow_book, args=(i,))
    threads.append(t)
    t.start()
    time.sleep(0.05)

for t in threads:
    t.join()

print("=" * 50)
print(f"📊 测试结果：成功 {success_count} 次，失败 {fail_count} 次")
print("=" * 50)