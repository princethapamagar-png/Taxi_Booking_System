import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from storage.file_handler import FileHandler
from services.authentication import AuthenticationService
from services.booking_service import BookingService
from services.driver_service import DriverService

class TaxiApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("GoCab | Taxi Booking System")
        self.geometry("1050x700")
        self.minsize(900, 600)
        self.configure(bg="#F3F6FB")

        self.files = FileHandler()
        self.auth = AuthenticationService(self.files)
        self.bookings = BookingService(self.files)
        self.drivers = DriverService(self.files)
        self.user = None
        self.role = None
        self._seed_accounts()

        self.style = ttk.Style(self)
        try:
            self.style.theme_use("clam")
        except tk.TclError:
            pass
        self.style.configure("TButton", font=("Segoe UI", 10), padding=8)
        self.style.configure("Primary.TButton", background="#1769AA", foreground="white",
                             font=("Segoe UI", 10, "bold"))
        self.style.map("Primary.TButton", background=[("active", "#12558A")])
        self.style.configure("Treeview", rowheight=30, font=("Segoe UI", 9))
        self.style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))
        self.show_login()

    def _seed_accounts(self):
        if not self.files.read("admins"):
            self.files.append("admins", {"user_id":"A-001","username":"admin",
                "password_hash":self.auth.hash_password("Admin123!"),"role":"admin"})
        if not self.files.read("drivers"):
            self.files.append("drivers", {"user_id":"D-001","username":"driver1",
                "password_hash":self.auth.hash_password("Driver123!"),"role":"driver",
                "name":"Demo Driver","phone":"9800000000"})

    def clear(self):
        for child in self.winfo_children():
            child.destroy()

    def shell(self, title, subtitle=""):
        self.clear()
        header = tk.Frame(self, bg="#102A43", height=88)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="GoCab", fg="#F9C846", bg="#102A43",
                 font=("Segoe UI", 17, "bold")).pack(anchor="w", padx=28, pady=(13,0))
        tk.Label(header, text=title, fg="white", bg="#102A43",
                 font=("Segoe UI", 11)).pack(anchor="w", padx=29)
        body = tk.Frame(self, bg="#F3F6FB")
        body.pack(fill="both", expand=True, padx=28, pady=24)
        if subtitle:
            tk.Label(body, text=subtitle, bg="#F3F6FB", fg="#526477",
                     font=("Segoe UI", 10)).pack(anchor="w", pady=(0,14))
        return body

    def field(self, parent, label, show=None):
        tk.Label(parent, text=label, bg="white", fg="#334E68",
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(9,3))
        entry = ttk.Entry(parent, width=38, show=show)
        entry.pack(fill="x", ipady=5)
        return entry

    def password_field(self, parent, label="Password"):
        """Create a password entry with a simple show/hide toggle."""
        tk.Label(parent, text=label, bg="white", fg="#334E68",
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(9,3))
        row = tk.Frame(parent, bg="white")
        row.pack(fill="x")
        entry = ttk.Entry(row, width=32, show="•")
        entry.pack(side="left", fill="x", expand=True, ipady=5)
        visible = tk.BooleanVar(value=False)
        toggle = ttk.Button(row, text="Show", width=7)
        def toggle_password():
            visible.set(not visible.get())
            entry.configure(show="" if visible.get() else "•")
            toggle.configure(text="Hide" if visible.get() else "Show")
        toggle.configure(command=toggle_password)
        toggle.pack(side="left", padx=(6,0))
        return entry

    def show_login(self):
        body = self.shell("Welcome back", "Sign in to manage your journeys.")
        card = tk.Frame(body, bg="white", padx=34, pady=28,
                        highlightthickness=1, highlightbackground="#D9E2EC")
        card.place(relx=.5, rely=.45, anchor="center")
        tk.Label(card, text="Sign in", bg="white", fg="#102A43",
                 font=("Segoe UI", 21, "bold")).pack(anchor="w")
        role = tk.StringVar(value="customer")
        tk.Label(card, text="Account type", bg="white", fg="#334E68").pack(anchor="w", pady=(16,4))
        ttk.Combobox(card, textvariable=role, values=["customer","driver","admin"],
                     state="readonly", width=35).pack(fill="x", ipady=4)
        username = self.field(card, "Username")
        password = self.password_field(card)
        def do_login():
            user = self.auth.login(username.get().strip(), password.get(), role.get())
            if not user:
                messagebox.showerror("Sign in failed", "Incorrect username, password or account type.")
                return
            self.user, self.role = user, role.get()
            self.show_dashboard()
        ttk.Button(card, text="Sign in", style="Primary.TButton", command=do_login).pack(fill="x", pady=(20,8))
        ttk.Button(card, text="Create customer account", command=self.show_register).pack(fill="x")
        tk.Label(card, text="New here? Create a customer account to get started.",
                 bg="white", fg="#829AB1", font=("Segoe UI", 8)).pack(pady=(16,0))

    def show_register(self):
        body = self.shell("Create customer account", "Complete the details below to register.")
        card = tk.Frame(body, bg="white", padx=28, pady=20,
                        highlightthickness=1, highlightbackground="#D9E2EC")
        card.place(relx=.5, rely=.48, anchor="center")
        entries = {}
        for label in ["Full name","Address","Phone","Email","Username","Password"]:
            entries[label] = (self.password_field(card, label) if label == "Password" else self.field(card, label))
        def register():
            try:
                customer = self.auth.register_customer(*(entries[k].get() for k in
                    ["Full name","Address","Phone","Email","Username","Password"]))
                messagebox.showinfo("Registration successful",
                                    f"Your customer ID is {customer['user_id']}")
                self.show_login()
            except ValueError as e:
                messagebox.showerror("Could not register", str(e))
        ttk.Button(card, text="Register", style="Primary.TButton", command=register).pack(fill="x", pady=(18,6))
        ttk.Button(card, text="Back to sign in", command=self.show_login).pack(fill="x")

    def show_dashboard(self):
        name = self.user.get("name", self.user.get("username", ""))
        body = self.shell(f"{self.role.title()} dashboard",
                          f"Hello, {name}. Here's an overview of your taxi bookings.")
        bar = tk.Frame(body, bg="#F3F6FB")
        bar.pack(fill="x", pady=(0,12))
        ttk.Button(bar, text="Refresh", command=self.show_dashboard).pack(side="left")
        ttk.Button(bar, text="Log out", command=self.logout).pack(side="right")

        if self.role == "customer":
            rows = self.bookings.customer_bookings(self.user["user_id"])
        elif self.role == "driver":
            rows = self.drivers.driver_trips(self.user["user_id"])
        else:
            rows = self.files.read("bookings")

        summary = tk.Frame(body, bg="#F3F6FB")
        summary.pack(fill="x", pady=(0,14))
        counts = [
            ("Total bookings", len(rows), "#1769AA"),
            ("Pending", sum(b.get("status") == "Pending" for b in rows), "#D97706"),
            ("Accepted", sum(b.get("status") == "Accepted" for b in rows), "#16834A"),
            ("Cancelled", sum(b.get("status") == "Cancelled" for b in rows), "#64748B"),
        ]
        for title, count, accent in counts:
            card = tk.Frame(summary, bg="white", padx=14, pady=9,
                            highlightthickness=1, highlightbackground="#D9E2EC")
            card.pack(side="left", fill="both", expand=True, padx=(0,8))
            tk.Label(card, text=title, bg="white", fg="#627D98",
                     font=("Segoe UI", 9)).pack(anchor="w")
            tk.Label(card, text=str(count), bg="white", fg=accent,
                     font=("Segoe UI", 20, "bold")).pack(anchor="w")

        actions = tk.Frame(body, bg="#F3F6FB")
        actions.pack(fill="x", pady=(0,10))
        if self.role == "customer":
            ttk.Button(actions, text="＋  Book a taxi", style="Primary.TButton",
                       command=self.booking_form).pack(side="left", padx=(0,8))
            ttk.Button(actions, text="Edit selected booking", command=self.edit_selected).pack(side="left", padx=4)
            ttk.Button(actions, text="Cancel selected booking", command=self.cancel_selected).pack(side="left", padx=4)
        elif self.role == "driver":
            ttk.Button(actions, text="Accept selected booking", style="Primary.TButton",
                       command=lambda: self.respond_selected("Accepted")).pack(side="left", padx=(0,8))
            ttk.Button(actions, text="Decline selected booking",
                       command=lambda: self.respond_selected("Declined")).pack(side="left")
        else:
            ttk.Button(actions, text="Assign driver to selected booking",
                       style="Primary.TButton", command=self.assign_selected).pack(side="left", padx=(0,8))
            ttk.Button(actions, text="Manage drivers", command=self.manage_drivers).pack(side="left")

        self.tree = ttk.Treeview(body, columns=("id","date","time","route","duration","status","driver"),
                                 show="headings", selectmode="browse")
        headings = [("id","Booking ID",125),("date","Date",100),("time","Time",80),
                    ("route","Pickup → Drop-off",260),("duration","Minutes",85),
                    ("status","Status",100),("driver","Driver ID",110)]
        for key, label, width in headings:
            self.tree.heading(key, text=label)
            self.tree.column(key, width=width, anchor="w")
        self.tree.tag_configure("pending", foreground="#B45309")
        self.tree.tag_configure("assigned", foreground="#1769AA")
        self.tree.tag_configure("accepted", foreground="#16834A")
        self.tree.tag_configure("declined", foreground="#DC2626")
        self.tree.tag_configure("cancelled", foreground="#64748B")
        self.tree.tag_configure("completed", foreground="#0F766E")
        self.tree.pack(fill="both", expand=True)
        for b in rows:
            status = b.get("status", "Pending")
            self.tree.insert("", "end", values=(b["booking_id"],b["date"],b["time"],
                f'{b["pickup"]} → {b["dropoff"]}',b["duration_minutes"],status,
                b.get("driver_id") or "Unassigned"), tags=(status.lower(),))
        if self.role == "admin":
            tk.Label(body, text="Select a booking to assign a driver, or open Manage drivers to maintain driver accounts.",
                     bg="#F3F6FB", fg="#627D98").pack(anchor="w", pady=8)
        elif self.role == "driver":
            tk.Label(body, text="Select a booking with status Assigned, then accept or decline it.",
                     bg="#F3F6FB", fg="#627D98").pack(anchor="w", pady=8)

    def respond_selected(self, response):
        bid = self.selected_id()
        if not bid:
            return
        verb = "accept" if response == "Accepted" else "decline"
        if not messagebox.askyesno("Confirm response", f"Do you want to {verb} booking {bid}?"):
            return
        try:
            self.drivers.respond_to_booking(bid, self.user["user_id"], response)
            messagebox.showinfo("Response saved", f"Booking {response.lower()} successfully.")
            self.show_dashboard()
        except ValueError as e:
            messagebox.showerror("Unable to respond", str(e))

    def selected_id(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Select a booking", "Please select a booking first.")
            return None
        return self.tree.item(selection[0], "values")[0]

    def booking_form(self, existing=None):
        edit = existing is not None
        win = tk.Toplevel(self)
        win.title("Edit booking" if edit else "Book a taxi")
        win.configure(bg="white")
        win.resizable(False, False)
        win.transient(self)
        win.grab_set()
        frame = tk.Frame(win, bg="white", padx=24, pady=20)
        frame.pack(fill="both", expand=True)
        tk.Label(frame, text="Journey details", bg="white", fg="#102A43",
                 font=("Segoe UI", 17, "bold")).pack(anchor="w")
        values = existing or {}
        fields = {}
        for label, key in [("Pickup location","pickup"),("Drop-off location","dropoff"),
                           ("Date (YYYY-MM-DD)","date"),("Time (HH:MM, 24-hour)","time"),
                           ("Estimated duration (minutes)","duration_minutes")]:
            fields[key] = self.field(frame, label)
            if key in values:
                fields[key].insert(0, str(values[key]))
        def save():
            try:
                args = [fields[k].get().strip() for k in
                        ["pickup","dropoff","date","time","duration_minutes"]]
                if edit:
                    self.bookings.update_booking(existing["booking_id"], self.user["user_id"], *args)
                    messagebox.showinfo("Updated", "Your booking has been updated.")
                else:
                    b = self.bookings.create_booking(self.user["user_id"], *args)
                    messagebox.showinfo("Booking created", f"Your booking ID is {b['booking_id']}.")
                win.destroy()
                self.show_dashboard()
            except (ValueError, KeyError) as e:
                messagebox.showerror("Unable to save booking", str(e))
        ttk.Button(frame, text="Save booking", style="Primary.TButton", command=save).pack(fill="x", pady=(18,5))
        ttk.Button(frame, text="Close", command=win.destroy).pack(fill="x")

    def edit_selected(self):
        bid = self.selected_id()
        if not bid: return
        booking = next((b for b in self.bookings.customer_bookings(self.user["user_id"])
                        if b["booking_id"] == bid), None)
        if booking: self.booking_form(booking)

    def cancel_selected(self):
        bid = self.selected_id()
        if not bid: return
        if messagebox.askyesno("Confirm cancellation", "Cancel this booking?"):
            try:
                self.bookings.cancel_booking(bid, self.user["user_id"])
                messagebox.showinfo("Cancelled", "Booking cancelled.")
                self.show_dashboard()
            except ValueError as e:
                messagebox.showerror("Unable to cancel", str(e))

    def assign_selected(self):
        bid = self.selected_id()
        if not bid: return
        drivers = self.files.read("drivers")
        if not drivers:
            messagebox.showerror("No drivers", "There are no registered drivers.")
            return
        win = tk.Toplevel(self)
        win.title("Assign driver")
        win.transient(self); win.grab_set()
        frame = tk.Frame(win, padx=20, pady=18); frame.pack(fill="both", expand=True)
        tk.Label(frame, text=f"Booking {bid}", font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(0,10))
        options = {f'{d["user_id"]} — {d.get("name",d["username"])}':d["user_id"] for d in drivers}
        choice = tk.StringVar(value=next(iter(options)))
        ttk.Combobox(frame, textvariable=choice, values=list(options), state="readonly", width=35).pack(pady=8)
        def assign():
            try:
                self.drivers.assign_driver(bid, options[choice.get()])
                messagebox.showinfo("Assigned", "Driver assigned successfully.")
                win.destroy(); self.show_dashboard()
            except (ValueError, KeyError) as e:
                messagebox.showerror("Cannot assign driver", str(e))
        ttk.Button(frame, text="Confirm assignment", style="Primary.TButton", command=assign).pack(fill="x", pady=8)

    def manage_drivers(self):
        """Admin-only window for adding, editing and safely removing driver accounts."""
        if self.role != "admin":
            return
        win = tk.Toplevel(self)
        win.title("Driver management")
        win.geometry("650x430")
        win.transient(self)
        win.grab_set()
        frame = tk.Frame(win, bg="#F3F6FB", padx=18, pady=16)
        frame.pack(fill="both", expand=True)
        tk.Label(frame, text="Driver management", bg="#F3F6FB", fg="#102A43",
                 font=("Segoe UI", 17, "bold")).pack(anchor="w", pady=(0,10))
        tree = ttk.Treeview(frame, columns=("id","name","username","phone"),
                            show="headings", selectmode="browse", height=9)
        for key, label, width in [("id","Driver ID",110),("name","Name",180),
                                  ("username","Username",150),("phone","Phone",130)]:
            tree.heading(key, text=label)
            tree.column(key, width=width, anchor="w")
        tree.pack(fill="both", expand=True)

        def refresh():
            for item in tree.get_children():
                tree.delete(item)
            for driver in self.files.read("drivers"):
                tree.insert("", "end", values=(driver.get("user_id",""), driver.get("name",""),
                    driver.get("username",""), driver.get("phone","")))

        def selected_driver():
            selection = tree.selection()
            if not selection:
                messagebox.showwarning("Select a driver", "Please select a driver first.", parent=win)
                return None
            driver_id = tree.item(selection[0], "values")[0]
            return next((d for d in self.files.read("drivers") if d.get("user_id") == driver_id), None)

        def driver_form(existing=None):
            edit = existing is not None
            form = tk.Toplevel(win)
            form.title("Edit driver" if edit else "Add driver")
            form.configure(bg="white")
            form.resizable(False, False)
            form.transient(win)
            form.grab_set()
            panel = tk.Frame(form, bg="white", padx=22, pady=18)
            panel.pack(fill="both", expand=True)
            tk.Label(panel, text="Driver details", bg="white", fg="#102A43",
                     font=("Segoe UI", 15, "bold")).pack(anchor="w")
            fields = {}
            for label in ("Full name", "Phone", "Username", "Password"):
                fields[label] = self.password_field(panel, label) if label == "Password" else self.field(panel, label)
                key = {"Full name":"name", "Phone":"phone", "Username":"username"}.get(label)
                if existing and key:
                    fields[label].insert(0, existing.get(key, ""))
            if edit:
                tk.Label(panel, text="Leave password blank to keep the current password.",
                         bg="white", fg="#627D98", font=("Segoe UI", 8)).pack(anchor="w", pady=(5,0))

            def save():
                name, phone = fields["Full name"].get().strip(), fields["Phone"].get().strip()
                username, password = fields["Username"].get().strip(), fields["Password"].get()
                if not all((name, phone, username)):
                    messagebox.showerror("Missing details", "Name, phone and username are required.", parent=form)
                    return
                drivers = self.files.read("drivers")
                if any(d.get("username","").lower() == username.lower()
                       and (not existing or d.get("user_id") != existing.get("user_id")) for d in drivers):
                    messagebox.showerror("Username unavailable", "That username is already in use.", parent=form)
                    return
                if not edit and not password:
                    messagebox.showerror("Password required", "Please set an initial password.", parent=form)
                    return
                if existing:
                    for driver in drivers:
                        if driver.get("user_id") == existing.get("user_id"):
                            driver.update({"name":name, "phone":phone, "username":username})
                            if password:
                                driver["password_hash"] = self.auth.hash_password(password)
                            break
                else:
                    import uuid
                    drivers.append({"user_id":"D-" + uuid.uuid4().hex[:8].upper(),
                        "username":username, "password_hash":self.auth.hash_password(password),
                        "role":"driver", "name":name, "phone":phone})
                self.files.write("drivers", drivers)
                form.destroy()
                refresh()
                messagebox.showinfo("Driver saved", "Driver details were saved successfully.", parent=win)

            ttk.Button(panel, text="Save driver", style="Primary.TButton", command=save).pack(fill="x", pady=(16,5))
            ttk.Button(panel, text="Close", command=form.destroy).pack(fill="x")

        def remove_driver():
            driver = selected_driver()
            if not driver:
                return
            active = [b for b in self.files.read("bookings")
                      if b.get("driver_id") == driver["user_id"]
                      and b.get("status") not in ("Cancelled", "Declined")]
            if active:
                messagebox.showerror("Driver has active bookings",
                    "This driver cannot be removed while they have assigned or accepted bookings.", parent=win)
                return
            if not messagebox.askyesno("Remove driver",
                    f"Remove {driver.get('name', driver.get('username'))}'s account?", parent=win):
                return
            self.files.write("drivers", [d for d in self.files.read("drivers")
                                         if d.get("user_id") != driver["user_id"]])
            refresh()

        buttons = tk.Frame(frame, bg="#F3F6FB")
        buttons.pack(fill="x", pady=(12,0))
        ttk.Button(buttons, text="Add driver", style="Primary.TButton", command=lambda: driver_form()).pack(side="left", padx=(0,6))
        ttk.Button(buttons, text="Edit selected", command=lambda: (selected_driver() and driver_form(selected_driver()))).pack(side="left", padx=6)
        ttk.Button(buttons, text="Remove selected", command=remove_driver).pack(side="left", padx=6)
        ttk.Button(buttons, text="Close", command=win.destroy).pack(side="right")
        refresh()

    def logout(self):
        self.user = self.role = None
        self.show_login()

if __name__ == "__main__":
    TaxiApp().mainloop()
