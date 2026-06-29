from flask import Blueprint, request, jsonify
from models import db
from auth import admin_required, hash_password, verify_password, generate_token
from embeddings import embedding_manager
from utils import validate_email, validate_password
from config import DUPLICATE_THRESHOLD

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/login', methods=['POST'])
def admin_login():
    """Admin login"""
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
    
    # Check if admin
    if user['role'] != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    
    # Generate token
    token = generate_token(user['id'], user['email'], user['role'])
    
    return jsonify({
        'message': 'Login successful',
        'token': token,
        'user': {
            'id': user['id'],
            'email': user['email'],
            'role': user['role']
        }
    }), 200

@admin_bp.route('/dashboard', methods=['GET'])
@admin_required
def get_dashboard(current_user):
    """Get dashboard statistics"""
    department = request.args.get('department')
    
    stats = db.get_dashboard_stats(department)
    
    return jsonify(stats), 200

@admin_bp.route('/qa', methods=['GET'])
@admin_required
def get_qa_pairs(current_user):
    """Get all Q&A pairs"""
    department = request.args.get('department')
    
    qa_pairs = db.get_all_qa_pairs(department=department)
    
    return jsonify({'qa_pairs': qa_pairs}), 200

@admin_bp.route('/qa', methods=['POST'])
@admin_required
def create_qa(current_user):
    """Create new Q&A pair"""
    data = request.get_json()
    
    question = data.get('question', '').strip()
    answer = data.get('answer', '').strip()
    department = data.get('department', '').strip()
    designation = data.get('designation', '').strip()
    tags = data.get('tags', [])
    
    if not question or not answer or not department or not designation:
        return jsonify({'error': 'Question, answer, department, and designation are required'}), 400
    
    # Check for duplicates
    duplicate_id = embedding_manager.check_duplicate(question, DUPLICATE_THRESHOLD)
    if duplicate_id:
        duplicate_qa = db.get_qa_pair(duplicate_id)
        return jsonify({
            'error': 'Similar question already exists',
            'duplicate': duplicate_qa
        }), 409
    
    # Create Q&A pair
    qa_id = db.create_qa_pair(question, answer, department, designation, tags, current_user['user_id'])
    
    # Add embedding
    embedding_manager.add_qa_embedding(qa_id, question, department)
    
    # Get created Q&A
    qa_pair = db.get_qa_pair(qa_id)
    
    return jsonify({
        'message': 'Q&A pair created successfully',
        'qa_pair': qa_pair
    }), 201

@admin_bp.route('/qa/<int:qa_id>', methods=['GET'])
@admin_required
def get_qa(current_user, qa_id):
    """Get specific Q&A pair"""
    qa_pair = db.get_qa_pair(qa_id)
    
    if not qa_pair:
        return jsonify({'error': 'Q&A pair not found'}), 404
    
    return jsonify(qa_pair), 200

@admin_bp.route('/qa/<int:qa_id>', methods=['PUT'])
@admin_required
def update_qa(current_user, qa_id):
    """Update Q&A pair"""
    data = request.get_json()
    
    question = data.get('question', '').strip() if 'question' in data else None
    answer = data.get('answer', '').strip() if 'answer' in data else None
    department = data.get('department', '').strip() if 'department' in data else None
    designation = data.get('designation', '').strip() if 'designation' in data else None
    tags = data.get('tags') if 'tags' in data else None
    
    # Update in database
    success = db.update_qa_pair(qa_id, question, answer, department, designation, tags)
    
    if not success:
        return jsonify({'error': 'Q&A pair not found'}), 404
    
    # Update embedding if question changed
    if question:
        qa_pair = db.get_qa_pair(qa_id)
        embedding_manager.update_qa_embedding(qa_id, question, qa_pair['department'])
    
    # Get updated Q&A
    qa_pair = db.get_qa_pair(qa_id)
    
    return jsonify({
        'message': 'Q&A pair updated successfully',
        'qa_pair': qa_pair
    }), 200

@admin_bp.route('/qa/<int:qa_id>', methods=['DELETE'])
@admin_required
def delete_qa(current_user, qa_id):
    """Delete Q&A pair"""
    success = db.delete_qa_pair(qa_id)
    
    if not success:
        return jsonify({'error': 'Q&A pair not found'}), 404
    
    # Delete embedding
    embedding_manager.delete_qa_embedding(qa_id)
    
    return jsonify({'message': 'Q&A pair deleted successfully'}), 200

@admin_bp.route('/unanswered', methods=['GET'])
@admin_required
def get_unanswered(current_user):
    """Get unanswered queries"""
    limit = request.args.get('limit', 100, type=int)
    
    queries = db.get_unanswered_queries(limit)
    
    return jsonify({'queries': queries}), 200

@admin_bp.route('/not-helpful', methods=['GET'])
@admin_required
def get_not_helpful(current_user):
    """Get queries marked as not helpful"""
    limit = request.args.get('limit', 100, type=int)
    
    queries = db.get_not_helpful_queries(limit)
    
    return jsonify({'queries': queries}), 200

@admin_bp.route('/analytics/trends', methods=['GET'])
@admin_required
def get_trends(current_user):
    """Get query trends"""
    days = request.args.get('days', 7, type=int)
    
    trends = db.get_query_trends(days)
    
    return jsonify({'trends': trends}), 200

@admin_bp.route('/rebuild-embeddings', methods=['POST'])
@admin_required
def rebuild_embeddings(current_user):
    """Rebuild all embeddings (maintenance operation)"""
    qa_pairs = db.get_all_qa_pairs()
    embedding_manager.rebuild_embeddings(qa_pairs)
    
    return jsonify({
        'message': 'Embeddings rebuilt successfully',
        'count': len(qa_pairs)
    }), 200

@admin_bp.route('/reports', methods=['GET'])
@admin_required
def get_reports(current_user):
    """Get all reported answers"""
    status = request.args.get('status')
    
    reports = db.get_all_reports(status)
    
    return jsonify({'reports': reports}), 200

@admin_bp.route('/reports/<int:report_id>', methods=['PUT'])
@admin_required
def update_report(current_user, report_id):
    """Update report status"""
    data = request.get_json()
    status = data.get('status')
    
    if status not in ['pending', 'resolved', 'dismissed']:
        return jsonify({'error': 'Invalid status'}), 400
    
    success = db.update_report_status(report_id, status)
    
    if not success:
        return jsonify({'error': 'Report not found'}), 404
    
    return jsonify({'message': 'Report status updated successfully'}), 200

