import firebase_admin
from firebase_admin import credentials, firestore
from .config import config
import os

class FirestoreDB:
    def __init__(self):
        # Initialize Firebase Admin SDK
        if not firebase_admin._apps:
            if os.path.exists(config.FIREBASE_CRED_PATH):
                cred = credentials.Certificate(config.FIREBASE_CRED_PATH)
                firebase_admin.initialize_app(cred)
                print(f"Firebase initialized with credentials from {config.FIREBASE_CRED_PATH}")
            else:
                print(f"Warning: serviceAccountKey.json not found at {config.FIREBASE_CRED_PATH}. Database operations will fail.")
        
        self.db = firestore.client() if firebase_admin._apps else None

    def add_item(self, data: dict):
        """Add scanned item to 'inventory' collection."""
        if not self.db: return None
        # Use name as document ID or auto-generate
        # Here we let Firestore auto-generate ID
        doc_ref = self.db.collection('inventory').add(data)
        return doc_ref[1].id

    def get_all_items(self):
        """Retrieve all documents."""
        if not self.db: return []
        docs = self.db.collection('inventory').stream()
        items = []
        for doc in docs:
            item = doc.to_dict()
            item['id'] = doc.id
            items.append(item)
        return items

    def update_item_status(self, item_id: str, status: str):
        """Update stock level."""
        if not self.db: return False
        doc_ref = self.db.collection('inventory').document(item_id)
        doc_ref.update({'status': status})
        return True

    def get_low_stock_items(self):
        """Filter items where status is 'Low'."""
        if not self.db: return []
        docs = self.db.collection('inventory').where('status', '==', 'Low').stream()
        items = []
        for doc in docs:
            item = doc.to_dict()
            item['id'] = doc.id
            items.append(item)
        return items

db = FirestoreDB()
