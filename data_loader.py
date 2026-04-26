import json
import xml.etree.ElementTree as ET
import os


def load_sample_data_json(filepath="sample_data.json"):
    """
    Load sample data from JSON file.
    
    :param filepath: Path to JSON file
    :return: Dictionary with customers, tables, orders, menu_items
    """
    if not os.path.exists(filepath):
        return {"customers": {}, "tables": {}, "orders": {}, "menu_items": []}
    
    try:
        with open(filepath, "r") as f:
            data = json.load(f)
        
        # Convert lists to dicts where needed
        customers = {c["customer_id"]: c for c in data.get("customers", [])}
        tables = {t["table_id"]: t for t in data.get("tables", [])}
        menu_items = data.get("menu_items", [])
        orders = {o["order_id"]: o for o in data.get("orders", [])}
        
        return {
            "customers": customers,
            "tables": tables,
            "orders": orders,
            "menu_items": menu_items
        }
    except Exception as e:
        print(f"Error loading JSON: {e}")
        return {"customers": {}, "tables": {}, "orders": {}, "menu_items": []}


def load_sample_data_xml(filepath="sample_data.xml"):
    """
    Load sample data from XML file.
    
    :param filepath: Path to XML file
    :return: Dictionary with customers, tables, orders, menu_items
    """
    if not os.path.exists(filepath):
        return {"customers": {}, "tables": {}, "orders": {}, "menu_items": []}
    
    try:
        tree = ET.parse(filepath)
        root = tree.getroot()
        
        customers = {}
        for cust in root.findall("customers/customer"):
            cust_id = cust.findtext("customer_id", "")
            name = cust.findtext("name", "")
            contact = cust.findtext("contact", "")
            if cust_id:
                customers[cust_id] = {
                    "customer_id": cust_id,
                    "name": name,
                    "contact": contact
                }
        
        tables = {}
        for tbl in root.findall("tables/table"):
            table_id = int(tbl.findtext("table_id", "0"))
            capacity = int(tbl.findtext("capacity", "2"))
            is_available = tbl.findtext("is_available", "true").lower() == "true"
            if table_id:
                tables[table_id] = {
                    "table_id": table_id,
                    "capacity": capacity,
                    "is_available": is_available
                }
        
        menu_items = []
        for item in root.findall("menu/item"):
            name = item.findtext("name", "")
            price = float(item.findtext("price", "0"))
            if name:
                menu_items.append({"name": name, "price": price})
        
        orders = {}
        for order in root.findall("orders/order"):
            order_id = order.findtext("order_id", "")
            if order_id:
                order_data = {
                    "order_id": order_id,
                    "customer_id": order.findtext("customer_id", ""),
                    "order_type": order.findtext("order_type", ""),
                    "items": []
                }
                
                if order_data["order_type"] == "DineIn":
                    table_id = order.findtext("table_id")
                    if table_id:
                        order_data["table_id"] = int(table_id)
                elif order_data["order_type"] == "Delivery":
                    order_data["delivery_address"] = order.findtext("delivery_address", "")
                    order_data["delivery_time"] = order.findtext("delivery_time", "")
                
                for item in order.findall("items/item"):
                    item_data = {
                        "name": item.findtext("name", ""),
                        "price": float(item.findtext("price", "0"))
                    }
                    order_data["items"].append(item_data)
                
                orders[order_id] = order_data
        
        return {
            "customers": customers,
            "tables": tables,
            "orders": orders,
            "menu_items": menu_items
        }
    except Exception as e:
        print(f"Error loading XML: {e}")
        return {"customers": {}, "tables": {}, "orders": {}, "menu_items": []}


def load_sample_data(use_json=True):
    """
    Load sample data from either JSON or XML file.
    
    :param use_json: If True, load from JSON; otherwise from XML
    :return: Dictionary with restaurant data
    """
    if use_json:
        return load_sample_data_json()
    else:
        return load_sample_data_xml()
