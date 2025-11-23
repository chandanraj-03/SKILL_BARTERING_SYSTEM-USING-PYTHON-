# Skill Endorsement System - Core Features
from database.db_manager import DatabaseManager

db_manager = DatabaseManager()

# ============= SKILL ENDORSEMENTS =============

def endorse_skill(skill_id, endorser_id, comment=None):
    """Endorse a user's skill"""
    try:
        query = """
            INSERT INTO skill_endorsements (skill_id, endorser_id, comment)
            VALUES (%s, %s, %s)
        """
        db_manager.execute_query(query, (skill_id, endorser_id, comment))
        return True
    except:
        return False

def get_skill_endorsements(skill_id):
    """Get all endorsements for a skill"""
    query = """
        SELECT 
            se.*,
            u.full_name as endorser_name
        FROM skill_endorsements se
        JOIN users u ON se.endorser_id = u.id
        WHERE se.skill_id = %s
        ORDER BY se.created_at DESC
    """
    return db_manager.fetch_all(query, (skill_id,))

def get_endorsement_count(skill_id):
    """Get count of endorsements for a skill"""
    query = "SELECT COUNT(*) as count FROM skill_endorsements WHERE skill_id = %s"
    result = db_manager.fetch_one(query, (skill_id,))
    return result['count'] if result else 0

