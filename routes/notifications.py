from flask import Blueprint, render_template, redirect, url_for, request, jsonify
from flask_login import login_required, current_user
from models import Notification
from app import db

notifications_bp = Blueprint('notifications', __name__)


@notifications_bp.route('/notifications')
@login_required
def list_notifications():
    filter_type = request.args.get('filter', 'semua')

    query = Notification.query.filter_by(user_id=current_user.id)
    if filter_type == 'kritis':
        query = query.filter_by(notif_type='critical')
    elif filter_type == 'jadwal':
        query = query.filter_by(notif_type='jadwal')
    elif filter_type == 'laporan':
        query = query.filter_by(notif_type='laporan')

    notifications = query.order_by(Notification.created_at.desc()).all()

    # Group by recency
    from datetime import datetime, timedelta
    now = datetime.utcnow()
    terbaru = [n for n in notifications if (now - n.created_at).total_seconds() < 86400]
    kemarin = [n for n in notifications if 86400 <= (now - n.created_at).total_seconds() < 172800]

    return render_template('notifications.html',
                           terbaru=terbaru,
                           kemarin=kemarin,
                           filter_type=filter_type)


@notifications_bp.route('/notifications/<int:notif_id>/read', methods=['POST'])
@login_required
def mark_read(notif_id):
    notif = Notification.query.filter_by(
        id=notif_id, user_id=current_user.id
    ).first_or_404()
    notif.is_read = True
    db.session.commit()
    return jsonify({'status': 'ok'})


@notifications_bp.route('/notifications/read-all', methods=['POST'])
@login_required
def mark_all_read():
    Notification.query.filter_by(user_id=current_user.id, is_read=False).update({'is_read': True})
    db.session.commit()
    return redirect(url_for('notifications.list_notifications'))
