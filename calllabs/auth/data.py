fake_users_db = {
    "amar": {
        "username": "amar",
        "email": "amar@emaik.com",
        "role": "admin",
        "hashed_password": "$2b$12$RT7Y81L2FwYzwg0DFXFMPuYH.RGg636rxuERlEtlf4ENFUa3eJeOK",  # password is 'amar123'
        "is_disabled": False,
    },
    "alice": {
        "username": "alice",
        "email": "alice@emaik.com",
        "role": "admin",
        "hashed_password": "2b$12$yMuzZaJl5QfRTINXrsISvuKaX3oqWsyMWzkhIBtSAwwDOkWQXUKq.",  # password is 'alice123'
        "is_disabled": False,
    },
    "test": {
        "username": "test",
        "email": "test@emaik.com",
        "role": "patient",
        "hashed_password": '$2b$12$.Z0PeKRAR0hA0j.ZJSGfi.DJXOkXNiWYbs1VKk.DEQxFDBJjk1fTa', # password is 'test123'
        "is_disabled": False,
    },
    
}

refresh_tokens = []
