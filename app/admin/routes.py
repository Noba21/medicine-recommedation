from flask import render_template, flash, redirect, url_for, request, Response, make_response, session
from flask_login import login_required, current_user
from app import db
from app.admin import bp
from app.models import User, Disease, Medicine, Prediction, Message,Chat
from functools import wraps
from datetime import datetime
from werkzeug.security import generate_password_hash
import csv
import io
from sqlalchemy import func
from sqlalchemy import text
from app.decorators import no_cache

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin():
            flash('Access denied. Admin privileges required.', 'danger')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function

@bp.route('/dashboard')
@login_required
@no_cache
@admin_required
def dashboard():
    users = User.query.filter_by(role='patient').order_by(User.created_at.desc()).limit(5).all()
    prediction_count = Prediction.query.count()
    medical_experts = User.query.filter_by(role='medical_expert').all()
    expert_count = len(medical_experts)
    now = datetime.utcnow()
    
    return render_template('admin/dashboard.html',
                         title='Admin Dashboard',
                         users=users,
                         prediction_count=prediction_count,
                         medical_experts=medical_experts,
                         expert_count=expert_count,
                         now=now)

@bp.route('/add_expert', methods=['POST'])
@login_required
@no_cache
@admin_required
def add_expert():
    full_name = request.form.get('full_name')
    email = request.form.get('email')
    specialization = request.form.get('specialization')
    license_number = request.form.get('license_number')
    password = request.form.get('password')
    
    # Debug logging
    print(f"Adding expert with email: {email}")
    
    if User.query.filter_by(email=email).first():
        flash('Email already registered.', 'danger')
        return redirect(url_for('admin.dashboard'))
    
    expert = User(
        email=email,
        full_name=full_name,
        specialization=specialization,
        license_number=license_number,
        role='medical_expert',
        is_approved=True  # Auto-approve experts created by admin
    )
    
    # Use PBKDF2-SHA256 explicitly
    expert.password_hash = generate_password_hash(
        password,
        method='pbkdf2:sha256',
        salt_length=16
    )
    print(f"Password hash created: {expert.password_hash}")
    
    db.session.add(expert)
    db.session.commit()
    
    flash('Medical expert added successfully.', 'success')
    return redirect(url_for('admin.dashboard'))

@bp.route('/approve_expert/<int:user_id>', methods=['POST'])
@login_required
@no_cache
@admin_required
def approve_expert(user_id):
    expert = User.query.get_or_404(user_id)
    if expert.role != 'medical_expert':
        flash('Invalid user role.', 'danger')
        return redirect(url_for('admin.dashboard'))
    
    expert.is_approved = True
    db.session.commit()
    
    flash('Medical expert approved successfully.', 'success')
    return redirect(url_for('admin.dashboard'))

@bp.route('/delete_expert/<int:user_id>', methods=['POST'])
@login_required
@no_cache
@admin_required
def delete_expert(user_id):
    expert = User.query.get_or_404(user_id)

    if not expert.is_medical_expert():
        flash('User is not a medical expert.', 'danger')
        return redirect(url_for('admin.dashboard'))

    try:
        db.session.delete(expert)
        db.session.commit()

        flash('Medical expert deleted successfully.', 'success')
        return redirect(url_for('admin.dashboard'))
    except Exception as e:
        db.session.rollback() # Always rollback on error
        flash(f'Error deleting expert: {e}', 'danger')
        return redirect(url_for('admin.dashboard'))
    
    
@bp.route('/delete_user/<int:user_id>', methods=['POST'])
@login_required
@no_cache
@admin_required
def delete_user(user_id):
    try:
        user = User.query.get_or_404(user_id)

        # Prevent deletion of admin users
        if user.role == 'admin':
            flash('Cannot delete an admin user.', 'danger')
            return redirect(url_for('admin.manage_users'))

        # Prevent deletion of current user
        if user.id == current_user.id:
            flash('You cannot delete your own account while logged in.', 'danger')
            return redirect(url_for('admin.manage_users'))

        # First get all prediction IDs for this user
        prediction_ids = [p.id for p in Prediction.query.filter_by(user_id=user.id).all()]
        
        # Delete messages referencing these predictions
        if prediction_ids:
            # Delete messages where user is sender or recipient
            Message.query.filter(
                (Message.sender_id == user.id) | 
                (Message.recipient_id == user.id)
            ).delete(synchronize_session=False)
            
            # Delete messages referencing the user's predictions
            Message.query.filter(
                Message.prediction_id.in_(prediction_ids)
            ).delete(synchronize_session=False)

        #Delete from prediction_medicine junction table
        if prediction_ids:
            db.session.execute(
                text('DELETE FROM prediction_medicine WHERE prediction_id IN :ids'),
                {'ids': tuple(prediction_ids)}
            )

        # Delete predictions
        Prediction.query.filter_by(user_id=user.id).delete()

        #delete the user
        db.session.delete(user)
        db.session.commit()

        flash(f'User {user.email} and all associated data have been deleted successfully.', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash(f'An error occurred while deleting the user: {str(e)}', 'danger')
        return redirect(url_for('admin.manage_users'))

    return redirect(url_for('admin.dashboard'))

@bp.route('/manage_users')
@login_required
@no_cache
@admin_required
def manage_users():
    users = User.query.order_by(User.role, User.created_at.desc()).all()
    now = datetime.utcnow()
    return render_template('admin/manage_users.html', title='Manage Users', users=users, now=now)

@bp.route('/reset_password/<int:user_id>', methods=['POST'])
@login_required
@no_cache
@admin_required
def reset_password(user_id):
    user = User.query.get_or_404(user_id)
    
    # Generate a temporary password (8 characters long)
    import random
    import string
    temp_password = ''.join(random.choices(string.ascii_letters + string.digits, k=8))
    
    # Update user's password
    user.set_password(temp_password)
    
    # Store the user ID in a list of users with temporary passwords
    if 'users_with_temp_passwords' not in session:
        session['users_with_temp_passwords'] = []
    
    if user.id not in session['users_with_temp_passwords']:
        temp_passwords = session['users_with_temp_passwords']
        temp_passwords.append(user.id)
        session['users_with_temp_passwords'] = temp_passwords
    
    db.session.commit()
    
    flash(f'Password for {user.email} has been reset to: {temp_password}', 'success')
    return redirect(url_for('admin.manage_users'))

@bp.route('/analytics')
@login_required
@no_cache
@admin_required
def analytics():
    # Get basic statistics
    total_users = User.query.count()
    total_patients = User.query.filter_by(role='patient').count()
    total_experts = User.query.filter_by(role='medical_expert').count()
    total_predictions = Prediction.query.count()
    total_diseases = Disease.query.count()
    total_medicines = Medicine.query.count()
    
    # Get top predicted diseases
    disease_counts = db.session.query(
        Disease.name, 
        db.func.count(Prediction.id).label('count')
    ).join(Prediction).group_by(Disease.name).order_by(db.desc('count')).limit(5).all()
    
    top_diseases = [{'name': name, 'count': count} for name, count in disease_counts]
    
    # Get prediction trends (by month)
    month_counts = db.session.query(
        db.func.date_format(Prediction.created_at, '%Y-%m').label('month'),
        db.func.count(Prediction.id).label('count')
    ).group_by('month').order_by('month').all()
    
    prediction_trends = [{'month': month, 'count': count} for month, count in month_counts]
    
    # Get user registration trends
    user_month_counts = db.session.query(
        db.func.date_format(User.created_at, '%Y-%m').label('month'),
        db.func.count(User.id).label('count')
    ).group_by('month').order_by('month').all()
    
    user_trends = [{'month': month, 'count': count} for month, count in user_month_counts]
    
    # Get common symptoms
    all_symptoms = []
    for prediction in Prediction.query.all():
        symptoms = prediction.symptoms.split(',')
        all_symptoms.extend([s.strip() for s in symptoms])
    
    symptom_counts = {}
    for symptom in all_symptoms:
        if symptom:
            symptom_counts[symptom] = symptom_counts.get(symptom, 0) + 1
    
    top_symptoms = sorted(symptom_counts.items(), key=lambda x: x[1], reverse=True)[:10]
    top_symptoms = [{'name': name, 'count': count} for name, count in top_symptoms]
    
    now = datetime.utcnow()
    return render_template('admin/analytics.html', 
                         title='Analytics Dashboard',
                         total_users=total_users,
                         total_patients=total_patients,
                         total_experts=total_experts,
                         total_predictions=total_predictions,
                         total_diseases=total_diseases,
                         total_medicines=total_medicines,
                         top_diseases=top_diseases,
                         prediction_trends=prediction_trends,
                         user_trends=user_trends,
                         top_symptoms=top_symptoms,
                         now=now)

@bp.route('/download_report/<report_type>')
@login_required
@no_cache
@admin_required
def download_report(report_type):
    # Create a string buffer to write CSV data
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Generate timestamp for filename
    timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
    filename = f"medrec_{report_type}_report_{timestamp}.csv"
    
    if report_type == 'users':
        # Users report
        writer.writerow(['ID', 'Email', 'Full Name', 'Role', 'Registration Date', 'Last Login', 'Total Predictions'])
        
        users = User.query.filter_by(role='patient').all()
        for user in users:
            prediction_count = Prediction.query.filter_by(user_id=user.id).count()
            writer.writerow([
                user.id,
                user.email,
                user.full_name or 'N/A',
                user.role,
                user.created_at.strftime('%Y-%m-%d %H:%M:%S') if user.created_at else 'N/A',
                user.updated_at.strftime('%Y-%m-%d %H:%M:%S') if user.updated_at else 'N/A',
                prediction_count
            ])
    
    elif report_type == 'predictions':
        prediction_medicine = db.Table(
        'prediction_medicine',
        db.Column('id', db.Integer, primary_key=True),
        db.Column('prediction_id', db.Integer, db.ForeignKey('prediction.id')),
        db.Column('medicine_id', db.Integer, db.ForeignKey('medicine.id')),
        db.Column('is_recommended', db.Boolean, default=True),
        db.Column('notes', db.Text),
        db.Column('created_at', db.DateTime, default=datetime.utcnow),
        extend_existing=True  # Allows redefinition if table is already mapped
    )
        # Predictions report
        writer.writerow([
        'ID', 'User', 'Disease', 'Symptoms', 'Confidence', 
        'Created At', 'Expert', 'Medicines (Dosage)'
    ])
        
        predictions = db.session.query(Prediction).all()
        for prediction in predictions:
            user = db.session.get(User, prediction.user_id)
            disease = db.session.get(Disease, prediction.disease_id)
            expert = db.session.get(User, prediction.reviewed_by) if prediction.reviewed_by else None
            

            medicines = db.session.query(Medicine)\
            .join(prediction_medicine, Medicine.id == prediction_medicine.c.medicine_id)\
            .filter(prediction_medicine.c.prediction_id == prediction.id)\
            .all()
            med_list = [f"{m.name} ({m.dosage})" for m in medicines] if medicines else ["None"]
            writer.writerow([
                prediction.id,
                user.email if user else 'N/A',
                disease.name if disease else 'N/A',
                prediction.symptoms,
                f"{prediction.confidence:.2f}%",
                prediction.created_at.strftime('%Y-%m-%d %H:%M:%S') if prediction.created_at else 'N/A',
                # 'Yes' if prediction.is_reviewed else 'No',
                # 'Yes' if prediction.is_approved else 'No',
                expert.email if expert else 'Not Assigned',
                  ", ".join(med_list)
            ])
    elif report_type == 'experts':
        # Medical experts report
        writer.writerow(['ID', 'Email', 'Full Name', 'Specialization', 'License Number', 'Approved', 'Cases Reviewed', 'Response Rate'])
        
        experts = User.query.filter_by(role='medical_expert').all()
        for expert in experts:
            cases_reviewed = Prediction.query.filter_by(reviewed_by=expert.id).count()
            total_assigned = max(cases_reviewed, 1)
            responded = Message.query.filter_by(sender_id=expert.id).distinct(Message.prediction_id).count()
            response_rate = int((responded / total_assigned) * 100)
            
            writer.writerow([
                expert.id,
                expert.email,
                expert.full_name or 'N/A',
                expert.specialization or 'N/A',
                expert.license_number or 'N/A',
                'Yes' if expert.is_approved else 'No',
                cases_reviewed,
                f"{response_rate}%"
            ])
    
    elif report_type == 'system':
        # System summary report
        writer.writerow(['Metric', 'Value'])
        
        # User statistics
        total_users = User.query.count()
        total_patients = User.query.filter_by(role='patient').count()
        total_experts = User.query.filter_by(role='medical_expert').count()
        approved_experts = User.query.filter_by(role='medical_expert', is_approved=True).count()
        
        # Prediction statistics
        total_predictions = Prediction.query.count()
        reviewed_predictions = Prediction.query.filter_by(is_reviewed=True).count()
        approved_predictions = Prediction.query.filter_by(is_approved=True).count()
        
        # Disease statistics
        total_diseases = Disease.query.count()
        ai_predicted_diseases = Disease.query.filter_by(is_ai_predicted=True).count()
        
        # Medicine statistics
        total_medicines = Medicine.query.count()
        
        # Message statistics
        total_messages = Message.query.count()
        
        # Write statistics to CSV
        writer.writerow(['Total Users', total_users])
        writer.writerow(['Total Patients', total_patients])
        writer.writerow(['Total Medical Experts', total_experts])
        writer.writerow(['Approved Medical Experts', approved_experts])
        writer.writerow(['Total Predictions', total_predictions])
        writer.writerow(['Reviewed Predictions', reviewed_predictions])
        writer.writerow(['Approved Predictions', approved_predictions])
        writer.writerow(['Total Diseases', total_diseases])
        writer.writerow(['AI Predicted Diseases', ai_predicted_diseases])
        writer.writerow(['Total Medicines', total_medicines])
        writer.writerow(['Total Messages', total_messages])
        writer.writerow(['Report Generated At', datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')])
    
    else:
        flash('Invalid report type requested.', 'danger')
        return redirect(url_for('admin.dashboard'))
    
    # Prepare the response
    output.seek(0)
    response = make_response(output.getvalue())
    response.headers["Content-Disposition"] = f"attachment; filename={filename}"
    response.headers["Content-type"] = "text/csv"
    
    return response

@bp.route('/init_sample_data')
@login_required
@no_cache
@admin_required
def init_sample_data():
    # Add sample diseases
    diseases = [
        {
            'name': 'Common Cold',
            'description': 'A viral infection of the upper respiratory tract, causing symptoms like runny nose, sore throat, and cough.',
            'medicines': [
                {
                    'name': 'Acetaminophen',
                    'description': 'Pain reliever and fever reducer',
                    'dosage': '500mg every 4-6 hours'
                },
                {
                    'name': 'Pseudoephedrine',
                    'description': 'Decongestant',
                    'dosage': '60mg every 4-6 hours'
                }
            ]
        },
        {
            'name': 'Influenza',
            'description': 'A viral infection that attacks your respiratory system, causing fever, body aches, and fatigue.',
            'medicines': [
                {
                    'name': 'Oseltamivir',
                    'description': 'Antiviral medication',
                    'dosage': '75mg twice daily for 5 days'
                },
                {
                    'name': 'Ibuprofen',
                    'description': 'Pain reliever and fever reducer',
                    'dosage': '400mg every 4-6 hours'
                }
            ]
        },
        {
            'name': 'Migraine',
            'description': 'A neurological condition causing severe headaches, often with nausea and sensitivity to light and sound.',
            'medicines': [
                {
                    'name': 'Sumatriptan',
                    'description': 'Migraine-specific medication',
                    'dosage': '50-100mg at onset of migraine'
                },
                {
                    'name': 'Rizatriptan',
                    'description': 'Migraine relief medication',
                    'dosage': '5-10mg as needed'
                }
            ]
        }
    ]

    for disease_data in diseases:
        # Check if disease already exists
        if not Disease.query.filter_by(name=disease_data['name']).first():
            disease = Disease(
                name=disease_data['name'],
                description=disease_data['description']
            )
            db.session.add(disease)
            db.session.flush()  # Get the disease ID

            # Add medicines for this disease
            for medicine_data in disease_data['medicines']:
                medicine = Medicine(
                    name=medicine_data['name'],
                    description=medicine_data['description'],
                    dosage=medicine_data['dosage'],
                    disease_id=disease.id
                )
                db.session.add(medicine)

    db.session.commit()
    flash('Sample diseases and medicines added successfully.', 'success')
    return redirect(url_for('main.index'))
