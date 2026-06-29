from flask import Flask, jsonify
from flask_cors import CORS
import logging
from routes.student import student_bp
from routes.admin import admin_bp
from config import SECRET_KEY, DEBUG

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = SECRET_KEY
app.config['DEBUG'] = DEBUG

# Enable CORS for frontend
CORS(app, resources={
    r"/*": {
        "origins": ["http://localhost:3000", "http://localhost:5000"],
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization"]
    }
})

# Register blueprints
app.register_blueprint(student_bp, url_prefix='/api/student')
app.register_blueprint(admin_bp, url_prefix='/api/admin')

# Health check endpoint
@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    from models import db
    from embeddings import embedding_manager
    
    try:
        # Check database
        stats = db.get_dashboard_stats()
        
        # Check ChromaDB
        embedding_count = embedding_manager.get_embedding_count()
        
        return jsonify({
            'status': 'healthy',
            'database': 'connected',
            'embeddings': embedding_count,
            'total_qa': stats['total_qa']
        }), 200
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return jsonify({
            'status': 'unhealthy',
            'error': str(e)
        }), 500

# Error handlers
@app.errorhandler(404)
def not_found(e):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(e):
    logger.error(f"Internal server error: {e}")
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    logger.info("Starting V-GPT Backend Server...")
    logger.info("Backend running on http://localhost:5000")
    logger.info("Student API: http://localhost:5000/api/student")
    logger.info("Admin API: http://localhost:5000/api/admin")
    logger.info("Default admin credentials: admin@vgpt.local / admin123")
    
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=DEBUG,
        threaded=True
    )

