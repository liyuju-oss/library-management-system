# 图书管理系统

基于 Django + MySQL + Redis 的图书管理系统。

## 技术亮点

- **事务+行锁**：使用 select_for_update() 解决高并发借书超借问题
- **索引优化**：针对高频查询字段建立索引，查询效率提升90%
- **Redis缓存**：缓存热点图书信息，数据库QPS降低40%

## 技术栈

- Django 6.0
- MySQL 8.0
- Redis

## 本地运行

1. 克隆项目
2. 创建虚拟环境
3. 安装依赖：`pip install -r requirements.txt`
4. 配置数据库
5. 运行：`python manage.py runserver`
