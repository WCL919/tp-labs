from sqlalchemy import Column, Float, ForeignKey, Integer, String, create_engine
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

Base = declarative_base()


class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True)
    name = Column(String(50), nullable=False)

    # удаляем категорию - товары тоже удаляются
    products = relationship("Product", back_populates="category",
                            cascade="all, delete-orphan")

    def __repr__(self):
        return f"Category(id={self.id}, name={self.name})"


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True)
    name = Column(String(50), nullable=False)
    price = Column(Float, nullable=False)
    category_id = Column(Integer, ForeignKey("categories.id"))

    category = relationship("Category", back_populates="products")

    def __repr__(self):
        return ("Product(id=" + str(self.id) + ", name=" + self.name
                + ", price=" + str(self.price) + ")")

def create_category(session, name):
    category = Category(name=name)
    session.add(category)
    session.commit()
    return category

def create_product(session, name, price, category):
    product = Product(name=name, price=price, category=category)
    session.add(product)
    session.commit()
    return product


def products_of(session, category):
    return session.query(Product).filter_by(category_id=category.id).all()

def change_price(session, product, new_price):
    product.price = new_price
    session.commit()

def delete_category(session, category):
    session.delete(category)
    session.commit()


def main():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine)()
    # print(session.query(Category).all())

    print("=== create ===")
    books = create_category(session, "books")
    print("  category:", books)
    book = create_product(session, "python book", 500, books)
    print("  product:", book)
    create_product(session, "sql book", 350, books)

    print("\n=== read ===")
    for product in products_of(session, books):
        print("  ", product)

    print("\n=== update ===")
    change_price(session, book, 450)
    print("  new price:", book.price)

    print("\n=== delete category ===")
    delete_category(session, books)
    print("  products left:", session.query(Product).count())


if __name__ == "__main__":
    main()