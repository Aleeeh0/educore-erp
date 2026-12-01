from tkinter import ttk

COLORS = {
    "bg_sidebar": "#161B22",
    "bg_main": "#0D1117",
    "bg_card": "#1E242C",
    "accent": "#1F6FEB",
    "accent_hover": "#388BFD",
    "success": "#238636",
    "success_hover": "#2EA043",
    "warning": "#9E6A03",
    "warning_hover": "#BB8009",
    "danger": "#DA3633",
    "danger_hover": "#F85149",
    "text_primary": "#F0F6FC",
    "text_muted": "#8B949E",
    "table_bg": "#161B22",
    "table_header": "#21262D",
    "table_select": "#1F6FEB",
}

def configurar_estilo_treeview():
    style = ttk.Style()
    style.theme_use("clam")

    # Quita el marco blanco exterior de las tablas
    style.layout("EduCore.Treeview", [
        ("EduCore.Treeview.treearea", {"sticky": "nswe"})
    ])

    style.configure(
        "EduCore.Treeview",
        background=COLORS["table_bg"],
        foreground=COLORS["text_primary"],
        fieldbackground=COLORS["table_bg"],
        borderwidth=0,
        relief="flat",
        rowheight=34,
        font=("Segoe UI", 10),
    )
    style.configure(
        "EduCore.Treeview.Heading",
        background=COLORS["table_header"],
        foreground=COLORS["text_primary"],
        borderwidth=0,
        relief="flat",
        font=("Segoe UI", 10, "bold"),
        padding=(10, 9),
    )
    style.map(
        "EduCore.Treeview",
        background=[("selected", COLORS["table_select"])],
        foreground=[("selected", "#FFFFFF")],
    )
    style.map(
        "EduCore.Treeview.Heading",
        background=[("active", COLORS["accent"])],
    )

    # Barra de scroll vertical en modo oscuro
    style.configure(
        "Vertical.TScrollbar",
        gripcount=0,
        background="#30363D",
        darkcolor=COLORS["table_bg"],
        lightcolor=COLORS["table_bg"],
        troughcolor=COLORS["table_bg"],
        bordercolor=COLORS["table_bg"],
        arrowcolor=COLORS["text_muted"],
        relief="flat",
    )
    style.map(
        "Vertical.TScrollbar",
        background=[("active", "#484F58"), ("pressed", COLORS["accent"])],
    )