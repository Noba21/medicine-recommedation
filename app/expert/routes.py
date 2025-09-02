from flask import render_template, flash, redirect, url_for, request
from flask_login import login_required, current_user
from app import db
from app.expert import bp
from app.models import User, Prediction
from functools import wraps
from datetime import datetime
from app.decorators import no_cache

def expert_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_medical_expert():
            flash('Access denied. Medical expert privileges required.', 'danger')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function

@bp.route('/dashboard')
@login_required
@no_cache
@expert_required
def dashboard():
    # Ensure only medical experts can access this dashboard
    if not current_user.is_medical_expert():
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('home')) # Redirect to a suitable home page

    pending_reviews_count = Prediction.query.filter_by(is_reviewed=False).count()

    # Total reviews by the current expert
    total_reviews = Prediction.query.filter_by(reviewed_by=current_user.id).count()

    # Approved predictions by the current expert
    approved_predictions = Prediction.query.filter_by(
        reviewed_by=current_user.id,
        is_reviewed=True # Assuming 'Reviewed' means approved
    ).count()
    flagged_cases = 0 
    pending_cases = Prediction.query.filter_by(
        is_reviewed=False
    ).order_by(Prediction.created_at.desc()).limit(10).all()

    # Get recent activities (predictions reviewed by the current expert)
    recent_activities = Prediction.query.filter_by(
        reviewed_by=current_user.id
    ).order_by(Prediction.updated_at.desc()).limit(10).all()

    now = datetime.utcnow()

    return render_template('expert/dashboard.html',
                           title='Expert Dashboard',
                           total_reviews=total_reviews,
                           pending_reviews=pending_reviews_count, # Use the count here
                           approved_predictions=approved_predictions,
                           flagged_cases=flagged_cases,
                           pending_cases=pending_cases, # This is the list of Prediction objects
                           recent_activities=recent_activities,
                           now=now)


@bp.route('/review/<int:case_id>', methods=['GET', 'POST'])
@login_required
@no_cache
@expert_required
def review_case(case_id):
    prediction = Prediction.query.get_or_404(case_id)
    now = datetime.utcnow()
    
    if request.method == 'POST':
        prediction.is_reviewed = True
        prediction.reviewed_by = current_user.id
        prediction.is_approved = request.form.get('approve') == 'true'
        prediction.expert_notes = request.form.get('notes')
        prediction.needs_attention = request.form.get('flag') == 'true'
        prediction.updated_at = now
        
        db.session.commit()
        flash('Review submitted successfully.', 'success')
        return redirect(url_for('expert.dashboard'))
    
    return render_template('expert/review_case.html', 
                         title='Review Case',
                         prediction=prediction,
                         now=now)
