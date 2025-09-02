from flask import Blueprint, render_template, flash, redirect, url_for, request, jsonify
from app.models import Chat, Message, User, Prediction 
from app import db 
from flask_login import login_required, current_user
from datetime import datetime
from app.chat import bp
from app.decorators import no_cache



def get_user_direct_conversations(user_id):
    """Helper to fetch a list of all direct chat partners for a user using the Chat model."""
    all_user_messages = Chat.query.filter(
        (Chat.sender_id == user_id) |
        (Chat.recipient_id == user_id)
    ).order_by(Chat.created_at.desc()).all()

    conversations = []
    seen_chat_partners = set()

    for msg in all_user_messages:
        other_party_id = msg.sender_id if msg.sender_id != user_id else msg.recipient_id

        if other_party_id not in seen_chat_partners:
            seen_chat_partners.add(other_party_id)
            other_party_user = User.query.get(other_party_id)
            if other_party_user:
                last_msg_with_partner = Chat.query.filter(
                    ((Chat.sender_id == user_id) & (Chat.recipient_id == other_party_id)) |
                    ((Chat.sender_id == other_party_id) & (Chat.recipient_id == user_id))
                ).order_by(Chat.created_at.desc()).first()

                conversations.append({
                    'full_name': other_party_user.full_name,
                    'last_message_time': last_msg_with_partner.created_at if last_msg_with_partner else msg.created_at,
                    'user_id': other_party_id,
                })
    conversations.sort(key=lambda x: x['last_message_time'], reverse=True)
    return conversations

# Route to display chat options for admin/expert
@bp.route('/admin_expert_chat')
@login_required
@no_cache
def admin_expert_chat():
    if current_user.role == 'admin':
        # Admin sees all approved medical experts to chat with
        experts = User.query.filter_by(role='medical_expert', is_approved=True).all()
        return render_template('admin_expert_chat_admin.html', experts=experts)
    elif current_user.role == 'medical_expert':
        # Expert only sees admins as an option
        admins = User.query.filter_by(role='admin').all() # Get all admins
        return render_template('admin_expert_chat_expert.html', admins=admins)
    else:
        flash('Unauthorized access to this chat feature.', 'danger')
        return redirect(url_for('index')) # Redirect to a safe page if unauthorized

# Route for specific admin/expert conversation
@bp.route('/admin_expert_conversation/<int:user_id>')
@login_required
@no_cache
def admin_expert_conversation(user_id):
    other_user = User.query.get_or_404(user_id)

    # Authorization check: ensures only admin-expert and expert-admin chats are allowed here
    is_valid_chat_partner = (current_user.role == 'admin' and other_user.role == 'medical_expert') or \
                             (current_user.role == 'medical_expert' and other_user.role == 'admin')

    if not is_valid_chat_partner:
        flash('Unauthorized access to this specific conversation type.', 'danger')
        return redirect(url_for('admin_expert_chat'))

    # Fetch messages using the 'Chat' model (no prediction_id filtering needed)
    messages = Chat.query.filter(
        ((Chat.sender_id == current_user.id) & (Chat.recipient_id == user_id)) |
        ((Chat.sender_id == user_id) & (Chat.recipient_id == current_user.id))
    ).order_by(Chat.created_at.asc()).all()

    # Mark messages as read
    for msg in messages:
        if msg.recipient_id == current_user.id and not msg.is_read:
            msg.is_read = True
    db.session.commit()

    last_message_id_initial = messages[-1].id if messages else 0

    return render_template('admin_expert_conversation.html',
                           other_user=other_user,
                           messages=messages,
                           last_message_id_initial=last_message_id_initial)

# Route to send messages in admin/expert chat
@bp.route('/admin_expert_send_message', methods=['POST'])
@login_required
@no_cache
def admin_expert_send_message():
    data = request.get_json()
    recipient_id = data.get('recipient_id')
    message_body = data.get('message')

    if not recipient_id or not message_body:
        return jsonify(success=False, message='Recipient and message cannot be empty'), 400

    recipient_user = User.query.get(recipient_id)
    if not recipient_user:
        return jsonify(success=False, message='Recipient not found.'), 404

    # Ensure valid roles for this chat type
    is_valid_chat_roles = (current_user.role == 'admin' and recipient_user.role == 'medical_expert') or \
                           (current_user.role == 'medical_expert' and recipient_user.role == 'admin')

    if not is_valid_chat_roles:
        return jsonify(success=False, message='Invalid recipient for this chat type.'), 403

    # Create new message using the 'Chat' model
    new_chat_message = Chat(
        sender_id=current_user.id,
        recipient_id=recipient_id,
        body=message_body,
        created_at=datetime.utcnow(),
        is_read=False
    )
    db.session.add(new_chat_message)
    db.session.commit()

    message_data = {
        'id': new_chat_message.id,
        'sender_id': new_chat_message.sender_id,
        'recipient_id': new_chat_message.recipient_id,
        'body': new_chat_message.body,
        'created_at': new_chat_message.created_at.strftime('%H:%M %p') # Format for display
    }
    return jsonify(success=True, message_data=message_data)

# Route to get new messages in admin/expert chat
@bp.route('/admin_expert_get_new_messages/<int:user_id>/<int:last_message_id>')
@login_required
@no_cache
def admin_expert_get_new_messages(user_id, last_message_id):
    # Fetch new messages using the 'Chat' model
    new_messages = Chat.query.filter(
        ((Chat.sender_id == user_id) & (Chat.recipient_id == current_user.id)) |
        ((Chat.sender_id == current_user.id) & (Chat.recipient_id == user_id)),
        Chat.id > last_message_id
    ).order_by(Chat.created_at.asc()).all()

    for msg in new_messages:
        if msg.recipient_id == current_user.id and not msg.is_read:
            msg.is_read = True
    db.session.commit()

    messages_data = [{
        'id': msg.id,
        'sender_id': msg.sender_id,
        'recipient_id': msg.recipient_id,
        'body': msg.body,
        'created_at': msg.created_at.strftime('%H:%M %p')
    } for msg in new_messages]

    return jsonify(success=True, messages=messages_data)
