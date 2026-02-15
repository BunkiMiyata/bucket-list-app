import sqlite3
import os
from datetime import datetime
from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any

# --- Interfaces ---

class BaseRepository(ABC):
    @abstractmethod
    def add_item(self, user_id: str, title: str, due_date: str, note: Optional[str] = None) -> Dict[str, Any]:
        pass

    @abstractmethod
    def get_items(self, user_id: str) -> List[Dict[str, Any]]:
        pass

    @abstractmethod
    def update_item(self, item_id: int, **kwargs) -> Dict[str, Any]:
        pass

    @abstractmethod
    def delete_item(self, item_id: int) -> bool:
        pass


# --- SQLite Implementation (v0) ---

class SQLiteRepository(BaseRepository):
    def __init__(self, db_path: str = "bucket_list.db"):
        self.db_path = db_path
        self._init_db()

    def _get_connection(self):
        return sqlite3.connect(self.db_path)

    def _init_db(self):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS bucket_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                title TEXT NOT NULL,
                due_date TEXT NOT NULL,
                note TEXT,
                status TEXT NOT NULL DEFAULT 'todo',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        ''')
        conn.commit()
        conn.close()

    def add_item(self, user_id: str, title: str, due_date: str, note: Optional[str] = None) -> Dict[str, Any]:
        now = datetime.now().isoformat()
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO bucket_items (user_id, title, due_date, note, status, created_at, updated_at)
            VALUES (?, ?, ?, ?, 'todo', ?, ?)
        ''', (user_id, title, due_date, note, now, now))
        item_id = cursor.lastrowid
        conn.commit()
        
        # Fetch the created item to return it
        cursor.execute('SELECT * FROM bucket_items WHERE id = ?', (item_id,))
        row = cursor.fetchone()
        conn.close()
        
        return self._row_to_dict(row)

    def get_items(self, user_id: str) -> List[Dict[str, Any]]:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM bucket_items WHERE user_id = ? ORDER BY due_date ASC', (user_id,))
        rows = cursor.fetchall()
        conn.close()
        return [self._row_to_dict(row) for row in rows]

    def update_item(self, item_id: int, **kwargs) -> Dict[str, Any]:
        allowed_keys = {'title', 'due_date', 'note', 'status'}
        updates = {k: v for k, v in kwargs.items() if k in allowed_keys}
        if not updates:
            return None

        updates['updated_at'] = datetime.now().isoformat()
        
        set_clause = ", ".join([f"{k} = ?" for k in updates.keys()])
        values = list(updates.values())
        values.append(item_id)

        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(f'''
            UPDATE bucket_items
            SET {set_clause}
            WHERE id = ?
        ''', values)
        conn.commit()

        cursor.execute('SELECT * FROM bucket_items WHERE id = ?', (item_id,))
        row = cursor.fetchone()
        conn.close()
        return self._row_to_dict(row) if row else None

    def delete_item(self, item_id: int) -> bool:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM bucket_items WHERE id = ?', (item_id,))
        conn.commit()
        deleted = cursor.rowcount > 0
        conn.close()
        return deleted

    def _row_to_dict(self, row):
        return {
            "id": row[0],
            "user_id": row[1],
            "title": row[2],
            "due_date": row[3],
            "note": row[4],
            "status": row[5],
            "created_at": row[6],
            "updated_at": row[7]
        }


# --- Supabase Implementation (v1 Skeleton) ---

class SupabaseRepository(BaseRepository):
    def __init__(self, url: str, key: str):
        # from supabase import create_client
        # self.supabase = create_client(url, key)
        pass

    def add_item(self, user_id: str, title: str, due_date: str, note: Optional[str] = None) -> Dict[str, Any]:
        # data = {
        #     "user_id": user_id,
        #     "title": title,
        #     "due_date": due_date,
        #     "note": note,
        #     "status": "todo"
        # }
        # response = self.supabase.table("bucket_items").insert(data).execute()
        # return response.data[0]
        raise NotImplementedError("Supabase integration is planned for v1.")

    def get_items(self, user_id: str) -> List[Dict[str, Any]]:
        # response = self.supabase.table("bucket_items").select("*").eq("user_id", user_id).execute()
        # return response.data
        raise NotImplementedError("Supabase integration is planned for v1.")

    def update_item(self, item_id: int, **kwargs) -> Dict[str, Any]:
        # response = self.supabase.table("bucket_items").update(kwargs).eq("id", item_id).execute()
        # return response.data[0]
        raise NotImplementedError("Supabase integration is planned for v1.")

    def delete_item(self, item_id: int) -> bool:
        # response = self.supabase.table("bucket_items").delete().eq("id", item_id).execute()
        # return len(response.data) > 0
        raise NotImplementedError("Supabase integration is planned for v1.")
