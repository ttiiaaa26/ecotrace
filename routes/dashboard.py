from flask import Blueprint, render_template
from flask_login import login_required, current_user
from models import SmartBin, WasteRecord, Notification
from datetime import date, timedelta

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/beranda')
@login_required
def home():
    bins = SmartBin.query.filter_by(user_id=current_user.id).order_by(SmartBin.bin_id).all()
    full_bins = [b for b in bins if b.capacity_percent >= 80]

    # Weekly efficiency stats
    today = date.today()
    week_records = WasteRecord.query.filter(
        WasteRecord.user_id == current_user.id,
        WasteRecord.record_date >= today - timedelta(days=7)
    ).all()

    total_kg = sum(r.total_kg for r in week_records)
    unread_count = Notification.query.filter_by(
        user_id=current_user.id, is_read=False
    ).count()

    return render_template('dashboard.html',
                           bins=bins,
                           full_bins=full_bins,
                           total_kg=round(total_kg, 1),
                           ai_accuracy=99.4,
                           recycling_rate=76,
                           energy_saved=420,
                           unread_count=unread_count)
