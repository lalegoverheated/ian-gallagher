# memory_handler.py

import chromadb
from chromadb.config import Settings
import uuid
import os

class MemoryHandler:
    def __init__(self, persist_directory="./chroma_db"):
        self.client = chromadb.PersistentClient(path=persist_directory)
        self.collection = self.client.get_or_create_collection(name="conversation_history")

    def add_memory(self, user_id: int, message: str, response: str):
        """Добавляет пару (сообщение пользователя, ответ бота) в память."""
        # Сохраняем не сами тексты, а их суть, чтобы не перегружать память
        memory_text = f"User: {message}\nYen: {response}"
        self.collection.add(
            documents=[memory_text],
            metadatas={"user_id": user_id},
            ids=[str(uuid.uuid4())]
        )

    def get_recent_context(self, user_id: int, n_results=5):
        """Получает последние N воспоминаний для контекста."""
        try:
            results = self.collection.query(
                query_texts=[""],
                where={"user_id": user_id},
                n_results=n_results
            )
            if results and results['documents']:
                # Объединяем все воспоминания в один текст
                return "\n".join([doc for sublist in results['documents'] for doc in sublist])
            return ""
        except Exception as e:
            print(f"Error getting context: {e}")
            return ""

# Создаем глобальный экземпляр обработчика памяти
memory_handler = MemoryHandler()
