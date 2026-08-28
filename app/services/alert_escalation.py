"""
Phase 3.2 — Alert Escalation Scheduler
Uses APScheduler (already installed) to run every 5 minutes.
Any emergency or critical alert unacknowledged for > 15 minutes is re-emitted
via WebSocket at elevated priority, and marked as escalated in the DB.

Integration: call start_escalation_scheduler(app) from the app factory.
"""
from datetime import datetime, timedelta
from app.extensions import db, socketio


def _run_escalation_check(app):
    """Called by APScheduler every 5 minutes inside the app context."""
    with app.app_context():
        from app.models.alert import Alert
        cutoff = datetime.utcnow() - timedelta(minutes=15)

        unacked_critical = Alert.query.filter(
            Alert.alert_type.in_(['emergency', 'vital_spike']),
            Alert.priority.in_(['critical', 'warning']),
            Alert.resolved == False,
            Alert.acknowledged_by == None,
            Alert.escalated == False,
            Alert.timestamp <= cutoff
        ).all()

        for alert in unacked_critical:
            # Mark as escalated so we don't keep re-firing
            alert.escalated = True
            db.session.add(alert)

            # Re-emit with escalation flag so the UI can flash/ring differently
            payload = alert.to_dict()
            payload['escalated_renotification'] = True
            payload['escalation_message'] = (
                f'⚠️ ESCALATION: Alert "{alert.title}" has not been acknowledged '
                f'for 15+ minutes. Immediate action required.'
            )
            try:
                socketio.emit('alert_escalation', payload)
            except Exception as e:
                print(f'[Escalation WebSocket Error] {e}')

        if unacked_critical:
            db.session.commit()
            print(f'[Escalation] Re-notified {len(unacked_critical)} unacknowledged alerts.')


def start_escalation_scheduler(app):
    """
    Initialises and starts the APScheduler escalation job.
    Call this from app factory after db.create_all().
    """
    from apscheduler.schedulers.background import BackgroundScheduler

    scheduler = BackgroundScheduler()
    scheduler.add_job(
        func=_run_escalation_check,
        args=[app],
        trigger='interval',
        minutes=5,
        id='alert_escalation_job',
        replace_existing=True
    )
    scheduler.start()
    print('[Scheduler] Alert escalation job started (every 5 min).')
    return scheduler
