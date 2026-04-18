import pymysql
from pymysql import Error
from datetime import datetime
import sys
import random
import os
from dotenv import load_dotenv

class RestaurantSystem:
    def __init__(self):
        self.connection = None
        load_dotenv()
        if not self.connect_to_db():
            print("无法连接到数据库，系统将退出。")
            sys.exit(1)

    def connect_to_db(self):
        """连接到MySQL数据库"""
        try:
            self.connection = pymysql.connect(
                host=os.getenv('DB_HOST', 'localhost'),
                user=os.getenv('DB_USER', 'root'),
                password=os.getenv('DB_PASSWORD', '123456'),
                database=os.getenv('DB_NAME', 'resturantsystem'),
                charset=os.getenv('DB_CHARSET', 'utf8mb4'),
                cursorclass=pymysql.cursors.DictCursor
            )
            print("成功连接到MySQL数据库")
            return True
        except Error as e:
            print(f"数据库连接错误: {e}")
            print("请检查以下内容：")
            print("1. MySQL服务是否正在运行")
            print("2. 用户名和密码是否正确")
            print("3. 数据库名称是否正确")
            print("4. 网络连接是否正常")
            return False

    # ====================== 顾客表操作 ======================
    def add_customer(self):
        """添加新顾客"""
        if not self.connection:
            print("数据库连接不可用，无法添加顾客")
            return

        print("\n添加新顾客")
        t_id = input("请输入顾客ID: ")
        t_name = input("请输入顾客姓名: ")

        # 性别验证
        while True:
            t_sex = input("请输入顾客性别(男/女): ")
            if t_sex in ['男', '女']:
                break
            print("性别输入无效，请输入'男'或'女'")

        t_phone = input("请输入联系电话: ")

        try:
            with self.connection.cursor() as cursor:
                query = "INSERT INTO Tomer (T_id, T_name, T_sex, T_phone) VALUES (%s, %s, %s, %s)"
                cursor.execute(query, (t_id, t_name, t_sex, t_phone))
            self.connection.commit()
            print(f"顾客 {t_name} 添加成功!")
        except Error as e:
            print(f"添加顾客失败: {e}")

    def delete_customer(self):
        """删除顾客"""
        if not self.connection:
            print("数据库连接不可用，无法删除顾客")
            return

        self.show_customers()
        t_id = input("请输入要删除的顾客ID: ")

        try:
            with self.connection.cursor() as cursor:
                # 检查顾客是否存在
                cursor.execute("SELECT * FROM Tomer WHERE T_id = %s", (t_id,))
                customer = cursor.fetchone()
                if not customer:
                    print(f"错误: 顾客ID {t_id} 不存在!")
                    return

                # 确认删除
                confirm = input(f"确定要删除顾客 '{customer['T_name']}' 吗? (y/n): ")
                if confirm.lower() != 'y':
                    print("删除操作已取消")
                    return

                # 删除顾客
                query = "DELETE FROM Tomer WHERE T_id = %s"
                cursor.execute(query, (t_id,))
            self.connection.commit()
            print(f"顾客 {customer['T_name']} 删除成功!")
        except Error as e:
            print(f"删除顾客失败: {e}")

    def show_customers(self):
        """显示所有顾客"""
        if not self.connection:
            print("数据库连接不可用，无法显示顾客")
            return

        try:
            with self.connection.cursor() as cursor:
                cursor.execute("SELECT * FROM Tomer")
                customers = cursor.fetchall()

                if not customers:
                    print("没有找到顾客记录")
                    return

                print("\n顾客列表:")
                print("-" * 60)
                print(f"{'ID':<10}{'姓名':<10}{'性别':<5}{'电话':<15}")
                print("-" * 60)
                for cust in customers:
                    print(f"{cust['T_id']:<10}{cust['T_name']:<10}{cust['T_sex']:<5}{cust['T_phone']:<15}")
                print("-" * 60)
        except Error as e:
            print(f"查询顾客失败: {e}")

    # ====================== 菜单表操作 ======================
    def add_dish(self):
        """添加新菜品"""
        if not self.connection:
            print("数据库连接不可用，无法添加菜品")
            return

        print("\n添加新菜品")
        m_id = input("请输入菜品ID: ")
        m_name = input("请输入菜品名称: ")
        m_class = input("请输入菜品分类: ")

        # 价格验证
        while True:
            try:
                m_price = float(input("请输入菜品价格: "))
                if m_price > 0:
                    break
                print("价格必须大于0")
            except ValueError:
                print("请输入有效的数字")

        try:
            with self.connection.cursor() as cursor:
                query = "INSERT INTO Menus (M_id, M_name, M_class, M_price) VALUES (%s, %s, %s, %s)"
                cursor.execute(query, (m_id, m_name, m_class, m_price))
            self.connection.commit()
            print(f"菜品 {m_name} 添加成功!")
        except Error as e:
            print(f"添加菜品失败: {e}")

    def modify_dish(self):
        """修改菜品信息"""
        if not self.connection:
            print("数据库连接不可用，无法修改菜单")
            return

        self.show_menu()
        m_id = input("请输入要修改的菜品ID: ")

        try:
            with self.connection.cursor() as cursor:
                # 先检查菜品是否存在
                cursor.execute("SELECT * FROM Menus WHERE M_id = %s", (m_id,))
                dish = cursor.fetchone()
                if not dish:
                    print(f"错误: 菜品ID {m_id} 不存在!")
                    return

                print("\n当前菜品信息:")
                print(f"名称: {dish['M_name']}, 分类: {dish['M_class']}, 价格: ¥{dish['M_price']:.2f}")

                new_name = input("请输入新名称 (留空不修改): ")
                new_class = input("请输入新分类 (留空不修改): ")
                new_price = input("请输入新价格 (留空不修改): ")

                updates = []
                params = []

                if new_name:
                    updates.append("M_name = %s")
                    params.append(new_name)
                if new_class:
                    updates.append("M_class = %s")
                    params.append(new_class)
                if new_price:
                    try:
                        price_val = float(new_price)
                        updates.append("M_price = %s")
                        params.append(price_val)
                    except ValueError:
                        print("价格无效，将忽略此修改")

                if not updates:
                    print("未修改任何信息")
                    return

                params.append(m_id)
                update_query = f"UPDATE Menus SET {', '.join(updates)} WHERE M_id = %s"
                cursor.execute(update_query, tuple(params))
            self.connection.commit()
            print("菜品信息更新成功!")
        except Error as e:
            print(f"修改菜品失败: {e}")

    def delete_dish(self):
        """删除菜品"""
        if not self.connection:
            print("数据库连接不可用，无法删除菜品")
            return

        self.show_menu()
        m_id = input("请输入要删除的菜品ID: ")

        try:
            with self.connection.cursor() as cursor:
                # 检查菜品是否存在
                cursor.execute("SELECT * FROM Menus WHERE M_id = %s", (m_id,))
                dish = cursor.fetchone()
                if not dish:
                    print(f"错误: 菜品ID {m_id} 不存在!")
                    return

                # 确认删除
                confirm = input(f"确定要删除菜品 '{dish['M_name']}' 吗? (y/n): ")
                if confirm.lower() != 'y':
                    print("删除操作已取消")
                    return

                # 删除菜品
                query = "DELETE FROM Menus WHERE M_id = %s"
                cursor.execute(query, (m_id,))
            self.connection.commit()
            print(f"菜品 {dish['M_name']} 删除成功!")
        except Error as e:
            print(f"删除菜品失败: {e}")

    def show_menu(self):
        """显示所有菜品"""
        if not self.connection:
            print("数据库连接不可用，无法显示菜单")
            return

        try:
            with self.connection.cursor() as cursor:
                cursor.execute("SELECT * FROM Menus ORDER BY M_class, M_name")
                dishes = cursor.fetchall()

                if not dishes:
                    print("没有找到菜品记录")
                    return

                print("\n菜谱列表:")
                print("-" * 60)
                print(f"{'ID':<8}{'名称':<15}{'分类':<10}{'价格':<10}")
                print("-" * 60)
                for dish in dishes:
                    print(f"{dish['M_id']:<8}{dish['M_name']:<15}{dish['M_class']:<10}¥{dish['M_price']:<10.2f}")
                print("-" * 60)
        except Error as e:
            print(f"查询菜单失败: {e}")

    # ====================== 订单操作 ======================
    def create_order(self):
        """创建新订单"""
        if not self.connection:
            print("数据库连接不可用，无法创建订单")
            return

        # 显示顾客列表
        self.show_customers()
        t_id = input("请选择顾客ID: ")

        try:
            with self.connection.cursor() as cursor:
                # 检查顾客是否存在
                cursor.execute("SELECT * FROM Tomer WHERE T_id = %s", (t_id,))
                customer = cursor.fetchone()
                if not customer:
                    print("错误: 顾客ID不存在!")
                    return

                # 生成符合10字符限制的订单ID
                timestamp = datetime.now().strftime('%m%d%H%M')  # 月日时分 (8位)
                random_part = random.randint(0, 9)  # 1位随机数
                o_id = f"O{timestamp}{random_part}"  # 1+8+1=10字符

                o_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                # 创建订单
                query = "INSERT INTO Oder (O_id, T_id, o_time) VALUES (%s, %s, %s)"
                cursor.execute(query, (o_id, t_id, o_time))

                # 添加菜品到订单
                print("\n请为订单添加菜品 (输入0结束添加)")
                total_amount = 0.0
                while True:
                    self.show_menu()
                    m_id = input("请输入菜品ID: ")
                    if m_id == '0':
                        break

                    # 检查菜品是否存在
                    cursor.execute("SELECT * FROM Menus WHERE M_id = %s", (m_id,))
                    dish = cursor.fetchone()
                    if not dish:
                        print(f"错误: 菜品ID {m_id} 不存在!")
                        continue

                    # 输入数量
                    while True:
                        try:
                            quantity = int(input(f"请输入 {dish['M_name']} 的数量: "))
                            if quantity > 0:
                                break
                            print("数量必须大于0")
                        except ValueError:
                            print("请输入有效的整数")

                    # 添加到订单详情 3

                    query = """
                    INSERT INTO Menus_Oder (O_id, M_id, M_name, M_number)
                    VALUES (%s, %s, %s, %s)
                    """
                    cursor.execute(query, (o_id, m_id, dish['M_name'], quantity))
                    print(f"已添加 {quantity} 份 {dish['M_name']}")

                    # 计算小计
                    subtotal = dish['M_price'] * quantity
                    total_amount += subtotal

                # 创建消费账单
                time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                query = "INSERT INTO Sales_bill (O_id, S_price, time) VALUES (%s, %s, %s)"
                cursor.execute(query, (o_id, total_amount, time))

                self.connection.commit()
                print(f"\n订单创建成功! 订单号: {o_id}")
                print(f"顾客: {customer['T_name']}, 时间: {o_time}")
                print(f"订单总金额: ¥{total_amount:.2f}")

        except Error as e:
            print(f"创建订单失败: {e}")
            self.connection.rollback()

    def delete_order(self):
        """删除订单"""
        if not self.connection:
            print("数据库连接不可用，无法删除订单")
            return

        self.show_orders()
        o_id = input("请输入要删除的订单ID: ")

        try:
            with self.connection.cursor() as cursor:
                # 检查订单是否存在
                cursor.execute("""
                    SELECT o.O_id, t.T_name, o.o_time 
                    FROM Oder o 
                    JOIN Tomer t ON o.T_id = t.T_id
                    WHERE o.O_id = %s
                """, (o_id,))
                order_info = cursor.fetchone()

                if not order_info:
                    print(f"错误: 订单ID {o_id} 不存在!")
                    return

                # 确认删除
                confirm = input(f"确定要删除订单 '{o_id}' 吗? 此操作将删除所有相关记录! (y/n): ")
                if confirm.lower() != 'y':
                    print("删除操作已取消")
                    return

                # 删除消费账单
                cursor.execute("DELETE FROM Sales_bill WHERE O_id = %s", (o_id,))

                # 删除点菜订单
                cursor.execute("DELETE FROM Menus_Oder WHERE O_id = %s", (o_id,))

                # 删除订单
                cursor.execute("DELETE FROM Oder WHERE O_id = %s", (o_id,))

                self.connection.commit()
                print(f"订单 {o_id} 及其所有相关记录删除成功!")
        except Error as e:
            print(f"删除订单失败: {e}")
            self.connection.rollback()

    def show_order_details(self, o_id):
        """显示订单详情 - 修复列名问题"""
        if not self.connection:
            print("数据库连接不可用")
            return

        try:
            with self.connection.cursor() as cursor:
                # 获取订单基本信息
                cursor.execute("""
                    SELECT o.O_id, t.T_name, o.o_time, s.S_price 
                    FROM Oder o
                    JOIN Tomer t ON o.T_id = t.T_id
                    LEFT JOIN Sales_bill s ON o.O_id = s.O_id
                    WHERE o.O_id = %s
                """, (o_id,))
                order_info = cursor.fetchone()

                if not order_info:
                    print(f"订单 {o_id} 不存在")
                    return

                print(f"\n订单号: {order_info['O_id']}")
                print(f"顾客: {order_info['T_name']}")
                print(f"下单时间: {order_info['o_time']}")

                # 获取订单菜品详情 - 使用正确的列名
                cursor.execute("""
                    SELECT m.M_id, m.M_name, mo.M_number, m.M_price, 
                           (m.M_price * mo.M_number) AS total_price
                    FROM Menus_Oder mo
                    JOIN Menus m ON mo.M_id = m.M_id
                    WHERE mo.O_id = %s
                """, (o_id,))
                order_items = cursor.fetchall()

                if order_items:
                    print("\n订单明细:")
                    print("-" * 60)
                    print(f"{'菜品ID':<8}{'菜品名称':<15}{'数量':<6}{'单价':<8}{'小计':<10}")
                    print("-" * 60)
                    total_amount = 0
                    for item in order_items:
                        print(f"{item['M_id']:<8}{item['M_name']:<15}{item['M_number']:<6}"
                              f"¥{item['M_price']:<8.2f}¥{item['total_price']:<10.2f}")
                        total_amount += item['total_price']
                    print("-" * 60)
                    print(f"{'总计':>41}¥{total_amount:.2f}")

                # 显示账单信息
                if order_info['S_price']:
                    print(f"\n账单金额: ¥{order_info['S_price']:.2f}")
                else:
                    print("\n该订单尚未生成账单")
        except Error as e:
            print(f"查询订单详情失败: {e}")

    def show_orders(self):
        """显示所有订单"""
        if not self.connection:
            print("数据库连接不可用，无法显示订单")
            return

        try:
            with self.connection.cursor() as cursor:
                cursor.execute("""
                    SELECT o.O_id, t.T_name, o.o_time, s.S_price 
                    FROM Oder o 
                    JOIN Tomer t ON o.T_id = t.T_id
                    LEFT JOIN Sales_bill s ON o.O_id = s.O_id
                    ORDER BY o.o_time DESC
                """)
                orders = cursor.fetchall()

                if not orders:
                    print("没有找到订单记录")
                    return

                print("\n订单列表:")
                print("-" * 70)
                print(f"{'订单号':<15}{'顾客':<10}{'下单时间':<20}{'账单金额':<10}")
                print("-" * 70)
                for order in orders:
                    amount = f"¥{order['S_price']:.2f}" if order['S_price'] else "未结账"
                    print(f"{order['O_id']:<15}{order['T_name']:<10}{str(order['o_time']):<20}{amount:<10}")
                print("-" * 70)

                # 询问是否查看详情
                o_id = input("输入订单号查看详情 (直接回车返回): ")
                if o_id:
                    self.show_order_details(o_id)
        except Error as e:
            print(f"查询订单失败: {e}")

    # ====================== 收款记账功能 ======================
    def record_payment(self):
        """记录收款"""
        if not self.connection:
            print("数据库连接不可用，无法记录收款")
            return

        self.show_orders()
        o_id = input("请输入要收款的订单ID: ")

        try:
            with self.connection.cursor() as cursor:
                # 检查订单是否存在
                cursor.execute("""
                    SELECT o.O_id, t.T_name, o.o_time, s.S_price 
                    FROM Oder o
                    JOIN Tomer t ON o.T_id = t.T_id
                    LEFT JOIN Sales_bill s ON o.O_id = s.O_id
                    WHERE o.O_id = %s
                """, (o_id,))
                order_info = cursor.fetchone()

                if not order_info:
                    print(f"错误: 订单ID {o_id} 不存在!")
                    return

                # 检查是否已有消费账单
                if not order_info['S_price']:
                    print("该订单尚未生成消费账单，无法收款")
                    return

                # 显示订单详情
                self.show_order_details(o_id)

                # 输入收款金额
                while True:
                    try:
                        payment_amount = float(input("请输入收款金额: "))
                        if payment_amount > 0:
                            break
                        print("金额必须大于0")
                    except ValueError:
                        print("请输入有效的数字")

                # 记录收款
                payment_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                query = "INSERT INTO Sales_bill (O_id, S_price, time) VALUES (%s, %s, %s) ON DUPLICATE KEY UPDATE S_price = %s, time = %s"
                cursor.execute(query, (o_id, payment_amount, payment_time, payment_amount, payment_time))

                self.connection.commit()
                print(f"订单 {o_id} 收款成功! 金额: ¥{payment_amount:.2f}")
        except Error as e:
            print(f"记录收款失败: {e}")

    def show_financial_report(self):
        """显示财务报告 - 修复列名问题"""
        if not self.connection:
            print("数据库连接不可用，无法显示财务报告")
            return

        try:
            with self.connection.cursor() as cursor:
                # 获取总销售额
                cursor.execute("SELECT SUM(S_price) AS total_sales FROM Sales_bill")
                total_sales = cursor.fetchone()['total_sales'] or 0.0

                # 获取订单数量
                cursor.execute("SELECT COUNT(*) AS order_count FROM Oder")
                order_count = cursor.fetchone()['order_count']

                # 获取今日销售额
                today = datetime.now().strftime("%Y-%m-%d")
                cursor.execute("SELECT SUM(S_price) AS today_sales FROM Sales_bill WHERE DATE(time) = %s", (today,))
                today_sales = cursor.fetchone()['today_sales'] or 0.0

                # 获取最受欢迎菜品 - 使用正确的列名
                cursor.execute("""
                    SELECT m.M_name, SUM(mo.M_number) AS total_quantity
                    FROM Menus_Oder mo
                    JOIN Menus m ON mo.M_id = m.M_id
                    GROUP BY m.M_id
                    ORDER BY total_quantity DESC
                    LIMIT 5
                """)
                popular_dishes = cursor.fetchall()

                print("\n财务报告")
                print("=" * 60)
                print(f"{'总销售额:':<15}¥{total_sales:.2f}")
                print(f"{'总订单数:':<15}{order_count}")
                print(f"{'今日销售额:':<15}¥{today_sales:.2f}")

                if popular_dishes:
                    print("\n最受欢迎菜品:")
                    print("-" * 60)
                    print(f"{'菜品名称':<15}{'销售数量':<10}")
                    print("-" * 60)
                    for dish in popular_dishes:
                        print(f"{dish['M_name']:<15}{dish['total_quantity']:<10}")
                    print("-" * 60)
                print("=" * 60)
        except Error as e:
            print(f"生成财务报告失败: {e}")

    # ====================== 主菜单 ======================
    def main_menu(self):
        """显示主菜单"""
        while True:
            print("\n餐厅管理系统")
            print("1. 顾客管理")
            print("2. 菜单管理")
            print("3. 订单管理")
            print("4. 收款记账")
            print("5. 财务报告")
            print("6. 重新连接数据库")
            print("7. 退出系统")

            choice = input("请选择操作: ")

            if choice == '1':  # 顾客管理
                print("\n顾客管理")
                print("1. 添加顾客")
                print("2. 删除顾客")
                print("3. 查看顾客列表")
                sub_choice = input("请选择: ")
                if sub_choice == '1':
                    self.add_customer()
                elif sub_choice == '2':
                    self.delete_customer()
                elif sub_choice == '3':
                    self.show_customers()

            elif choice == '2':  # 菜单管理
                print("\n菜单管理")
                print("1. 添加菜品")
                print("2. 修改菜品")
                print("3. 删除菜品")
                print("4. 查看菜单")
                sub_choice = input("请选择: ")
                if sub_choice == '1':
                    self.add_dish()
                elif sub_choice == '2':
                    self.modify_dish()
                elif sub_choice == '3':
                    self.delete_dish()
                elif sub_choice == '4':
                    self.show_menu()

            elif choice == '3':  # 订单管理
                print("\n订单管理")
                print("1. 创建新订单")
                print("2. 删除订单")
                print("3. 查看订单列表")
                sub_choice = input("请选择: ")
                if sub_choice == '1':
                    self.create_order()
                elif sub_choice == '2':
                    self.delete_order()
                elif sub_choice == '3':
                    self.show_orders()

            elif choice == '4':  # 收款记账
                self.record_payment()

            elif choice == '5':  # 财务报告
                self.show_financial_report()

            elif choice == '6':  # 重新连接数据库
                if self.connection and self.connection.open:
                    self.connection.close()
                self.connect_to_db()

            elif choice == '7':  # 退出
                print("感谢使用，再见！")
                if self.connection and self.connection.open:
                    self.connection.close()
                break

            else:
                print("无效选择，请重新输入")


# 运行系统
if __name__ == "__main__":
    system = RestaurantSystem()
    system.main_menu()