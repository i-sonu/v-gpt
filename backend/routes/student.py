from flask import Blueprint, request, jsonify
from models import db
from auth import token_required, generate_session_id, hash_password, verify_password, generate_token
from embeddings import embedding_manager
from utils import rephrase_with_ollama, format_fallback_message, validate_email, validate_password
from config import SIMILARITY_THRESHOLD
import time

student_bp = Blueprint('student', __name__)

@student_bp.route('/register', methods=['POST'])
def register():
    """Student registration"""
    data = request.get_json()
    
    email = data.get('email')
    password = data.get('password')
    department = data.get('department')
    
    # Validation
    if not email or not password or not department:
        return jsonify({'error': 'Email, password, and department are required'}), 400
    
    if not validate_email(email):
        return jsonify({'error': 'Invalid email format'}), 400
    
    valid, msg = validate_password(password)
    if not valid:
        return jsonify({'error': msg}), 400
    
    # Hash password and create user
    password_hash = hash_password(password)
    user_id = db.create_user(email, password_hash, 'student', department)
    
    if not user_id:
        return jsonify({'error': 'Email already registered'}), 409
    
    # Generate token
    token = generate_token(user_id, email, 'student')
    
    return jsonify({
        'message': 'Registration successful',
        'token': token,
        'user': {
            'id': user_id,
            'email': email,
            'role': 'student',
            'department': department
        }
    }), 201

@student_bp.route('/login', methods=['POST'])
def login():
    """Student login"""
    data = request.get_json()
    
    email = data.get('email')
    password = data.get('password')
    
    if not email or not password:
        return jsonify({'error': 'Email and password are required'}), 400
    
    # Get user
    user = db.get_user_by_email(email)
    if not user:
        return jsonify({'error': 'Invalid email or password'}), 401
    
    # Verify password
    if not verify_password(password, user['password_hash']):
        return jsonify({'error': 'Invalid email or password'}), 401
    
    # Check if student
    if user['role'] != 'student':
        return jsonify({'error': 'Invalid credentials for student login'}), 401
    
    # Generate token
    token = generate_token(user['id'], user['email'], user['role'])
    
    return jsonify({
        'message': 'Login successful',
        'token': token,
        'user': {
            'id': user['id'],
            'email': user['email'],
            'role': user['role'],
            'department': user['department']
        }
    }), 200

@student_bp.route('/ask', methods=['POST'])
@token_required
def ask_question(current_user):
    """Student asks a question"""
    start_time = time.time()
    
    data = request.get_json()
    question = data.get('question', '').strip()
    
    if not question:
        return jsonify({'error': 'Question is required'}), 400
    
    user_id = current_user['user_id']
    user_department = db.get_user_by_id(user_id).get('department')
    
    # Generate session ID if not provided
    session_id = data.get('session_id') or generate_session_id()
    
    # Search for similar questions
    matches = embedding_manager.search_similar(question, department=user_department, top_k=1)
    
    matched_qa_id = None
    confidence = None
    answer = None
    
    if matches:
        # Found at least one match
        matched_qa_id = matches[0][0]
        confidence = matches[0][1]
        
        # Get answer from database
        qa_pair = db.get_qa_pair(matched_qa_id)
        if qa_pair:
            answer = qa_pair['answer']
            
            # If confidence is low, add disclaimer
            if confidence < SIMILARITY_THRESHOLD:
                disclaimer = f"⚠️ Note: This answer may not fully match your question (low confidence match). Here's the closest Query I found:\n\nQuestion: {qa_pair['question']}\n\nAnswer: "
                answer = disclaimer + answer
            else:
                # Optionally rephrase with Ollama for high-confidence matches only
                answer = rephrase_with_ollama(answer, question)
    else:
        # No matches at all (empty database)
        answer = format_fallback_message()
    
    # Log the query
    log_id = db.log_query(user_id, session_id, question, matched_qa_id, confidence, answer)
    
    response_time = time.time() - start_time
    
    return jsonify({
        'answer': answer,
        'confidence': confidence,
        'matched': matched_qa_id is not None,
        'log_id': log_id,
        'session_id': session_id,
        'response_time': round(response_time, 3)
    }), 200

@student_bp.route('/feedback', methods=['POST'])
@token_required
def submit_feedback(current_user):
    """Submit feedback on an answer"""
    data = request.get_json()
    
    log_id = data.get('log_id')
    feedback = data.get('feedback')  # 'helpful' or 'not_helpful'
    
    if not log_id or feedback not in ['helpful', 'not_helpful']:
        return jsonify({'error': 'Valid log_id and feedback (helpful/not_helpful) are required'}), 400
    
    # Update feedback
    success = db.update_query_feedback(log_id, feedback)
    
    if not success:
        return jsonify({'error': 'Failed to update feedback'}), 500
    
    return jsonify({'message': 'Feedback recorded successfully'}), 200

@student_bp.route('/profile', methods=['GET'])
@token_required
def get_profile(current_user):
    """Get student profile"""
    user = db.get_user_by_id(current_user['user_id'])
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    return jsonify({
        'id': user['id'],
        'email': user['email'],
        'department': user['department'],
        'created_at': user['created_at']
    }), 200

@student_bp.route('/history', methods=['GET'])
@token_required
def get_history(current_user):
    """Get query history for current user"""
    limit = request.args.get('limit', 50, type=int)
    user_id = current_user['user_id']
    
    history = db.get_user_query_history(user_id, limit)
    
    return jsonify({'history': history}), 200

@student_bp.route('/report', methods=['POST'])
@token_required
def report_answer(current_user):
    """Report an answer as incorrect"""
    data = request.get_json()
    
    log_id = data.get('log_id')
    message = data.get('message', '')
    
    if not log_id:
        return jsonify({'error': 'log_id is required'}), 400
    
    # Create report
    report_id = db.create_report(log_id, current_user['user_id'], message)
    
    return jsonify({
        'message': 'Report submitted successfully',
        'report_id': report_id
    }), 201

