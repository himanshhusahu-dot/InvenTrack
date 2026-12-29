import random
import string
import psycopg
import pandas as pd
import os
from dotenv import load_dotenv
load_dotenv() 

class Inventory:


    def __generate_product_id():
        digits = random.choices(string.digits, k=9)
        return "".join(digits)
    

    def Add_product(self):

        info = {
            "product_name": input("Enter your Product Name: "),
            "category": input("Enter Product Category: "),
            "supplier_contact": input("Enter your Supplier Contact Number: "),
            "supplier_email": input("Enter supplier email id: "),
            "product_code": input("Enter Product Code: "),
            "product_id": Inventory.__generate_product_id()
        }
        while True:
            try:
                info["quantity"] = int(input("Enter Product Quantity : "))
                if info["quantity"]<=0:
                    print("Please Enter a Valid Quantity!")
                    continue
                break
            except ValueError:
                print("Enter Valid Quantity!")

        


        if "@gmail.com" not in info["supplier_email"]:
            print("Account can not be created!")
            print("Enter a valid email!")
            print()
            return 

        else:
            with psycopg.connect(
                dbname=os.getenv("db_name"),
                user=os.getenv("db_user"),
                password=os.getenv("db_password"),
                host= os.getenv("db_host"),
                port=os.getenv("db_port")
            ) as conn:

                with conn.cursor() as cur:

                    cur.execute("""
                        INSERT INTO inventory
                        (product_id, product_name, category, supplier_contact, supplier_email, product_code, quantity)
                        VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """, (
                        int(info["product_id"]),
                        info["product_name"],
                        info["category"],
                        info["supplier_contact"],
                        info["supplier_email"],
                        info["product_code"],
                        info["quantity"]
                    ))

        print("Product Added successfully!")
        print() 

        for i in info:
            print(f"{i}: {info[i]}")
        print() 



    def AddStock(self):
        while True:
            try:
                product_id = int(input("Enter Product ID: "))
                if product_id<=0:
                    print("Please enter a valid Product ID!")
                    continue
                break
            except ValueError:
                print("Please Enter a Valid Product ID!")
        product_code = input("Enter Product Code: ")

        with psycopg.connect(
                dbname=os.getenv("db_name"),
                user=os.getenv("db_user"),
                password=os.getenv("db_password"),
                host= os.getenv("db_host"),
                port=os.getenv("db_port")
            ) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """SELECT quantity FROM inventory WHERE product_id = %s AND product_code = %s""",(product_id, product_code))

                product_info = cur.fetchone()

                if product_info is None:
                    print("Product does not exist!")
                else:
                    while True:
                        try:
                            add_quantity = int(input("Enter quantity to add: "))
                            if add_quantity<=0:
                                print("Please add a valid quantity!")
                                continue
                            break
                        except ValueError:
                            print("Please enter a valid quantity!")


                    new_quantity = product_info[0] + add_quantity

                    cur.execute("""UPDATE inventory SET quantity = %s WHERE product_id = %s""",(new_quantity, product_id))

                    print("Stock added successfully!")
                    print(f"New quantity: {new_quantity}")
                    print()



    def RemoveStock(self):
        while True:
                try:
                    product_id = int(input("Enter Product ID: "))
                    if product_id<=0:
                        print("Please enter a valid Product ID!")
                        continue
                    break
                except ValueError:
                    print("Please Enter a Valid Product ID!")
        product_code = input("Enter Product Code: ")

        with psycopg.connect(
                dbname=os.getenv("db_name"),
                user=os.getenv("db_user"),
                password=os.getenv("db_password"),
                host= os.getenv("db_host"),
                port=os.getenv("db_port")
            ) as conn:
            with conn.cursor() as cur:
                cur.execute("select quantity from inventory where product_id = %s AND product_code = %s",(product_id,product_code))
                product_info = cur.fetchone()
                if product_info is None:
                    print("No such Product exist!")
                else:
                    while True:
                        try:
                            remove_quantity = int(input("Enter the quantity to remove : "))
                            if remove_quantity<=0:
                                print("Please add a valid quantity!")
                                continue
                            break
                        except ValueError:
                            print("Please enter a valid quantity!")
                    
                    if remove_quantity>product_info[0]:
                        print("Insufficient Stock!")
                    else:
                        new_quantity = product_info[0]-remove_quantity
                        cur.execute("update inventory set quantity = %s where product_id = %s",(new_quantity,product_id))
                        print("Stock Removed Successfully!")
                        print(f"New Quantity : {new_quantity}")
                        print()

    def show_product(self):
        while True:
            try:
                product_id = int(input("Enter Product ID: "))
                if product_id<=0:
                    print("Please enter a valid Product ID!")
                    continue
                break
            except ValueError:
                print("Please Enter a Valid Product ID!")
        product_code = input("Enter Product Code: ") 
        with psycopg.connect(
                dbname=os.getenv("db_name"),
                user=os.getenv("db_user"),
                password=os.getenv("db_password"),
                host= os.getenv("db_host"),
                port=os.getenv("db_port")
            ) as conn:
            with conn.cursor() as cur:
                cur.execute("select * from inventory where product_id = %s and product_code = %s",(product_id,product_code))
                product_info = cur.fetchone()
                if product_info is None:
                    print("Product not exist!")
                else:
                    columns = ["Product ID","Product Name","Category","Supplier Contact","Supplier Email","Product Code","Quantity"]
                    for i in range(len(product_info)):
                        print(f"{columns[i]} : {product_info[i]}")
                    print()



    def Delete_product(self):
        while True:
            try:
                product_id = int(input("Enter Product ID: "))
                if product_id<=0:
                    print("Please enter a valid Product ID!")
                    continue
                break
            except ValueError:
                print("Please Enter a Valid Product ID!")
        product_code = input("Enter Product Code: ") 

        with psycopg.connect(
                dbname=os.getenv("db_name"),
                user=os.getenv("db_user"),
                password=os.getenv("db_password"),
                host= os.getenv("db_host"),
                port=os.getenv("db_port")
            ) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM inventory WHERE product_id = %s AND product_code = %s",(product_id, product_code))

                product_info = cur.fetchone()

                if product_info is None:
                    print("Product does not exist!")
                else:
                    while True:
                        check = input("Do you really want to delete this product? (y/n): ")
                        check = check.lower()
                        if check == "y" or check =="n":
                            break
                        else:
                            print("Enter valid input!")

                    if check == "y":
                        cur.execute(
                            "DELETE FROM inventory WHERE product_id = %s AND product_code = %s",
                            (product_id, product_code)
                        )
                        print("Product deleted successfully!")
                        print()
                    else:
                        print("Product deletion cancelled!")
                        print()


    
    

    def Update_product(self):
        while True:
            try:
                product_id = int(input("Enter Product ID: "))
                if product_id<=0:
                    print("Please enter a valid Product ID!")
                    continue
                break
            except ValueError:
                print("Please Enter a Valid Product ID!")
        product_code = input("Enter Product Code: ") 

        with psycopg.connect(
                dbname=os.getenv("db_name"),
                user=os.getenv("db_user"),
                password=os.getenv("db_password"),
                host= os.getenv("db_host"),
                port=os.getenv("db_port")
            ) as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT product_name, category, supplier_contact, supplier_email, product_code FROM inventory WHERE product_id = %s AND product_code = %s
                """, (product_id, product_code))

                product_info = cur.fetchone()

                if product_info is None:
                    print("Product does not exist!")
                    print()

                else:
                    product_info = list(product_info)

                    print("For fields you don't want to modify, press ENTER!")
                    
                    while True:
                        modify_product = [
                            input("Enter new product name: "),
                            input("Enter new category: "),
                            input("Enter new supplier contact: "),
                            input("Enter new supplier email: "),
                            input("Enter new product code: ")
                        ]
                        if modify_product[4]=="":
                            modify_product[4]=product_info[4]
                        cur.execute("select * from inventory where product_code = %s and product_id != %s",
                                                                         (modify_product[4],product_id)) 
                        all_product_id = cur.fetchone() 
                        if modify_product[3] != "" and "@gmail.com" not in modify_product[3]:
                            print("Enter a valid email!")
                            print() 
                        elif all_product_id is not None:
                            print("Product Code already exist!")
                            print() 
                        else:
                            break

                    for i in range(len(product_info)):
                        if modify_product[i] == "":
                            pass
                        else:
                            product_info[i] = modify_product[i]

                    cur.execute("""
                        UPDATE inventory SET product_name = %s,category = %s,supplier_contact = %s,supplier_email = %s,
                            product_code = %s WHERE product_id = %s""", (product_info[0],product_info[1],product_info[2],product_info[3],product_info[4],product_id))

                    print("Product details updated successfully!")
                    print()
    
    
    def Show_all_product(self):
        with psycopg.connect(
                dbname=os.getenv("db_name"),
                user=os.getenv("db_user"),
                password=os.getenv("db_password"),
                host= os.getenv("db_host"),
                port=os.getenv("db_port")
            )as conn:
            with conn.cursor() as cur:
                cur.execute("select * from inventory")
                product_info = cur.fetchall()

                if product_info:
                    df = pd.DataFrame(product_info,columns=["Product ID", "Product Name", "Category","Supplier Contact", "Supplier Email","Product Code", "Quantity"])
                    print() 
                    print(df) 
                    print() 
                else:
                    print("Inventory is Empty!")
                    print()


    def sell_product(self):
        try:
            sell_product = int(input("Enter Product ID : "))
            if sell_product<=0:
                print("Please enter a valid Product ID!")
                return
        except ValueError:
            print("Please enter a valid Product ID!")
            return
        while True:
            quan = input("Enter quantity to sell : ")
            if quan == "":
                quan = 1
                break 
            else:
                if quan.isdigit():
                    quan = int(quan) 
                    if quan<=0:
                        print("Quantity should not be Zero!")
                        continue
                    break
                else:
                    print("Plese enter valid quantity!")
                    
                    
        with psycopg.connect(
                dbname=os.getenv("db_name"),
                user=os.getenv("db_user"),
                password=os.getenv("db_password"),
                host= os.getenv("db_host"),
                port=os.getenv("db_port")
            ) as conn:
            with conn.cursor() as cur:
                cur.execute("select * from inventory where product_id = %s",(sell_product,))
                sell = cur.fetchone()
                if sell is None:
                    print("No such Product Found!")
                else:
                    if quan > sell[6]:
                        print("Product out of stock!")
                    else:
                        newquan = sell[6]-quan
                        cur.execute("update inventory set quantity = %s where product_id = %s",(newquan,sell_product))
                        print("Product sold!")







user = Inventory()

while True:
    print("Press 0 for sell items")
    print("Press 1 for Adding Product")
    print("Press 2 to Add Stock Money")
    print("Press 3 to Remove Stock")
    print("press 4 for Showing Product Details")
    print("press 5 for Updating Product details")
    print("press 6 for Deleting Product Records")
    print("Press 7 to show all product details")
    print("press 8 for exit")
    print() 

    try:
        choice = int(input("Enter your choice: "))
    except ValueError:
        print("Please Enter a Valid number!")
        print()
        continue
    if choice == 1:
        user.Add_product()
    elif choice == 2:
        user.AddStock()
    elif choice == 3:
        user.RemoveStock() 
    elif choice == 4:
        user.show_product()
    elif choice == 6:
        user.Delete_product()
    elif choice == 5:
        user.Update_product()
    elif choice == 7:
        user.Show_all_product() 
    elif choice == 0:
        user.sell_product()
    elif choice == 8:
        break    
    else:
        print("Invalid Choice!")


