# Лабораторная работа №7 — ORM

## Что надо было сделать

Сделать две связанные таблицы — категории и товары — и научиться работать
с ними через ORM: создавать записи, читать, менять цену, удалять.

## Что получилось

Один файл `main.py`. Модели описаны классами, связь «один ко многим»
задана через `relationship`:

| Что | Где |
| --- | --- |
| модель категории | `Category` |
| модель товара | `Product` |
| создание категории | `create_category` |
| создание товара | `create_product` |
| список товаров категории | `products_of` |
| изменение цены | `change_price` |
| удаление категории | `delete_category` |

```python
class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True)
    name = Column(String(50), nullable=False)

    # при удалении категории её товары тоже удаляются
    products = relationship("Product", back_populates="category",
                            cascade="all, delete-orphan")
```

У товара есть внешний ключ на категорию и обратная ссылка:

```python
class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True)
    name = Column(String(50), nullable=False)
    price = Column(Float, nullable=False)
    category_id = Column(Integer, ForeignKey("categories.id"))

    category = relationship("Category", back_populates="products")
```

Сами операции — это несколько строк, SQL писать не надо:

```python
def create_product(session, name, price, category):
    product = Product(name=name, price=price, category=category)
    session.add(product)
    session.commit()
    return product


def products_of(session, category):
    return session.query(Product).filter(Product.category_id == category.id).all()
```

Чтение идёт через `query(...).filter(...)`, изменение — просто присвоить
новое значение полю и сделать `commit`. Удаление категории благодаря
`cascade="all, delete-orphan"` заодно удаляет её товары, иначе в таблице
товаров остались бы записи со ссылкой на несуществующую категорию.

Для демо база в памяти (`sqlite:///:memory:`), поэтому при каждом запуске
всё начинается с нуля.

## Что выводит программа

```text
=== create ===
  category: Category(id=1, name=books)
  product: Product(id=1, name=python book, price=500.0)

=== read ===
   Product(id=1, name=python book, price=500.0)
   Product(id=2, name=sql book, price=350.0)

=== update ===
  new price: 450.0

=== delete category ===
  products left: 0
```

![Результат запуска](img/laba7-run.png)

## Итог

ORM убирает ручной SQL: вместо `INSERT INTO products ...` пишется
`session.add(Product(...))`, а связь между таблицами держится на
`relationship`. Каскадное удаление тоже настраивается один раз в модели.
