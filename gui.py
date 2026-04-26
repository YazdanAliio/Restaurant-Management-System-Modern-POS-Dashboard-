import customtkinter as ctk
import tkinter as tk
from tkinter import ttk
import implementation as backend
import data_loader


class RestaurantGUI(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("Dark")
        ctk.set_default_color_theme("dark-blue")

        self.title("Restaurant POS Dashboard")
        self.geometry("1180x720")
        self.minsize(1120, 660)
        self.configure(fg_color="#0f1524")

        self.accent = "#ff9f1c"
        self.card_bg = "#16213e"
        self.section_bg = "#1a1a2e"
        self.text_color = "#f5f5f5"

        # Load sample data
        self._load_initial_data()

        self._create_sidebar()
        self._create_main_area()
        self.show_dashboard()

    def _load_initial_data(self):
        """Load sample data from JSON/XML files and populate the backend structures."""
        sample_data = data_loader.load_sample_data(use_json=True)
        
        # Populate customers
        self.customers = {}
        for cust_id, cust_data in sample_data.get("customers", {}).items():
            self.customers[cust_id] = backend.Customer(
                cust_data["customer_id"],
                cust_data["name"],
                cust_data["contact"]
            )
        
        # Populate tables
        self.tables = {}
        for table_id, table_data in sample_data.get("tables", {}).items():
            table = backend.Table(table_data["table_id"], table_data["capacity"])
            table.is_available = table_data.get("is_available", True)
            self.tables[table_id] = table
        
        # Populate orders
        self.orders = {}
        for order_id, order_data in sample_data.get("orders", {}).items():
            customer_id = order_data.get("customer_id")
            if customer_id not in self.customers:
                continue
            
            customer = self.customers[customer_id]
            order_type = order_data.get("order_type", "DineIn")
            
            if order_type == "DineIn":
                table_id = order_data.get("table_id")
                table = self.tables.get(table_id) if table_id else None
                order = backend.DineInOrder(order_id, customer, table)
            elif order_type == "Takeaway":
                order = backend.TakeawayOrder(order_id, customer)
            elif order_type == "Delivery":
                delivery_address = order_data.get("delivery_address", "")
                delivery_time = order_data.get("delivery_time", "")
                order = backend.DeliveryOrder(order_id, customer, delivery_address, delivery_time)
            else:
                continue
            
            # Add items to order
            for item in order_data.get("items", []):
                order.add_item({
                    "name": item.get("name"),
                    "price": float(item.get("price", 0))
                })
            
            self.orders[order_id] = order

    def _create_sidebar(self):
        self.sidebar = ctk.CTkFrame(self, width=240, fg_color="#11172b", corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsw")
        self.sidebar.grid_rowconfigure(5, weight=1)

        brand = ctk.CTkLabel(
            self.sidebar,
            text="Bistro POS",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color=self.text_color,
            anchor="w",
            pady=20,
        )
        brand.grid(row=0, column=0, padx=24, pady=(24, 8), sticky="w")

        self.nav_buttons = {}
        nav_items = [
            ("Dashboard", self.show_dashboard),
            ("Customers", self.show_customers),
            ("Orders", self.show_orders),
            ("Tables", self.show_tables),
        ]
        for index, (name, command) in enumerate(nav_items, start=1):
            button = ctk.CTkButton(
                self.sidebar,
                text=name,
                command=command,
                fg_color="#11172b",
                hover_color="#1e2a4f",
                text_color=self.text_color,
                corner_radius=12,
                anchor="w",
                height=45,
            )
            button.grid(row=index, column=0, padx=16, pady=6, sticky="ew")
            self.nav_buttons[name] = button

        footer = ctk.CTkLabel(
            self.sidebar,
            text="Modern restaurant interface",
            font=ctk.CTkFont(size=12),
            text_color="#7a8cb5",
            anchor="w",
            pady=10,
        )
        footer.grid(row=6, column=0, padx=24, pady=(0, 24), sticky="sw")

    def _create_main_area(self):
        self.content = ctk.CTkFrame(self, fg_color=self.section_bg, corner_radius=24)
        self.content.grid(row=0, column=1, sticky="nsew", padx=(16, 16), pady=16)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

    def _clear_content(self):
        for child in self.content.winfo_children():
            child.destroy()

    def _build_card(self, parent, title, row, column, colspan=1, rowspan=1):
        card = ctk.CTkFrame(parent, fg_color=self.card_bg, corner_radius=20)
        card.grid(row=row, column=column, padx=12, pady=12, sticky="nsew", columnspan=colspan, rowspan=rowspan)
        card.grid_columnconfigure(0, weight=1)
        title_label = ctk.CTkLabel(
            card,
            text=title,
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=self.text_color,
            anchor="w",
        )
        title_label.grid(row=0, column=0, padx=18, pady=(18, 8), sticky="w")
        return card

    def _style_treeview(self, tree):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(
            "Custom.Treeview",
            background="#152239",
            fieldbackground="#152239",
            foreground="#f5f5f5",
            rowheight=28,
            bordercolor="#16213e",
            borderwidth=0,
        )
        style.configure(
            "Custom.Treeview.Heading",
            background="#11172b",
            foreground="#ff9f1c",
            relief="flat",
            font=("Segoe UI", 11, "bold"),
        )
        style.map(
            "Custom.Treeview",
            background=[("selected", "#ff9f1c")],
            foreground=[("selected", "#11172b")],
        )
        tree.configure(style="Custom.Treeview")

    def show_dashboard(self):
        self._clear_content()
        self.content.grid_columnconfigure((0, 1), weight=1, uniform="a")
        self.content.grid_rowconfigure((0, 1), weight=1, uniform="a")

        summary = self._build_card(self.content, "Live Dashboard", 0, 0, colspan=2)
        description = ctk.CTkLabel(
            summary,
            text="A premium POS interface for customer, order and table management.",
            font=ctk.CTkFont(size=14),
            text_color="#c5d8ff",
            wraplength=980,
            justify="left",
        )
        description.grid(row=1, column=0, padx=18, pady=(0, 18), sticky="w")

        cards = [
            ("Customers", str(len(self.customers))),
            ("Orders", str(len(self.orders))),
            ("Tables", f"{len(self.tables)} total"),
        ]

        for index, (label, value) in enumerate(cards):
            card = ctk.CTkFrame(self.content, fg_color=self.card_bg, corner_radius=20)
            card.grid(row=1, column=index, padx=12, pady=12, sticky="nsew")
            card.grid_columnconfigure(0, weight=1)
            ctk.CTkLabel(
                card,
                text=label,
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color="#9ab8ff",
                anchor="w",
            ).grid(row=0, column=0, padx=18, pady=(18, 4), sticky="w")
            ctk.CTkLabel(
                card,
                text=value,
                font=ctk.CTkFont(size=32, weight="bold"),
                text_color=self.text_color,
                anchor="w",
            ).grid(row=1, column=0, padx=18, pady=(0, 18), sticky="w")

    def show_customers(self):
        self._clear_content()
        self.content.grid_columnconfigure((0, 1), weight=1, uniform="a")
        self.content.grid_rowconfigure(1, weight=1)

        form = self._build_card(self.content, "Customer Management", 0, 0)
        form.grid_columnconfigure((0, 1, 2), weight=1)

        self.customer_id_entry = ctk.CTkEntry(form, placeholder_text="Customer ID")
        self.customer_name_entry = ctk.CTkEntry(form, placeholder_text="Name")
        self.customer_contact_entry = ctk.CTkEntry(form, placeholder_text="Contact")
        self.customer_id_entry.grid(row=1, column=0, padx=12, pady=6, sticky="ew")
        self.customer_name_entry.grid(row=1, column=1, padx=12, pady=6, sticky="ew")
        self.customer_contact_entry.grid(row=1, column=2, padx=12, pady=6, sticky="ew")

        action_frame = ctk.CTkFrame(form, fg_color=self.card_bg, corner_radius=16)
        action_frame.grid(row=2, column=0, columnspan=3, padx=12, pady=(8, 18), sticky="ew")
        action_frame.grid_columnconfigure((0, 1, 2), weight=1)

        add_button = ctk.CTkButton(
            action_frame,
            text="Add Customer",
            command=self._gui_add_customer,
            fg_color=self.accent,
            hover_color="#ffb355",
        )
        update_button = ctk.CTkButton(
            action_frame,
            text="Update Customer",
            command=self._gui_update_customer,
            fg_color="#2d65ff",
            hover_color="#556bff",
        )
        remove_button = ctk.CTkButton(
            action_frame,
            text="Remove Customer",
            command=self._gui_remove_customer,
            fg_color="#ff5c8a",
            hover_color="#ff8fa5",
        )
        add_button.grid(row=0, column=0, padx=8, pady=12, sticky="ew")
        update_button.grid(row=0, column=1, padx=8, pady=12, sticky="ew")
        remove_button.grid(row=0, column=2, padx=8, pady=12, sticky="ew")

        metrics_card = self._build_card(self.content, "Customer Insights", 0, 1)
        total_customers = len(self.customers)
        avg_orders = round(len(self.orders) / total_customers, 1) if total_customers else 0
        order_counts = {}
        for order in self.orders.values():
            cid = order.customer.customer_id
            order_counts[cid] = order_counts.get(cid, 0) + 1
        top_customer = max(order_counts, key=order_counts.get) if order_counts else "—"
        top_name = self.customers[top_customer].name if top_customer in self.customers else "—"

        ctk.CTkLabel(
            metrics_card,
            text=f"{total_customers}",
            font=ctk.CTkFont(size=34, weight="bold"),
            text_color=self.text_color,
            anchor="w",
        ).grid(row=1, column=0, padx=18, pady=(0, 4), sticky="w")
        ctk.CTkLabel(
            metrics_card,
            text="Total customers",
            font=ctk.CTkFont(size=13),
            text_color="#9ab8ff",
            anchor="w",
        ).grid(row=2, column=0, padx=18, pady=(0, 12), sticky="w")
        ctk.CTkLabel(
            metrics_card,
            text=f"Avg orders/customer: {avg_orders}",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=self.text_color,
            anchor="w",
        ).grid(row=3, column=0, padx=18, pady=(0, 6), sticky="w")
        progress = ctk.CTkProgressBar(metrics_card, width=220)
        progress.set(min(avg_orders / 5, 1.0))
        progress.grid(row=4, column=0, padx=18, pady=(0, 16), sticky="w")
        ctk.CTkLabel(
            metrics_card,
            text=f"Top customer: {top_name}",
            font=ctk.CTkFont(size=13),
            text_color="#9ab8ff",
            anchor="w",
        ).grid(row=5, column=0, padx=18, pady=(0, 18), sticky="w")

        list_card = self._build_card(self.content, "Customer Records", 1, 0, colspan=2)
        tree_frame = ctk.CTkFrame(list_card, fg_color="#11172b", corner_radius=16)
        tree_frame.grid(row=1, column=0, padx=16, pady=12, sticky="nsew")
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)

        columns = ("id", "name", "contact")
        self.customer_tree = ttk.Treeview(tree_frame, columns=columns, show="headings", selectmode="browse", height=10)
        for col, heading in zip(columns, ("ID", "Name", "Contact")):
            self.customer_tree.heading(col, text=heading)
            self.customer_tree.column(col, anchor="center", width=220)
        self.customer_tree.grid(row=0, column=0, sticky="nsew")        
        self._style_treeview(self.customer_tree)
        self.customer_tree.bind("<<TreeviewSelect>>", self._on_customer_select)

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.customer_tree.yview)
        self.customer_tree.configure(yscroll=scrollbar.set)
        scrollbar.grid(row=0, column=1, sticky="ns")

        self._refresh_customers_table()

    def _on_customer_select(self, event):
        selection = self.customer_tree.selection()
        if not selection:
            return
        item = self.customer_tree.item(selection[0])
        values = item["values"]
        if values:
            self.customer_id_entry.delete(0, tk.END)
            self.customer_id_entry.insert(0, values[0])
            self.customer_name_entry.delete(0, tk.END)
            self.customer_name_entry.insert(0, values[1])
            self.customer_contact_entry.delete(0, tk.END)
            self.customer_contact_entry.insert(0, values[2])

    def _gui_add_customer(self):
        customer_id = self.customer_id_entry.get().strip()
        name = self.customer_name_entry.get().strip()
        contact = self.customer_contact_entry.get().strip()
        if not customer_id or not name or not contact:
            self._show_alert("Customer ID, name, and contact are required.")
            return
        if customer_id in self.customers:
            self._show_alert("Customer ID already exists.")
            return
        self.customers[customer_id] = backend.Customer(customer_id, name, contact)
        self._refresh_customers_table()
        self._show_alert("Customer added.", success=True)

    def _gui_update_customer(self):
        customer_id = self.customer_id_entry.get().strip()
        if not customer_id:
            self._show_alert("Customer ID is required for update.")
            return
        if customer_id not in self.customers:
            self._show_alert("Customer not found.")
            return
        self.customers[customer_id].name = self.customer_name_entry.get().strip()
        self.customers[customer_id].contact = self.customer_contact_entry.get().strip()
        self._refresh_customers_table()
        self._show_alert("Customer updated.", success=True)

    def _gui_remove_customer(self):
        customer_id = self.customer_id_entry.get().strip()
        if not customer_id:
            self._show_alert("Customer ID is required to remove.")
            return
        if customer_id in self.customers:
            del self.customers[customer_id]
            self._refresh_customers_table()
            self._show_alert("Customer removed.", success=True)
        else:
            self._show_alert("Customer not found.")

    def _refresh_customers_table(self):
        for row in self.customer_tree.get_children():
            self.customer_tree.delete(row)
        for customer in self.customers.values():
            self.customer_tree.insert("", tk.END, values=(customer.customer_id, customer.name, customer.contact))

    def show_tables(self):
        self._clear_content()
        self.content.grid_columnconfigure((0, 1), weight=1, uniform="a")
        self.content.grid_rowconfigure(1, weight=1)

        control_card = self._build_card(self.content, "Table Management", 0, 0)
        control_card.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self.table_customer_option = ctk.CTkOptionMenu(
            control_card,
            values=[""] + list(self.customers.keys()),
            dynamic_resizing=False,
            button_color=self.card_bg,
            fg_color=self.card_bg,
            text_color=self.text_color,
            dropdown_text_color=self.text_color,
            dropdown_fg_color="#11172b",
        )
        self.table_id_entry = ctk.CTkEntry(control_card, placeholder_text="Table ID")
        assign_button = ctk.CTkButton(
            control_card,
            text="Assign Table",
            command=self._gui_assign_table,
            fg_color=self.accent,
            hover_color="#ffb355",
        )
        release_button = ctk.CTkButton(
            control_card,
            text="Release Table",
            command=self._gui_release_table,
            fg_color="#2d65ff",
            hover_color="#556bff",
        )

        self.table_id_entry.grid(row=1, column=0, padx=12, pady=10, sticky="ew")
        self.table_customer_option.grid(row=1, column=1, padx=12, pady=10, sticky="ew")
        assign_button.grid(row=1, column=2, padx=12, pady=10, sticky="ew")
        release_button.grid(row=1, column=3, padx=12, pady=10, sticky="ew")

        metrics_card = self._build_card(self.content, "Table Occupancy", 0, 1)
        occupied = sum(1 for table in self.tables.values() if not table.is_available)
        total_tables = len(self.tables)
        occupancy_ratio = occupied / total_tables if total_tables else 0
        ctk.CTkLabel(
            metrics_card,
            text=f"{occupied}/{total_tables}",
            font=ctk.CTkFont(size=34, weight="bold"),
            text_color=self.text_color,
            anchor="w",
        ).grid(row=1, column=0, padx=18, pady=(0, 4), sticky="w")
        ctk.CTkLabel(
            metrics_card,
            text="Tables occupied",
            font=ctk.CTkFont(size=13),
            text_color="#9ab8ff",
            anchor="w",
        ).grid(row=2, column=0, padx=18, pady=(0, 12), sticky="w")
        occupancy_bar = ctk.CTkProgressBar(metrics_card, width=220)
        occupancy_bar.set(occupancy_ratio)
        occupancy_bar.grid(row=3, column=0, padx=18, pady=(0, 16), sticky="w")
        ctk.CTkLabel(
            metrics_card,
            text=f"Available: {total_tables - occupied}",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=self.text_color,
            anchor="w",
        ).grid(row=4, column=0, padx=18, pady=(0, 6), sticky="w")
        total_capacity = sum(table.capacity for table in self.tables.values())
        ctk.CTkLabel(
            metrics_card,
            text=f"Total seats: {total_capacity}",
            font=ctk.CTkFont(size=13),
            text_color="#9ab8ff",
            anchor="w",
        ).grid(row=5, column=0, padx=18, pady=(0, 18), sticky="w")

        list_card = self._build_card(self.content, "Table Status", 1, 0, colspan=2)
        tree_frame = ctk.CTkFrame(list_card, fg_color="#11172b", corner_radius=16)
        tree_frame.grid(row=1, column=0, padx=16, pady=12, sticky="nsew")
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)

        columns = ("id", "capacity", "status")
        self.table_tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=8)
        for col, heading in zip(columns, ("Table", "Capacity", "Status")):
            self.table_tree.heading(col, text=heading)
            self.table_tree.column(col, anchor="center", width=200)
        self.table_tree.grid(row=0, column=0, sticky="nsew")
        self._style_treeview(self.table_tree)

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.table_tree.yview)
        self.table_tree.configure(yscroll=scrollbar.set)
        scrollbar.grid(row=0, column=1, sticky="ns")

        self._refresh_table_tree()

    def _gui_assign_table(self):
        table_id_text = self.table_id_entry.get().strip()
        customer_id = self.table_customer_option.get().strip()
        if not table_id_text or not customer_id:
            self._show_alert("Table ID and customer are required.")
            return
        try:
            table_id = int(table_id_text)
        except ValueError:
            self._show_alert("Table ID must be a number.")
            return
        if customer_id not in self.customers:
            self._show_alert("Customer not found.")
            return
        if table_id not in self.tables:
            self._show_alert("Table not found.")
            return
        if not self.tables[table_id].is_available:
            self._show_alert("Table is already assigned.")
            return
        self.tables[table_id].assign_to_customer()
        self._refresh_table_tree()
        self._show_alert(f"Table {table_id} assigned.", success=True)

    def _gui_release_table(self):
        table_id_text = self.table_id_entry.get().strip()
        if not table_id_text:
            self._show_alert("Table ID is required.")
            return
        try:
            table_id = int(table_id_text)
        except ValueError:
            self._show_alert("Table ID must be a number.")
            return
        if table_id not in self.tables:
            self._show_alert("Table not found.")
            return
        self.tables[table_id].release()
        self._refresh_table_tree()
        self._show_alert(f"Table {table_id} released.", success=True)

    def _refresh_table_tree(self):
        for row in self.table_tree.get_children():
            self.table_tree.delete(row)
        for table in self.tables.values():
            status = "Available" if table.is_available else "Assigned"
            self.table_tree.insert("", tk.END, values=(table.table_id, table.capacity, status))

    def show_orders(self):
        self._clear_content()
        self.content.grid_columnconfigure((0, 1), weight=1, uniform="a")
        self.content.grid_rowconfigure(2, weight=1)

        order_card = self._build_card(self.content, "Order Management", 0, 0)
        order_card.grid_columnconfigure((0, 1, 2), weight=1)

        self.order_id_entry = ctk.CTkEntry(order_card, placeholder_text="Order ID")
        self.order_customer_option = ctk.CTkOptionMenu(
            order_card,
            values=[""] + list(self.customers.keys()),
            dynamic_resizing=False,
            button_color=self.card_bg,
            fg_color=self.card_bg,
            text_color=self.text_color,
            dropdown_text_color=self.text_color,
            dropdown_fg_color="#11172b",
        )
        self.order_type_option = ctk.CTkOptionMenu(
            order_card,
            values=["DineIn", "Takeaway", "Delivery"],
            dynamic_resizing=False,
            button_color=self.card_bg,
            fg_color=self.card_bg,
            text_color=self.text_color,
            dropdown_text_color=self.text_color,
            dropdown_fg_color="#11172b",
        )
        self.order_id_entry.grid(row=1, column=0, padx=12, pady=6, sticky="ew")
        self.order_customer_option.grid(row=1, column=1, padx=12, pady=6, sticky="ew")
        self.order_type_option.grid(row=1, column=2, padx=12, pady=6, sticky="ew")

        self.dinein_table_entry = ctk.CTkEntry(order_card, placeholder_text="Table ID (DineIn)")
        self.delivery_address_entry = ctk.CTkEntry(order_card, placeholder_text="Delivery Address")
        self.delivery_time_entry = ctk.CTkEntry(order_card, placeholder_text="Delivery Time")
        self.dinein_table_entry.grid(row=2, column=0, padx=12, pady=6, sticky="ew")
        self.delivery_address_entry.grid(row=2, column=1, padx=12, pady=6, sticky="ew")
        self.delivery_time_entry.grid(row=2, column=2, padx=12, pady=6, sticky="ew")

        create_button = ctk.CTkButton(
            order_card,
            text="Create Order",
            command=self._gui_create_order,
            fg_color=self.accent,
            hover_color="#ffb355",
        )
        create_button.grid(row=3, column=0, columnspan=3, padx=12, pady=12, sticky="ew")

        insights_card = self._build_card(self.content, "Order Analytics", 0, 1)
        total_orders = len(self.orders)
        total_revenue = sum(order.calculate_total() for order in self.orders.values())
        avg_items = round(sum(len(order.items) for order in self.orders.values()) / total_orders, 1) if total_orders else 0
        type_counts = {"DineIn": 0, "Takeaway": 0, "Delivery": 0}
        for order in self.orders.values():
            type_counts[order.order_type] = type_counts.get(order.order_type, 0) + 1

        ctk.CTkLabel(
            insights_card,
            text=f"{total_orders}",
            font=ctk.CTkFont(size=34, weight="bold"),
            text_color=self.text_color,
            anchor="w",
        ).grid(row=1, column=0, padx=18, pady=(0, 4), sticky="w")
        ctk.CTkLabel(
            insights_card,
            text="Total orders",
            font=ctk.CTkFont(size=13),
            text_color="#9ab8ff",
            anchor="w",
        ).grid(row=2, column=0, padx=18, pady=(0, 12), sticky="w")
        ctk.CTkLabel(
            insights_card,
            text=f"Revenue: ${total_revenue:.2f}",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=self.text_color,
            anchor="w",
        ).grid(row=3, column=0, padx=18, pady=(0, 6), sticky="w")
        ctk.CTkLabel(
            insights_card,
            text=f"Avg items/order: {avg_items}",
            font=ctk.CTkFont(size=13),
            text_color="#9ab8ff",
            anchor="w",
        ).grid(row=4, column=0, padx=18, pady=(0, 18), sticky="w")

        distribution = ctk.CTkFrame(insights_card, fg_color="#11172b", corner_radius=16)
        distribution.grid(row=5, column=0, padx=18, pady=(0, 18), sticky="ew")
        distribution.grid_columnconfigure(0, weight=1)
        for idx, label in enumerate(("DineIn", "Takeaway", "Delivery"), start=0):
            count = type_counts[label]
            pct = count / total_orders if total_orders else 0
            ctk.CTkLabel(
                distribution,
                text=f"{label}: {count}",
                font=ctk.CTkFont(size=12),
                text_color="#c5d8ff",
                anchor="w",
            ).grid(row=idx * 2, column=0, padx=12, pady=(12, 0), sticky="w")
            bar = ctk.CTkProgressBar(distribution, width=260)
            bar.set(pct)
            bar.grid(row=idx * 2 + 1, column=0, padx=12, pady=(6, 0), sticky="w")

        item_card = self._build_card(self.content, "Order Items & Actions", 1, 0, colspan=2)
        item_card.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self.order_select_option = ctk.CTkOptionMenu(
            item_card,
            values=[""] + list(self.orders.keys()),
            dynamic_resizing=False,
            button_color=self.card_bg,
            fg_color=self.card_bg,
            text_color=self.text_color,
            dropdown_text_color=self.text_color,
            dropdown_fg_color="#11172b",
        )
        self.item_name_entry = ctk.CTkEntry(item_card, placeholder_text="Item name")
        self.item_price_entry = ctk.CTkEntry(item_card, placeholder_text="Item price")
        add_item_button = ctk.CTkButton(
            item_card,
            text="Add Item",
            command=self._gui_add_order_item,
            fg_color="#2d65ff",
            hover_color="#556bff",
        )
        cancel_button = ctk.CTkButton(
            item_card,
            text="Cancel Order",
            command=self._gui_cancel_order,
            fg_color="#ff5c8a",
            hover_color="#ff8fa5",
        )
        remove_button = ctk.CTkButton(
            item_card,
            text="Remove Order",
            command=self._gui_remove_order,
            fg_color="#9d4edd",
            hover_color="#b57fff",
        )

        self.order_select_option.grid(row=1, column=0, padx=12, pady=6, sticky="ew")
        self.item_name_entry.grid(row=1, column=1, padx=12, pady=6, sticky="ew")
        self.item_price_entry.grid(row=1, column=2, padx=12, pady=6, sticky="ew")
        add_item_button.grid(row=1, column=3, padx=12, pady=6, sticky="ew")
        cancel_button.grid(row=2, column=0, padx=12, pady=6, sticky="ew")
        remove_button.grid(row=2, column=1, padx=12, pady=6, sticky="ew")

        list_card = self._build_card(self.content, "Active Orders", 2, 0)
        tree_frame = ctk.CTkFrame(list_card, fg_color="#11172b", corner_radius=16)
        tree_frame.grid(row=1, column=0, padx=16, pady=12, sticky="nsew")
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)

        columns = ("id", "customer", "type", "items", "total")
        self.order_tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=10)
        headings = ["Order", "Customer", "Type", "Items", "Total"]
        widths = [100, 180, 120, 300, 100]
        for col, heading, width in zip(columns, headings, widths):
            self.order_tree.heading(col, text=heading)
            self.order_tree.column(col, anchor="center", width=width)
        self.order_tree.grid(row=0, column=0, sticky="nsew")
        self._style_treeview(self.order_tree)

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.order_tree.yview)
        self.order_tree.configure(yscroll=scrollbar.set)
        scrollbar.grid(row=0, column=1, sticky="ns")

        self._refresh_order_views()

    def _gui_create_order(self):
        order_id = self.order_id_entry.get().strip()
        customer_id = self.order_customer_option.get().strip()
        order_type = self.order_type_option.get().strip()
        if not order_id or not customer_id or not order_type:
            self._show_alert("Order ID, customer and type are required.")
            return
        if order_id in self.orders:
            self._show_alert("Order ID already exists.")
            return
        if customer_id not in self.customers:
            self._show_alert("Customer not found.")
            return
        customer = self.customers[customer_id]
        order = None
        if order_type == "DineIn":
            table_id_text = self.dinein_table_entry.get().strip()
            if not table_id_text:
                self._show_alert("Table ID is required for DineIn order.")
                return
            try:
                table_id = int(table_id_text)
            except ValueError:
                self._show_alert("Table ID must be numeric.")
                return
            if table_id not in self.tables or not self.tables[table_id].is_available:
                self._show_alert("Table is not available or does not exist.")
                return
            self.tables[table_id].assign_to_customer()
            order = backend.DineInOrder(order_id, customer, self.tables[table_id])
        elif order_type == "Takeaway":
            order = backend.TakeawayOrder(order_id, customer)
        elif order_type == "Delivery":
            address = self.delivery_address_entry.get().strip()
            time_text = self.delivery_time_entry.get().strip()
            if not address or not time_text:
                self._show_alert("Delivery address and time are required.")
                return
            order = backend.DeliveryOrder(order_id, customer, address, time_text)
        else:
            self._show_alert("Invalid order type.")
            return
        self.orders[order_id] = order
        self._refresh_order_views()
        self._show_alert("Order created.", success=True)

    def _gui_add_order_item(self):
        order_id = self.order_select_option.get().strip()
        item_name = self.item_name_entry.get().strip()
        item_price = self.item_price_entry.get().strip()
        if not order_id or order_id not in self.orders:
            self._show_alert("Select a valid order.")
            return
        if not item_name or not item_price:
            self._show_alert("Item name and price are required.")
            return
        try:
            price = float(item_price)
        except ValueError:
            self._show_alert("Item price must be numeric.")
            return
        order = self.orders[order_id]
        order.add_item({"name": item_name, "price": price})
        self._refresh_order_views()
        self._show_alert("Item added.", success=True)

    def _gui_cancel_order(self):
        order_id = self.order_select_option.get().strip()
        if not order_id or order_id not in self.orders:
            self._show_alert("Select a valid order to cancel.")
            return
        self.orders[order_id].cancel_order()
        self._refresh_order_views()
        self._show_alert("Order canceled.", success=True)

    def _gui_remove_order(self):
        order_id = self.order_select_option.get().strip()
        if not order_id or order_id not in self.orders:
            self._show_alert("Select a valid order to remove.")
            return
        del self.orders[order_id]
        self._refresh_order_views()
        self._show_alert("Order removed.", success=True)

    def _refresh_order_views(self):
        if hasattr(self, "order_select_option"):
            self.order_select_option.configure(values=[""] + list(self.orders.keys()))
        if hasattr(self, "table_customer_option"):
            self.table_customer_option.configure(values=[""] + list(self.customers.keys()))
        for row in self.order_tree.get_children():
            self.order_tree.delete(row)
        for order in self.orders.values():
            items_summary = ", ".join(item["name"] for item in order.items)
            total = f"${order.calculate_total():.2f}" if order.items else "$0.00"
            self.order_tree.insert(
                "",
                tk.END,
                values=(order.order_id, order.customer.name, order.order_type, items_summary, total),
            )

    def _show_alert(self, message, success=False):
        color = "#38b000" if success else "#ff5c5c"
        alert = ctk.CTkLabel(
            self.content,
            text=message,
            text_color=color,
            font=ctk.CTkFont(size=13, weight="bold"),
        )
        alert.place(relx=0.5, rely=0.98, anchor="s")
        self.after(2000, alert.destroy)


if __name__ == "__main__":
    app = RestaurantGUI()
    app.mainloop()
