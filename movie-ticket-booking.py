import tkinter as tk
from tkinter import messagebox, Toplevel, Label
import sqlite3

class Movie:
    def __init__(self, title, duration, available_regular_seats, regular_price, available_premium_seats, premium_price):
        self.title = title
        self.duration = duration
        self.available_regular_seats = available_regular_seats
        self.regular_price = regular_price
        self.available_premium_seats = available_premium_seats
        self.premium_price = premium_price

class Snack:
    def __init__(self, name, price):
        self.name = name
        self.price = price

class Theater:
    def __init__(self, name):
        self.name = name
        self.movies = []
    def add_movie(self, movie):
        self.movies.append(movie)

class Mall:
    def __init__(self, name):
        self.name = name
        self.theaters = []
    def add_theater(self, theater):
        self.theaters.append(theater)

class BookingSystem:
    def __init__(self):
        self.malls = []
        self.snacks = []
        self.conn = sqlite3.connect('booking_info.db')
        self.cursor = self.conn.cursor()
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS bookings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT,
                customer_email TEXT,
                customer_phone TEXT,
                movie_title TEXT,
                duration INTEGER,
                seats INTEGER,
                total_amount INTEGER
            )
        ''')
        self.conn.commit()

    def __del__(self):
        self.conn.close()

    def add_mall(self, mall):
        self.malls.append(mall)

    def book_ticket(self, customer_name, customer_email, customer_phone, mall_index, theater_index, movie_index, seat_type, num_seats, snack_indices):
        mall = self.malls[mall_index]
        theater = mall.theaters[theater_index]
        movie = theater.movies[movie_index]

        total_amount = 0
        snacks_selected = []

        if seat_type == "regular":
            if movie.available_regular_seats >= num_seats:
                movie.available_regular_seats -= num_seats
                total_amount += num_seats * movie.regular_price
            else:
                messagebox.showerror("Error", "Not enough regular seats.")
                return
        else:
            if movie.available_premium_seats >= num_seats:
                movie.available_premium_seats -= num_seats
                total_amount += num_seats * movie.premium_price
            else:
                messagebox.showerror("Error", "Not enough premium seats.")
                return

        for i in snack_indices:
            snack = self.snacks[i]
            snacks_selected.append(snack)
            total_amount += snack.price

        self.cursor.execute(
            "INSERT INTO bookings (customer_name, customer_email, customer_phone, movie_title, duration, seats, total_amount) VALUES (?,?,?,?,?,?,?)",
            (customer_name, customer_email, customer_phone, movie.title, movie.duration, num_seats, total_amount)
        )
        self.conn.commit()

        return self.get_receipt(customer_name, customer_email, customer_phone, movie, seat_type, num_seats, snacks_selected, total_amount)

    def get_receipt(self, name, email, phone, movie, seat_type, seats, snacks, total):
        r = f"Customer Name: {name}\n"
        r += f"Customer Email: {email}\n"
        r += f"Customer Phone: {phone}\n"
        r += f"Movie: {movie.title}\n"
        r += f"Duration: {movie.duration} mins\n"
        r += f"Seats: {seats} {seat_type}\n"
        if snacks:
            r += "Snacks:\n"
            for s in snacks:
                r += f"- {s.name} ₹{s.price}\n"
        r += f"Total Amount: ₹{total}\n"
        return r

    def get_all_bookings(self):
        self.cursor.execute("SELECT * FROM bookings")
        return self.cursor.fetchall()

    def clear_all_bookings(self):
        self.cursor.execute("DELETE FROM bookings")
        self.conn.commit()

class BookingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Movie Booking System")
        self.root.geometry("400x550")
        self.system = BookingSystem()
        self.setup_data()
        self.mall_screen()

    def center(self):
        self.root.update_idletasks()
        w = self.root.winfo_width()
        h = self.root.winfo_height()
        x = (self.root.winfo_screenwidth()//2) - (w//2)
        y = (self.root.winfo_screenheight()//2) - (h//2)
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    def styled_button(self, text, cmd):
        return tk.Button(self.root, text=text, command=cmd,
                         bg="lavender", fg="black",
                         activebackground="thistle",
                         padx=10, pady=6,
                         font=("Arial", 12, "bold"), bd=0)

    def back_button(self, command):
        btn = tk.Button(self.root, text="← Back", command=command,
                        bg="lavender", fg="black",
                        activebackground="thistle",
                        font=("Arial", 11, "bold"), bd=0)
        btn.pack(anchor="nw", padx=10, pady=10)

    def setup_data(self):
        mall1 = Mall("Mall of India")
        mall2 = Mall("GIP")
        mall3 = Mall("Spice Mall")

        t1 = Theater("PVR")
        t2 = Theater("INOX")
        t3 = Theater("Cinepolis")

        m1 = Movie("3 Idiots", 160, 100, 250, 40, 400)
        m2 = Movie("Baahubali: The Beginning", 159, 80, 300, 35, 450)
        m3 = Movie("Baahubali 2", 171, 110, 280, 50, 420)
        m4 = Movie("Taare Zameen Par", 165, 90, 350, 45, 500)
        m5 = Movie("Dangal", 161, 120, 400, 60, 550)

        t1.add_movie(m1)
        t1.add_movie(m2)
        t2.add_movie(m3)
        t2.add_movie(m4)
        t3.add_movie(m5)

        mall1.add_theater(t1)
        mall2.add_theater(t2)
        mall3.add_theater(t3)

        self.system.add_mall(mall1)
        self.system.add_mall(mall2)
        self.system.add_mall(mall3)

        snacks = [
            Snack("Popcorn", 300),
            Snack("Coke", 120),
            Snack("Nachos", 250),
            Snack("Fries", 200)
        ]
        self.system.snacks.extend(snacks)

    def clear(self):
        for w in self.root.winfo_children():
            w.destroy()

    def mall_screen(self):
        self.clear()
        tk.Label(self.root, text="Select Mall", font=("Arial", 18, "bold")).pack(pady=20)
        self.mall_var = tk.StringVar(value="Select Mall")
        tk.OptionMenu(self.root, self.mall_var, *[m.name for m in self.system.malls]).pack(pady=10)
        self.styled_button("Continue", self.theater_screen).pack(pady=20)
        tk.Label(self.root, text="Project by Dipanshu", fg="gray").pack(side="bottom", pady=10)
        self.center()

    def theater_screen(self):
        if self.mall_var.get() == "Select Mall":
            messagebox.showerror("Error", "Select a mall.")
            return
        self.clear()
        self.back_button(self.mall_screen)
        tk.Label(self.root, text=f"Mall: {self.mall_var.get()}", font=("Arial", 16, "bold")).pack(pady=20)

        self.mall_idx = [m.name for m in self.system.malls].index(self.mall_var.get())
        self.selected_mall = self.system.malls[self.mall_idx]

        self.theater_var = tk.StringVar(value="Select Theater")
        tk.OptionMenu(self.root, self.theater_var, *[t.name for t in self.selected_mall.theaters]).pack(pady=10)
        self.styled_button("Continue", self.movie_screen).pack(pady=20)
        self.center()

    def movie_screen(self):
        if self.theater_var.get() == "Select Theater":
            messagebox.showerror("Error", "Select a theater.")
            return
        self.clear()
        self.back_button(self.theater_screen)

        tk.Label(self.root, text=f"Theater: {self.theater_var.get()}", font=("Arial", 16, "bold")).pack(pady=20)

        self.theater_idx = [t.name for t in self.selected_mall.theaters].index(self.theater_var.get())
        self.selected_theater = self.selected_mall.theaters[self.theater_idx]

        fields = [("Name", "name"), ("Email", "email"), ("Phone", "phone")]
        self.entry_data = {}

        for label, key in fields:
            tk.Label(self.root, text=label, font=("Arial", 12)).pack()
            e = tk.Entry(self.root, font=("Arial", 12))
            e.pack(pady=5)
            self.entry_data[key] = e

        self.movie_var = tk.StringVar(value="Select Movie")
        tk.OptionMenu(self.root, self.movie_var, *[m.title for m in self.selected_theater.movies]).pack(pady=10)

        tk.Label(self.root, text="Seat Type", font=("Arial", 12)).pack()
        self.seat_var = tk.StringVar(value="regular")
        tk.Radiobutton(self.root, text="Regular", variable=self.seat_var, value="regular").pack()
        tk.Radiobutton(self.root, text="Premium", variable=self.seat_var, value="premium").pack()

        tk.Label(self.root, text="Seats", font=("Arial", 12)).pack()
        self.seat_count = tk.Spinbox(self.root, from_=1, to=10, font=("Arial", 12))
        self.seat_count.pack(pady=10)

        tk.Label(self.root, text="Snacks", font=("Arial", 12)).pack()
        self.snack_vars = []
        for s in self.system.snacks:
            v = tk.IntVar()
            tk.Checkbutton(self.root, text=f"{s.name} ₹{s.price}", variable=v, font=("Arial", 12)).pack()
            self.snack_vars.append(v)

        self.styled_button("Book Ticket", self.book).pack(pady=10)
        self.styled_button("View Bookings", self.view_bookings).pack(pady=5)
        self.styled_button("Clear Bookings", self.clear_bookings).pack(pady=5)

        self.center()

    def book(self):
        if self.movie_var.get() == "Select Movie":
            messagebox.showerror("Error", "Select a movie.")
            return

        name = self.entry_data["name"].get()
        phone = self.entry_data["phone"].get()
        email = self.entry_data["email"].get()

        if not name or not phone:
            messagebox.showerror("Error", "Name and Phone required.")
            return

        movie_idx = [m.title for m in self.selected_theater.movies].index(self.movie_var.get())
        seat_type = self.seat_var.get()
        seats = int(self.seat_count.get())
        snacks = [i for i, v in enumerate(self.snack_vars) if v.get() == 1]

        receipt = self.system.book_ticket(name, email, phone, self.mall_idx, self.theater_idx, movie_idx, seat_type, seats, snacks)

        if receipt:
            self.show_ticket(receipt)

    def show_ticket(self, receipt):
        w = Toplevel(self.root)
        w.title("Ticket")
        tk.Label(w, text=receipt, justify="left", font=("Arial", 12)).pack(padx=20, pady=20)
        tk.Button(w, text="Close", command=w.destroy).pack(pady=10)

    def view_bookings(self):
        w = Toplevel(self.root)
        w.title("Bookings")
        w.geometry("400x400")

        bookings = self.system.get_all_bookings()
        if not bookings:
            Label(w, text="No bookings found", font=("Arial", 12)).pack(pady=20)
        else:
            for b in bookings:
                bid, name, email, phone, movie, duration, seats, total = b

                frame = tk.Frame(w, pady=5)
                frame.pack(fill="x", padx=20)

                tk.Label(frame, text=f"Booking ID: {bid}", font=("Arial", 11, "bold"), anchor="w").pack(fill="x")
                tk.Label(frame, text=f"Name: {name}", anchor="w").pack(fill="x")
                tk.Label(frame, text=f"Email: {email}", anchor="w").pack(fill="x")
                tk.Label(frame, text=f"Phone: {phone}", anchor="w").pack(fill="x")
                tk.Label(frame, text=f"Movie: {movie} ({duration} mins)", anchor="w").pack(fill="x")
                tk.Label(frame, text=f"Seats: {seats}", anchor="w").pack(fill="x")
                tk.Label(frame, text=f"Total: ₹{total}", anchor="w").pack(fill="x")

        tk.Button(w, text="Close", command=w.destroy).pack(pady=10)

    def clear_bookings(self):
        if messagebox.askyesno("Confirm", "Clear all bookings?"):
            self.system.clear_all_bookings()
            messagebox.showinfo("Done", "All bookings cleared.")

if __name__ == "__main__":
    root = tk.Tk()
    BookingApp(root)
    root.mainloop()
