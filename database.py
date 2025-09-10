import sqlite3

def initialize_database():
    conn = sqlite3.connect('vidyanti.db')
    cursor = conn.cursor()

    # Create users table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY,
        username TEXT UNIQUE NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL
    )''')

    # Create knowledge_sources table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS knowledge_sources (
        id INTEGER PRIMARY KEY,
        user_id INTEGER,
        collection_name TEXT NOT NULL,
        source_type TEXT NOT NULL,
        source_identifier TEXT NOT NULL,
        status TEXT NOT NULL,
        keywords TEXT,
        tags TEXT,
        description TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )''')
    
    # Create knowledge_base_config table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS knowledge_base_config (
        id INTEGER PRIMARY KEY,
        user_id INTEGER,
        embedding_model TEXT DEFAULT 'all-MiniLM-L6-v2',
        search_algorithm TEXT DEFAULT 'similarity',
        chunk_size INTEGER DEFAULT 1000,
        chunk_overlap INTEGER DEFAULT 200,
        max_results INTEGER DEFAULT 5,
        similarity_threshold REAL DEFAULT 0.7,
        huggingface_api_key TEXT DEFAULT '',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )''')
    
    # Create knowledge_tags table for better tag management
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS knowledge_tags (
        id INTEGER PRIMARY KEY,
        user_id INTEGER,
        tag_name TEXT NOT NULL,
        color TEXT DEFAULT '#3b82f6',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id),
        UNIQUE(user_id, tag_name)
    )''')
    
    # Create templates table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS templates (
        id INTEGER PRIMARY KEY,
        user_id INTEGER,
        name TEXT NOT NULL,
        source TEXT,
        category TEXT NOT NULL,
        status TEXT NOT NULL,
        content TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )''')
    
    # Create documents table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS documents (
        id INTEGER PRIMARY KEY,
        user_id INTEGER,
        name TEXT NOT NULL,
        content TEXT NOT NULL,
        status TEXT NOT NULL,
        type TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )''')
    
    # Create categories table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS categories (
        id INTEGER PRIMARY KEY,
        name TEXT UNIQUE NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')
    
    # Create sources table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS sources (
        id INTEGER PRIMARY KEY,
        name TEXT UNIQUE NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')
    
    # Insert default categories
    default_categories = ["Question Paper", "Presentation", "Assignment", "Quiz"]
    for category in default_categories:
        cursor.execute("INSERT OR IGNORE INTO categories (name) VALUES (?)", (category,))
    
    # Insert default sources
    default_sources = ["CBSE Board", "State Board", "School District", "Custom"]
    for source in default_sources:
        cursor.execute("INSERT OR IGNORE INTO sources (name) VALUES (?)", (source,))
    
    # Create llm_config table for LLM provider settings
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS llm_config (
        id INTEGER PRIMARY KEY,
        user_id INTEGER,
        llm_provider TEXT NOT NULL,
        llm_api_url TEXT NOT NULL,
        llm_api_key TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )''')
    
    # Create user_preferences table for UI settings including font preferences
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS user_preferences (
        id INTEGER PRIMARY KEY,
        user_id INTEGER,
        font_family TEXT DEFAULT 'Arial',
        font_size INTEGER DEFAULT 14,
        show_page_numbers BOOLEAN DEFAULT 1,
        auto_save BOOLEAN DEFAULT 1,
        show_line_numbers BOOLEAN DEFAULT 1,
        word_wrap BOOLEAN DEFAULT 1,
        spell_check BOOLEAN DEFAULT 0,
        editor_theme TEXT DEFAULT 'github',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )''')
    
    # Insert default knowledge tags for all users (will be created per user when they first login)
    default_tags = [
        ("mathematics", "#3b82f6"), ("science", "#10b981"), ("history", "#f59e0b"),
        ("literature", "#8b5cf6"), ("physics", "#ef4444"), ("chemistry", "#06b6d4"),
        ("biology", "#84cc16"), ("geography", "#f97316"), ("economics", "#ec4899"),
        ("general", "#6b7280")
    ]

    conn.commit()
    conn.close()
    print("Vidyanti database initialized successfully.")

if __name__ == '__main__':
    initialize_database()
