import sqlite3
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("DB_Server")
DB_PATH = "data.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

# Initialize on startup
init_db()

@mcp.tool()
def add_note(title: str, content: str) -> str:
    """Add a new note to the database. Returns a confirmation message."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO notes (title, content) VALUES (?, ?)", (title, content))
    conn.commit()
    note_id = cursor.lastrowid
    conn.close()
    return f"Successfully added note '{title}' with ID {note_id}."

@mcp.tool()
def list_notes() -> str:
    """List all notes in the database with their IDs and titles."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, content, created_at FROM notes ORDER BY created_at DESC")
    rows = cursor.fetchall()
    conn.close()
    
    if not rows:
        return "No notes found in the database."
    
    output = []
    for row in rows:
        output.append(f"ID: {row[0]} | Title: {row[1]} | Content: {row[2]} | Created at: {row[3]}")
    return "\n".join(output)

@mcp.tool()
def search_notes(query: str) -> str:
    """Search for notes containing a query in the title or content."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, title, content, created_at FROM notes WHERE title LIKE ? OR content LIKE ? ORDER BY created_at DESC",
        (f"%{query}%", f"%{query}%")
    )
    rows = cursor.fetchall()
    conn.close()
    
    if not rows:
        return f"No notes found matching search query: '{query}'."
    
    output = []
    for row in rows:
        output.append(f"ID: {row[0]} | Title: {row[1]} | Content: {row[2]} | Created at: {row[3]}")
    return "\n".join(output)

@mcp.tool()
def delete_note(note_id: int) -> str:
    """Delete a note by its integer ID. Returns a confirmation message."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT title FROM notes WHERE id = ?", (note_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        return f"Note with ID {note_id} not found."
    
    title = row[0]
    cursor.execute("DELETE FROM notes WHERE id = ?", (note_id,))
    conn.commit()
    conn.close()
    return f"Successfully deleted note '{title}' (ID {note_id})."

if __name__ == "__main__":
    mcp.run(transport="stdio")
