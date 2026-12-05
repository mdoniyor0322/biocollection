"""
Построение SVG-графика динамики жизнеспособности (log10 КОЕ).
Тот же визуальный язык, что и в прототипе: область-заливка, пунктир порога,
выделенная конечная точка. Возвращает безопасный HTML.
"""
from django.utils.safestring import mark_safe


def line_chart(points, labels, threshold, width=560, height=240):
    """points: list[float]; labels: list[str]; threshold: float."""
    if not points:
        return mark_safe('<div class="empty">Нет данных контроля</div>')

    pad = {"l": 34, "r": 14, "t": 14, "b": 26}
    n = len(points)
    lo = min([threshold] + points) - 0.4
    hi = max(points) + 0.4
    span = (hi - lo) or 1

    def X(i):
        return pad["l"] + (width - pad["l"] - pad["r"]) * (i / (n - 1) if n > 1 else 0)

    def Y(v):
        return pad["t"] + (height - pad["t"] - pad["b"]) * (1 - (v - lo) / span)

    grid, ylabs = "", ""
    import math
    g = math.ceil(lo)
    while g <= math.floor(hi):
        y = Y(g)
        grid += f'<line x1="{pad["l"]}" y1="{y:.1f}" x2="{width-pad["r"]}" y2="{y:.1f}" stroke="var(--line-2)" stroke-width="1"/>'
        ylabs += (f'<text x="{pad["l"]-7}" y="{y+3.5:.1f}" text-anchor="end" font-size="10" '
                  f'fill="var(--faint)" font-family="var(--mono)">{g}</text>')
        g += 1

    pts_xy = [(X(i), Y(v)) for i, v in enumerate(points)]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts_xy)
    area = (f'{pad["l"]},{height-pad["b"]} ' + line +
            f' {X(n-1):.1f},{height-pad["b"]}')
    thr_y = Y(threshold)

    dots = ""
    for i, (x, y) in enumerate(pts_xy):
        last = i == n - 1
        r = 4.5 if last else 3
        fill = "var(--primary)" if last else "var(--surface)"
        dots += (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" '
                 f'stroke="var(--primary)" stroke-width="2"/>')
        if last:
            dots += (f'<text x="{x:.1f}" y="{y-10:.1f}" text-anchor="end" font-size="11" '
                     f'font-weight="600" fill="var(--primary-ink)" font-family="var(--mono)">'
                     f'{points[i]:.1f}</text>')

    xlabs = "".join(
        f'<text x="{X(i):.1f}" y="{height-8}" text-anchor="middle" font-size="9.5" '
        f'fill="var(--faint)">{lab}</text>' for i, lab in enumerate(labels))

    svg = f'''<svg viewBox="0 0 {width} {height}" width="100%" style="display:block" role="img" aria-label="Динамика жизнеспособности">
<defs><linearGradient id="gchart" x1="0" x2="0" y1="0" y2="1">
<stop offset="0" stop-color="var(--primary)" stop-opacity=".22"/>
<stop offset="1" stop-color="var(--primary)" stop-opacity="0"/></linearGradient></defs>
{grid}{ylabs}
<polygon points="{area}" fill="url(#gchart)"/>
<line x1="{pad["l"]}" y1="{thr_y:.1f}" x2="{width-pad["r"]}" y2="{thr_y:.1f}" stroke="var(--warn)" stroke-width="1.4" stroke-dasharray="5 4"/>
<text x="{width-pad["r"]}" y="{thr_y-5:.1f}" text-anchor="end" font-size="9.5" fill="var(--warn)" font-weight="600">порог {threshold:.1f}</text>
<polyline points="{line}" fill="none" stroke="var(--primary)" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
{dots}{xlabs}
</svg>'''
    return mark_safe(svg)
