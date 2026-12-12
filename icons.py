"""
Set ikon SVG custom, dibuat khusus untuk konteks skrining tidur.
Alasan (R-04): tidak memakai satu library ikon generik (mis. Lucide) secara
default; setiap bentuk dipilih karena relevan langsung dengan metrik/kategori
yang diwakilinya (jam = durasi, cangkir = kafein, dst), bukan dekorasi acak.
Gaya stroke dibuat konsisten (stroke-width 1.8, round cap) agar terasu sebagai
satu set yang dirancang, bukan impor sembarangan.
"""

_WRAP = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{inner}</svg>'

ICONS = {
    # Metrik input
    "clock": '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5v4.8l3.2 1.9"/>',
    "battery": '<rect x="2.5" y="8" width="16" height="8" rx="2"/><path d="M21 10.5v3"/><path d="M6 11v2M9.5 11v2M13 11v2"/>',
    "bolt": '<path d="M12.5 3 5 13.5h5.5L11 21l7.5-10.5H13z"/>',
    "activity": '<path d="M3 12h3.5l2-5.5 4 11 2-7.5h6.5"/>',
    "smartphone": '<rect x="7" y="2.5" width="10" height="19" rx="2"/><path d="M11 18.5h2"/>',
    "coffee": '<path d="M5 9h12v5.5a4.5 4.5 0 0 1-4.5 4.5h-3A4.5 4.5 0 0 1 5 14.5V9Z"/><path d="M17 10.5h1.5a2.3 2.3 0 0 1 0 4.6H17"/><path d="M8 6c0-.8.5-1 .5-1.8S8 2.8 8 2"/><path d="M11.5 6c0-.8.5-1 .5-1.8S11.5 2.8 11.5 2"/>',
    # Akademik & gejala
    "sunrise": '<path d="M4.5 17h15"/><path d="M6.5 14a5.5 5.5 0 0 1 11 0"/><path d="M12 5.5V9"/><path d="M6 7l2 2M18 7l-2 2"/>',
    "moon-dots": '<path d="M19 13.2A7.8 7.8 0 1 1 10.8 5a6.2 6.2 0 0 0 8.2 8.2Z"/><circle cx="18.5" cy="6" r=".6" fill="currentColor"/><circle cx="20.5" cy="9" r=".5" fill="currentColor"/>',
    "eye-tired": '<path d="M2.5 12S6 6.5 12 6.5 21.5 12 21.5 12 18 17.5 12 17.5 2.5 12 2.5 12Z"/><circle cx="12" cy="12" r="2.6"/><path d="M4 4.5l2 2M20 4.5l-2 2"/>',
    "bed": '<path d="M3 18v-6.5A2.5 2.5 0 0 1 5.5 9H18a3 3 0 0 1 3 3v6"/><path d="M3 15.5h18"/><path d="M6 9V6.5A1.5 1.5 0 0 1 7.5 5h3A1.5 1.5 0 0 1 12 6.5V9"/><path d="M3 20.5V18M21 20.5V18"/>',
    "coffee-moon": '<path d="M5 9h10v4.5A4.5 4.5 0 0 1 10.5 18h-2A4.5 4.5 0 0 1 4 13.5V9Z"/><path d="M15 10h1.3a2 2 0 0 1 0 4H15"/><path d="M19.5 5.5a3 3 0 1 1-3-3 2.3 2.3 0 0 0 3 3Z"/>',
    # Status & kategori rekomendasi
    "check-shield": '<path d="M12 3 5 5.8v5.4c0 4.4 3 6.9 7 8.3 4-1.4 7-3.9 7-8.3V5.8Z"/><path d="M9 12l2 2 4-4.5"/>',
    "alert": '<path d="M12 3.5 2.5 20h19L12 3.5Z"/><path d="M12 9.5v5"/><circle cx="12" cy="17.2" r=".2" fill="currentColor" stroke="none"/>',
    "shield": '<path d="M12 3 5 5.8v5.4c0 4.4 3 6.9 7 8.3 4-1.4 7-3.9 7-8.3V5.8Z"/>',
    "filter": '<path d="M4 5h16M7 12h10M10.5 19h3"/>',
    "cycle": '<path d="M4 12a8 8 0 0 1 13.5-5.8"/><path d="M20 12a8 8 0 0 1-13.5 5.8"/><path d="M15.5 4.5h2.3v2.3M8.5 19.5H6.2v-2.3"/>',
    "calendar-alert": '<rect x="3.5" y="5" width="17" height="15" rx="2"/><path d="M3.5 9.5h17"/><path d="M8 3v3.5M16 3v3.5"/><path d="M12 12.5V15M12 17.2v.1"/>',
    "stethoscope": '<path d="M6 4v6a4.5 4.5 0 0 0 9 0V4"/><path d="M6 4H4.5M15 4h1.5"/><circle cx="19" cy="15.5" r="2"/><path d="M15 10.5v1.5a4.5 4.5 0 0 0 4 4.5"/>',
    "brain": '<path d="M9 4.5a2.8 2.8 0 0 0-2.8 2.8 2.6 2.6 0 0 0-1.7 4.3 2.8 2.8 0 0 0 2 4.7h.2a2.5 2.5 0 0 0 2.3 2.2V4.6A2.8 2.8 0 0 0 9 4.5Z"/><path d="M15 4.5a2.8 2.8 0 0 1 2.8 2.8 2.6 2.6 0 0 1 1.7 4.3 2.8 2.8 0 0 1-2 4.7h-.2a2.5 2.5 0 0 1-2.3 2.2V4.6a2.8 2.8 0 0 1 2-2.1Z"/>',
    "sparkle-node": '<circle cx="5.5" cy="6" r="1.8"/><circle cx="18.5" cy="6" r="1.8"/><circle cx="12" cy="18" r="1.8"/><path d="M7.1 6.9 16.9 6.9M6.4 7.6 11 16.5M17.6 7.6 13 16.5"/>',
    "chevron-right": '<path d="M9 5.5 15.5 12 9 18.5"/>',
}


def icon(name: str, size: int = 20) -> str:
    inner = ICONS.get(name, "")
    svg = _WRAP.format(inner=inner)
    return svg.replace('viewBox="0 0 24 24"', f'viewBox="0 0 24 24" width="{size}" height="{size}"')