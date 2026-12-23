orders = [
    {"customer": "张三", "amount": "120.5"},
    {"customer": "李四", "amount": "五百元"},
    {"customer": "王五"},
    {"customer": "赵六", "amount": "680"}
]

for order in orders:
    try:
        amount = float(order["amount"])
        if amount >= 500:
            print("[高额人工复核]", order["customer"], "金额:", amount)
        else:
            print("[自动放行]", order["customer"], "金额:", amount)
    except Exception as e:
        print("[脏数据拦截]", order["customer"], "失败原因:", e)
