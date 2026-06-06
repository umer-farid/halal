import sqlite3

def init_db():
    conn = sqlite3.connect("halal.db")
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS ingredients (
        name TEXT PRIMARY KEY,
        status TEXT
    )
    """)
    
    c.execute("""
    CREATE TABLE IF NOT EXISTS common_words (
        name TEXT PRIMARY KEY
    )
    """)

    # HARAM ingredients
    haram_items = [
        ("pork", "haram"),
        ("PORK FLAVOUR", "haram"),
        ("pork flavour", "haram"),
        ("돼지고기", "haram"),
        ("alcohol", "haram"),
        ("ethanol", "haram"),
        ("wine", "haram"),
        ("beer", "haram"),
        ("lard", "haram"),
        ("bacon", "haram"),
        ("ham", "haram"),
        ("gelatin (pork)", "haram"),
        ("enzymes (pork)", "haram"),
    ]
    
    # DOUBTFUL ingredients
    doubtful_items = [
        ("gelatin", "doubtful"),
        ("emulsifier", "doubtful"),
        ("enzymes", "doubtful"),
        ("monoglyceride", "doubtful"),
        ("diglyceride", "doubtful"),
        ("e471", "doubtful"),
        ("e472", "doubtful"),
        ("e441", "doubtful"),
    ]
    
    # HALAL ingredients (only real food items, NOT common words)
    halal_items = [
        ("chicken", "halal"),
        ("beef", "halal"),
        ("lamb", "halal"),
        ("fish", "halal"),
        ("vegetable", "halal"),
        ("sugar", "halal"),
        ("salt", "halal"),
        ("flour", "halal"),
        ("wheat", "halal"),
        ("rice", "halal"),
        ("noodle", "halal"),
        ("spice", "halal"),
        ("msg", "halal"),
        ("monosodium glutamate", "halal"),
    ]
    
    # Common words to IGNORE (not ingredients)
    common_words = [
        "packs", "pack", "gram", "g", "kg", "flavour", "flavoured", 
        "net", "weight", "serving", "suggestion", "house", "ofyum",
        "hot", "spicy", "noodles", "added", "free", "no", "with",
        "contains", "ingredients", "product", "made", "produced",
        "distributed", "best", "before", "expiry", "date", "store",
        "keep", "refrigerate", "ready", "eat", "cooking", "instruction",
        "serving", "suggestion", "of", "yum", "hot", "n", "spicy", "flavoured"
    ]

    # Insert all data
    for item in haram_items + doubtful_items + halal_items:
        c.execute("INSERT OR IGNORE INTO ingredients VALUES (?,?)", item)
    
    for word in common_words:
        c.execute("INSERT OR IGNORE INTO common_words VALUES (?)", (word.lower(),))

    conn.commit()
    conn.close()


def check_ingredient(word):
    conn = sqlite3.connect("halal.db")
    c = conn.cursor()
    c.execute("SELECT status FROM ingredients WHERE name=?", (word.lower(),))
    result = c.fetchone()
    conn.close()
    return result[0] if result else "unknown"


def is_common_word(word):
    """Check if word is a common non-ingredient word"""
    conn = sqlite3.connect("halal.db")
    c = conn.cursor()
    c.execute("SELECT name FROM common_words WHERE name=?", (word.lower(),))
    result = c.fetchone()
    conn.close()
    return result is not None