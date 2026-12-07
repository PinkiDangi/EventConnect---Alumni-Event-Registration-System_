import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import csv
import re
from datetime import datetime, date
import database as db

BG = "#F3F6FC"
NAVY = "#172554"
BLUE = "#2563EB"
PURPLE = "#6D28D9"
WHITE = "#FFFFFF"
TEXT = "#1E293B"
MUTED = "#64748B"

class EventAlumniApp:
    def __init__(self, root):
        self.root = root
        self.root.title("EventConnect - Alumni Event Registration System")
        self.root.geometry("1180x740")
        self.root.minsize(980, 620)
        self.root.configure(bg=BG)
        self.user = None
        self.role = None
        self.style = ttk.Style()
        try:
            self.style.theme_use("clam")
        except tk.TclError:
            pass
        self.configure_styles()
        db.init_db()
        self.show_login()

    def configure_styles(self):
        self.style.configure("Treeview", background=WHITE, foreground=TEXT,
                             rowheight=29, fieldbackground=WHITE, font=("Segoe UI", 10))
        self.style.configure("Treeview.Heading", background="#E8EEFA", foreground=NAVY,
                             font=("Segoe UI", 10, "bold"), padding=8)
        self.style.map("Treeview", background=[("selected", "#DBEAFE")],
                       foreground=[("selected", NAVY)])
        self.style.configure("TNotebook", background=BG, borderwidth=0)
        self.style.configure("TNotebook.Tab", padding=(14, 8), font=("Segoe UI", 10, "bold"))
        self.style.configure("TButton", font=("Segoe UI", 10), padding=7)
        self.style.configure("TEntry", padding=6)
        self.style.configure("TCombobox", padding=6)

    def clear(self):
        for w in self.root.winfo_children():
            w.destroy()

    def heading(self, parent, title, subtitle=None):
        tk.Label(parent, text=title, bg=BG, fg=NAVY,
                 font=("Segoe UI", 22, "bold")).pack(anchor="w", pady=(0, 4))
        if subtitle:
            tk.Label(parent, text=subtitle, bg=BG, fg=MUTED,
                     font=("Segoe UI", 10)).pack(anchor="w", pady=(0, 16))

    def button(self, parent, text, command, color=BLUE):
        return tk.Button(parent, text=text, command=command, bg=color, fg=WHITE,
                         activebackground=color, activeforeground=WHITE,
                         relief="flat", bd=0, padx=14, pady=8,
                         font=("Segoe UI", 10, "bold"), cursor="hand2")

    def show_login(self):
        self.clear()
        outer = tk.Frame(self.root, bg=BG)
        outer.pack(fill="both", expand=True)
        panel = tk.Frame(outer, bg=WHITE, padx=42, pady=36,
                         highlightthickness=1, highlightbackground="#E2E8F0")
        panel.place(relx=.5, rely=.5, anchor="center", width=470, height=560)
        tk.Label(panel, text="EC", bg="#DBEAFE", fg=BLUE, width=4, height=2,
                 font=("Segoe UI", 20, "bold")).pack(pady=(5, 14))
        tk.Label(panel, text="EventConnect - Alumni Event Registration System", bg=WHITE, fg=NAVY,
                 font=("Segoe UI", 16, "bold"), wraplength=380, justify="center").pack()
        tk.Label(panel, text="Sign in to continue", bg=WHITE, fg=MUTED,
                 font=("Segoe UI", 10)).pack(pady=(5, 24))
        self.login_role = tk.StringVar(value="Admin")
        ttk.Combobox(panel, textvariable=self.login_role, values=["Admin", "Alumni"],
                     state="readonly").pack(fill="x", pady=6)
        self.login_username = tk.StringVar()
        self.login_password = tk.StringVar()
        self.field(panel, "Username (admin) / Alumni email", self.login_username)
        self.field(panel, "Password", self.login_password, show="*")
        self.button(panel, "LOGIN", self.login, BLUE).pack(fill="x", pady=(20, 8))
        self.button(panel, "CREATE ALUMNI ACCOUNT", self.show_register, PURPLE).pack(fill="x")
        tk.Label(panel, text="Demo admin: admin  |  Password: admin123",
                 bg=WHITE, fg=MUTED, font=("Segoe UI", 9)).pack(pady=(22, 0))
        tk.Label(panel, text="Change the demo password before real use.",
                 bg=WHITE, fg="#B45309", font=("Segoe UI", 9)).pack(pady=(4, 0))

    def field(self, parent, label, variable, show=None):
        tk.Label(parent, text=label, bg=WHITE, fg=TEXT,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(8, 3))
        entry = ttk.Entry(parent, textvariable=variable, show=show)
        entry.pack(fill="x")
        return entry

    def login(self):
        role = self.login_role.get()
        username = self.login_username.get().strip()
        password = self.login_password.get()
        if not username or not password:
            messagebox.showwarning("Missing details", "Please enter username/email and password.")
            return
        user = db.authenticate(username, password, role)
        if not user:
            messagebox.showerror("Login failed", "Invalid login details.")
            return
        self.user, self.role = user, role
        self.show_main()

    def show_register(self):
        self.clear()
        wrap = tk.Frame(self.root, bg=BG)
        wrap.pack(fill="both", expand=True, padx=35, pady=22)
        self.heading(wrap, "Alumni Registration", "Create your alumni account")
        card = tk.Frame(wrap, bg=WHITE, padx=24, pady=18)
        card.pack(fill="both", expand=True)
        fields = [
            ("Full Name", "full_name"), ("Email Address", "email"),
            ("Mobile Number", "mobile"), ("Password", "password"),
            ("Confirm Password", "confirm"), ("Enrollment Number", "enrollment_no"),
            ("Course / Department", "department"), ("Graduation Year", "graduation_year"),
            ("Current Organization", "organization"), ("Current Job Position", "job_position"),
            ("City", "city")
        ]
        self.reg_vars = {}
        grid = tk.Frame(card, bg=WHITE)
        grid.pack(fill="both", expand=True)
        for i, (label, key) in enumerate(fields):
            r, c = divmod(i, 2)
            cell = tk.Frame(grid, bg=WHITE)
            cell.grid(row=r, column=c, sticky="ew", padx=10, pady=5)
            tk.Label(cell, text=label, bg=WHITE, fg=TEXT,
                     font=("Segoe UI", 9, "bold")).pack(anchor="w")
            var = tk.StringVar()
            self.reg_vars[key] = var
            ttk.Entry(cell, textvariable=var,
                      show="*" if key in ("password", "confirm") else None).pack(fill="x", pady=3)
        grid.columnconfigure(0, weight=1)
        grid.columnconfigure(1, weight=1)
        actions = tk.Frame(card, bg=WHITE)
        actions.pack(fill="x", pady=(12, 0))
        self.button(actions, "SUBMIT REGISTRATION", self.register_alumni).pack(side="left", padx=5)
        self.button(actions, "BACK TO LOGIN", self.show_login, "#475569").pack(side="left", padx=5)

    def register_alumni(self):
        d = {k: v.get().strip() for k, v in self.reg_vars.items()}
        required = ["full_name", "email", "mobile", "password", "confirm",
                    "enrollment_no", "department", "graduation_year"]
        if any(not d[k] for k in required):
            messagebox.showwarning("Required fields", "Please complete all required fields.")
            return
        if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", d["email"]):
            messagebox.showwarning("Invalid email", "Enter a valid email address.")
            return
        if not d["mobile"].isdigit() or len(d["mobile"]) < 10:
            messagebox.showwarning("Invalid mobile", "Enter a valid mobile number.")
            return
        if d["password"] != d["confirm"]:
            messagebox.showwarning("Password mismatch", "Passwords do not match.")
            return
        try:
            year = int(d["graduation_year"])
            if year < 1950 or year > date.today().year + 6:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Invalid year", "Enter a valid graduation year.")
            return
        try:
            db.create_alumni(d)
            messagebox.showinfo("Success", "Alumni account created. You can now log in.")
            self.show_login()
        except Exception as e:
            messagebox.showerror("Registration failed", f"Email or enrollment number may already exist.\n\n{e}")

    def show_main(self):
        self.clear()
        shell = tk.Frame(self.root, bg=BG)
        shell.pack(fill="both", expand=True)
        sidebar = tk.Frame(shell, bg=NAVY, width=225)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        tk.Label(sidebar, text="EVENTCONNECT", bg=NAVY, fg=WHITE,
                 font=("Segoe UI", 16, "bold")).pack(anchor="w", padx=18, pady=(25, 3))
        tk.Label(sidebar, text=f"{self.role} Portal", bg=NAVY, fg="#BFDBFE",
                 font=("Segoe UI", 10)).pack(anchor="w", padx=18, pady=(0, 24))
        items = [("Dashboard", self.show_dashboard)]
        if self.role == "Admin":
            items += [("Manage Alumni", self.show_alumni), ("Event Management", self.show_events),
                      ("Registrations", self.show_registrations), ("Attendance", self.show_attendance),
                      ("Reports", self.show_reports)]
        else:
            items += [("Browse Events", self.show_events), ("My Registrations", self.show_my_registrations)]
        for label, command in items:
            tk.Button(sidebar, text="  "+label, command=command, anchor="w",
                      bg=NAVY, fg=WHITE, activebackground="#1E40AF", activeforeground=WHITE,
                      relief="flat", bd=0, padx=16, pady=12,
                      font=("Segoe UI", 10), cursor="hand2").pack(fill="x", padx=8, pady=2)
        tk.Frame(sidebar, bg="#334155", height=1).pack(fill="x", padx=16, pady=14)
        tk.Button(sidebar, text="  Logout", command=self.logout, anchor="w",
                  bg="#7F1D1D", fg=WHITE, activebackground="#991B1B",
                  relief="flat", bd=0, padx=16, pady=12,
                  font=("Segoe UI", 10, "bold")).pack(fill="x", padx=8, side="bottom", pady=16)
        self.content = tk.Frame(shell, bg=BG, padx=28, pady=24)
        self.content.pack(side="left", fill="both", expand=True)
        self.show_dashboard()

    def logout(self):
        self.user = self.role = None
        self.show_login()

    def clear_content(self):
        for w in self.content.winfo_children():
            w.destroy()

    def show_dashboard(self):
        self.clear_content()
        name = self.user.get("full_name", self.user.get("username", "Admin"))
        self.heading(self.content, f"Welcome, {name}", "Here is an overview of your alumni event portal.")
        cards = tk.Frame(self.content, bg=BG)
        cards.pack(fill="x", pady=10)
        if self.role == "Admin":
            stats = [
                ("Total Alumni", db.count("SELECT COUNT(*) FROM alumni"), BLUE),
                ("Total Events", db.count("SELECT COUNT(*) FROM events"), PURPLE),
                ("Registrations", db.count("SELECT COUNT(*) FROM registrations"), "#0F766E"),
                ("Upcoming Events", db.count("SELECT COUNT(*) FROM events WHERE event_date >= ?", (date.today().isoformat(),)), "#B45309")
            ]
        else:
            aid = self.user["id"]
            stats = [
                ("Available Events", db.count("SELECT COUNT(*) FROM events WHERE status='Upcoming'")),
                ("My Registrations", db.count("SELECT COUNT(*) FROM registrations WHERE alumni_id=?", (aid,))),
                ("My Attendance", db.count("""SELECT COUNT(*) FROM attendance a JOIN registrations r
                    ON a.registration_id=r.id WHERE r.alumni_id=? AND a.status='Present'""", (aid,)))
            ]
        for title, value, color in stats:
            card = tk.Frame(cards, bg=WHITE, padx=18, pady=18,
                            highlightthickness=1, highlightbackground="#E2E8F0")
            card.pack(side="left", fill="both", expand=True, padx=(0, 12))
            tk.Label(card, text=title, bg=WHITE, fg=MUTED,
                     font=("Segoe UI", 10)).pack(anchor="w")
            tk.Label(card, text=str(value), bg=WHITE, fg=color,
                     font=("Segoe UI", 26, "bold")).pack(anchor="w", pady=(8, 0))
        tk.Label(self.content, text="Upcoming Events", bg=BG, fg=NAVY,
                 font=("Segoe UI", 15, "bold")).pack(anchor="w", pady=(25, 10))
        self.table(self.content, ["ID","Event","Date","Time","Venue","Category"],
                   [[e["id"],e["name"],e["event_date"],e["event_time"],e["venue"],e["category"]]
                    for e in db.fetch_all("SELECT * FROM events WHERE event_date >= ? ORDER BY event_date LIMIT 8",
                                          (date.today().isoformat(),))])

    def table(self, parent, columns, rows, height=12):
        frame = tk.Frame(parent, bg=WHITE)
        frame.pack(fill="both", expand=True)
        tree = ttk.Treeview(frame, columns=columns, show="headings", height=height)
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=max(100, int(800/max(1,len(columns)))), anchor="w")
        y = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        x = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=y.set, xscrollcommand=x.set)
        tree.grid(row=0, column=0, sticky="nsew")
        y.grid(row=0, column=1, sticky="ns")
        x.grid(row=1, column=0, sticky="ew")
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)
        for row in rows:
            tree.insert("", "end", values=row)
        return tree

    def show_alumni(self):
        self.clear_content()
        self.heading(self.content, "Manage Alumni", "View and maintain registered alumni records.")
        top = tk.Frame(self.content, bg=BG)
        top.pack(fill="x", pady=(0, 12))
        search = tk.StringVar()
        ttk.Entry(top, textvariable=search, width=32).pack(side="left", padx=(0,8))
        tree_holder = tk.Frame(self.content, bg=BG)
        tree_holder.pack(fill="both", expand=True)
        def load():
            for w in tree_holder.winfo_children(): w.destroy()
            q = f"%{search.get().strip()}%"
            rows = db.fetch_all("""SELECT id,full_name,email,mobile,enrollment_no,department,graduation_year
                FROM alumni WHERE full_name LIKE ? OR email LIKE ? OR enrollment_no LIKE ? OR department LIKE ?
                ORDER BY id DESC""", (q,q,q,q))
            self.alumni_tree = self.table(tree_holder,
                ["ID","Name","Email","Mobile","Enrollment","Department","Year"],
                [[r["id"],r["full_name"],r["email"],r["mobile"],r["enrollment_no"],r["department"],r["graduation_year"]] for r in rows])
        self.button(top, "Search", load).pack(side="left")
        self.button(top, "Refresh", load, "#475569").pack(side="left", padx=6)
        self.button(top, "Delete Selected", self.delete_alumni, "#B91C1C").pack(side="right")
        load()

    def delete_alumni(self):
        selected = self.alumni_tree.selection()
        if not selected:
            messagebox.showwarning("Select alumni", "Select an alumni record first.")
            return
        aid = self.alumni_tree.item(selected[0])["values"][0]
        if messagebox.askyesno("Confirm", "Delete this alumni and related registrations?"):
            db.execute("DELETE FROM alumni WHERE id=?", (aid,))
            self.show_alumni()

    def show_events(self):
        self.clear_content()
        admin = self.role == "Admin"
        self.heading(self.content, "Event Management" if admin else "Browse Events",
                     "Create and maintain university events." if admin else "Explore events and register to participate.")
        top = tk.Frame(self.content, bg=BG)
        top.pack(fill="x", pady=(0, 12))
        if admin:
            self.button(top, "＋ Add Event", self.event_form).pack(side="left")
            self.button(top, "Edit Selected", self.edit_event, PURPLE).pack(side="left", padx=6)
            self.button(top, "Delete Selected", self.delete_event, "#B91C1C").pack(side="left")
        else:
            self.button(top, "Register for Selected Event", self.register_for_event).pack(side="left")
        self.event_tree = self.table(self.content,
            ["ID","Event","Date","Time","Venue","Category","Deadline","Capacity","Status"],
            [[e["id"],e["name"],e["event_date"],e["event_time"],e["venue"],e["category"],e["deadline"],e["capacity"],e["status"]]
             for e in db.fetch_all("SELECT * FROM events ORDER BY event_date")])
    def selected_id(self, tree, label):
        sel = tree.selection()
        if not sel:
            messagebox.showwarning("Select record", f"Please select {label} first.")
            return None
        return tree.item(sel[0])["values"][0]
    def event_form(self, event=None):
        win = tk.Toplevel(self.root); win.title("Event Details"); win.geometry("500x600"); win.configure(bg=BG); win.transient(self.root); win.grab_set()
        fields = [("Event Name","name"),("Description","description"),("Date (YYYY-MM-DD)","event_date"),
                  ("Time","event_time"),("Venue","venue"),("Category","category"),
                  ("Registration Deadline (YYYY-MM-DD)","deadline"),("Maximum Participants","capacity"),("Status","status")]
        vars = {}
        tk.Label(win,text="Event Details",bg=BG,fg=NAVY,font=("Segoe UI",18,"bold")).pack(pady=15)
        form=tk.Frame(win,bg=WHITE,padx=22,pady=15); form.pack(fill="both",expand=True,padx=20,pady=10)
        for label,key in fields:
            tk.Label(form,text=label,bg=WHITE,fg=TEXT,font=("Segoe UI",9,"bold")).pack(anchor="w",pady=(6,1))
            var=tk.StringVar(value=str(event.get(key,"") if event else ("Upcoming" if key=="status" else "Alumni Meet" if key=="category" else "100" if key=="capacity" else "")))
            vars[key]=var
            if key=="status":
                ttk.Combobox(form,textvariable=var,values=["Upcoming","Completed","Cancelled"],state="readonly").pack(fill="x")
            elif key=="category":
                ttk.Combobox(form,textvariable=var,values=["Alumni Meet","Reunion","Cultural Event","Technical Event","Workshop","Seminar","Annual Function"]).pack(fill="x")
            else:
                ttk.Entry(form,textvariable=var).pack(fill="x")
        def save():
            d={k:v.get().strip() for k,v in vars.items()}
            if not d["name"] or not d["event_date"] or not d["venue"] or not d["deadline"]:
                messagebox.showwarning("Required", "Name, date, venue and deadline are required.", parent=win); return
            try:
                datetime.strptime(d["event_date"],"%Y-%m-%d"); datetime.strptime(d["deadline"],"%Y-%m-%d")
                cap=int(d["capacity"]); assert cap>0
            except Exception:
                messagebox.showwarning("Invalid details","Use YYYY-MM-DD dates and a positive capacity.",parent=win); return
            vals=(d["name"],d["description"],d["event_date"],d["event_time"],d["venue"],d["category"],d["deadline"],cap,d["status"])
            if event:
                db.execute("""UPDATE events SET name=?,description=?,event_date=?,event_time=?,venue=?,category=?,deadline=?,capacity=?,status=? WHERE id=?""", vals+(event["id"],))
            else:
                db.execute("""INSERT INTO events(name,description,event_date,event_time,venue,category,deadline,capacity,status) VALUES(?,?,?,?,?,?,?,?,?)""",vals)
            win.destroy(); self.show_events()
        self.button(win,"SAVE EVENT",save).pack(pady=10)
    def edit_event(self):
        eid=self.selected_id(self.event_tree,"an event")
        if eid is not None:
            event=db.fetch_all("SELECT * FROM events WHERE id=?",(eid,))[0]; self.event_form(event)
    def delete_event(self):
        eid=self.selected_id(self.event_tree,"an event")
        if eid is not None and messagebox.askyesno("Confirm","Delete this event and its registrations?"):
            db.execute("DELETE FROM events WHERE id=?",(eid,)); self.show_events()

    def register_for_event(self):
        eid=self.selected_id(self.event_tree,"an event")
        if eid is None: return
        event=db.fetch_all("SELECT * FROM events WHERE id=?",(eid,))[0]
        today=date.today().isoformat()
        if event["status"]!="Upcoming" or event["deadline"]<today or event["event_date"]<today:
            messagebox.showwarning("Registration closed","Registration for this event is closed."); return
        current=db.count("SELECT COUNT(*) FROM registrations WHERE event_id=? AND status='Registered'",(eid,))
        if current>=event["capacity"]:
            messagebox.showwarning("Event full","Maximum participants reached."); return
        try:
            rid=db.execute("INSERT INTO registrations(alumni_id,event_id,registered_at) VALUES(?,?,?)",
                           (self.user["id"],eid,datetime.now().isoformat(timespec="seconds")))
            db.execute("INSERT INTO attendance(registration_id,status) VALUES(?,?)",(rid,"Absent"))
            messagebox.showinfo("Registered","You have successfully registered for this event.")
        except Exception:
            messagebox.showwarning("Already registered","You have already registered for this event.")

    def show_registrations(self):
        self.clear_content()
        self.heading(self.content,"Event Registrations","All alumni event registrations.")
        rows=db.fetch_all("""SELECT r.id,a.full_name,e.name,e.event_date,r.registered_at,r.status
            FROM registrations r JOIN alumni a ON a.id=r.alumni_id JOIN events e ON e.id=r.event_id ORDER BY r.id DESC""")
        self.reg_tree=self.table(self.content,["ID","Alumni","Event","Event Date","Registered At","Status"],
                                 [[r["id"],r["full_name"],r["name"],r["event_date"],r["registered_at"],r["status"]] for r in rows])
    def show_my_registrations(self):
        self.clear_content()
        self.heading(self.content,"My Registrations","Your event registration history.")
        rows=db.fetch_all("""SELECT r.id,e.name,e.event_date,e.venue,r.registered_at,r.status
            FROM registrations r JOIN events e ON e.id=r.event_id WHERE r.alumni_id=? ORDER BY r.id DESC""",
                          (self.user["id"],))
        self.table(self.content,["ID","Event","Date","Venue","Registered At","Status"],
                   [[r["id"],r["name"],r["event_date"],r["venue"],r["registered_at"],r["status"]] for r in rows])

    def show_attendance(self):
        self.clear_content()
        self.heading(self.content,"Attendance Management","Select a registration and mark attendance.")
        rows=db.fetch_all("""SELECT a.id attendance_id,r.id registration_id,al.full_name,e.name event_name,
            e.event_date,COALESCE(at.status,'Absent') attendance
            FROM registrations r JOIN alumni al ON al.id=r.alumni_id JOIN events e ON e.id=r.event_id
            LEFT JOIN attendance at ON at.registration_id=r.id ORDER BY e.event_date DESC""")
        tree=self.table(self.content,["Attendance ID","Reg ID","Alumni","Event","Date","Attendance"],
                        [[r["attendance_id"],r["registration_id"],r["full_name"],r["event_name"],r["event_date"],r["attendance"]] for r in rows])
        actions=tk.Frame(self.content,bg=BG); actions.pack(fill="x",pady=10)
        def mark(status):
            aid=self.selected_id(tree,"a registration")
            if aid is None:return
            db.execute("UPDATE attendance SET status=?,marked_at=? WHERE id=?",
                       (status,datetime.now().isoformat(timespec="seconds"),aid))
            self.show_attendance()
        self.button(actions,"Mark Present",lambda:mark("Present"),"#0F766E").pack(side="left",padx=4)
        self.button(actions,"Mark Absent",lambda:mark("Absent"),"#B45309").pack(side="left",padx=4)

    def show_reports(self):
        self.clear_content()
        self.heading(self.content,"Reports","Export project records as CSV files.")
        options=[("Alumni Report","SELECT id,full_name,email,mobile,enrollment_no,department,graduation_year FROM alumni"),
                 ("Event Report","SELECT * FROM events"),
                 ("Registration Report","SELECT r.id,a.full_name,a.email,e.name event,e.event_date,r.registered_at,r.status FROM registrations r JOIN alumni a ON a.id=r.alumni_id JOIN events e ON e.id=r.event_id"),
                 ("Attendance Report","SELECT a.id,al.full_name,e.name event,e.event_date,at.status,at.marked_at FROM attendance at JOIN registrations a ON a.id=at.registration_id JOIN alumni al ON al.id=a.alumni_id JOIN events e ON e.id=a.event_id")]
        for label,sql in options:
            frame=tk.Frame(self.content,bg=WHITE,padx=18,pady=16); frame.pack(fill="x",pady=7)
            tk.Label(frame,text=label,bg=WHITE,fg=NAVY,font=("Segoe UI",12,"bold")).pack(side="left")
            self.button(frame,"Export CSV",lambda q=sql,n=label:self.export_csv(q,n),BLUE).pack(side="right")
    def export_csv(self,sql,name):
        rows=db.fetch_all(sql)
        if not rows:
            messagebox.showinfo("No data","There are no records to export."); return
        path=filedialog.asksaveasfilename(defaultextension=".csv",initialfile=name.lower().replace(" ","_")+".csv",
                                          filetypes=[("CSV files","*.csv")])
        if not path:return
        with open(path,"w",newline="",encoding="utf-8-sig") as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0].keys()))
            writer.writeheader(); writer.writerows(rows)
        messagebox.showinfo("Export complete",f"Report saved to:\n{path}")

if __name__ == "__main__":
    root=tk.Tk()
    app=EventAlumniApp(root)
    root.mainloop()
