from flask import Blueprint, render_template, send_file, flash, redirect, url_for
from flask_login import login_required, current_user
from models import WasteRecord
from datetime import date, timedelta
import io

analytics_bp = Blueprint('analytics', __name__)


@analytics_bp.route('/analytics')
@login_required
def analytics():
    today = date.today()

    # Last 7 days records
    records = WasteRecord.query.filter(
        WasteRecord.user_id == current_user.id,
        WasteRecord.record_date >= today - timedelta(days=6)
    ).order_by(WasteRecord.record_date).all()

    # Totals this week
    total_kg = sum(r.total_kg for r in records)
    organic_total = sum(r.organic_kg for r in records)
    plastic_total = sum(r.plastic_kg for r in records)
    paper_total = sum(r.paper_kg for r in records)
    metal_total = sum(r.metal_kg for r in records)

    # Carbon footprint saved (rough estimate: 0.36 kg CO2e per kg waste diverted)
    carbon_saved = round(total_kg * 0.36, 1)

    # Weekly chart data
    day_names = ['Sen', 'Sel', 'Rab', 'Kam', 'Jum', 'Sab', 'Min']
    chart_labels = []
    chart_values = []

    for i in range(7):
        day = today - timedelta(days=6 - i)
        label = day_names[day.weekday()]
        chart_labels.append(label)
        rec = next((r for r in records if r.record_date == day), None)
        chart_values.append(round(rec.total_kg, 1) if rec else 0)

    # Composition for donut chart
    all_organic = sum(r.organic_kg for r in records)
    all_plastic = sum(r.plastic_kg for r in records)
    all_paper = sum(r.paper_kg for r in records)
    all_metal = sum(r.metal_kg for r in records)
    all_total = all_organic + all_plastic + all_paper + all_metal or 1

    composition = {
        'Organik': round(all_organic / all_total * 100),
        'Plastik': round(all_plastic / all_total * 100),
        'Kertas': round(all_paper / all_total * 100),
        'Logam': round(all_metal / all_total * 100),
    }

    # Last month total for comparison
    last_month_records = WasteRecord.query.filter(
        WasteRecord.user_id == current_user.id,
        WasteRecord.record_date >= today - timedelta(days=14),
        WasteRecord.record_date < today - timedelta(days=7)
    ).all()
    last_month_total = sum(r.total_kg for r in last_month_records) or 1
    change_pct = round((total_kg - last_month_total) / last_month_total * 100, 1)

    # Recent activities
    activities = [
        {'icon': 'truck', 'title': 'Penjemputan Sampah Anorganik', 'subtitle': 'Hari ini, 09:45 • 42 kg', 'badge': 'Selesai', 'badge_color': 'success'},
        {'icon': 'leaf', 'title': 'Pembaruan Skor Keberlanjutan', 'subtitle': 'Kemarin, 18:20 • Grade A-', 'badge': '+5 Poin', 'badge_color': 'primary'},
    ]

    return render_template('analytics.html',
                           total_kg=round(total_kg, 1),
                           carbon_saved=carbon_saved,
                           sustainability_grade='A-',
                           recycling_rate=76,
                           chart_labels=chart_labels,
                           chart_values=chart_values,
                           composition=composition,
                           change_pct=change_pct,
                           activities=activities)


@analytics_bp.route('/analytics/download')
@login_required
def download_report():
    today = date.today()
    records = WasteRecord.query.filter(
        WasteRecord.user_id == current_user.id,
        WasteRecord.record_date >= today - timedelta(days=30)
    ).order_by(WasteRecord.record_date).all()

    lines = [
        f"EcoTrace - Laporan Pengelolaan Sampah",
        f"Kafe: {current_user.cafe_name}",
        f"Periode: {(today - timedelta(days=30)).strftime('%d %b %Y')} - {today.strftime('%d %b %Y')}",
        "",
        "Tanggal,Organik(kg),Plastik(kg),Kertas(kg),Logam(kg),Total(kg)",
    ]
    for r in records:
        lines.append(f"{r.record_date},{r.organic_kg:.1f},{r.plastic_kg:.1f},{r.paper_kg:.1f},{r.metal_kg:.1f},{r.total_kg:.1f}")

    content = "\n".join(lines)
    buf = io.BytesIO(content.encode('utf-8'))
    buf.seek(0)
    return send_file(
        buf,
        mimetype='text/csv',
        as_attachment=True,
        download_name=f'ecotrace_laporan_{today}.csv'
    )
