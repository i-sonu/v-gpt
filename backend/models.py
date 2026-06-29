import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any
import json
from config import DATABASE_PATH

class Database:
    """Database manager for V-GPT"""
    
    def __init__(self, db_path: Path = DATABASE_PATH):
        self.db_path = db_path
        self.init_db()
    
    def get_connection(self):
        """Get database connection"""
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_db(self):
        """Initialize database tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Users table (students and admins)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('student', 'admin')),
                department TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Q&A pairs table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS qa_pairs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question TEXT NOT NULL,
                answer TEXT NOT NULL,
                department TEXT,
                designation TEXT,
                tags TEXT,
                created_by INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                active BOOLEAN DEFAULT 1,
                FOREIGN KEY (created_by) REFERENCES users(id)
            )
        ''')
        
        # Query logs table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS query_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                session_id TEXT,
                question TEXT NOT NULL,
                matched_qa_id INTEGER,
                confidence REAL,
                answer TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                feedback TEXT CHECK(feedback IN ('helpful', 'not_helpful', NULL)),
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (matched_qa_id) REFERENCES qa_pairs(id)
            )
        ''')
        
        # Analytics table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS analytics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date DATE NOT NULL,
                department TEXT,
                total_queries INTEGER DEFAULT 0,
                answered_queries INTEGER DEFAULT 0,
                helpful_count INTEGER DEFAULT 0,
                not_helpful_count INTEGER DEFAULT 0,
                avg_confidence REAL DEFAULT 0.0,
                UNIQUE(date, department)
            )
        ''')
        
        # Reports table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                query_log_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                message TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'pending',
                FOREIGN KEY (query_log_id) REFERENCES query_logs(id),
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')
        
        conn.commit()
        conn.close()
        
        # Create default admin user if not exists
        self.create_default_admin()
    
    def create_default_admin(self):
        """Create default admin user"""
        from auth import hash_password
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                'INSERT INTO users (email, password_hash, role, department) VALUES (?, ?, ?, ?)',
                ('admin@vgpt.local', hash_password('admin123'), 'admin', 'Administration')
            )
            conn.commit()
        except sqlite3.IntegrityError:
            # Admin already exists
            pass
        finally:
            conn.close()
    
    # User operations
    def create_user(self, email: str, password_hash: str, role: str, department: str = None) -> Optional[int]:
        """Create new user"""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                'INSERT INTO users (email, password_hash, role, department) VALUES (?, ?, ?, ?)',
                (email, password_hash, role, department)
            )
            conn.commit()
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            return None
        finally:
            conn.close()
    
    def get_user_by_email(self, email: str) -> Optional[Dict]:
        """Get user by email"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE email = ?', (email,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None
    
    def get_user_by_id(self, user_id: int) -> Optional[Dict]:
        """Get user by ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None
    
    # Q&A operations
    def create_qa_pair(self, question: str, answer: str, department: str, 
                      designation: str, tags: List[str], created_by: int) -> int:
        """Create new Q&A pair"""
        conn = self.get_connection()
        cursor = conn.cursor()
        tags_str = json.dumps(tags) if tags else None
        cursor.execute(
            '''INSERT INTO qa_pairs (question, answer, department, designation, tags, created_by) 
               VALUES (?, ?, ?, ?, ?, ?)''',
            (question, answer, department, designation, tags_str, created_by)
        )
        conn.commit()
        qa_id = cursor.lastrowid
        conn.close()
        return qa_id
    
    def get_qa_pair(self, qa_id: int) -> Optional[Dict]:
        """Get Q&A pair by ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM qa_pairs WHERE id = ? AND active = 1', (qa_id,))
        row = cursor.fetchone()
        conn.close()
        if row:
            data = dict(row)
            data['tags'] = json.loads(data['tags']) if data['tags'] else []
            return data
        return None
    
    def get_all_qa_pairs(self, department: str = None, active_only: bool = True) -> List[Dict]:
        """Get all Q&A pairs"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        query = 'SELECT * FROM qa_pairs WHERE 1=1'
        params = []
        
        if active_only:
            query += ' AND active = 1'
        if department:
            query += ' AND department = ?'
            params.append(department)
        
        query += ' ORDER BY created_at DESC'
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        
        results = []
        for row in rows:
            data = dict(row)
            data['tags'] = json.loads(data['tags']) if data['tags'] else []
            results.append(data)
        return results
    
    def update_qa_pair(self, qa_id: int, question: str = None, answer: str = None,
                      department: str = None, designation: str = None, tags: List[str] = None) -> bool:
        """Update Q&A pair"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        updates = []
        params = []
        
        if question is not None:
            updates.append('question = ?')
            params.append(question)
        if answer is not None:
            updates.append('answer = ?')
            params.append(answer)
        if department is not None:
            updates.append('department = ?')
            params.append(department)
        if designation is not None:
            updates.append('designation = ?')
            params.append(designation)
        if tags is not None:
            updates.append('tags = ?')
            params.append(json.dumps(tags))
        
        if not updates:
            return False
        
        updates.append('updated_at = CURRENT_TIMESTAMP')
        params.append(qa_id)
        
        query = f'UPDATE qa_pairs SET {", ".join(updates)} WHERE id = ?'
        cursor.execute(query, params)
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        return success
    
    def delete_qa_pair(self, qa_id: int) -> bool:
        """Soft delete Q&A pair"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('UPDATE qa_pairs SET active = 0 WHERE id = ?', (qa_id,))
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        return success
    
    # Query log operations
    def log_query(self, user_id: Optional[int], session_id: str, question: str,
                 matched_qa_id: Optional[int], confidence: Optional[float], 
                 answer: str) -> int:
        """Log a student query"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            '''INSERT INTO query_logs 
               (user_id, session_id, question, matched_qa_id, confidence, answer)
               VALUES (?, ?, ?, ?, ?, ?)''',
            (user_id, session_id, question, matched_qa_id, confidence, answer)
        )
        conn.commit()
        log_id = cursor.lastrowid
        conn.close()
        return log_id
    
    def update_query_feedback(self, log_id: int, feedback: str) -> bool:
        """Update feedback for a query"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            'UPDATE query_logs SET feedback = ? WHERE id = ?',
            (feedback, log_id)
        )
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        return success
    
    def get_unanswered_queries(self, limit: int = 100) -> List[Dict]:
        """Get queries with low confidence or no match"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            '''SELECT * FROM query_logs 
               WHERE (confidence IS NULL OR confidence < 0.80) 
                 AND feedback IS NULL
               ORDER BY timestamp DESC 
               LIMIT ?''',
            (limit,)
        )
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    
    def get_not_helpful_queries(self, limit: int = 100) -> List[Dict]:
        """Get queries marked as not helpful"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            '''SELECT * FROM query_logs 
               WHERE feedback = 'not_helpful'
               ORDER BY timestamp DESC 
               LIMIT ?''',
            (limit,)
        )
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    
    # Analytics operations
    def get_dashboard_stats(self, department: str = None) -> Dict:
        """Get dashboard statistics"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Total Q&A pairs
        if department:
            cursor.execute('SELECT COUNT(*) FROM qa_pairs WHERE active = 1 AND department = ?', (department,))
        else:
            cursor.execute('SELECT COUNT(*) FROM qa_pairs WHERE active = 1')
        total_qa = cursor.fetchone()[0]
        
        # Total queries
        cursor.execute('SELECT COUNT(*) FROM query_logs')
        total_queries = cursor.fetchone()[0]
        
        # Helpful rate
        cursor.execute('''
            SELECT 
                COUNT(CASE WHEN feedback = 'helpful' THEN 1 END) as helpful,
                COUNT(CASE WHEN feedback = 'not_helpful' THEN 1 END) as not_helpful
            FROM query_logs
            WHERE feedback IS NOT NULL
        ''')
        feedback_row = cursor.fetchone()
        helpful = feedback_row[0] or 0
        not_helpful = feedback_row[1] or 0
        total_feedback = helpful + not_helpful
        helpful_rate = (helpful / total_feedback * 100) if total_feedback > 0 else 0
        
        # Unanswered queries
        cursor.execute('''
            SELECT COUNT(*) FROM query_logs 
            WHERE confidence IS NULL OR confidence < 0.80
        ''')
        unanswered = cursor.fetchone()[0]
        
        # Average confidence
        cursor.execute('SELECT AVG(confidence) FROM query_logs WHERE confidence IS NOT NULL')
        avg_confidence = cursor.fetchone()[0] or 0
        
        # Q&A by department
        cursor.execute('''
            SELECT department, COUNT(*) as count 
            FROM qa_pairs 
            WHERE active = 1 
            GROUP BY department
            ORDER BY count DESC
        ''')
        qa_by_dept = [{'department': row[0], 'count': row[1]} for row in cursor.fetchall()]
        
        conn.close()
        
        return {
            'total_qa': total_qa,
            'total_queries': total_queries,
            'helpful_rate': round(helpful_rate, 2),
            'helpful_count': helpful,
            'not_helpful_count': not_helpful,
            'unanswered_count': unanswered,
            'avg_confidence': round(avg_confidence, 2) if avg_confidence else 0,
            'qa_by_department': qa_by_dept
        }
    
    def get_query_trends(self, days: int = 7) -> List[Dict]:
        """Get query trends for last N days"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT 
                DATE(timestamp) as date,
                COUNT(*) as total,
                COUNT(CASE WHEN confidence >= 0.80 THEN 1 END) as answered,
                COUNT(CASE WHEN feedback = 'helpful' THEN 1 END) as helpful
            FROM query_logs
            WHERE timestamp >= DATE('now', ?)
            GROUP BY DATE(timestamp)
            ORDER BY date DESC
        ''', (f'-{days} days',))
        
        rows = cursor.fetchall()
        conn.close()
        return [{'date': row[0], 'total': row[1], 'answered': row[2], 'helpful': row[3]} 
                for row in rows]
    
    # Query history operations
    def get_user_query_history(self, user_id: int, limit: int = 50) -> List[Dict]:
        """Get query history for a specific user"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, question, answer, confidence, matched_qa_id, timestamp, feedback
            FROM query_logs
            WHERE user_id = ?
            ORDER BY timestamp DESC
            LIMIT ?
        ''', (user_id, limit))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    
    # Report operations
    def create_report(self, query_log_id: int, user_id: int, message: str) -> int:
        """Create a new report"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO reports (query_log_id, user_id, message) VALUES (?, ?, ?)',
            (query_log_id, user_id, message)
        )
        conn.commit()
        report_id = cursor.lastrowid
        conn.close()
        return report_id
    
    def get_all_reports(self, status: str = None) -> List[Dict]:
        """Get all reports with related information"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT 
                r.id, r.query_log_id, r.user_id, r.message, r.timestamp, r.status,
                ql.question, ql.answer, ql.matched_qa_id, ql.confidence,
                u.email as reporter_email,
                qa.question as matched_question, qa.created_by,
                qa.designation, qa.department,
                creator.email as creator_email
            FROM reports r
            JOIN query_logs ql ON r.query_log_id = ql.id
            JOIN users u ON r.user_id = u.id
            LEFT JOIN qa_pairs qa ON ql.matched_qa_id = qa.id
            LEFT JOIN users creator ON qa.created_by = creator.id
        '''
        
        if status:
            query += ' WHERE r.status = ?'
            cursor.execute(query + ' ORDER BY r.timestamp DESC', (status,))
        else:
            cursor.execute(query + ' ORDER BY r.timestamp DESC')
        
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    
    def update_report_status(self, report_id: int, status: str) -> bool:
        """Update report status"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('UPDATE reports SET status = ? WHERE id = ?', (status, report_id))
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        return success

# Singleton instance
db = Database()

