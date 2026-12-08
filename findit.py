"""
FindIt — Smart Lost & Found System
A clean, beginner-friendly desktop application for college campuses.
Built with Python 3, Tkinter, SQLite3, and difflib.
"""

import sqlite3
import datetime
import difflib
import tkinter as tk
from tkinter import ttk, messagebox

# ==============================================================================
# CONFIGURATION & CONSTANTS
# ==============================================================================
DB_FILE = "findit.db"

CATEGORIES = [
    "Electronics",
    "ID & Cards",
    "Books & Stationery",
    "Keys & Wallets",
    "Personal Accessories",
    "Clothing",
    "Bags & Backpacks",
    "Other",
]

# Modern Color Palette (Blue and White College Theme)
COLOR_PRIMARY = "#1E40AF"       # Deep Royal Blue
COLOR_PRIMARY_HOVER = "#1D4ED8" # Vibrant Hover Blue
COLOR_ACCENT = "#3B82F6"        # Bright Accent Blue
COLOR_BG = "#F1F5F9"            # Light Slate Gray background
COLOR_SURFACE = "#FFFFFF"       # Clean White card background
COLOR_BORDER = "#CBD5E1"        # Soft border gray
COLOR_TEXT_MAIN = "#0F172A"     # Very dark slate for readability
COLOR_TEXT_MUTED = "#64748B"    # Secondary muted text
COLOR_LOST = "#DC2626"          # Crimson Red for Lost badge
COLOR_FOUND = "#16A34A"         # Emerald Green for Found badge
COLOR_STAT_BG = "#EFF6FF"       # Soft ice-blue for stat boxes


# ==============================================================================
# DATABASE MANAGEMENT CLASS
# ==============================================================================
class DatabaseManager:
    """Handles all SQLite database connections and parameterized queries."""

    def __init__(self, db_path=DB_FILE):
        self.db_path = db_path
        self.initialize_database()

    def get_connection(self):
        """Returns a new SQLite connection with foreign keys enabled."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Enables dictionary-like column access
        return conn

    def initialize_database(self):
        """Creates the reports table if it doesn't already exist and loads sample data once."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS reports (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        report_type TEXT NOT NULL,
                        item_name TEXT NOT NULL,
                        category TEXT NOT NULL,
                        location TEXT NOT NULL,
                        date TEXT NOT NULL,
                        description TEXT NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                conn.commit()

                # Seed sample data ONLY if the database is newly created and completely empty
                cursor.execute("SELECT COUNT(*) FROM reports")
                count = cursor.fetchone()[0]
                if count == 0:
                    self._seed_sample_data(cursor)
                    conn.commit()
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"Failed to initialize database:\n{e}")

    def _seed_sample_data(self, cursor):
        """Inserts beginner-friendly sample records for realistic college demonstrations."""
        sample_records = [
            (
                "Lost",
                "Dell Inspiron Laptop",
                "Electronics",
                "Central Library 2nd Floor",
                "2026-10-18",
                "Silver Dell laptop with blue React sticker on lid and black charger."
            ),
            (
                "Found",
                "Dell Silver Laptop",
                "Electronics",
                "Library Reading Hall",
                "2026-10-19",
                "Found a silver 15-inch Dell laptop left near desk 14 with a tech sticker."
            ),
            (
                "Lost",
                "Student Identity Card",
                "ID & Cards",
                "Campus Canteen",
                "2026-10-20",
                "College ID card for Semmalai, Computer Science Department, Batch 2026."
            ),
            (
                "Found",
                "College Student ID",
                "ID & Cards",
                "Food Court Counter 3",
                "2026-10-20",
                "CS Department identity badge found on the canteen dining table."
            ),
            (
                "Lost",
                "Casio Scientific Calculator",
                "Books & Stationery",
                "Math Block Room 304",
                "2026-10-21",
                "Casio FX-991EX ClassWiz calculator with white cover and initial 'S' scratched on back."
            ),
            (
                "Found",
                "Scientific Calculator",
                "Books & Stationery",
                "Room 302 Desk",
                "2026-10-21",
                "Casio scientific calculator left behind after afternoon exam."
            ),
            (
                "Lost",
                "Black Leather Wallet",
                "Keys & Wallets",
                "Basketball Court",
                "2026-10-21",
                "Tommy Hilfiger black wallet with driver license and student bus pass inside."
            ),
            (
                "Found",
                "Blue Hydro Water Bottle",
                "Other",
                "Auditorium Foyer",
                "2026-10-22",
                "Insulated blue stainless steel water flask found under seat G-12."
            ),
        ]
        cursor.executemany("""
            INSERT INTO reports (report_type, item_name, category, location, date, description)
            VALUES (?, ?, ?, ?, ?, ?)
        """, sample_records)

    def add_report(self, report_type, item_name, category, location, date_str, description):
        """Inserts a new lost or found report using parameterized queries."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO reports (report_type, item_name, category, location, date, description)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (report_type, item_name, category, location, date_str, description))
            conn.commit()
            return cursor.lastrowid

    def get_all_reports(self, filter_type="All", search_field="All", search_query=""):
        """Fetches reports with optional type filtering and text search."""
        query = "SELECT id, report_type, item_name, category, location, date, description FROM reports WHERE 1=1"
        params = []

        if filter_type in ("Lost", "Found"):
            query += " AND report_type = ?"
            params.append(filter_type)

        clean_query = search_query.strip()
        if clean_query:
            wildcard = f"%{clean_query}%"
            if search_field == "Item Name":
                query += " AND item_name LIKE ?"
                params.append(wildcard)
            elif search_field == "Category":
                query += " AND category LIKE ?"
                params.append(wildcard)
            elif search_field == "Location":
                query += " AND location LIKE ?"
                params.append(wildcard)
            elif search_field == "Description":
                query += " AND description LIKE ?"
                params.append(wildcard)
            else:  # "All Fields"
                query += """ AND (
                    item_name LIKE ? OR 
                    category LIKE ? OR 
                    location LIKE ? OR 
                    description LIKE ?
                )"""
                params.extend([wildcard, wildcard, wildcard, wildcard])

        query += " ORDER BY id DESC"

        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            return cursor.fetchall()

    def get_report_by_id(self, report_id):
        """Retrieves a single report by its primary key ID."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM reports WHERE id = ?", (report_id,))
            return cursor.fetchone()

    def delete_report(self, report_id):
        """Deletes a report by its primary key ID."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM reports WHERE id = ?", (report_id,))
            conn.commit()

    def get_statistics(self):
        """Calculates total, lost, and found counts for the dashboard cards."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT 
                    COUNT(*) as total,
                    SUM(CASE WHEN report_type = 'Lost' THEN 1 ELSE 0 END) as total_lost,
                    SUM(CASE WHEN report_type = 'Found' THEN 1 ELSE 0 END) as total_found
                FROM reports
            """)
            row = cursor.fetchone()
            total = row["total"] or 0
            lost = row["total_lost"] or 0
            found = row["total_found"] or 0
            return total, lost, found


# ==============================================================================
# SMART MATCHER (TEXT SIMILARITY USING DIFFLIB)
# ==============================================================================
class SmartMatcher:
    """
    Compares Lost reports and Found reports using text similarity heuristics.
    Uses difflib.SequenceMatcher to calculate similarity ratios between names,
    categories, locations, and descriptions.
    """

    @staticmethod
    def calculate_similarity_score(report_a, report_b):
        """
        Calculates a weighted similarity percentage between two reports.
        
        Weights breakdown:
        - Category match: 30% (Identical = 100%, different = 0%)
        - Item Name similarity: 40% (via difflib SequenceMatcher)
        - Location similarity: 15% (via difflib SequenceMatcher)
        - Description similarity: 15% (via difflib SequenceMatcher)
        """
        # 1. Category Similarity (Exact match gives full 1.0, mismatch gives 0.0)
        cat_a = report_a["category"].strip().lower()
        cat_b = report_b["category"].strip().lower()
        category_score = 1.0 if cat_a == cat_b else 0.0

        # 2. Item Name Similarity
        name_a = report_a["item_name"].strip().lower()
        name_b = report_b["item_name"].strip().lower()
        name_score = difflib.SequenceMatcher(None, name_a, name_b).ratio()

        # 3. Location Similarity
        loc_a = report_a["location"].strip().lower()
        loc_b = report_b["location"].strip().lower()
        location_score = difflib.SequenceMatcher(None, loc_a, loc_b).ratio()

        # 4. Description Similarity
        desc_a = report_a["description"].strip().lower()
        desc_b = report_b["description"].strip().lower()
        desc_score = difflib.SequenceMatcher(None, desc_a, desc_b).ratio()

        # Weighted calculation
        total_weighted = (
            (category_score * 0.30) +
            (name_score * 0.40) +
            (location_score * 0.15) +
            (desc_score * 0.15)
        )

        # Scale to 0 - 100 percentage
        match_percentage = round(total_weighted * 100, 1)

        breakdown = {
            "category_score": round(category_score * 100, 1),
            "name_score": round(name_score * 100, 1),
            "location_score": round(location_score * 100, 1),
            "desc_score": round(desc_score * 100, 1),
            "total_score": match_percentage
        }
        return match_percentage, breakdown

    @classmethod
    def find_matches_for_report(cls, target_report, candidate_reports, min_threshold=30.0):
        """
        Ranks opposite-type candidate reports by calculated similarity score.
        Filters out candidates below the minimum threshold.
        """
        matches = []
        for candidate in candidate_reports:
            # Only match against reports of the opposite type (Lost <-> Found)
            if candidate["report_type"] == target_report["report_type"]:
                continue

            score, breakdown = cls.calculate_similarity_score(target_report, candidate)
            if score >= min_threshold:
                matches.append({
                    "candidate": candidate,
                    "score": score,
                    "breakdown": breakdown
                })

        # Sort descending by match score
        matches.sort(key=lambda item: item["score"], reverse=True)
        return matches


# ==============================================================================
# MAIN APPLICATION GUI (TKINTER)
# ==============================================================================
class FindItApp:
    """Main desktop user interface for the FindIt Lost & Found System."""

    def __init__(self, root):
        self.root = root
        self.root.title("FindIt — Smart Lost & Found System")
        self.root.geometry("1180x760")
        self.root.minsize(980, 640)
        self.root.configure(bg=COLOR_BG)

        # Initialize backend database
        self.db = DatabaseManager()

        # Configure Tkinter styles
        self._setup_styles()

        # Build UI layout
        self._build_header()
        self._build_dashboard_cards()
        self._build_main_content()

        # Populate initial table data and statistics
        self.refresh_data()

    def _setup_styles(self):
        """Configures fonts, colors, and ttk element themes."""
        self.style = ttk.Style()
        self.style.theme_use("clam")

        # Global Treeview Styling
        self.style.configure(
            "Treeview",
            background=COLOR_SURFACE,
            foreground=COLOR_TEXT_MAIN,
            fieldbackground=COLOR_SURFACE,
            rowheight=32,
            font=("Segoe UI", 10),
            borderwidth=0
        )
        self.style.configure(
            "Treeview.Heading",
            background="#E2E8F0",
            foreground=COLOR_TEXT_MAIN,
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padding=6
        )
        self.style.map(
            "Treeview.Heading",
            background=[("active", "#CBD5E1")]
        )
        self.style.map(
            "Treeview",
            background=[("selected", "#DBEAFE")],
            foreground=[("selected", "#1E3A8A")]
        )

        # Custom TCombobox styling
        self.style.configure(
            "TCombobox",
            fieldbackground=COLOR_SURFACE,
            background=COLOR_SURFACE,
            font=("Segoe UI", 10),
            padding=4
        )

    # --------------------------------------------------------------------------
    # HEADER & DASHBOARD
    # --------------------------------------------------------------------------
    def _build_header(self):
        """Constructs the top brand header."""
        header_frame = tk.Frame(self.root, bg=COLOR_PRIMARY, padx=24, pady=16)
        header_frame.pack(fill=tk.X)

        title_label = tk.Label(
            header_frame,
            text="FindIt — Smart Lost & Found System",
            font=("Segoe UI", 18, "bold"),
            fg="#FFFFFF",
            bg=COLOR_PRIMARY
        )
        title_label.pack(anchor="w")

        subtitle_label = tk.Label(
            header_frame,
            text="Campus Lost & Found Management with Automated Text Similarity Matching",
            font=("Segoe UI", 10),
            fg="#BFDBFE",
            bg=COLOR_PRIMARY
        )
        subtitle_label.pack(anchor="w", pady=(2, 0))

    def _build_dashboard_cards(self):
        """Constructs modern statistical summary metric cards."""
        stats_frame = tk.Frame(self.root, bg=COLOR_BG, padx=20, pady=12)
        stats_frame.pack(fill=tk.X)

        # Container for 3 responsive cards
        self.stat_cards = {}
        card_configs = [
            ("total", "Total Reports", "0", COLOR_PRIMARY, "#DBEAFE"),
            ("lost", "Lost Items Reported", "0", COLOR_LOST, "#FEE2E2"),
            ("found", "Found Items Reported", "0", COLOR_FOUND, "#DCFCE7")
        ]

        for idx, (key, title, default_val, text_color, badge_bg) in enumerate(card_configs):
            card = tk.Frame(
                stats_frame,
                bg=COLOR_SURFACE,
                highlightthickness=1,
                highlightbackground=COLOR_BORDER,
                padx=16,
                pady=10
            )
            card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0 if idx == 0 else 10, 0))

            lbl_title = tk.Label(
                card,
                text=title.upper(),
                font=("Segoe UI", 9, "bold"),
                fg=COLOR_TEXT_MUTED,
                bg=COLOR_SURFACE
            )
            lbl_title.pack(anchor="w")

            val_label = tk.Label(
                card,
                text=default_val,
                font=("Segoe UI", 20, "bold"),
                fg=text_color,
                bg=COLOR_SURFACE
            )
            val_label.pack(anchor="w", pady=(4, 0))
            self.stat_cards[key] = val_label

    # --------------------------------------------------------------------------
    # MAIN WORKSPACE LAYOUT
    # --------------------------------------------------------------------------
    def _build_main_content(self):
        """Constructs split-pane containing the Report Form and the Report Table."""
        content_paned = tk.PanedWindow(
            self.root,
            orient=tk.HORIZONTAL,
            bg=COLOR_BG,
            sashrelief=tk.FLAT,
            sashwidth=6
        )
        content_paned.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 16))

        # Left Column: Report Submission Form
        form_panel = self._build_form_panel(content_paned)
        content_paned.add(form_panel, minsize=340, width=370)

        # Right Column: Filter Bar + Table + Action Buttons
        table_panel = self._build_table_panel(content_paned)
        content_paned.add(table_panel, minsize=580)

    def _build_form_panel(self, parent):
        """Constructs the left-hand form to submit new reports."""
        panel = tk.Frame(
            parent,
            bg=COLOR_SURFACE,
            highlightthickness=1,
            highlightbackground=COLOR_BORDER,
            padx=18,
            pady=16
        )

        title = tk.Label(
            panel,
            text="Submit New Report",
            font=("Segoe UI", 13, "bold"),
            fg=COLOR_TEXT_MAIN,
            bg=COLOR_SURFACE
        )
        title.pack(anchor="w", pady=(0, 12))

        # 1. Report Type (Lost / Found Radio)
        lbl_type = tk.Label(panel, text="Report Type *", font=("Segoe UI", 9, "bold"), fg=COLOR_TEXT_MAIN, bg=COLOR_SURFACE)
        lbl_type.pack(anchor="w")

        type_frame = tk.Frame(panel, bg=COLOR_SURFACE)
        type_frame.pack(fill=tk.X, pady=(2, 10))
        self.var_report_type = tk.StringVar(value="Lost")

        rb_lost = tk.Radiobutton(
            type_frame,
            text="Lost Item",
            value="Lost",
            variable=self.var_report_type,
            font=("Segoe UI", 9, "bold"),
            fg=COLOR_LOST,
            bg=COLOR_SURFACE,
            activebackground=COLOR_SURFACE,
            selectcolor=COLOR_SURFACE
        )
        rb_lost.pack(side=tk.LEFT, padx=(0, 16))

        rb_found = tk.Radiobutton(
            type_frame,
            text="Found Item",
            value="Found",
            variable=self.var_report_type,
            font=("Segoe UI", 9, "bold"),
            fg=COLOR_FOUND,
            bg=COLOR_SURFACE,
            activebackground=COLOR_SURFACE,
            selectcolor=COLOR_SURFACE
        )
        rb_found.pack(side=tk.LEFT)

        # 2. Item Name
        lbl_item = tk.Label(panel, text="Item Name *", font=("Segoe UI", 9, "bold"), fg=COLOR_TEXT_MAIN, bg=COLOR_SURFACE)
        lbl_item.pack(anchor="w")
        self.entry_item_name = tk.Entry(panel, font=("Segoe UI", 10), bg="#F8FAFC", relief=tk.SOLID, bd=1)
        self.entry_item_name.pack(fill=tk.X, pady=(2, 10), ipady=3)

        # 3. Category
        lbl_category = tk.Label(panel, text="Category *", font=("Segoe UI", 9, "bold"), fg=COLOR_TEXT_MAIN, bg=COLOR_SURFACE)
        lbl_category.pack(anchor="w")
        self.combo_category = ttk.Combobox(panel, values=CATEGORIES, state="readonly", style="TCombobox")
        self.combo_category.set(CATEGORIES[0])
        self.combo_category.pack(fill=tk.X, pady=(2, 10))

        # 4. Location
        lbl_location = tk.Label(panel, text="Location (Where lost / found) *", font=("Segoe UI", 9, "bold"), fg=COLOR_TEXT_MAIN, bg=COLOR_SURFACE)
        lbl_location.pack(anchor="w")
        self.entry_location = tk.Entry(panel, font=("Segoe UI", 10), bg="#F8FAFC", relief=tk.SOLID, bd=1)
        self.entry_location.pack(fill=tk.X, pady=(2, 10), ipady=3)

        # 5. Date (YYYY-MM-DD)
        lbl_date = tk.Label(panel, text="Date (YYYY-MM-DD) *", font=("Segoe UI", 9, "bold"), fg=COLOR_TEXT_MAIN, bg=COLOR_SURFACE)
        lbl_date.pack(anchor="w")
        today_str = datetime.date.today().strftime("%Y-%m-%d")
        self.entry_date = tk.Entry(panel, font=("Segoe UI", 10), bg="#F8FAFC", relief=tk.SOLID, bd=1)
        self.entry_date.insert(0, today_str)
        self.entry_date.pack(fill=tk.X, pady=(2, 10), ipady=3)

        # 6. Description
        lbl_desc = tk.Label(panel, text="Description & Identifying Details *", font=("Segoe UI", 9, "bold"), fg=COLOR_TEXT_MAIN, bg=COLOR_SURFACE)
        lbl_desc.pack(anchor="w")
        self.text_description = tk.Text(panel, height=4, font=("Segoe UI", 9), bg="#F8FAFC", relief=tk.SOLID, bd=1)
        self.text_description.pack(fill=tk.X, pady=(2, 14))

        # Buttons
        btn_frame = tk.Frame(panel, bg=COLOR_SURFACE)
        btn_frame.pack(fill=tk.X)

        btn_submit = tk.Button(
            btn_frame,
            text="Save Report",
            font=("Segoe UI", 9, "bold"),
            bg=COLOR_PRIMARY,
            fg="#FFFFFF",
            activebackground=COLOR_PRIMARY_HOVER,
            activeforeground="#FFFFFF",
            relief=tk.FLAT,
            cursor="hand2",
            padx=14,
            pady=7,
            command=self.submit_report
        )
        btn_submit.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6))

        btn_clear = tk.Button(
            btn_frame,
            text="Clear",
            font=("Segoe UI", 9),
            bg="#E2E8F0",
            fg=COLOR_TEXT_MAIN,
            relief=tk.FLAT,
            cursor="hand2",
            padx=14,
            pady=7,
            command=self.clear_form
        )
        btn_clear.pack(side=tk.LEFT)

        return panel

    def _build_table_panel(self, parent):
        """Constructs the right-hand container with Search filters, Table, and Actions."""
        panel = tk.Frame(
            parent,
            bg=COLOR_SURFACE,
            highlightthickness=1,
            highlightbackground=COLOR_BORDER,
            padx=16,
            pady=16
        )

        # ---------------- Filter / Search Bar ----------------
        filter_bar = tk.Frame(panel, bg=COLOR_SURFACE)
        filter_bar.pack(fill=tk.X, pady=(0, 10))

        # Type filter dropdown
        lbl_f_type = tk.Label(filter_bar, text="Type:", font=("Segoe UI", 9, "bold"), fg=COLOR_TEXT_MAIN, bg=COLOR_SURFACE)
        lbl_f_type.pack(side=tk.LEFT, padx=(0, 4))
        self.combo_filter_type = ttk.Combobox(
            filter_bar,
            values=["All", "Lost", "Found"],
            state="readonly",
            width=8
        )
        self.combo_filter_type.set("All")
        self.combo_filter_type.pack(side=tk.LEFT, padx=(0, 10))
        self.combo_filter_type.bind("<<ComboboxSelected>>", lambda e: self.search_reports())

        # Search field dropdown
        lbl_f_field = tk.Label(filter_bar, text="Field:", font=("Segoe UI", 9, "bold"), fg=COLOR_TEXT_MAIN, bg=COLOR_SURFACE)
        lbl_f_field.pack(side=tk.LEFT, padx=(0, 4))
        self.combo_search_field = ttk.Combobox(
            filter_bar,
            values=["All Fields", "Item Name", "Category", "Location", "Description"],
            state="readonly",
            width=12
        )
        self.combo_search_field.set("All Fields")
        self.combo_search_field.pack(side=tk.LEFT, padx=(0, 10))

        # Search query entry
        self.entry_search = tk.Entry(filter_bar, font=("Segoe UI", 9), bg="#F8FAFC", relief=tk.SOLID, bd=1)
        self.entry_search.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6), ipady=3)
        self.entry_search.bind("<Return>", lambda e: self.search_reports())

        btn_search = tk.Button(
            filter_bar,
            text="Search",
            font=("Segoe UI", 9, "bold"),
            bg=COLOR_ACCENT,
            fg="#FFFFFF",
            relief=tk.FLAT,
            cursor="hand2",
            padx=10,
            pady=3,
            command=self.search_reports
        )
        btn_search.pack(side=tk.LEFT, padx=(0, 6))

        btn_reset = tk.Button(
            filter_bar,
            text="Reset",
            font=("Segoe UI", 9),
            bg="#E2E8F0",
            fg=COLOR_TEXT_MAIN,
            relief=tk.FLAT,
            cursor="hand2",
            padx=10,
            pady=3,
            command=self.reset_search
        )
        btn_reset.pack(side=tk.LEFT)

        # ---------------- Treeview Table ----------------
        table_container = tk.Frame(panel, bg=COLOR_SURFACE)
        table_container.pack(fill=tk.BOTH, expand=True)

        columns = ("id", "type", "item_name", "category", "location", "date", "description")
        self.tree = ttk.Treeview(table_container, columns=columns, show="headings", selectmode="browse")

        # Column definitions
        col_headers = {
            "id": ("ID", 45, tk.CENTER),
            "type": ("Type", 75, tk.CENTER),
            "item_name": ("Item Name", 140, tk.W),
            "category": ("Category", 120, tk.W),
            "location": ("Location", 140, tk.W),
            "date": ("Date", 90, tk.CENTER),
            "description": ("Description", 200, tk.W),
        }

        # Track sorting states
        self.sort_reverse = {col: False for col in columns}

        for col, (header_text, width, anchor) in col_headers.items():
            self.tree.heading(col, text=header_text, command=lambda c=col: self.sort_treeview(c))
            self.tree.column(col, width=width, minwidth=40, anchor=anchor)

        # Scrollbars
        vsb = ttk.Scrollbar(table_container, orient=tk.VERTICAL, command=self.tree.yview)
        hsb = ttk.Scrollbar(table_container, orient=tk.HORIZONTAL, command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")

        table_container.grid_rowconfigure(0, weight=1)
        table_container.grid_columnconfigure(0, weight=1)

        # Double click to view full detail
        self.tree.bind("<Double-1>", lambda e: self.view_selected_report_details())

        # Tag colors for Lost and Found rows
        self.tree.tag_configure("row_lost", foreground="#B91C1C")
        self.tree.tag_configure("row_found", foreground="#15803D")

        # ---------------- Bottom Action Bar ----------------
        action_bar = tk.Frame(panel, bg=COLOR_SURFACE)
        action_bar.pack(fill=tk.X, pady=(12, 0))

        # Prominent Match Finder Button
        btn_match = tk.Button(
            action_bar,
            text="✨ Find Matches for Selected",
            font=("Segoe UI", 9, "bold"),
            bg="#2563EB",
            fg="#FFFFFF",
            activebackground="#1D4ED8",
            activeforeground="#FFFFFF",
            relief=tk.FLAT,
            cursor="hand2",
            padx=14,
            pady=6,
            command=self.open_matches_dialog
        )
        btn_match.pack(side=tk.LEFT, padx=(0, 8))

        btn_view = tk.Button(
            action_bar,
            text="View Details",
            font=("Segoe UI", 9),
            bg="#E2E8F0",
            fg=COLOR_TEXT_MAIN,
            relief=tk.FLAT,
            cursor="hand2",
            padx=12,
            pady=6,
            command=self.view_selected_report_details
        )
        btn_view.pack(side=tk.LEFT, padx=(0, 8))

        btn_refresh = tk.Button(
            action_bar,
            text="↻ Refresh",
            font=("Segoe UI", 9),
            bg="#E2E8F0",
            fg=COLOR_TEXT_MAIN,
            relief=tk.FLAT,
            cursor="hand2",
            padx=12,
            pady=6,
            command=self.refresh_data
        )
        btn_refresh.pack(side=tk.LEFT, padx=(0, 8))

        btn_delete = tk.Button(
            action_bar,
            text="🗑 Delete Report",
            font=("Segoe UI", 9),
            bg="#FEE2E2",
            fg=COLOR_LOST,
            activebackground="#FCA5A5",
            relief=tk.FLAT,
            cursor="hand2",
            padx=12,
            pady=6,
            command=self.delete_selected_report
        )
        btn_delete.pack(side=tk.RIGHT)

        return panel

    # --------------------------------------------------------------------------
    # BUSINESS LOGIC & FORM HANDLERS
    # --------------------------------------------------------------------------
    def validate_inputs(self, item_name, location, date_str, description):
        """Validates all form fields before database insertion."""
        if not item_name.strip():
            messagebox.showwarning("Validation Error", "Please provide the Item Name.")
            self.entry_item_name.focus_set()
            return False

        if not location.strip():
            messagebox.showwarning("Validation Error", "Please specify where the item was lost or found.")
            self.entry_location.focus_set()
            return False

        if not date_str.strip():
            messagebox.showwarning("Validation Error", "Please provide a valid date.")
            self.entry_date.focus_set()
            return False

        # Validate date format (YYYY-MM-DD)
        try:
            datetime.datetime.strptime(date_str.strip(), "%Y-%m-%d")
        except ValueError:
            messagebox.showwarning(
                "Invalid Date",
                "Date must be in YYYY-MM-DD format (for example: 2026-10-22)."
            )
            self.entry_date.focus_set()
            return False

        if not description.strip():
            messagebox.showwarning("Validation Error", "Please provide a short description or distinctive features.")
            self.text_description.focus_set()
            return False

        return True

    def submit_report(self):
        """Processes form submission and persists the report."""
        report_type = self.var_report_type.get()
        item_name = self.entry_item_name.get().strip()
        category = self.combo_category.get()
        location = self.entry_location.get().strip()
        date_str = self.entry_date.get().strip()
        description = self.text_description.get("1.0", tk.END).strip()

        if not self.validate_inputs(item_name, location, date_str, description):
            return

        try:
            new_id = self.db.add_report(
                report_type=report_type,
                item_name=item_name,
                category=category,
                location=location,
                date_str=date_str,
                description=description
            )
            messagebox.showinfo(
                "Report Saved",
                f"Your {report_type} report has been successfully recorded!\n\nReport ID: #{new_id}\nItem: {item_name}"
            )
            self.clear_form()
            self.refresh_data()
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"Failed to save report:\n{e}")

    def clear_form(self):
        """Resets all input fields to their defaults."""
        self.var_report_type.set("Lost")
        self.entry_item_name.delete(0, tk.END)
        self.combo_category.set(CATEGORIES[0])
        self.entry_location.delete(0, tk.END)
        self.entry_date.delete(0, tk.END)
        self.entry_date.insert(0, datetime.date.today().strftime("%Y-%m-%d"))
        self.text_description.delete("1.0", tk.END)
        self.entry_item_name.focus_set()

    # --------------------------------------------------------------------------
    # DATA RETRIEVAL & TABLE POPULATION
    # --------------------------------------------------------------------------
    def refresh_data(self):
        """Reloads all records from the database and updates statistics."""
        self.populate_treeview(self.db.get_all_reports())
        self.update_statistics()

    def update_statistics(self):
        """Updates the 3 dashboard stat cards."""
        total, lost, found = self.db.get_statistics()
        self.stat_cards["total"].config(text=str(total))
        self.stat_cards["lost"].config(text=str(lost))
        self.stat_cards["found"].config(text=str(found))

    def populate_treeview(self, records):
        """Fills the Treeview with given report records."""
        # Clear existing rows
        for item in self.tree.get_children():
            self.tree.delete(item)

        for row in records:
            tag = "row_lost" if row["report_type"] == "Lost" else "row_found"
            self.tree.insert(
                "",
                tk.END,
                values=(
                    row["id"],
                    f"● {row['report_type']}",
                    row["item_name"],
                    row["category"],
                    row["location"],
                    row["date"],
                    row["description"]
                ),
                tags=(tag,)
            )

    def search_reports(self):
        """Filters reports according to active search query and dropdown selections."""
        filter_type = self.combo_filter_type.get()
        search_field = self.combo_search_field.get()
        query = self.entry_search.get()
        filtered = self.db.get_all_reports(filter_type, search_field, query)
        self.populate_treeview(filtered)

    def reset_search(self):
        """Clears search fields and shows all records."""
        self.combo_filter_type.set("All")
        self.combo_search_field.set("All Fields")
        self.entry_search.delete(0, tk.END)
        self.refresh_data()

    def sort_treeview(self, column):
        """Sorts table rows when a column header is clicked."""
        items = [(self.tree.set(item, column), item) for item in self.tree.get_children("")]

        # Check if numerical ID column
        if column == "id":
            items.sort(key=lambda x: int(x[0]), reverse=self.sort_reverse[column])
        else:
            items.sort(key=lambda x: x[0].lower(), reverse=self.sort_reverse[column])

        # Rearrange items in treeview
        for index, (_, item) in enumerate(items):
            self.tree.move(item, "", index)

        # Toggle sort order for subsequent clicks
        self.sort_reverse[column] = not self.sort_reverse[column]

    def get_selected_report_id(self):
        """Returns the ID of the currently selected tree row or None."""
        selected = self.tree.selection()
        if not selected:
            return None
        values = self.tree.item(selected[0], "values")
        return int(values[0])

    def delete_selected_report(self):
        """Prompts for confirmation and deletes the selected report."""
        report_id = self.get_selected_report_id()
        if not report_id:
            messagebox.showwarning("Selection Required", "Please select a report from the table to delete.")
            return

        report = self.db.get_report_by_id(report_id)
        if not report:
            messagebox.showerror("Error", "Report could not be found.")
            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to permanently delete this report?\n\n"
            f"ID: #{report['id']}\n"
            f"Type: {report['report_type']}\n"
            f"Item: {report['item_name']}\n"
            f"Date: {report['date']}\n\n"
            "This action cannot be undone."
        )

        if confirm:
            try:
                self.db.delete_report(report_id)
                messagebox.showinfo("Deleted", f"Report #{report_id} has been removed.")
                self.refresh_data()
            except sqlite3.Error as e:
                messagebox.showerror("Database Error", f"Failed to delete report:\n{e}")

    def view_selected_report_details(self):
        """Opens a modal dialog showing full details for the selected report."""
        report_id = self.get_selected_report_id()
        if not report_id:
            messagebox.showwarning("Selection Required", "Please select a report from the table to view.")
            return

        report = self.db.get_report_by_id(report_id)
        if not report:
            return

        detail_win = tk.Toplevel(self.root)
        detail_win.title(f"Report #{report['id']} Details — FindIt")
        detail_win.geometry("520x440")
        detail_win.minsize(440, 360)
        detail_win.configure(bg=COLOR_BG)
        detail_win.transient(self.root)
        detail_win.grab_set()

        # Modal Header
        badge_color = COLOR_LOST if report["report_type"] == "Lost" else COLOR_FOUND
        header = tk.Frame(detail_win, bg=COLOR_PRIMARY, padx=16, pady=12)
        header.pack(fill=tk.X)
        tk.Label(
            header,
            text=f"Report #{report['id']} — {report['report_type']} Item",
            font=("Segoe UI", 12, "bold"),
            fg="#FFFFFF",
            bg=COLOR_PRIMARY
        ).pack(anchor="w")

        # Body container
        body = tk.Frame(detail_win, bg=COLOR_SURFACE, padx=20, pady=16)
        body.pack(fill=tk.BOTH, expand=True, padx=16, pady=16)

        fields = [
            ("Item Name", report["item_name"]),
            ("Report Type", report["report_type"]),
            ("Category", report["category"]),
            ("Location", report["location"]),
            ("Date Reported", report["date"]),
            ("Record Created", report["created_at"])
        ]

        for label_text, val in fields:
            row_frame = tk.Frame(body, bg=COLOR_SURFACE)
            row_frame.pack(fill=tk.X, pady=3)
            tk.Label(
                row_frame,
                text=f"{label_text}:",
                font=("Segoe UI", 9, "bold"),
                width=16,
                anchor="w",
                fg=COLOR_TEXT_MUTED,
                bg=COLOR_SURFACE
            ).pack(side=tk.LEFT)
            tk.Label(
                row_frame,
                text=str(val),
                font=("Segoe UI", 9),
                anchor="w",
                fg=COLOR_TEXT_MAIN,
                bg=COLOR_SURFACE
            ).pack(side=tk.LEFT, fill=tk.X, expand=True)

        # Full Description
        tk.Label(
            body,
            text="Description:",
            font=("Segoe UI", 9, "bold"),
            fg=COLOR_TEXT_MUTED,
            bg=COLOR_SURFACE
        ).pack(anchor="w", pady=(10, 2))

        desc_box = tk.Text(body, height=5, font=("Segoe UI", 9), bg="#F8FAFC", relief=tk.SOLID, bd=1, wrap=tk.WORD)
        desc_box.insert("1.0", report["description"])
        desc_box.config(state="disabled")
        desc_box.pack(fill=tk.BOTH, expand=True)

        btn_close = tk.Button(
            detail_win,
            text="Close",
            font=("Segoe UI", 9),
            bg="#E2E8F0",
            fg=COLOR_TEXT_MAIN,
            relief=tk.FLAT,
            padx=14,
            pady=6,
            command=detail_win.destroy
        )
        btn_close.pack(pady=(0, 16))

    # --------------------------------------------------------------------------
    # SMART MATCH FINDER MODAL
    # --------------------------------------------------------------------------
    def open_matches_dialog(self):
        """
        Compares the selected report with all opposite-type reports in the database
        and suggests possible matches ranked by text similarity.
        """
        report_id = self.get_selected_report_id()
        if not report_id:
            messagebox.showwarning(
                "Select a Report First",
                "Please select an item from the table first.\n\n"
                "• If you select a Lost item, FindIt will search for matching Found items.\n"
                "• If you select a Found item, FindIt will search for matching Lost items."
            )
            return

        target = self.db.get_report_by_id(report_id)
        if not target:
            return

        # Fetch candidate reports of the opposite type
        opposite_type = "Found" if target["report_type"] == "Lost" else "Lost"
        candidates = self.db.get_all_reports(filter_type=opposite_type)

        if not candidates:
            messagebox.showinfo(
                "No Candidates Available",
                f"There are currently no {opposite_type} reports in the database to compare against."
            )
            return

        # Run text similarity matcher
        matches = SmartMatcher.find_matches_for_report(target, candidates, min_threshold=20.0)

        # Create Match Modal Dialog
        match_win = tk.Toplevel(self.root)
        match_win.title(f"Smart Match Suggestions for Report #{target['id']} — FindIt")
        match_win.geometry("820x580")
        match_win.minsize(700, 480)
        match_win.configure(bg=COLOR_BG)
        match_win.transient(self.root)
        match_win.grab_set()

        # Dialog Header
        dlg_header = tk.Frame(match_win, bg=COLOR_PRIMARY, padx=20, pady=14)
        dlg_header.pack(fill=tk.X)

        tk.Label(
            dlg_header,
            text=f"Matching Candidates for {target['report_type']} Item: '{target['item_name']}'",
            font=("Segoe UI", 12, "bold"),
            fg="#FFFFFF",
            bg=COLOR_PRIMARY
        ).pack(anchor="w")

        tk.Label(
            dlg_header,
            text=f"Target: #{target['id']} | Category: {target['category']} | Location: {target['location']} | Date: {target['date']}",
            font=("Segoe UI", 9),
            fg="#BFDBFE",
            bg=COLOR_PRIMARY
        ).pack(anchor="w", pady=(2, 0))

        # Scientific explanation banner (Honest explanation as required)
        disclaimer_frame = tk.Frame(match_win, bg="#FEF3C7", padx=14, pady=8, highlightthickness=1, highlightbackground="#FCD34D")
        disclaimer_frame.pack(fill=tk.X, padx=16, pady=(12, 6))

        tk.Label(
            disclaimer_frame,
            text="ℹ How Matching Works: Matches are scored via text similarity heuristics (difflib.SequenceMatcher) comparing item names, categories, locations, and descriptions. Match scores are automated suggestions only and do not replace physical verification or proof of ownership.",
            font=("Segoe UI", 8),
            fg="#92400E",
            bg="#FEF3C7",
            wraplength=760,
            justify=tk.LEFT
        ).pack(anchor="w")

        # Results Container
        results_container = tk.Frame(match_win, bg=COLOR_SURFACE, padx=12, pady=12)
        results_container.pack(fill=tk.BOTH, expand=True, padx=16, pady=(6, 12))

        if not matches:
            no_match_label = tk.Label(
                results_container,
                text=f"No matching {opposite_type.lower()} items found with a similarity score above 20%.\n\n"
                     f"Try checking back later when new reports are submitted.",
                font=("Segoe UI", 11),
                fg=COLOR_TEXT_MUTED,
                bg=COLOR_SURFACE,
                pady=40
            )
            no_match_label.pack(expand=True)
        else:
            # Table of matches
            match_cols = ("score", "id", "item_name", "category", "location", "date", "description")
            tree_matches = ttk.Treeview(results_container, columns=match_cols, show="headings", selectmode="browse")

            tree_matches.heading("score", text="Match Score", anchor=tk.CENTER)
            tree_matches.heading("id", text="ID", anchor=tk.CENTER)
            tree_matches.heading("item_name", text="Item Name", anchor=tk.W)
            tree_matches.heading("category", text="Category", anchor=tk.W)
            tree_matches.heading("location", text="Location", anchor=tk.W)
            tree_matches.heading("date", text="Date", anchor=tk.CENTER)
            tree_matches.heading("description", text="Description", anchor=tk.W)

            tree_matches.column("score", width=95, anchor=tk.CENTER)
            tree_matches.column("id", width=45, anchor=tk.CENTER)
            tree_matches.column("item_name", width=140, anchor=tk.W)
            tree_matches.column("category", width=120, anchor=tk.W)
            tree_matches.column("location", width=120, anchor=tk.W)
            tree_matches.column("date", width=85, anchor=tk.CENTER)
            tree_matches.column("description", width=190, anchor=tk.W)

            vsb_m = ttk.Scrollbar(results_container, orient=tk.VERTICAL, command=tree_matches.yview)
            hsb_m = ttk.Scrollbar(results_container, orient=tk.HORIZONTAL, command=tree_matches.xview)
            tree_matches.configure(yscrollcommand=vsb_m.set, xscrollcommand=hsb_m.set)

            tree_matches.grid(row=0, column=0, sticky="nsew")
            vsb_m.grid(row=0, column=1, sticky="ns")
            hsb_m.grid(row=1, column=0, sticky="ew")

            results_container.grid_rowconfigure(0, weight=1)
            results_container.grid_columnconfigure(0, weight=1)

            # Insert candidates with visual score labels
            for match in matches:
                cand = match["candidate"]
                score = match["score"]

                if score >= 70:
                    badge = f"🟢 {score}%"
                elif score >= 45:
                    badge = f"🟡 {score}%"
                else:
                    badge = f"⚪ {score}%"

                tree_matches.insert(
                    "",
                    tk.END,
                    values=(
                        badge,
                        cand["id"],
                        cand["item_name"],
                        cand["category"],
                        cand["location"],
                        cand["date"],
                        cand["description"]
                    )
                )

        # Dialog Footer
        footer = tk.Frame(match_win, bg=COLOR_BG, padx=16, pady=8)
        footer.pack(fill=tk.X)

        tk.Label(
            footer,
            text=f"Total candidate matches found: {len(matches)}",
            font=("Segoe UI", 9, "bold"),
            fg=COLOR_TEXT_MUTED,
            bg=COLOR_BG
        ).pack(side=tk.LEFT)

        btn_close = tk.Button(
            footer,
            text="Close Window",
            font=("Segoe UI", 9),
            bg="#E2E8F0",
            fg=COLOR_TEXT_MAIN,
            relief=tk.FLAT,
            cursor="hand2",
            padx=14,
            pady=4,
            command=match_win.destroy
        )
        btn_close.pack(side=tk.RIGHT)


# ==============================================================================
# ENTRY POINT
# ==============================================================================
def main():
    """Main entry point to launch the FindIt application."""
    root = tk.Tk()
    app = FindItApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
