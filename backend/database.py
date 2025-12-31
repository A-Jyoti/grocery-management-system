import firebase_admin
from firebase_admin import credentials, firestore
import os
import json
from datetime import datetime, timedelta

from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class FirestoreDB:
    def __init__(self):
        # Initialize Firebase Admin SDK
        cred_path = os.path.join(os.path.dirname(__file__), "serviceAccountKey.json")
        
        if not firebase_admin._apps:
            # Check for environment variable first (for Vercel/Production)
            firebase_creds = os.environ.get("FIREBASE_CREDENTIALS")
            
            if firebase_creds:
                try:
                    cred_dict = json.loads(firebase_creds)
                    cred = credentials.Certificate(cred_dict)
                    firebase_admin.initialize_app(cred)
                    print("Firebase initialized with credentials from FIREBASE_CREDENTIALS env var")
                except json.JSONDecodeError as e:
                    print(f"Error parsing FIREBASE_CREDENTIALS: {e}")
                except Exception as e:
                    print(f"Error initializing Firebase from env var: {e}")
            
            # Fallback to local file
            elif os.path.exists(cred_path):
                cred = credentials.Certificate(cred_path)
                firebase_admin.initialize_app(cred)
                print(f"Firebase initialized with credentials from {cred_path}")
            else:
                print(f"Warning: serviceAccountKey.json not found at {cred_path} and FIREBASE_CREDENTIALS not set. Database operations will fail.")
        
        self.db = firestore.client() if firebase_admin._apps else None

    def _get_inventory_ref(self, user_id: str):
        """Helper to get the inventory collection reference for a specific user."""
        if not self.db or not user_id: return None
        return self.db.collection('users').document(user_id).collection('inventory')

    def add_item(self, data: dict, user_id: str):
        """Add scanned item to user's 'inventory' collection. Aggregates if name exists."""
        if not self.db or not user_id: return None
        
        inventory_ref = self._get_inventory_ref(user_id)
        
        # Check if item exists (simple case-insensitive match)
        # Note: Ideally do a query, but scanning all for duplicate check is expensive if list is huge.
        # For now, we fetch all. Optimize later.
        existing_items = self.search_items(data.get('name', ''), user_id)
        
        target_item = None
        for item in existing_items:
            if item.get('name', '').lower() == data.get('name', '').lower():
                target_item = item
                break
        
        if target_item:
            # Update quantity
            new_qty = self._sum_quantities(target_item.get('quantity'), data.get('quantity'))
            inventory_ref.document(target_item['id']).update({
                'quantity': new_qty,
                'updated_at': firestore.SERVER_TIMESTAMP
            })
            print(f"[INFO] Aggregated item {data['name']} for user {user_id}. New Qty: {new_qty}")
            return target_item['id']
        else:
            # Create new
            doc_data = data.copy()
            doc_data['created_at'] = firestore.SERVER_TIMESTAMP
            doc_ref = inventory_ref.add(doc_data)
            return doc_ref[1].id

    def _sum_quantities(self, qty1, qty2):
        """Helper to sum two quantity strings if they are numbers."""
        try:
            # Try to treat as integers
            v1 = int(''.join(filter(str.isdigit, str(qty1)))) if any(c.isdigit() for c in str(qty1)) else 1
            v2 = int(''.join(filter(str.isdigit, str(qty2)))) if any(c.isdigit() for c in str(qty2)) else 1
            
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

    def get_all_items(self, user_id: str):
        """Retrieve all documents for a user."""
        if not self.db or not user_id: return []
        docs = self._get_inventory_ref(user_id).stream()
        items = []
        for doc in docs:
            item = doc.to_dict()
            item['id'] = doc.id
            items.append(self._convert_timestamps(item))
        return items

    def update_item_status(self, item_id: str, status: str, user_id: str):
        """Update stock level."""
        if not self.db or not user_id: return False
        doc_ref = self._get_inventory_ref(user_id).document(item_id)
        doc_ref.update({'status': status})
        return True

    def get_low_stock_items(self, user_id: str):
        """Filter items where status is 'Low'."""
        if not self.db or not user_id: return []
        docs = self._get_inventory_ref(user_id).where('status', '==', 'Low').stream()
        items = []
        for doc in docs:
            item = doc.to_dict()
            item['id'] = doc.id
            items.append(self._convert_timestamps(item))
        return items
    
    def get_empty_items(self, user_id: str):
        """Filter items where status is 'Empty'."""
        if not self.db or not user_id: return []
        docs = self._get_inventory_ref(user_id).where('status', '==', 'Empty').stream()
        items = []
        for doc in docs:
            item = doc.to_dict()
            item['id'] = doc.id
            items.append(self._convert_timestamps(item))
        return items

    def get_expiring_soon_items(self, user_id: str, days_threshold=10):
        """Get items expiring within X days."""
        if not self.db or not user_id: return []
        
        docs = self._get_inventory_ref(user_id).stream()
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
                
                if today <= exp_date <= threshold:
                    expiring.append(item)
                elif exp_date < today:
                    item['is_expired'] = True
                    expiring.append(item)
            except ValueError:
                pass 
                
        return expiring

    
    def delete_item_by_name(self, name_query: str, user_id: str):
        """Delete items matching the name query (case-insensitive partial match)."""
        if not self.db or not user_id: return False
        
        docs = self._get_inventory_ref(user_id).stream()
        deleted_count = 0
        
        for doc in docs:
            item = doc.to_dict()
            if name_query.lower() in item.get('name', '').lower():
                self._get_inventory_ref(user_id).document(doc.id).delete()
                deleted_count += 1
                
        return deleted_count

    def search_items(self, query: str, user_id: str):
        """Search items by name."""
        if not self.db or not user_id: return []
        docs = self._get_inventory_ref(user_id).stream()
        results = []
        for doc in docs:
            item = doc.to_dict()
            if query.lower() in item.get('name', '').lower():
                item['id'] = doc.id
                results.append(self._convert_timestamps(item))
        return results

db = FirestoreDB()
