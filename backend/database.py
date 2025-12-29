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
        """Add scanned item to 'inventory' collection. Aggregates if name exists."""
        if not self.db: return None
        
        # Check if item exists (simple case-insensitive match)
        existing_items = self.search_items(data.get('name', ''))
        # Filter for exact-ish match to avoid "Apple Pie" matching "Apple" incorrectly if search is partial
        # But search_items is partial. Let's do exact match check.
        target_item = None
        for item in existing_items:
            if item.get('name', '').lower() == data.get('name', '').lower():
                target_item = item
                break
        
        if target_item:
            # Update quantity
            new_qty = self._sum_quantities(target_item.get('quantity'), data.get('quantity'))
            self.db.collection('inventory').document(target_item['id']).update({
                'quantity': new_qty,
                'updated_at': firestore.SERVER_TIMESTAMP
            })
            print(f"[INFO] Aggregated item {data['name']}. New Qty: {new_qty}")
            return target_item['id']
        else:
            # Create new
            doc_data = data.copy()
            doc_data['created_at'] = firestore.SERVER_TIMESTAMP
            doc_ref = self.db.collection('inventory').add(doc_data)
            return doc_ref[1].id

    def _sum_quantities(self, qty1, qty2):
        """Helper to sum two quantity strings if they are numbers."""
        try:
            # Try to treat as integers
            v1 = int(''.join(filter(str.isdigit, str(qty1)))) if any(c.isdigit() for c in str(qty1)) else 1
            v2 = int(''.join(filter(str.isdigit, str(qty2)))) if any(c.isdigit() for c in str(qty2)) else 1
            
            # Simple heuristic: if original had unit like 'g' or 'kg' or 'pcs', preserve it?
            # For now, just returning the number implies units are lost unless we detect them.
            # User asked to "increase the amount count", implying a counter is fine.
            # Let's try to keep the suffix of the first item if exists.
            
            import re
            match = re.search(r"[a-zA-Z]+", str(qty1))
            unit = match.group(0) if match else ""
            
            return f"{v1 + v2}{unit}"
        except:
            return f"{qty1}, {qty2}"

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
