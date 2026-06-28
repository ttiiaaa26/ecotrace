from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import PickupSchedule, Notification
from app import db
from datetime import date, datetime

schedule_bp = Blueprint('schedule', __name__)


@schedule_bp.route('/schedule')
@login_required
def list_schedule():
    today = date.today()
    upcoming = PickupSchedule.query.filter(
        PickupSchedule.user_id == current_user.id,
        PickupSchedule.pickup_date >= today,
        PickupSchedule.status.in_(['terjadwal', 'menunggu'])
    ).order_by(PickupSchedule.pickup_date, PickupSchedule.pickup_time).all()

    past = PickupSchedule.query.filter(
        PickupSchedule.user_id == current_user.id,
        PickupSchedule.pickup_date < today
    ).order_by(PickupSchedule.pickup_date.desc()).limit(10).all()

    # Monthly summary
    month_pickups = PickupSchedule.query.filter(
        PickupSchedule.user_id == current_user.id,
        PickupSchedule.pickup_date >= date(today.year, today.month, 1)
    ).all()
    done_count = sum(1 for p in month_pickups if p.status == 'selesai')
    pending_count = sum(1 for p in month_pickups if p.status in ['terjadwal', 'menunggu'])

    return render_template('schedule.html',
                           upcoming=upcoming,
                           past=past,
                           today=today,
                           done_count=done_count,
                           pending_count=pending_count,
                           total_weight=124.5)


@schedule_bp.route('/schedule/request', methods=['POST'])
@login_required
def request_pickup():
    pickup_time = request.form.get('pickup_time', '').strip()
    pickup_date_str = request.form.get('pickup_date', '').strip()
    team_name = request.form.get('team_name', '').strip()
    location = request.form.get('location', '').strip()
    bin_ids = request.form.get('bin_ids', '').strip()
    notes = request.form.get('notes', '').strip()

    if not pickup_time or not pickup_date_str or not team_name:
        flash('Waktu, tanggal, dan nama tim wajib diisi.', 'error')
        return redirect(url_for('schedule.list_schedule'))

    try:
        pickup_date = datetime.strptime(pickup_date_str, '%Y-%m-%d').date()
    except ValueError:
        flash('Format tanggal tidak valid.', 'error')
        return redirect(url_for('schedule.list_schedule'))

    pickup = PickupSchedule(
        pickup_time=pickup_time,
        pickup_date=pickup_date,
        team_name=team_name,
        location=location,
        bin_ids=bin_ids,
        notes=notes,
        status='menunggu',
        user_id=current_user.id
    )
    db.session.add(pickup)

    notif = Notification(
        title='Permintaan penjemputan dikirim',
        message=f'Permintaan penjemputan untuk {pickup_date_str} pukul {pickup_time} WIB telah dikirim ke {team_name}.',
        notif_type='jadwal',
        action_url='/schedule',
        user_id=current_user.id
    )
    db.session.add(notif)
    db.session.commit()

    flash('Permintaan penjemputan berhasil dikirim! 🚛', 'success')
    return redirect(url_for('schedule.list_schedule'))


@schedule_bp.route('/schedule/<int:schedule_id>/cancel', methods=['POST'])
@login_required
def cancel_pickup(schedule_id):
    pickup = PickupSchedule.query.filter_by(
        id=schedule_id, user_id=current_user.id
    ).first_or_404()
    pickup.status = 'dibatalkan'
    db.session.commit()
    flash('Penjemputan dibatalkan.', 'info')
    return redirect(url_for('schedule.list_schedule'))
