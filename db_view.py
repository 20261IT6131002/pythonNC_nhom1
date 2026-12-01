"""Xem nhanh du lieu trong database ma khong can cai them cong cu.

Chay:  python db_view.py           -> tong quan tat ca collection
       python db_view.py products  -> in 10 ban ghi dau cua mot collection
"""
import sys

from app.database.connection import check_connection, get_db
from app.utils.formatters import money

sys.stdout.reconfigure(encoding="utf-8")   # console Windows in duoc chu co dau


def overview(db):
    print("Database:", db.name, "\n")
    for name in db.list_collection_names():
        print(f"  {name:14} {db[name].count_documents({}):>6} bản ghi")

    orders = db.orders
    total = list(orders.aggregate([
        {"$group": {"_id": None, "revenue": {"$sum": "$total"},
                    "orders": {"$sum": 1}}}
    ]))
    if total:
        row = total[0]
        print(f"\n  Tổng doanh thu: {money(row['revenue'])} từ {row['orders']} đơn")

    print("\nGõ:  python db_view.py <tên_collection>  để xem chi tiết")
    print("Ví dụ:  python db_view.py products")


def dump(db, name, limit=10):
    coll = db[name]
    count = coll.count_documents({})
    print(f"Collection '{name}': {count} bản ghi. Hiện {min(limit, count)} bản ghi đầu:\n")
    for doc in coll.find().limit(limit):
        print("-" * 60)
        for key, value in doc.items():
            if isinstance(value, list):
                print(f"  {key}: [{len(value)} phần tử]")
            else:
                print(f"  {key}: {value}")


def main():
    ok, message = check_connection()
    if not ok:
        print(message)
        return
    db = get_db()

    if len(sys.argv) > 1:
        name = sys.argv[1]
        if name not in db.list_collection_names():
            print(f"Không có collection '{name}'.")
            print("Các collection hiện có:", ", ".join(db.list_collection_names()))
            return
        dump(db, name)
    else:
        overview(db)


if __name__ == "__main__":
    main()
