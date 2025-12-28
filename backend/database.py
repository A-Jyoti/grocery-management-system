import firebase_admin
from firebase_admin import credentials, firestore
import os
from datetime import datetime, timedelta

class FirestoreDB:
    def __init__(self):
        # Initialize Firebase Admin SDK
        cred_path = os.path.join(os.path.dirname(__file__), "serviceAccountKey.json")
        
        if not firebase_admin._apps:
            if os.path.exists(cred_path):
                cred = credentials.Certificate(cred_path)
                firebase_admin.initialize_app(cred)
                print(f"Firebase initialized with credentials from {cred_path}")
            else:
                print(f"Warning: serviceAccountKey.json not found at {cred_path}. Database operations will fail.")
        
        self.db = firestore.client() if firebase_admin._apps else None

    def add_item(self, data: dict):
        """Add scanned item to 'inventory' collection."""
        if not self.db: return None
        # Add basic timestamp
        doc_data = data.copy()
        doc_data['created_at'] = firestore.SERVER_TIMESTAMP
        doc_ref = self.db.collection('inventory').add(doc_data)
        return doc_ref[1].id

    def _convert_timestamps(self, data: dict):
        """Recursively convert datetime/Timestamp objects to strings."""
        for key, value in data.items():
            if hasattr(value, 'isoformat'):  # datetime or Timestamp
                 data[key] = value.isoformat()
            elif isinstance(value, dict):
                 self._convert_timestamps(value)
        return data

    def get_all_items(self):
        """Retrieve all documents."""
        if not self.db: return []
        docs = self.db.collection('inventory').stream()
        items = []
        for doc in docs:
            item = doc.to_dict()
            item['id'] = doc.id
            items.append(self._convert_timestamps(item))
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
            items.append(self._convert_timestamps(item))
        return items
    
    def get_empty_items(self):
        """Filter items where status is 'Empty'."""
        if not self.db: return []
        docs = self.db.collection('inventory').where('status', '==', 'Empty').stream()
        items = []
        for doc in docs:
            item = doc.to_dict()
            item['id'] = doc.id
            items.append(self._convert_timestamps(item))
        return items

    def get_expiring_soon_items(self, days_threshold=10):
        """Get items expiring within X days."""
        if not self.db: return []
        
        # This is a client-side filter for simplicity regarding date formats
        # Ideally, store dates as Timestamp objects in Firestore for efficient server-side querying
        docs = self.db.collection('inventory').stream()
        expiring = []
        
        today = datetime.now()
        threshold = today + timedelta(days=days_threshold)
        
        for doc in docs:
            item = doc.to_dict()
            item['id'] = doc.id
            item = self._convert_timestamps(item)
            
            expiry_str = item.get('expiry_date')
            if not expiry_str or expiry_str == 'N/A' or expiry_str == 'Example':
                continue
                
            try:
                # Try parsing ISO format YYYY-MM-DD
                exp_date = datetime.strptime(expiry_str, "%Y-%m-%d")
                
                # Check if expiring in the window (and not already expired ideally, or include expired)
                if today <= exp_date <= threshold:
                    expiring.append(item)
                elif exp_date < today:
                    item['is_expired'] = True
                    expiring.append(item) # Add expired items too?
            except ValueError:
                pass # access invalid date format
                
        return expiring

    
    def delete_item_by_name(self, name_query: str):
        """Delete items matching the name query (case-insensitive partial match)."""
        if not self.db: return False
        
        # Firestore doesn't support native case-insensitive search easily without external tools.
        # We will fetch all and filter in python for this prototype.
        docs = self.db.collection('inventory').stream()
        deleted_count = 0
        
        for doc in docs:
            item = doc.to_dict()
            if name_query.lower() in item.get('name', '').lower():
                self.db.collection('inventory').document(doc.id).delete()
                deleted_count += 1
                
        return deleted_count

    def search_items(self, query: str):
        """Search items by name."""
        if not self.db: return []
        docs = self.db.collection('inventory').stream()
        results = []
        for doc in docs:
            item = doc.to_dict()
            if query.lower() in item.get('name', '').lower():
                item['id'] = doc.id
                results.append(self._convert_timestamps(item))
        return results

db = FirestoreDB()
